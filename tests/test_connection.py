"""Connection and queries without a server. With a real server: `tests/test_sql_real.py`."""

import importlib
import re

import pytest

from src.config import config
from src.db import connection


@pytest.fixture()
def mssql(monkeypatch):
    for name in dir(config):
        if name.startswith("MSSQL_") and name != "MSSQL_DRIVER":
            monkeypatch.setattr(config, name, None)
    monkeypatch.setattr(config, "MSSQL_HOST", "10.0.0.5")
    monkeypatch.setattr(config, "MSSQL_USER", "u")
    monkeypatch.setattr(config, "MSSQL_PASSWORD", "p+x;y}")
    return monkeypatch


def test_odbc_string_without_database(mssql):
    s = connection.mssql_connection_string()
    assert re.match(r"DRIVER=\{ODBC Driver \d+ for SQL Server\};SERVER=10\.0\.0\.5;", s)
    assert "PWD={p+x;y}}}" in s
    assert "DATABASE" not in s


def test_full_odbc_string(mssql):
    mssql.setattr(config, "MSSQL_NAME", "Sales")
    mssql.setattr(config, "MSSQL_PORT", 1433)
    mssql.setattr(config, "MSSQL_TRUST_CERT", "yes")
    s = connection.mssql_connection_string()
    assert "SERVER=10.0.0.5,1433;" in s
    assert s.endswith("DATABASE={Sales};TrustServerCertificate=yes")


def test_missing_variables_without_showing_values(mssql):
    mssql.setattr(config, "MSSQL_HOST", None)
    with pytest.raises(RuntimeError, match="MSSQL_HOST") as e:
        connection.mssql_connection_string()
    assert "p+x" not in str(e.value)


def test_group_off_says_what_to_turn_on(monkeypatch):
    def fail(name):
        raise ModuleNotFoundError(name=name)

    monkeypatch.setattr(importlib, "import_module", fail)
    with pytest.raises(ModuleNotFoundError, match='add "postgres" to default-groups'):
        connection.get_engine_postgres()


def test_postgres_and_oracle_url(monkeypatch):
    pytest.importorskip("psycopg")
    pytest.importorskip("oracledb")
    for prefix in ("PG", "ORACLE"):
        for field, value in {"HOST": "h", "USER": "u", "PASSWORD": "p@:/x", "NAME": "n"}.items():
            monkeypatch.setattr(config, f"{prefix}_{field}", value)
        monkeypatch.setattr(config, f"{prefix}_PORT", None)
    pg, ora = connection.get_engine_postgres().url, connection.get_engine_oracle().url
    assert (pg.password, pg.port, pg.database) == ("p@:/x", None, "n")
    assert (ora.port, ora.query["service_name"]) == (1521, "n")


# --- run_query() against in-memory SQLite --------------------------------------
@pytest.fixture()
def sales(tmp_path):
    sa = pytest.importorskip("sqlalchemy")
    import pandas as pd

    engine = sa.create_engine("sqlite://", poolclass=sa.StaticPool)
    pd.DataFrame({"id": [1, 2, 3], "city": ["Neiva", "O'Higgins", "Cali"]}).to_sql(
        "sales", engine, index=False
    )
    (tmp_path / "city.sql").write_text("SELECT id FROM sales WHERE city = :c")
    (tmp_path / "ids.sql").write_text("SELECT id FROM sales WHERE id IN :ids ORDER BY id")
    return engine, tmp_path


def test_run_query_binds_the_values(sales):
    from src.db.queries import run_query

    engine, folder = sales
    assert run_query("city.sql", engine, folder=folder, c="O'Higgins")["id"].tolist() == [2]
    assert run_query("city.sql", engine, folder=folder, c="x' OR 1=1 --").empty
    assert run_query("ids.sql", engine, folder=folder, ids=[1, 3])["id"].tolist() == [1, 3]
    assert run_query("ids.sql", engine, folder=folder, ids=[]).empty


def test_run_query_requires_the_exact_parameters(sales):
    from src.db.queries import run_query

    engine, folder = sales
    with pytest.raises(ValueError, match=r"missing parameters \['c'\], unexpected \['d'\]"):
        run_query("city.sql", engine, folder=folder, d=1)


def test_comments_do_not_count_as_parameters(sales):
    """Regression: naming `:c` in a comment broke the query on SQL Server."""
    from src.db.queries import run_query

    engine, folder = sales
    (folder / "commented.sql").write_text(
        "-- Parameters: :c (city), :other\n/* time 10:30, :c */\n"
        "SELECT id, '-- x' AS t FROM sales WHERE city = :c -- end :c",
        encoding="utf-8",
    )
    row = run_query("commented.sql", engine, folder=folder, c="Cali")
    assert row.to_dict("records") == [{"id": 3, "t": "-- x"}]


def test_a_long_integer_survives_an_empty_value(sales):
    """Regression: with a NULL in the column, the integer went through float and lost digits."""
    from src.db.queries import run_query
    from src.utils.clean_whitespace import strip_whitespace
    from src.utils.format_variables import format_flt, format_int

    engine, folder = sales
    big = 2**60 + 1
    (folder / "big.sql").write_text(f"SELECT {big} AS n, ' a ' AS t UNION ALL SELECT NULL, 'b'")
    df = strip_whitespace(run_query("big.sql", engine, folder=folder))
    assert df["n"].dropna().tolist() == [big]
    assert df["t"].tolist() == ["a", "b"]
    assert format_int(df, ["n"])["n"].iloc[0] == big
    assert format_flt(df, ["n"])["n"].iloc[0] == float(big)
