from decimal import Decimal

import pandas as pd
import pytest

from src.utils.format_variables import format_dates, format_datetime, format_flt, format_int


def col(values, **kw):
    return pd.DataFrame({"x": pd.Series(values, **kw)})


# --- Dates -------------------------------------------------------------------
def test_colombian_date_is_not_flipped():
    """Regression: without a format, 03/04/2026 became 4 March, with no warning."""
    out = format_dates(col(["03/04/2026"]), ["x"], date_format="%d/%m/%Y")
    assert out["x"].tolist() == [pd.Timestamp(2026, 4, 3)]


def test_text_without_format_is_rejected():
    with pytest.raises(ValueError, match="date_format"):
        format_dates(col(["03/04/2026"]), ["x"])


def test_number_without_unit_is_rejected():
    """Regression: an Excel serial without a unit ended up in 1970."""
    with pytest.raises(ValueError, match="timestamp_unit"):
        format_dates(col([46000]), ["x"])


@pytest.mark.parametrize(
    ("value", "unit"),
    [(46000.5, "excel"), (1765281600, "s"), (1765281600000, "ms")],
)
def test_numbers_with_unit(value, unit):
    out = format_datetime(col([value]), ["x"], timestamp_unit=unit)
    assert out["x"].iloc[0] == pd.Timestamp("2025-12-09 12:00")
    assert format_dates(col([value]), ["x"], timestamp_unit=unit)["x"].iloc[0] == pd.Timestamp(
        "2025-12-09"
    )


def test_invalid_date_says_which_one():
    with pytest.raises(ValueError, match="1 of 3.*31/02/2026"):
        format_dates(col(["01/02/2026", "31/02/2026", None]), ["x"], date_format="%d/%m/%Y")


def test_invalid_date_to_null_warns():
    with pytest.warns(UserWarning, match="left empty"):
        out = format_dates(
            col(["01/02/2026", "yesterday"]), ["x"], date_format="%d/%m/%Y", errors="null"
        )
    assert out["x"].isna().tolist() == [False, True]


def test_a_two_digit_year_is_rejected():
    with pytest.raises(ValueError, match="1 of 1"):
        format_dates(col(["03/04/26"]), ["x"], date_format="%d/%m/%Y")


def test_mixed_time_zones_say_which_column():
    mixed = ["2026-01-05T23:00:00", "2026-01-05T23:00:00Z"]
    with pytest.raises(ValueError, match="'x'.*time zone"):
        format_datetime(col(mixed), ["x"], date_format="ISO8601")


def test_iso_and_column_that_is_already_a_date():
    out = format_datetime(col(["2026-01-05", "2026-01-05T08:30"]), ["x"], date_format="ISO8601")
    assert out["x"].iloc[1] == pd.Timestamp("2026-01-05 08:30")
    assert format_datetime(out, ["x"])["x"].equals(out["x"])


# --- Numbers --------------------------------------------------------------------
def test_integer_with_empty_values():
    out = format_int(col(["1", " 2 ", None]), ["x"])
    assert str(out["x"].dtype) == "Int64"
    assert out["x"].tolist() == [1, 2, pd.NA]


@pytest.mark.parametrize("bad", ["x", "1.5", "", "inf", "1e3", str(2**63), str(10**20)])
def test_a_bad_integer_does_not_pass_silently(bad):
    """Regression: with a single bad value, the whole column stayed as text."""
    with pytest.raises(ValueError, match="1 of 2"):
        format_int(col(["1", bad]), ["x"])
    with pytest.warns(UserWarning):
        out = format_int(col(["1", bad]), ["x"], errors="null")
    assert out["x"].tolist() == [1, pd.NA]


@pytest.mark.parametrize("rest", [[], [None], ["2.0"], ["x"], ["1.5"]])
def test_long_integer_keeps_all_digits(rest):
    big = 2**60 + 1
    with pytest.warns(UserWarning) if rest in (["x"], ["1.5"]) else _no_warnings():
        out = format_int(col([str(big), *rest]), ["x"], errors="null")
    assert out["x"].iloc[0] == big


def test_an_integer_that_does_not_fit_is_rejected():
    """Regression: 2**63 came out negative, with no error."""
    with pytest.raises(ValueError, match="'x': 1 of 1"):
        format_int(col([2.0**63]), ["x"])


def test_what_is_already_a_number_ignores_the_decimal_mark():
    """Regression: an Excel cell with 1.125 became 1125 if the column also had text."""
    out = format_flt(col([1.125, "2,5", Decimal("12.345"), 3]), ["x"], decimal=",")
    assert out["x"].tolist() == [1.125, 2.5, 12.345, 3.0]


def test_decimal_with_comma():
    out = format_flt(col(["1.234,56", "0,5", "-10", None]), ["x"], decimal=",")
    assert out["x"].dtype == "float64"
    assert out["x"].iloc[:3].tolist() == [1234.56, 0.5, -10.0]
    assert pd.isna(out["x"].iloc[3])


@pytest.mark.parametrize(("value", "decimal"), [("1,5", "."), ("1.5", ","), ("1.23,4", ",")])
def test_ambiguous_decimal_is_rejected(value, decimal):
    with pytest.raises(ValueError, match="could not be converted to decimal"):
        format_flt(col([value]), ["x"], decimal=decimal)


# --- Common ------------------------------------------------------------------------
CASES = [
    (format_dates, {"date_format": "%d/%m/%Y"}),
    (format_datetime, {"date_format": "%d/%m/%Y"}),
    (format_int, {}),
    (format_flt, {}),
]


@pytest.mark.parametrize(("func", "kw"), CASES)
def test_missing_column(func, kw):
    with pytest.raises(KeyError, match="does_not_exist"):
        func(col(["1"]), ["does_not_exist"], **kw)


@pytest.mark.parametrize(("func", "kw"), CASES)
@pytest.mark.parametrize("values", [[], [None, None]])
def test_empty(func, kw, values):
    out = func(col(values, dtype="object"), ["x"], **kw)
    assert len(out) == len(values)
    assert out["x"].isna().all()


@pytest.mark.parametrize(("func", "kw"), CASES)
def test_does_not_modify_the_original(func, kw):
    df = col(["01/02/2026"]) if kw else col(["1"])
    copy = df.copy()
    func(df, ["x"], **kw)
    pd.testing.assert_frame_equal(df, copy)


def test_column_names_that_are_numbers_or_repeated():
    out = format_int(pd.DataFrame([["1", "2"]]), [0])
    assert out[0].tolist() == [1]
    with pytest.raises(ValueError, match="repeated"):
        format_int(pd.DataFrame([["1", "2"]], columns=["x", "x"]), ["x"])


def test_invalid_errors_option():
    with pytest.raises(ValueError, match="errors must be"):
        format_int(col(["1"]), ["x"], errors="ignore")


def _no_warnings():
    import contextlib

    return contextlib.nullcontext()
