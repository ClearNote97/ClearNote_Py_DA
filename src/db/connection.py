"""Fábrica de engines SQLAlchemy: una función por motor, con nombre propio.

Las tres están activas; cada una carga su driver **al usarla**, así que el proyecto solo
necesita instalado el grupo del motor que usa (`default-groups` en `pyproject.toml`).
Las consultas viven en `data/sql/` y se ejecutan con `src/db/consultas.py`.
"""

from __future__ import annotations

import importlib
from types import ModuleType
from typing import TYPE_CHECKING

from src.config import config

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine


def _requerir(modulo: str, grupo: str) -> ModuleType:
    """Importa un módulo opcional o explica qué grupo encender."""
    try:
        return importlib.import_module(modulo)
    except ModuleNotFoundError as e:
        raise ModuleNotFoundError(
            f"Falta '{e.name}': agrega \"{grupo}\" a default-groups en pyproject.toml "
            "y corre `bash init.sh`"
        ) from e


def _verificar(*nombres: str) -> None:
    """Exige que esas variables tengan valor (dice cuáles faltan, nunca su contenido)."""
    faltan = [n for n in nombres if getattr(config, n) is None]
    if faltan:
        raise RuntimeError(f"Faltan variables en el .env: {', '.join(faltan)}")


# --- SQL Server ---------------------------------------------------------------
def _odbc_value(value: object) -> str:
    """Cita un valor del string ODBC: `{…}` duplicando `}` (protege `;`, `}` y `=`)."""
    return "{" + str(value).replace("}", "}}") + "}"


def mssql_connection_string() -> str:
    """String ODBC exacto para SQL Server (función pura: testeable sin driver ni servidor).

    Sin `MSSQL_NAME` no se emite `DATABASE` → SQL Server usa la base por defecto del login.
    """
    _verificar("MSSQL_HOST", "MSSQL_USER", "MSSQL_PASSWORD")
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
    """Engine de SQL Server, entregándole a pyodbc el string ODBC EXACTO con `creator=`.

    No uses `URL.create(...)` ni `odbc_connect` aquí:
    - `URL.create` sin base cae en el modo DSN de `mssql+pyodbc`, descarta el `DRIVER=` y
      falla con **IM002**.
    - `odbc_connect` cambia según la versión de SQLAlchemy (2.0 convierte un `+` de la
      contraseña en espacio; 2.1 no).
    """
    sa = _requerir("sqlalchemy", "mssql")
    pyodbc = _requerir("pyodbc", "mssql")
    conn_str = mssql_connection_string()
    return sa.create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(conn_str))


# --- PostgreSQL -----------------------------------------------------------------
def get_engine_postgres() -> Engine:
    """Engine de PostgreSQL (psycopg 3). `PG_PORT` y `PG_NAME` son opcionales."""
    sa = _requerir("sqlalchemy", "postgres")
    _requerir("psycopg", "postgres")
    _verificar("PG_HOST", "PG_USER", "PG_PASSWORD")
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
    """Engine de Oracle en modo *thin* (sin Instant Client). `ORACLE_NAME` = service name."""
    sa = _requerir("sqlalchemy", "oracle")
    _requerir("oracledb", "oracle")
    _verificar("ORACLE_HOST", "ORACLE_USER", "ORACLE_PASSWORD", "ORACLE_NAME")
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
