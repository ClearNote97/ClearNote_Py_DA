import pandas as pd
import pytest

from src.utils.clean_whitespace import strip_whitespace
from src.utils.index_management import consolidate_unique_ids


def test_cleans_names_cells_and_empty_rows():
    df = pd.DataFrame({" Col   A ": ["  x   y ", "", " "], "n": [1.0, 2.0, None]})
    copy = df.copy()
    out = strip_whitespace(df)
    assert list(out.columns) == ["Col A", "n"]
    assert out["Col A"].iloc[0] == "x y"
    assert len(out) == 2 and pd.isna(out["Col A"].iloc[1])
    pd.testing.assert_frame_equal(df, copy)


def test_cleans_categories():
    df = pd.DataFrame({"c": pd.Categorical([" a", "b ", None])})
    assert strip_whitespace(df)["c"].tolist() == ["a", "b"]


def test_clean_empty_dataframe():
    assert strip_whitespace(pd.DataFrame()).empty


def test_names_that_collide_when_cleaned():
    with pytest.raises(ValueError, match="duplicate columns"):
        strip_whitespace(pd.DataFrame([[1, 2]], columns=["a ", "a"]))


def test_consolidates_ids():
    dfs = [pd.DataFrame({"ID": ["03", "01"]}), pd.DataFrame({"ID": ["01", "02", None]})]
    assert consolidate_unique_ids(dfs, return_as="list") == ["01", "02", "03"]
    assert consolidate_unique_ids(dfs, return_as="set") == {"01", "02", "03"}
    assert consolidate_unique_ids(dfs).index.tolist() == ["01", "02", "03"]


def test_ids_clear_errors():
    with pytest.raises(ValueError, match="is empty"):
        consolidate_unique_ids([])
    with pytest.raises(KeyError, match="ID"):
        consolidate_unique_ids([pd.DataFrame({"other": [1]})])
    with pytest.raises(TypeError, match="mixes text and numbers"):
        consolidate_unique_ids([pd.DataFrame({"ID": [1]}), pd.DataFrame({"ID": ["1"]})])
