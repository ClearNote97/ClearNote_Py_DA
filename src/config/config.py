"""Configuración del proyecto: credenciales y parámetros desde el `.env`.

Un prefijo por motor (`MSSQL_`, `PG_`, `ORACLE_`), nunca un genérico `DB_`. Lo que no esté en
el `.env` queda en `None`; `src/db/connection.py` avisa qué falta cuando se usa ese motor.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def _texto(nombre: str) -> str | None:
    return os.getenv(nombre) or None


def _entero(nombre: str) -> int | None:
    valor = _texto(nombre)
    return int(valor) if valor else None


# === SQL Server (grupo "mssql") ===
MSSQL_HOST = _texto("MSSQL_HOST")
MSSQL_PORT = _entero("MSSQL_PORT")
MSSQL_USER = _texto("MSSQL_USER")
MSSQL_PASSWORD = _texto("MSSQL_PASSWORD")
# Sin base = la base POR DEFECTO del login. Para explorar el servidor: MSSQL_NAME=master
MSSQL_NAME = _texto("MSSQL_NAME")
# Debe coincidir con el driver que instala .devcontainer/Dockerfile (hoy msodbcsql17).
MSSQL_DRIVER = _texto("MSSQL_DRIVER") or "ODBC Driver 17 for SQL Server"
# El Driver 17 no fuerza cifrado. El 18 sí: contra un certificado autofirmado necesita
# MSSQL_TRUST_SERVER_CERT=yes.
MSSQL_ENCRYPT = _texto("MSSQL_ENCRYPT")
MSSQL_TRUST_CERT = _texto("MSSQL_TRUST_SERVER_CERT")

# === PostgreSQL (grupo "postgres") ===
PG_HOST = _texto("PG_HOST")
PG_PORT = _entero("PG_PORT")
PG_USER = _texto("PG_USER")
PG_PASSWORD = _texto("PG_PASSWORD")
PG_NAME = _texto("PG_NAME")

# === Oracle (grupo "oracle") ===
ORACLE_HOST = _texto("ORACLE_HOST")
ORACLE_PORT = _entero("ORACLE_PORT")
ORACLE_USER = _texto("ORACLE_USER")
ORACLE_PASSWORD = _texto("ORACLE_PASSWORD")
ORACLE_NAME = _texto("ORACLE_NAME")  # nombre del servicio (service name)
