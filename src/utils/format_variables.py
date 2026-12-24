"""Conversión de formatos de variables (fechas, enteros, decimales).

Por defecto **fallan de forma visible**: si un valor no convierte, se lanza `ValueError` con
la columna, cuántos valores fallan y algunos ejemplos. Para aceptar la pérdida a propósito,
`errores="nulo"` deja esos valores vacíos y emite un aviso con el conteo.

Ninguna función modifica el DataFrame original. Una columna que no existe lanza `KeyError`.
"""

import warnings
from collections.abc import Callable
from typing import Literal

import numpy as np
import pandas as pd

TimestampUnit = Literal["ms", "s", "excel"]
Errores = Literal["error", "nulo"]
Decimal = Literal[".", ","]


def _reportar(serie: pd.Series, malos: pd.Series, destino: str, errores: Errores) -> None:
    """Lanza (o avisa, con `errores="nulo"`) si hay valores que no convirtieron."""
    if errores not in ("error", "nulo"):
        raise ValueError('errores debe ser "error" o "nulo"')
    if not malos.any():
        return
    ejemplos = serie[malos].drop_duplicates().head(5).tolist()
    mensaje = (
        f"Columna '{serie.name}': {int(malos.sum())} de {len(serie)} valores "
        f"no convierten a {destino}. Ejemplos: {ejemplos}"
    )
    if errores == "error":
        raise ValueError(mensaje)
    warnings.warn(f"{mensaje} (quedan vacíos)", stacklevel=4)


def _convertir(
    df: pd.DataFrame, columns: list[str], funcion: Callable[[pd.Series], pd.Series]
) -> pd.DataFrame:
    """Aplica `funcion` a cada columna sobre una copia."""
    faltantes = [c for c in columns if c not in df.columns]
    if faltantes:
        raise KeyError(f"Columnas que no existen: {faltantes}. Disponibles: {list(df.columns)}")
    return df.assign(**{c: funcion(df[c]) for c in columns})


def _a_datetime(
    serie: pd.Series,
    date_format: str | None,
    timestamp_unit: TimestampUnit | None,
    errores: Errores,
) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(serie):
        return serie
    if serie.isna().all():  # columna vacía: no hay formato que adivinar
        return pd.Series(pd.NaT, index=serie.index, name=serie.name, dtype="datetime64[us]")

    if pd.api.types.is_numeric_dtype(serie):
        if timestamp_unit not in ("ms", "s", "excel"):
            raise ValueError(
                f"Columna '{serie.name}': es numérica, indica timestamp_unit "
                '("excel" para seriales de Excel, "s" o "ms" para epoch)'
            )
        if timestamp_unit == "excel":
            fechas = pd.to_datetime(serie, unit="D", origin="1899-12-30", errors="coerce")
            fechas = fechas.dt.round("s")  # el serial es decimal: 0.5 días no siempre es exacto
        else:
            fechas = pd.to_datetime(serie, unit=timestamp_unit, errors="coerce")
    else:
        if not date_format:
            raise ValueError(
                f"Columna '{serie.name}': indica date_format. Sin él, 03/04/2026 puede leerse "
                'como 3 de abril o como 4 de marzo. Ejemplos: "%d/%m/%Y", "%Y-%m-%d", "ISO8601"'
            )
        fechas = pd.to_datetime(serie, format=date_format, errors="coerce")

    _reportar(serie, fechas.isna() & serie.notna(), "fecha", errores)
    return fechas


def format_dates(
    df: pd.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errores: Errores = "error",
) -> pd.DataFrame:
    """Convierte columnas a fecha, **descartando la hora** (queda a medianoche).

    - `date_format`: obligatorio en columnas de texto (`"%d/%m/%Y"`, `"ISO8601"`…).
    - `timestamp_unit`: obligatorio en columnas numéricas — `"ms"`, `"s"` o `"excel"`.
    - `errores`: `"error"` (por defecto) lanza; `"nulo"` deja vacío y avisa.

    Para conservar la hora, usa `format_datetime`.
    """
    return _convertir(
        df,
        columns,
        lambda s: _a_datetime(s, date_format, timestamp_unit, errores).dt.normalize(),
    )


def format_datetime(
    df: pd.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errores: Errores = "error",
) -> pd.DataFrame:
    """Igual que `format_dates`, pero **conservando la hora**."""
    return _convertir(df, columns, lambda s: _a_datetime(s, date_format, timestamp_unit, errores))


def _a_numero(serie: pd.Series, decimal: Decimal, destino: str, errores: Errores) -> pd.Series:
    if decimal not in (".", ","):
        raise ValueError('decimal debe ser "." o ","')
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    texto = serie.astype("string").str.strip()
    if decimal == ",":
        # 1.234.567,89 → 1234567.89. El punto solo se quita si separa miles: "1.5" no es 15.
        valido = texto.str.fullmatch(r"[+-]?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?").fillna(False)
        limpio = texto.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
        texto = limpio.where(valido)
    malos = pd.to_numeric(texto, errors="coerce").isna() & serie.notna()
    _reportar(serie, malos, destino, errores)
    # Segunda pasada solo con lo válido: un entero largo no pasa por float (perdería dígitos)
    return pd.to_numeric(texto.mask(malos), dtype_backend="numpy_nullable")


def format_int(
    df: pd.DataFrame, columns: list[str], decimal: Decimal = ".", errores: Errores = "error"
) -> pd.DataFrame:
    """Convierte columnas a entero **nullable** (`Int64`). Un valor con decimales no convierte.

    Los identificadores (cédulas, códigos) son texto: no los pases por aquí.
    """

    def convertir(serie: pd.Series) -> pd.Series:
        numero = _a_numero(serie, decimal, "entero", errores)
        if pd.api.types.is_float_dtype(numero):
            valores = numero.to_numpy(dtype="float64", na_value=np.nan)
            entero = np.isfinite(valores) & (np.floor(valores) == valores)
            malos = pd.Series(~entero, index=serie.index) & numero.notna()
            _reportar(serie, malos, "entero", errores)
            numero = numero.mask(malos)
        return numero.astype("Int64")

    return _convertir(df, columns, convertir)


def format_flt(
    df: pd.DataFrame, columns: list[str], decimal: Decimal = ".", errores: Errores = "error"
) -> pd.DataFrame:
    """Convierte columnas a decimal (`float64`).

    Con `decimal=","` lee el formato colombiano: `1.234,56` → `1234.56`.
    """

    def convertir(serie: pd.Series) -> pd.Series:
        numero = _a_numero(serie, decimal, "decimal", errores)
        return pd.Series(
            numero.to_numpy(dtype="float64", na_value=np.nan), index=serie.index, name=serie.name
        )

    return _convertir(df, columns, convertir)
