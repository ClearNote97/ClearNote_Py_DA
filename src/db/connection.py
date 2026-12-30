"""SQLAlchemy engine factory: one function per database engine, each with its own name.

All three are active; each one loads its driver **when you use it**, so the project only needs
the group of the engine it uses installed (`default-groups` in `pyproject.toml`).
Queries live in `data/sql/` and run with `src/db/queries.py`.
"""

from __future__ import annotations

import importlib
from types import ModuleType
from typing import TYPE_CHECKING

from src.config import config

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine


def _require(module: str, group: str) -> ModuleType:
    """Imports an optional module, or explains which group to turn on."""
    try:
        return importlib.import_module(module)
    except ModuleNotFoundError as e:
        raise ModuleNotFoundError(
            f"'{e.name}' is missing: add \"{group}\" to default-groups in pyproject.toml "
            "and run `bash init.sh`"
        ) from e


def _check(*names: str) -> None:
    """Requires those variables to have a value (says which are missing, never their content)."""
    missing = [n for n in names if getattr(config, n) is None]
    if missing:
        raise RuntimeError(f"Missing variables in .env: {', '.join(missing)}")


# --- SQL Server ---------------------------------------------------------------
def _odbc_value(value: object) -> str:
    """Quotes an ODBC string value: `{…}`, doubling `}` (protects `;`, `}` and `=`)."""
    return "{" + str(value).replace("}", "}}") + "}"


def mssql_connection_string() -> str:
    """Exact ODBC string for SQL Server (pure function: testable without driver or server).

    Without `MSSQL_NAME`, no `DATABASE` is sent → SQL Server uses the login's default database.
    """
    _check("MSSQL_HOST", "MSSQL_USER", "MSSQL_PASSWORD")
    server = str(config.MSSQL_HOST) + (f",{config.MSSQL_PORT}" if config.MSSQL_PORT else "")
    parts = [
        f"DRIVER={_odbc_value(config.MSSQL_DRIVER)}",
        f"SERVER={server}",
        f"UID={_odbc_value(config.MSSQL_USER)}",
        f"PWD={_odbc_value(config.MSSQL_PASSWORD)}",
    ]
    if config.MSSQL_NAME:
        parts.append(f"DATABASE={_odbc_value(config.MSSQL_NAME)}")
    if config.MSSQL_ENCRYPT:
        parts.append(f"Encrypt={config.MSSQL_ENCRYPT}")
    if config.MSSQL_TRUST_CERT:
        parts.append(f"TrustServerCertificate={config.MSSQL_TRUST_CERT}")
    return ";".join(parts)


def get_engine_mssql() -> Engine:
    """SQL Server engine that hands pyodbc the EXACT ODBC string through `creator=`.

    Don't use `URL.create(...)` or `odbc_connect` here:
    - `URL.create` without a database falls into the DSN mode of `mssql+pyodbc`, drops
      `DRIVER=` and fails with **IM002**.
    - `odbc_connect` behaves differently across SQLAlchemy versions (2.0 turns a `+` in the
      password into a space; 2.1 doesn't).
    """
    sa = _require("sqlalchemy", "mssql")
    pyodbc = _require("pyodbc", "mssql")
    conn_str = mssql_connection_string()
    return sa.create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(conn_str))


# --- PostgreSQL -----------------------------------------------------------------
def get_engine_postgres() -> Engine:
    """PostgreSQL engine (psycopg 3). `PG_PORT` and `PG_NAME` are optional."""
    sa = _require("sqlalchemy", "postgres")
    _require("psycopg", "postgres")
    _check("PG_HOST", "PG_USER", "PG_PASSWORD")
    return sa.create_engine(
        sa.URL.create(
            "postgresql+psycopg",
            username=config.PG_USER,
            password=config.PG_PASSWORD,
            host=config.PG_HOST,
            port=config.PG_PORT,
            database=config.PG_NAME,
        )
    )


# --- Oracle ---------------------------------------------------------------------
def get_engine_oracle() -> Engine:
    """Oracle engine in *thin* mode (no Instant Client). `ORACLE_NAME` = service name."""
    sa = _require("sqlalchemy", "oracle")
    _require("oracledb", "oracle")
    _check("ORACLE_HOST", "ORACLE_USER", "ORACLE_PASSWORD", "ORACLE_NAME")
    return sa.create_engine(
        sa.URL.create(
            "oracle+oracledb",
            username=config.ORACLE_USER,
            password=config.ORACLE_PASSWORD,
            host=config.ORACLE_HOST,
            port=config.ORACLE_PORT or 1521,
            query={"service_name": config.ORACLE_NAME},
        )
    )
