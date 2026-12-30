"""Format conversion for variables (dates, integers, decimals).

By default they **fail loudly**: if a value does not convert, `ValueError` is raised with the
column, how many values fail and a few examples. To accept the loss on purpose,
`errors="null"` leaves those values empty and issues a warning with the count.

No function modifies the original DataFrame. A column that does not exist raises `KeyError`.
"""

import warnings
from collections.abc import Callable
from typing import Literal

import numpy as np
import pandas as pd

TimestampUnit = Literal["ms", "s", "excel"]
Errors = Literal["error", "null"]
Decimal = Literal[".", ","]


def _report(series: pd.Series, bad: pd.Series, target: str, errors: Errors) -> None:
    """Raises (or warns, with `errors="null"`) if some values did not convert."""
    if errors not in ("error", "null"):
        raise ValueError('errors must be "error" or "null"')
    if not bad.any():
        return
    examples = series[bad].drop_duplicates().head(5).tolist()
    message = (
        f"Column '{series.name}': {int(bad.sum())} of {len(series)} values "
        f"could not be converted to {target}. Examples: {examples}"
    )
    if errors == "error":
        raise ValueError(message)
    warnings.warn(f"{message} (left empty)", stacklevel=4)


def _convert(
    df: pd.DataFrame, columns: list[str], func: Callable[[pd.Series], pd.Series]
) -> pd.DataFrame:
    """Applies `func` to each column, on a copy."""
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise KeyError(f"Columns that do not exist: {missing}. Available: {list(df.columns)}")
    repeated = [c for c in columns if (df.columns == c).sum() > 1]
    if repeated:
        raise ValueError(f"Columns repeated in the DataFrame: {repeated}. Rename them first")
    out = df.copy()
    for c in columns:
        out[c] = func(df[c])
    return out


def _to_datetime(
    series: pd.Series,
    date_format: str | None,
    timestamp_unit: TimestampUnit | None,
    errors: Errors,
) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    if series.isna().all():  # empty column: no format to guess
        return pd.Series(pd.NaT, index=series.index, name=series.name, dtype="datetime64[us]")

    if pd.api.types.is_numeric_dtype(series):
        if timestamp_unit not in ("ms", "s", "excel"):
            raise ValueError(
                f"Column '{series.name}': it is numeric, set timestamp_unit "
                '("excel" for Excel serials, "s" or "ms" for epoch)'
            )
        if timestamp_unit == "excel":
            dates = pd.to_datetime(series, unit="D", origin="1899-12-30", errors="coerce")
            dates = dates.dt.round("s")  # the serial is a float: 0.5 days is not always exact
        else:
            dates = pd.to_datetime(series, unit=timestamp_unit, errors="coerce")
    else:
        if not date_format:
            raise ValueError(
                f"Column '{series.name}': set date_format. Without it, 03/04/2026 can be read "
                'as 3 April or as 4 March. Examples: "%d/%m/%Y", "%Y-%m-%d", "ISO8601"'
            )
        try:
            dates = pd.to_datetime(series, format=date_format, errors="coerce")
        except ValueError as e:
            if "timezone" not in str(e):
                raise
            raise ValueError(
                f"Column '{series.name}': it mixes dates with different time zone, or with and "
                "without one. Convert them to a single one before formatting"
            ) from e

    _report(series, dates.isna() & series.notna(), "date", errors)
    return dates


def format_dates(
    df: pd.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errors: Errors = "error",
) -> pd.DataFrame:
    """Converts columns to date, **dropping the time** (it becomes midnight).

    - `date_format`: required for text columns (`"%d/%m/%Y"`, `"ISO8601"`…).
    - `timestamp_unit`: required for numeric columns — `"ms"`, `"s"` or `"excel"`.
    - `errors`: `"error"` (default) raises; `"null"` leaves empty and warns.

    To keep the time, use `format_datetime`.
    """
    return _convert(
        df,
        columns,
        lambda s: _to_datetime(s, date_format, timestamp_unit, errors).dt.normalize(),
    )


def format_datetime(
    df: pd.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errors: Errors = "error",
) -> pd.DataFrame:
    """Same as `format_dates`, but **keeping the time**."""
    return _convert(df, columns, lambda s: _to_datetime(s, date_format, timestamp_unit, errors))


def _to_text(series: pd.Series, decimal: Decimal) -> pd.Series:
    """The values as text with a decimal point (empty if the format does not fit)."""
    if decimal not in (".", ","):
        raise ValueError('decimal must be "." or ","')
    text = series.astype("string").str.strip()
    if decimal == ",":
        # 1.234.567,89 → 1234567.89. Dots are removed only as thousands separators: "1.5" is not 15.
        valid = text.str.fullmatch(r"[+-]?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?").fillna(False)
        cleaned = text.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
        # A cell that is already a number (mixed Excel column) does not follow the rule of the texts
        is_text = series.astype(object).map(lambda v: isinstance(v, str)).astype(bool)
        text = text.where(~is_text, cleaned.where(valid))
    return text


def format_int(
    df: pd.DataFrame, columns: list[str], decimal: Decimal = ".", errors: Errors = "error"
) -> pd.DataFrame:
    """Converts columns to a **nullable** integer (`Int64`). A value with decimals does not convert,
    nor does one that does not fit in 64 bits.

    Identifiers (ID numbers, codes) are text: don't pass them through here.
    """

    def convert(series: pd.Series) -> pd.Series:
        if pd.api.types.is_numeric_dtype(series):
            values = [None if pd.isna(v) or v % 1 != 0 else int(v) for v in series]
        else:
            # Never through float: a long integer would lose digits. "2.0" is an integer; "1.5" is not.
            text = _to_text(series, decimal).str.replace(r"\.0*$", "", regex=True)
            whole = text.str.fullmatch(r"[+-]?\d+").fillna(False)
            values = [int(v) if ok else None for v, ok in zip(text, whole, strict=True)]
        values = [v if v is not None and -(2**63) <= v < 2**63 else None for v in values]
        number = pd.Series(values, index=series.index, name=series.name, dtype="Int64")
        _report(series, number.isna() & series.notna(), "integer", errors)
        return number

    return _convert(df, columns, convert)


def format_flt(
    df: pd.DataFrame, columns: list[str], decimal: Decimal = ".", errors: Errors = "error"
) -> pd.DataFrame:
    """Converts columns to decimal (`float64`).

    With `decimal=","` it reads the Colombian format: `1.234,56` → `1234.56`.
    """

    def convert(series: pd.Series) -> pd.Series:
        number = series
        if not pd.api.types.is_numeric_dtype(series):
            number = pd.to_numeric(_to_text(series, decimal), errors="coerce")
            _report(series, number.isna() & series.notna(), "decimal", errors)
        return pd.Series(
            number.to_numpy(dtype="float64", na_value=np.nan), index=series.index, name=series.name
        )

    return _convert(df, columns, convert)
