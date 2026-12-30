"""Connection against REAL servers. Skipped unless you ask for it:

    RUN_SQL_TESTS=mssql,postgres uv run pytest tests/test_sql_real.py

Uses the credentials in `.env`. It only creates a temporary table, which dies with the connection.
"""

import os
from datetime import date

import pytest

from src.db import connection

ENGINES = [m for m in os.getenv("RUN_SQL_TESTS", "").split(",") if m]
if not ENGINES:
    pytest.skip("RUN_SQL_TESTS not set", allow_module_level=True)

import sqlalchemy as sa

from src.db.queries import SQL_FOLDER, run_query


@pytest.mark.parametrize("name", ENGINES)
def test_example_against_the_engine(name, tmp_path):
    engine = getattr(connection, f"get_engine_{name}")()
    table = {"mssql": "#sales", "postgres": "sales", "oracle": "ORA$PTT_sales"}[name]
    create = {
        "mssql": f"CREATE TABLE {table}",
        "postgres": f"CREATE TEMPORARY TABLE {table}",
        "oracle": f"CREATE PRIVATE TEMPORARY TABLE {table}",
    }[name]
    with engine.connect() as c:
        c.execute(sa.text(f"{create} (sale_id INT, sale_date DATE, city VARCHAR(30), amount INT)"))
        for row in [
            {"i": 1, "d": date(2026, 1, 5), "c": "O'Higgins", "a": 10},
            {"i": 2, "d": date(2026, 1, 6), "c": "Cali", "a": 20},
            {"i": 3, "d": date(2026, 2, 1), "c": "Cali", "a": 30},
        ]:
            c.execute(sa.text(f"INSERT INTO {table} VALUES (:i, :d, :c, :a)"), row)
        original = (SQL_FOLDER / "sales_by_period.sql").read_text(encoding="utf-8")
        (tmp_path / "sales.sql").write_text(
            original.replace("FROM sales", f"FROM {table}"), encoding="utf-8"
        )
        out = run_query(
            "sales.sql",
            c,
            folder=tmp_path,
            start=date(2026, 1, 1),
            end=date(2026, 2, 1),
            cities=["O'Higgins", "Cali"],
        )
        assert out["sale_id"].tolist() == [1, 2]
        assert "date" in out.columns
        c.rollback()
    engine.dispose()
