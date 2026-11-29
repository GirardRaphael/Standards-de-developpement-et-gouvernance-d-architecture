import os
import secrets
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from portal.archive import ACCOUNTS, ERROR_CODES
from portal.domain import (
    Actor,
    Forbidden,
    Invalid,
    Missing,
    PortalError,
    Unavailable,
    parse_status,
    required,
)
from portal.postgres import PostgresStorage
from portal.service import Service

PUBLIC = Path(__file__).parent / "public"
CASES = {f"demo-{i:03}" for i in range(1, 7)}
TOKEN_NAMES = {
    "viewer": "PORTAL_VIEWER_TOKEN",
    "reviewer": "PORTAL_REVIEWER_TOKEN",
    "admin": "PORTAL_ADMIN_TOKEN",
    "host-admin": "PORTAL_HOST_ADMIN_TOKEN",
}


def create_app(storage=None, tokens=None):
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 65536

    @app.get("/")
    def landing():
        return send_from_directory(PUBLIC, "index.html")

    @app.get("/<any(folder.css, terminal.js):asset>")
    def public_asset(asset):
        return send_from_directory(PUBLIC, asset)

    @app.errorhandler(PortalError)
    def portal_error(error):
        return jsonify(code=error.code, message=str(error)), ERROR_CODES.get(
            error.code, 500
        )

    @app.after_request
    def prevent_api_cache(response):
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.post("/api/requests")
    def request_action():
        db_url = os.environ.get("DATABASE_URL")
        credentials = (
            tokens
            if tokens is not None
            else {
                name: os.environ.get(variable, "")
                for name, variable in TOKEN_NAMES.items()
            }
        )
        if (storage is None and not db_url) or (
            len(set(credentials.values())) != len(TOKEN_NAMES)
            or any(len(value) < 24 for value in credentials.values())
        ):
            raise Unavailable("Le portail des demandes n'est pas encore configur�.")
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        account = next(
            (
                name
                for name, value in credentials.items()
                if secrets.compare_digest(value.encode(), token.encode())
            ),
            None,
        )
        if scheme.lower() != "bearer" or account is None:
            raise Forbidden("Jeton d'acc�s invalide.")
        form = request.get_json(silent=True)
        if not isinstance(form, dict):
            raise Invalid("Le corps doit �tre un objet JSON.")
        actor = Actor(account, ACCOUNTS[account][1])
        backend = storage if storage is not None else PostgresStorage(db_url)
        service = Service(backend, {name: role for name, (_, role) in ACCOUNTS.items()})
        operation = form.get("operation")
        request_id = form.get("request_id")
        key = form.get("key")
        if operation == "list":
            status = form.get("status")
            return jsonify(
                service.list(
                    actor,
                    parse_status(required(status, "�tat", 16)) if status else None,
                )
            )
        if operation == "get":
            return jsonify(service.get(actor, required(request_id, "Identifiant", 64)))
        if operation == "create":
            case = required(form.get("record"), "Dossier", 16)
            if case not in CASES:
                raise Missing("Dossier introuvable.")
            return jsonify(
                service.command(
                    actor,
                    key,
                    "create",
                    title=f"R�vision de {case.upper()}",
                    description=form.get("text"),
                )
            )
        if operation == "assign":
            return jsonify(
                service.command(
                    actor, key, "assign", request_id=request_id, assignee="reviewer"
                )
            )
        if operation == "status":
            return jsonify(
                service.command(
                    actor,
                    key,
                    "status",
                    request_id=request_id,
                    status=form.get("status"),
                )
            )
        if operation == "note":
            return jsonify(
                service.command(
                    actor, key, "note", request_id=request_id, text=form.get("text")
                )
            )
        raise Invalid("Action inconnue.")

    return app


app = create_app()
