from contextlib import contextmanager
from functools import cache
from pathlib import Path

from .domain import Unavailable
from .sqlite import SQLiteRepository


@cache
def initialize_postgres(database_url):
    import psycopg

    schema = (Path(__file__).resolve().parent.parent / "sql" / "archive.sql").read_text(
        encoding="utf-8"
    )
    with psycopg.connect(database_url, connect_timeout=5) as connection:
        connection.execute("SELECT pg_advisory_xact_lock(174092605)")
        connection.execute(schema)


class PostgresQueries:
    """Bind the existing repository's positional parameters for PostgreSQL."""

    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, parameters=()):
        return self.connection.execute(sql.replace("?", "%s"), parameters)


class PostgresRepository(SQLiteRepository):
    def list(self, owner, status):
        rows = self.db.execute(
            "SELECT body FROM requests WHERE (CAST(? AS TEXT) IS NULL OR owner = ?) "
            "AND (CAST(? AS TEXT) IS NULL OR status = ?) ORDER BY id",
            (owner, owner, status, status),
        )
        return [self.decode(body) for (body,) in rows]


class PostgresStorage:
    def __init__(self, database_url):
        self.database_url = database_url

    @contextmanager
    def transaction(self, *, write=False):
        import psycopg

        try:
            initialize_postgres(self.database_url)
            with psycopg.connect(self.database_url, connect_timeout=5) as connection:
                if write:
                    # Serialize the same check-and-write sequence as SQLite BEGIN IMMEDIATE.
                    connection.execute(
                        "LOCK TABLE requests IN SHARE ROW EXCLUSIVE MODE"
                    )
                yield PostgresRepository(PostgresQueries(connection))
        except psycopg.Error as error:
            raise Unavailable("Le stockage est indisponible. R�essayez.") from error
