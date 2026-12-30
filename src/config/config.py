"""Project settings: credentials and parameters from `.env`.

One prefix per engine (`MSSQL_`, `PG_`, `ORACLE_`), never a generic `DB_`. Whatever is not in
`.env` stays `None`; `src/db/connection.py` says what is missing when you use that engine.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _text(name: str) -> str | None:
    return os.getenv(name) or None


def _int(name: str) -> int | None:
    value = _text(name)
    try:
        return int(value) if value else None
    except ValueError:
        raise ValueError(f"{name} in .env must be a number, without spaces or letters") from None


# === SQL Server (group "mssql") ===
MSSQL_HOST = _text("MSSQL_HOST")
MSSQL_PORT = _int("MSSQL_PORT")
MSSQL_USER = _text("MSSQL_USER")
MSSQL_PASSWORD = _text("MSSQL_PASSWORD")
# No database = the login's DEFAULT database. To explore the server: MSSQL_NAME=master
MSSQL_NAME = _text("MSSQL_NAME")
# Must match the driver that .devcontainer/Dockerfile installs (today msodbcsql17).
MSSQL_DRIVER = _text("MSSQL_DRIVER") or "ODBC Driver 17 for SQL Server"
# Driver 17 doesn't force encryption. Driver 18 does: against a self-signed certificate it needs
# MSSQL_TRUST_SERVER_CERT=yes.
MSSQL_ENCRYPT = _text("MSSQL_ENCRYPT")
MSSQL_TRUST_CERT = _text("MSSQL_TRUST_SERVER_CERT")

# === PostgreSQL (group "postgres") ===
PG_HOST = _text("PG_HOST")
PG_PORT = _int("PG_PORT")
PG_USER = _text("PG_USER")
PG_PASSWORD = _text("PG_PASSWORD")
PG_NAME = _text("PG_NAME")

# === Oracle (group "oracle") ===
ORACLE_HOST = _text("ORACLE_HOST")
ORACLE_PORT = _int("ORACLE_PORT")
ORACLE_USER = _text("ORACLE_USER")
ORACLE_PASSWORD = _text("ORACLE_PASSWORD")
ORACLE_NAME = _text("ORACLE_NAME")  # service name
