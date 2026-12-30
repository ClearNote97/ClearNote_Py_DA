"""EJEMPLO de punta a punta (reemplázalo por el tuyo): insumo → limpieza → gate → corte → entregable.

Usa datos sintéticos para correr sin archivos ni bases. Para partir de una fuente real,
cambia `extraer()` y di en `INSUMO` cuál es (`Path("data/other/ventas.xlsx")` o el nombre del .sql):

    # archivo
    return pd.read_excel("data/other/ventas.xlsx", dtype=str)

    # base de datos (enciende el grupo del motor en pyproject.toml)
    return consultar("ventas_por_periodo.sql", get_engine_mssql(), desde=..., hasta=...,
                     ciudades=[...])
"""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils.clean_whitespace import limpiar_espacios_en_blanco
from src.utils.format_variables import format_dates, format_flt
from src.utils.procedencia import describir_origen, guardar_origen

SALIDA = Path(__file__).resolve().parents[2] / "output" / "ejemplo" / "ventas_por_mes.csv"
INSUMO: str | Path = "datos sintéticos (semilla 7)"
CORTE = date(2026, 3, 31)  # la del ejemplo; nunca la fecha de hoy


def extraer(n: int = 200, semilla: int = 7) -> pd.DataFrame:
    """Datos sintéticos con la suciedad típica: espacios, dd/mm/aaaa, coma decimal, fila vacía."""
    rng = np.random.default_rng(semilla)
    fechas = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D")
    montos = [f"{m:,.2f}" for m in rng.uniform(10_000, 900_000, n)]
    df = pd.DataFrame(
        {
            " id_venta ": [f"{i:05d}" for i in range(1, n + 1)],
            "fecha": fechas.strftime("%d/%m/%Y"),
            "ciudad": rng.choice(["Bogotá", " Cali", "Neiva  ", "Santa   Marta"], n),
            "monto": [m.translate(str.maketrans(",.", ".,")) for m in montos],
        }
    )
    df.loc[n] = ["", " ", "", ""]
    return df


def transformar(crudo: pd.DataFrame) -> pd.DataFrame:
    """Limpia y tipa. El formato de fecha y el decimal se declaran; nada se adivina."""
    df = limpiar_espacios_en_blanco(crudo)
    df = format_dates(df, ["fecha"], date_format="%d/%m/%Y")
    return format_flt(df, ["monto"], decimal=",")


def validar(df: pd.DataFrame) -> pd.DataFrame:
    """El gate: una carga sin error no es una carga buena."""
    if df.empty:
        raise ValueError("La fuente llegó vacía")
    nulos = df[["id_venta", "fecha", "ciudad", "monto"]].isna().sum()
    if nulos.any():
        raise ValueError(f"Valores vacíos: {nulos[nulos > 0].to_dict()}")
    if df["id_venta"].duplicated().any():
        raise ValueError("Hay id_venta repetidos")
    return df


def hasta_corte(df: pd.DataFrame, corte: date) -> pd.DataFrame:
    """Solo lo ocurrido hasta el corte, con ese día completo."""
    return df[df["fecha"] < pd.Timestamp(corte + timedelta(days=1))]


def resumir(df: pd.DataFrame) -> pd.DataFrame:
    """Ventas por mes y ciudad."""
    return (
        df.assign(mes=df["fecha"].dt.strftime("%Y-%m"))
        .groupby(["mes", "ciudad"], as_index=False)
        .agg(ventas=("id_venta", "count"), total=("monto", "sum"))
        .round({"total": 2})
    )


def main(salida: Path = SALIDA, corte: date = CORTE) -> Path:
    todas = validar(transformar(extraer()))
    df = hasta_corte(todas, corte)
    if df.empty:
        raise ValueError(f"No hay ventas hasta {corte}. No se generó ningún archivo.")
    origen = describir_origen(INSUMO, corte)
    salida.parent.mkdir(parents=True, exist_ok=True)
    resumir(df).to_csv(salida, index=False)
    guardar_origen(salida, origen)
    print(f"✅ {len(df)} ventas hasta {corte} ({len(todas) - len(df)} posteriores) → {salida}")
    return salida
