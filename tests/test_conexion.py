"""Conexión y consultas sin servidor. Con servidor real: `tests/test_sql_real.py`."""

import importlib
import re

import pytest

from src.config import config
from src.db import connection


@pytest.fixture()
def mssql(monkeypatch):
    for nombre in dir(config):
        if nombre.startswith("MSSQL_") and nombre != "MSSQL_DRIVER":
            monkeypatch.setattr(config, nombre, None)
    monkeypatch.setattr(config, "MSSQL_HOST", "10.0.0.5")
    monkeypatch.setattr(config, "MSSQL_USER", "u")
    monkeypatch.setattr(config, "MSSQL_PASSWORD", "p+x;y}")
    return monkeypatch


def test_string_odbc_sin_base(mssql):
    s = connection.mssql_connection_string()
    assert re.match(r"DRIVER=\{ODBC Driver \d+ for SQL Server\};SERVER=10\.0\.0\.5;", s)
    assert "PWD={p+x;y}}}" in s
    assert "DATABASE" not in s


def test_string_odbc_completo(mssql):
    mssql.setattr(config, "MSSQL_NAME", "Ventas")
    mssql.setattr(config, "MSSQL_PORT", 1433)
    mssql.setattr(config, "MSSQL_TRUST_CERT", "yes")
    s = connection.mssql_connection_string()
    assert "SERVER=10.0.0.5,1433;" in s
    assert s.endswith("DATABASE={Ventas};TrustServerCertificate=yes")


def test_variables_faltantes_sin_mostrar_valores(mssql):
    mssql.setattr(config, "MSSQL_HOST", None)
    with pytest.raises(RuntimeError, match="MSSQL_HOST") as e:
        connection.mssql_connection_string()
    assert "p+x" not in str(e.value)


def test_grupo_apagado_dice_que_encender(monkeypatch):
    def falla(nombre):
        raise ModuleNotFoundError(name=nombre)

    monkeypatch.setattr(importlib, "import_module", falla)
    with pytest.raises(ModuleNotFoundError, match='agrega "postgres" a default-groups'):
        connection.get_engine_postgres()


def test_url_postgres_y_oracle(monkeypatch):
    pytest.importorskip("psycopg")
    pytest.importorskip("oracledb")
    for prefijo in ("PG", "ORACLE"):
        for campo, valor in {"HOST": "h", "USER": "u", "PASSWORD": "p@:/x", "NAME": "n"}.items():
            monkeypatch.setattr(config, f"{prefijo}_{campo}", valor)
        monkeypatch.setattr(config, f"{prefijo}_PORT", None)
    pg, ora = connection.get_engine_postgres().url, connection.get_engine_oracle().url
    assert (pg.password, pg.port, pg.database) == ("p@:/x", None, "n")
    assert (ora.port, ora.query["service_name"]) == (1521, "n")


# --- consultar() contra SQLite en memoria --------------------------------------
@pytest.fixture()
def ventas(tmp_path):
    sa = pytest.importorskip("sqlalchemy")
    import pandas as pd

    engine = sa.create_engine("sqlite://", poolclass=sa.StaticPool)
    pd.DataFrame({"id": [1, 2, 3], "ciudad": ["Neiva", "O'Higgins", "Cali"]}).to_sql(
        "ventas", engine, index=False
    )
    (tmp_path / "ciudad.sql").write_text("SELECT id FROM ventas WHERE ciudad = :c")
    (tmp_path / "ids.sql").write_text("SELECT id FROM ventas WHERE id IN :ids ORDER BY id")
    return engine, tmp_path


def test_consultar_enlaza_los_valores(ventas):
    from src.db.consultas import consultar

    engine, carpeta = ventas
    assert consultar("ciudad.sql", engine, carpeta=carpeta, c="O'Higgins")["id"].tolist() == [2]
    assert consultar("ciudad.sql", engine, carpeta=carpeta, c="x' OR 1=1 --").empty
    assert consultar("ids.sql", engine, carpeta=carpeta, ids=[1, 3])["id"].tolist() == [1, 3]
    assert consultar("ids.sql", engine, carpeta=carpeta, ids=[]).empty


def test_consultar_exige_los_parametros_exactos(ventas):
    from src.db.consultas import consultar

    engine, carpeta = ventas
    with pytest.raises(ValueError, match=r"faltan parámetros \['c'\], sobran \['d'\]"):
        consultar("ciudad.sql", engine, carpeta=carpeta, d=1)


def test_los_comentarios_no_cuentan_como_parametros(ventas):
    """Regresión: nombrar `:c` en un comentario rompía la consulta en SQL Server."""
    from src.db.consultas import consultar

    engine, carpeta = ventas
    (carpeta / "comentada.sql").write_text(
        "-- Parámetros: :c (ciudad), :otro\n/* hora 10:30, :c */\n"
        "SELECT id, '-- x' AS t FROM ventas WHERE ciudad = :c -- fin :c",
        encoding="utf-8",
    )
    fila = consultar("comentada.sql", engine, carpeta=carpeta, c="Cali")
    assert fila.to_dict("records") == [{"id": 3, "t": "-- x"}]
