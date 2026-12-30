"""Whitespace cleaning for DataFrames.

First step of the processing flow: it normalizes column names and text cells, turns
empty strings into NaN and drops fully empty rows.
"""

import re

import numpy as np
import pandas as pd


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Normalizes whitespace in column names and text cells.

    - Trims both ends and collapses inner whitespace in text column names.
    - Does the same in text cells.
    - Turns empty strings into NaN and drops completely empty rows.

    A categorical column comes out as text (or as the type of its categories).

    Does not modify the original DataFrame.
    """
    df = df.copy()

    # Text column names: collapse inner whitespace and trim both ends
    df.columns = [
        re.sub(r"\s+", " ", col).strip() if isinstance(col, str) else col for col in df.columns
    ]
    repeated = df.columns[df.columns.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"Cleaning the names leaves duplicate columns: {repeated}")

    # Categories (parquet, .astype("category")) are cleaned as text
    for col in df.select_dtypes("category").columns:
        df[col] = df[col].astype(df[col].cat.categories.dtype)

    # Text cells: trim both ends and collapse inner whitespace
    df = df.replace(r"^\s+|\s+$", "", regex=True)
    df = df.replace(r"\s+", " ", regex=True)

    # Empty strings -> NaN; then drop fully empty rows
    df = df.replace("", np.nan)
    df = df.dropna(how="all")

    return df
