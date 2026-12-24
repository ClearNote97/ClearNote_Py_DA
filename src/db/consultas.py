"""Ejecuta las consultas de `data/sql/` con parámetros **enlazados**.

En el `.sql`, cada valor variable es un marcador `:nombre`; el valor viaja aparte del texto y
nunca se pega en él. Así `O'Higgins` funciona y un texto malicioso es solo un texto:

    SELECT * FROM ventas WHERE fecha >= :desde AND ciudad IN :ciudades

    consultar("ventas_por_periodo.sql", engine, desde=date(2026, 1, 1), ciudades=["Cali"])

Los comentarios del `.sql` pueden nombrar los marcadores: ahí no cuentan. Si el SQL lleva dos puntos
literales antes de una palabra, escápalos: `\\:`.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

if TYPE_CHECKING:
    from sqlalchemy.engine import Connection, Engine

CARPETA_SQL = Path(__file__).resolve().parents[2] / "data" / "sql"

# Textos y nombres entre comillas (se saltan) o comentarios (grupo 1)
_COMENTARIO = re.compile(r"""'[^']*'|"[^"]*"|(--[^\n]*|/\*.*?\*/)""", re.DOTALL)


def _sin_marcadores_en_comentarios(sql: str) -> str:
    """Escapa los `:` de los comentarios: SQL Server rechaza la consulta si se enlazan ahí."""
    return _COMENTARIO.sub(
        lambda m: re.sub(r"(?<!\\):", r"\:", m[0]) if m[1] else m[0],
        sql,
    )


def consultar(
    archivo: str, engine: Engine | Connection, *, carpeta: Path = CARPETA_SQL, **parametros: Any
) -> pd.DataFrame:
    """Lee `data/sql/<archivo>` y lo ejecuta. Una lista, tupla o set sirve para `IN :nombre`."""
    import sqlalchemy as sa

    sentencia = sa.text(
        _sin_marcadores_en_comentarios((carpeta / archivo).read_text(encoding="utf-8"))
    )

    esperados = set(sentencia.compile().params)
    if esperados != set(parametros):
        raise ValueError(
            f"{archivo}: faltan parámetros {sorted(esperados - set(parametros))}, "
            f"sobran {sorted(set(parametros) - esperados)}"
        )

    listas = {k: list(v) for k, v in parametros.items() if isinstance(v, list | tuple | set)}
    if listas:
        sentencia = sentencia.bindparams(*(sa.bindparam(k, expanding=True) for k in listas))
    return pd.read_sql(sentencia, engine, params={**parametros, **listas})
