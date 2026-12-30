import json
from datetime import date

import pandas as pd
import pytest

from src.pipelines import main_pipeline as p


def test_end_to_end(tmp_path):
    output = p.main(tmp_path / "new" / "summary.csv")
    out = pd.read_csv(output)
    assert out["sales"].sum() == 200  # the empty row is dropped, no sale is lost
    assert set(out["city"]) == {"Bogotá", "Cali", "Neiva", "Santa Marta"}
    assert set(out["month"]) == {"2026-01", "2026-02", "2026-03"}
    assert out["total"].min() > 10_000


def test_the_result_says_where_it_came_from(tmp_path):
    output = p.main(tmp_path / "summary.csv", cutoff=date(2026, 2, 28))
    origin = json.loads((tmp_path / "summary.csv.origin.json").read_text(encoding="utf-8"))
    assert origin["deliverable"] == output.name
    assert origin["source"] == p.SOURCE
    assert origin["cutoff_date"] == "2026-02-28"
    assert origin["run_at"] and origin["code_version"]


def test_the_cutoff_applies_and_repeating_gives_the_same(tmp_path):
    first = p.main(tmp_path / "a.csv", cutoff=date(2026, 2, 28)).read_bytes()
    assert set(pd.read_csv(tmp_path / "a.csv")["month"]) == {"2026-01", "2026-02"}
    assert p.main(tmp_path / "a.csv", cutoff=date(2026, 2, 28)).read_bytes() == first


def test_the_cutoff_day_is_included_in_full():
    sales = pd.DataFrame({"date": pd.to_datetime(["2026-02-28 18:30", "2026-03-01 00:00"])})
    assert len(p.up_to_cutoff(sales, date(2026, 2, 28))) == 1


def test_a_cutoff_without_sales_is_reported_and_leaves_no_file(tmp_path):
    with pytest.raises(ValueError, match="There are no sales up to 2025-12-31"):
        p.main(tmp_path / "a.csv", cutoff=date(2025, 12, 31))
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    ("damage", "message"),
    [
        (lambda d: d.iloc[0:0], "empty"),
        (lambda d: d.assign(amount=None), "amount"),
        (lambda d: pd.concat([d, d]), "duplicate"),
    ],
)
def test_the_gate_stops_bad_data(damage, message):
    good = p.transform(p.extract())
    with pytest.raises(ValueError, match=message):
        p.validate(damage(good))
