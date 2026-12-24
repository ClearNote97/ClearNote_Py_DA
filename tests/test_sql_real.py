"""Conexión contra servidores REALES. Se omite salvo que lo pidas:

    PROBAR_SQL=mssql,postgres uv run pytest tests/test_sql_real.py

Usa las credenciales del `.env`. Solo crea una tabla temporal, que muere con la conexión.
"""

import os
from datetime import date

import pytest

from src.db import connection

MOTORES = [m for m in os.getenv("PROBAR_SQL", "").split(",") if m]
if not MOTORES:
    pytest.skip("PROBAR_SQL no definida", allow_module_level=True)

import sqlalchemy as sa

from src.db.consultas import CARPETA_SQL, consultar


@pytest.mark.parametrize("motor", MOTORES)
def test_ejemplo_contra_el_motor(motor, tmp_path):
    engine = getattr(connection, f"get_engine_{motor}")()
    tabla = {"mssql": "#ventas", "postgres": "ventas", "oracle": "ORA$PTT_ventas"}[motor]
    crear = {
        "mssql": f"CREATE TABLE {tabla}",
        "postgres": f"CREATE TEMPORARY TABLE {tabla}",
        "oracle": f"CREATE PRIVATE TEMPORARY TABLE {tabla}",
    }[motor]
    with engine.connect() as c:
        c.execute(sa.text(f"{crear} (id_venta INT, fecha DATE, ciudad VARCHAR(30), monto INT)"))
        for fila in [
            {"i": 1, "f": date(2026, 1, 5), "c": "O'Higgins", "m": 10},
            {"i": 2, "f": date(2026, 1, 6), "c": "Cali", "m": 20},
            {"i": 3, "f": date(2026, 2, 1), "c": "Cali", "m": 30},
        ]:
            c.execute(sa.text(f"INSERT INTO {tabla} VALUES (:i, :f, :c, :m)"), fila)
        original = (CARPETA_SQL / "ventas_por_periodo.sql").read_text(encoding="utf-8")
        (tmp_path / "ventas.sql").write_text(
            original.replace("FROM ventas", f"FROM {tabla}"), encoding="utf-8"
        )
        out = consultar(
            "ventas.sql",
            c,
            carpeta=tmp_path,
            desde=date(2026, 1, 1),
            hasta=date(2026, 2, 1),
            ciudades=["O'Higgins", "Cali"],
        )
        assert out["id_venta"].tolist() == [1, 2]
        c.rollback()
    engine.dispose()
