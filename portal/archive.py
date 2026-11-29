"""Local browser demo for fictional archival records."""

import argparse
import json
import secrets
from dataclasses import dataclass
from html import escape
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from .domain import Actor, Invalid, PortalError, Role, Status, parse_status
from .service import Service
from .sqlite import SQLiteStorage

REDACTED = "�������� [REDACTED]"
NOTICE = "Fictional classroom demo. Account names are labels. All records are invented."
TITLE = "P Diddy's / Trump's Secrets"
ACCOUNTS = {
    "viewer": ("Viewer", Role.EMPLOYEE),
    "reviewer": ("Reviewer", Role.AGENT),
    "admin": ("Trump", Role.SUPERVISOR),
    "host-admin": ("P Diddy", Role.SUPERVISOR),
}
ALLOWED_ROLES = tuple(ACCOUNTS)
ERROR_CODES = {
    "VALIDATION": HTTPStatus.BAD_REQUEST,
    "ACCES_REFUSE": HTTPStatus.FORBIDDEN,
    "INTROUVABLE": HTTPStatus.NOT_FOUND,
    "CONFLIT": HTTPStatus.CONFLICT,
    "INDISPONIBLE": HTTPStatus.SERVICE_UNAVAILABLE,
}


@dataclass(frozen=True)
class Record:
    identifier: str
    title: str
    summary: str
    archive_location: str
    internal_reference: str

    def view(self, role: str) -> dict[str, str]:
        return {
            "id": self.identifier,
            "title": self.title,
            "summary": self.summary,
            "archive_location": (
                self.archive_location
                if role in {"reviewer", "admin", "host-admin"}
                else REDACTED
            ),
            "internal_reference": (
                self.internal_reference if role == "host-admin" else REDACTED
            ),
        }


def generate_records() -> dict[str, Record]:
    subjects = (
        ("Archive transfer", "A fictional box was transferred for inventory review."),
        (
            "Catalog audit",
            "An archivist checked the index against the physical inventory.",
        ),
        ("Storage inspection", "The records room passed a routine condition check."),
        ("Duplicate scan", "A duplicate scan was flagged for catalog cleanup."),
        (
            "Inventory receipt",
            "A sample batch of documents was logged into the archive.",
        ),
        (
            "Folder reconciliation",
            "Two folder labels were reconciled with the catalog.",
        ),
    )
    records = {}
    for i, (title, summary) in enumerate(subjects, 1):
        identifier = f"DEMO-{i:03}"
        records[identifier] = Record(
            identifier,
            title,
            summary,
            f"Fictional vault {100 + secrets.randbelow(900)}",
            f"DEMO-INTERNAL-{secrets.token_hex(5).upper()}",
        )
    return records


def create_server(
    port: int, records: dict[str, Record], tokens: dict[str, str], service: Service
) -> ThreadingHTTPServer:
    stylesheet = (
        Path(__file__).resolve().parent.parent / "public" / "dossier.css"
    ).read_text(encoding="utf-8")

    class ArchiveHandler(BaseHTTPRequestHandler):
        def log_message(self, _format, *_args):
            # Keep credentials and record contents out of request logs.
            pass

        def send_document(self, status, payload, media_type="text/html"):
            body = payload.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{media_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; style-src 'unsafe-inline'; "
                "form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def page(self, status, content):
            hero = ""
            if self.path == "/" and status == HTTPStatus.OK:
                hero = (
                    '<div class="tape">CLASSIFIED STYLE / FICTIONAL CLASSROOM DEMO</div>'
                    '<section class="hero"><div><span class="eyebrow">Records and evidence</span>'
                    f"<h1>{TITLE}</h1><p>{NOTICE}</p></div>"
                    '<div class="evidence" aria-label="Fictional evidence display">'
                    '<div class="beacons" aria-hidden="true"><span></span><span></span></div>'
                    '<div class="bottles" aria-hidden="true"><div class="bottle"><b>BABY OIL</b></div>'
                    '<div class="bottle"><b>BABY OIL</b></div></div>'
                    '<span class="caption">PROP INVENTORY / TRAINING ONLY</span></div></section>'
                )
            self.send_document(
                status,
                '<!doctype html><html lang="en"><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                f"<title>{TITLE}</title>"
                f"<style>{stylesheet}</style>"
                '<main><header class="masthead"><strong>Fictional Records Archive</strong></header>'
                f'{hero}<section class="actions">{content}</section></main></html>',
            )

        def valid_host(self):
            allowed = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != allowed:
                self.page(
                    HTTPStatus.BAD_REQUEST, "<p>Use the address shown by the host.</p>"
                )
                return False
            return True

        def do_GET(self):
            if not self.valid_host():
                return
            if self.path != "/":
                self.page(HTTPStatus.NOT_FOUND, "<p>Page unavailable.</p>")
                return
            options = "".join(
                f'<option value="{record.identifier}">{escape(record.title)}</option>'
                for record in records.values()
            )
            status_options = "".join(
                f"<option>{status.value}</option>" for status in Status
            )
            access_field = (
                '<label>Access token <input type="password" name="token" '
                'required autocomplete="off" maxlength="128"></label>'
            )
            self.page(
                HTTPStatus.OK,
                '<h2>Service requests</h2><form method="post" action="/requests">'
                '<label>Action <select name="operation"><option value="create">Request access</option>'
                '<option value="list">List requests</option><option value="get">Get request</option>'
                '<option value="assign">Assign to Reviewer</option><option value="status">Change status</option>'
                '<option value="note">Add internal note</option></select></label>'
                f'<label>Record for new request <select name="record">{options}</select></label>'
                '<label>Request ID for existing requests <input name="request_id" maxlength="64"></label>'
                f'<label>Status filter or target <select name="status"><option value="">Select status</option>{status_options}</select></label>'
                '<label>Request reason or internal note <textarea name="text" maxlength="4000"></textarea></label>'
                f'<input type="hidden" name="key" value="{secrets.token_hex(16)}">'
                f'{access_field}<button type="submit">Run request action</button></form>'
                "<h2>Browse fictional records</h2>"
                '<form method="post" action="/record">'
                f'<label>Record <select name="record">{options}</select></label>'
                f'{access_field}<button type="submit">Open record</button></form>',
            )

        def do_POST(self):
            if not self.valid_host():
                return
            if self.path not in {"/record", "/requests"}:
                self.page(HTTPStatus.NOT_FOUND, "<p>Page unavailable.</p>")
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536:
                    raise ValueError
                fields = parse_qs(
                    self.rfile.read(size).decode("utf-8"),
                    max_num_fields=8,
                    strict_parsing=True,
                )
                (token,) = fields["token"]
                if any(len(values) != 1 for values in fields.values()):
                    raise ValueError
                form = {name: values[0] for name, values in fields.items()}
            except (ValueError, KeyError):
                self.page(HTTPStatus.BAD_REQUEST, "<p>Invalid form submission.</p>")
                return
            role = next(
                (
                    role
                    for role in ALLOWED_ROLES
                    if secrets.compare_digest(tokens[role].encode(), token.encode())
                ),
                None,
            )
            if role is None:
                self.page(
                    HTTPStatus.FORBIDDEN,
                    '<p>Access denied. <a href="/">Try again</a>.</p>',
                )
                return
            if self.path == "/requests":
                self.handle_request(role, form)
                return
            identifier = form.get("record", "")
            record = records.get(identifier)
            if record is None:
                self.page(
                    HTTPStatus.NOT_FOUND,
                    '<p>Record unavailable. <a href="/">Back</a>.</p>',
                )
                return
            view = record.view(role)
            details = "".join(
                f"<dt>{escape(label)}</dt><dd>{escape(view[key])}</dd>"
                for key, label in (
                    ("id", "Record ID"),
                    ("summary", "Summary"),
                    ("archive_location", "Archive location"),
                    ("internal_reference", "Internal reference"),
                )
            )
            self.page(
                HTTPStatus.OK,
                f"<h2>{escape(view['title'])}</h2><p>Account: {ACCOUNTS[role][0]}</p>"
                f'<dl>{details}</dl><a href="/">Choose another record</a>',
            )

        def handle_request(self, role, form):
            actor = Actor(role, ACCOUNTS[role][1])
            operation = form.get("operation")
            request_id = form.get("request_id", "")
            key = form.get("key", "")
            status = form.get("status", "")
            message = form.get("text", "")
            try:
                if operation == "create":
                    record = records.get(form.get("record", ""))
                    if record is None:
                        raise Invalid("Choose a known record.")
                    result = service.command(
                        actor,
                        key,
                        "create",
                        title=f"Access review for {record.identifier}",
                        description=message,
                    )
                elif operation == "get":
                    result = service.get(actor, request_id)
                elif operation == "list":
                    result = service.list(
                        actor, parse_status(status) if status else None
                    )
                elif operation == "assign":
                    result = service.command(
                        actor, key, "assign", request_id=request_id, assignee="reviewer"
                    )
                elif operation == "status":
                    result = service.command(
                        actor, key, "status", request_id=request_id, status=status
                    )
                elif operation == "note":
                    result = service.command(
                        actor, key, "note", request_id=request_id, text=message
                    )
                else:
                    raise Invalid("Choose a request action.")
            except PortalError as error:
                self.page(
                    ERROR_CODES.get(error.code, HTTPStatus.INTERNAL_SERVER_ERROR),
                    f'<p>{escape(error.code)}: {escape(str(error))}</p><a href="/">Back</a>',
                )
                return
            self.page(
                HTTPStatus.OK,
                f"<h2>Request result</h2><pre>{escape(json.dumps(result, indent=2, ensure_ascii=False))}</pre>"
                '<a href="/">Back to actions</a>',
            )

    return ThreadingHTTPServer(("127.0.0.1", port), ArchiveHandler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--instance", type=Path, default=Path("instance"))
    args = parser.parse_args()
    tokens = {role: secrets.token_urlsafe(32) for role in ALLOWED_ROLES}
    args.instance.mkdir(parents=True, exist_ok=True)
    storage = SQLiteStorage(args.instance / "archive-requests.sqlite3")
    storage.initialize()
    service = Service(storage, {name: account[1] for name, account in ACCOUNTS.items()})
    with create_server(args.port, generate_records(), tokens, service) as server:
        print(f"Open http://127.0.0.1:{server.server_port}/", flush=True)
        print(
            "Demo tokens. admin = Trump; host-admin = P Diddy. Keep both private.",
            flush=True,
        )
        print(json.dumps(tokens, indent=2), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
