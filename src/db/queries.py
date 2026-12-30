"""Runs the queries in `data/sql/` with **bound** parameters.

In the `.sql` file, each variable value is a `:name` marker; the value travels apart from the text
and is never pasted into it. So `O'Higgins` works, and a malicious text is just a text:

    SELECT * FROM sales WHERE sale_date >= :start AND city IN :cities

    run_query("sales_by_period.sql", engine, start=date(2026, 1, 1), cities=["Cali"])

Comments in the `.sql` may name the markers: they don't count there. If the SQL has a literal colon
before a word, escape it: `\\:`.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

if TYPE_CHECKING:
    from sqlalchemy.engine import Connection, Engine

SQL_FOLDER = Path(__file__).resolve().parents[2] / "data" / "sql"

# Quoted texts and names (skipped) or comments (group 1)
_COMMENT = re.compile(r"""'[^']*'|"[^"]*"|(--[^\n]*|/\*.*?\*/)""", re.DOTALL)


def _escape_comment_markers(sql: str) -> str:
    """Escapes the `:` in comments: SQL Server rejects the query if they get bound there."""
    return _COMMENT.sub(
        lambda m: re.sub(r"(?<!\\):", r"\:", m[0]) if m[1] else m[0],
        sql,
    )


def run_query(
    file: str, engine: Engine | Connection, *, folder: Path = SQL_FOLDER, **params: Any
) -> pd.DataFrame:
    """Reads `data/sql/<file>` and runs it. A list, tuple or set works for `IN :name`.

    Integers with empty values stay integers (`Int64`). A NUMERIC/DECIMAL column arrives as float and
    loses digits after the 15th: if it is an identifier, convert it to text in the SQL (`CAST`).
    """
    import sqlalchemy as sa

    statement = sa.text(_escape_comment_markers((folder / file).read_text(encoding="utf-8")))

    expected = set(statement.compile().params)
    if expected != set(params):
        raise ValueError(
            f"{file}: missing parameters {sorted(expected - set(params))}, "
            f"unexpected {sorted(set(params) - expected)}"
        )

    lists = {k: list(v) for k, v in params.items() if isinstance(v, list | tuple | set)}
    if lists:
        statement = statement.bindparams(*(sa.bindparam(k, expanding=True) for k in lists))
    return pd.read_sql(
        statement, engine, params={**params, **lists}, dtype_backend="numpy_nullable"
    )
