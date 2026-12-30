"""End-to-end EXAMPLE (replace it with yours): input → cleaning → gate → cutoff → deliverable.

It uses synthetic data so it runs without files or databases. To start from a real source,
change `extract()` and say which one in `SOURCE` (`Path("data/other/sales.xlsx")` or the .sql name):

    # file
    return pd.read_excel("data/other/sales.xlsx", dtype={"sale_id": str})  # identifiers, as text

    # database (turn on the engine's group in pyproject.toml)
    return run_query("sales_by_period.sql", get_engine_mssql(), start=..., end=...,
                     cities=[...])
"""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils.clean_whitespace import strip_whitespace
from src.utils.format_variables import format_dates, format_flt
from src.utils.provenance import describe_origin, save_origin

OUTPUT = Path(__file__).resolve().parents[2] / "output" / "example" / "sales_by_month.csv"
SOURCE: str | Path = "synthetic data (seed 7)"
CUTOFF = date(2026, 3, 31)  # the example's date; never today's date


def extract(n: int = 200, seed: int = 7) -> pd.DataFrame:
    """Synthetic data with typical dirt: spaces, dd/mm/yyyy, decimal comma, empty row."""
    rng = np.random.default_rng(seed)
    dates = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D")
    amounts = [f"{m:,.2f}" for m in rng.uniform(10_000, 900_000, n)]
    df = pd.DataFrame(
        {
            " sale_id ": [f"{i:05d}" for i in range(1, n + 1)],
            "date": dates.strftime("%d/%m/%Y"),
            "city": rng.choice(["Bogotá", " Cali", "Neiva  ", "Santa   Marta"], n),
            "amount": [m.translate(str.maketrans(",.", ".,")) for m in amounts],
        }
    )
    df.loc[n] = ["", " ", "", ""]
    return df


def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Cleans and types. Date format and decimal mark are declared; nothing is guessed."""
    df = strip_whitespace(raw)
    df = format_dates(df, ["date"], date_format="%d/%m/%Y")
    return format_flt(df, ["amount"], decimal=",")


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """The gate: a load with no error is not a good load."""
    if df.empty:
        raise ValueError("The source came in empty")
    nulls = df[["sale_id", "date", "city", "amount"]].isna().sum()
    if nulls.any():
        raise ValueError(f"Empty values: {nulls[nulls > 0].to_dict()}")
    if df["sale_id"].duplicated().any():
        raise ValueError("There are duplicate sale_id values")
    return df


def up_to_cutoff(df: pd.DataFrame, cutoff: date) -> pd.DataFrame:
    """Only what happened up to the cutoff, including that whole day."""
    return df[df["date"] < pd.Timestamp(cutoff + timedelta(days=1))]


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Sales by month and city."""
    return (
        df.assign(month=df["date"].dt.strftime("%Y-%m"))
        .groupby(["month", "city"], as_index=False)
        .agg(sales=("sale_id", "count"), total=("amount", "sum"))
        .round({"total": 2})
    )


def main(output: Path = OUTPUT, cutoff: date = CUTOFF) -> Path:
    all_sales = validate(transform(extract()))
    df = up_to_cutoff(all_sales, cutoff)
    if df.empty:
        raise ValueError(f"There are no sales up to {cutoff}. No file was generated.")
    origin = describe_origin(SOURCE, cutoff)
    output.parent.mkdir(parents=True, exist_ok=True)
    summarize(df).to_csv(output, index=False)
    save_origin(output, origin)
    print(f"✅ {len(df)} sales up to {cutoff} ({len(all_sales) - len(df)} later) → {output}")
    return output
