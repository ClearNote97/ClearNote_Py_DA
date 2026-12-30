"""Consolidation of unique identifiers across several DataFrames."""

from typing import Literal

import pandas as pd


def consolidate_unique_ids(
    dataframes: list[pd.DataFrame],
    col_id: str = "ID",
    return_as: Literal["dataframe", "list", "set"] = "dataframe",
    set_index: bool = True,
) -> pd.DataFrame | list | set:
    """Consolidates the unique IDs found in several DataFrames.

    Parameters
    ----------
    dataframes : list of pd.DataFrame
        DataFrames to consolidate.
    col_id : str, default 'ID'
        Name of the column with the unique identifier.
    return_as : {'dataframe', 'list', 'set'}, default 'dataframe'
        - 'dataframe': DataFrame with the ID column.
        - 'list': sorted list of unique IDs.
        - 'set': set of unique IDs.
    set_index : bool, default True
        If True and `return_as='dataframe'`, uses `col_id` as the index.

    Returns
    -------
    pd.DataFrame, list or set
        Depends on `return_as`.

    Raises
    ------
    ValueError
        If `dataframes` is empty or `return_as` is not valid.
    KeyError
        If any DataFrame lacks the `col_id` column.
    """
    if not dataframes:
        raise ValueError("The list of DataFrames is empty")

    unique_ids: set = set()
    for df in dataframes:
        if col_id not in df.columns:
            raise KeyError(f"Column '{col_id}' does not exist in one of the DataFrames")
        unique_ids |= set(df[col_id].dropna().unique())

    if return_as != "set" and len({isinstance(i, str) for i in unique_ids}) > 1:
        raise TypeError(f"'{col_id}' mixes text and numbers: read identifiers as text")

    print(f"✅ Total unique IDs consolidated: {len(unique_ids)}")

    if return_as == "set":
        return unique_ids
    if return_as == "list":
        return sorted(unique_ids)
    if return_as == "dataframe":
        df_result = pd.DataFrame(sorted(unique_ids), columns=[col_id])
        if set_index:
            df_result = df_result.set_index(col_id)
        return df_result

    raise ValueError("return_as must be 'dataframe', 'list' or 'set'")
