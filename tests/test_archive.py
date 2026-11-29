import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from portal.archive import (
    ACCOUNTS,
    ALLOWED_ROLES,
    REDACTED,
    create_server,
    generate_records,
)
from portal.service import Service
from portal.sqlite import SQLiteStorage


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.records = generate_records()
        self.tokens = {role: f"test-{role}" for role in ALLOWED_ROLES}
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        storage = SQLiteStorage(Path(temporary.name) / "requests.sqlite3")
        storage.initialize()
        service = Service(
            storage, {name: account[1] for name, account in ACCOUNTS.items()}
        )
        self.server = create_server(0, self.records, self.tokens, service)
        self.addCleanup(self.server.server_close)

    def request(self, method, path, **fields):
        body = urlencode(fields)
        wire = (
            f"{method} {path} HTTP/1.0\r\n"
            f"Host: 127.0.0.1:{self.server.server_port}\r\n"
            f"Content-Length: {len(body)}\r\n\r\n{body}"
        )
        cls = self.server.RequestHandlerClass
        handler = cls.__new__(cls)
        handler.server = self.server
        handler.rfile = BytesIO(wire.encode())
        handler.wfile = BytesIO()
        handler.handle_one_request()
        headers, page = handler.wfile.getvalue().decode().split("\r\n\r\n", 1)
        self.assertIn("Cache-Control: no-store", headers)
        return int(headers.split()[1]), page

    def test_landing_page_contains_only_public_fields(self):
        status, page = self.request("GET", "/")
        self.assertEqual(status, 200)
        for identifier in self.records:
            self.assertIn(f'<option value="{identifier}">', page)
        for record in self.records.values():
            self.assertNotIn(record.archive_location, page)
            self.assertNotIn(record.internal_reference, page)

    def test_all_roles_receive_the_expected_fields(self):
        for record in self.records.values():
            for role, token in self.tokens.items():
                with self.subTest(record=record.identifier, role=role):
                    status, page = self.request(
                        "POST", "/record", token=token, record=record.identifier
                    )
                    self.assertEqual(status, 200)
                    self.assertEqual(record.archive_location in page, role != "viewer")
                    self.assertEqual(
                        record.internal_reference in page, role == "host-admin"
                    )
                    self.assertEqual(
                        page.count(REDACTED),
                        {"viewer": 2, "reviewer": 1, "admin": 1, "host-admin": 0}[role],
                    )

    def test_invalid_token_and_unknown_record(self):
        for record in self.records.values():
            with self.subTest(record=record.identifier):
                status, page = self.request(
                    "POST", "/record", record=record.identifier, **{"token": "invalid"}
                )
                self.assertEqual(status, 403)
                self.assertNotIn(record.internal_reference, page)
                self.assertNotIn(record.archive_location, page)
        status, _ = self.request(
            "POST", "/record", token=self.tokens["host-admin"], record="unknown"
        )
        self.assertEqual(status, 404)

    def test_service_request_workflow(self):
        def action(role, operation, **fields):
            return self.request(
                "POST",
                "/requests",
                token=self.tokens[role],
                operation=operation,
                **fields,
            )

        fields = {"record": "DEMO-001", "text": "Review for class", "key": "create"}
        status, page = action("viewer", "create", **fields)
        self.assertEqual(status, 200)
        request_id = page.split("&quot;request_id&quot;: &quot;")[1].split("&quot;")[0]
        self.assertIn(
            "&quot;replayed&quot;: true", action("viewer", "create", **fields)[1]
        )
        target = {"request_id": request_id}
        self.assertEqual(action("reviewer", "assign", key="assign", **target)[0], 200)
        self.assertEqual(
            action("admin", "status", key="early", status="CLOSED", **target)[0], 409
        )
        self.assertEqual(
            action("reviewer", "note", key="note", text="Internal", **target)[0], 200
        )
        self.assertNotIn("Internal", action("viewer", "get", **target)[1])
        self.assertIn("Internal", action("admin", "get", **target)[1])
        for status in ("IN_PROGRESS", "RESOLVED"):
            self.assertEqual(
                action("reviewer", "status", key=status, status=status, **target)[0],
                200,
            )
        self.assertEqual(
            action("reviewer", "status", key="close", status="CLOSED", **target)[0], 403
        )
        self.assertEqual(
            action("admin", "status", key="close", status="CLOSED", **target)[0], 200
        )
        self.assertIn(request_id, action("viewer", "list", status="CLOSED")[1])
        self.assertNotIn(request_id, action("viewer", "list", status="NEW")[1])
