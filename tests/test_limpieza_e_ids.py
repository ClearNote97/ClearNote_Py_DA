import pandas as pd
import pytest

from src.utils.clean_whitespace import limpiar_espacios_en_blanco
from src.utils.index_management import consolidar_ids_unicos


def test_limpia_nombres_celdas_y_filas_vacias():
    df = pd.DataFrame({" Col   A ": ["  x   y ", "", " "], "n": [1.0, 2.0, None]})
    copia = df.copy()
    out = limpiar_espacios_en_blanco(df)
    assert list(out.columns) == ["Col A", "n"]
    assert out["Col A"].iloc[0] == "x y"
    assert len(out) == 2 and pd.isna(out["Col A"].iloc[1])
    pd.testing.assert_frame_equal(df, copia)


def test_limpiar_dataframe_vacio():
    assert limpiar_espacios_en_blanco(pd.DataFrame()).empty


def test_nombres_que_chocan_al_limpiar():
    with pytest.raises(ValueError, match="repetidas"):
        limpiar_espacios_en_blanco(pd.DataFrame([[1, 2]], columns=["a ", "a"]))


def test_consolida_ids():
    dfs = [pd.DataFrame({"ID": ["03", "01"]}), pd.DataFrame({"ID": ["01", "02", None]})]
    assert consolidar_ids_unicos(dfs, return_as="list") == ["01", "02", "03"]
    assert consolidar_ids_unicos(dfs, return_as="set") == {"01", "02", "03"}
    assert consolidar_ids_unicos(dfs).index.tolist() == ["01", "02", "03"]


def test_ids_errores_claros():
    with pytest.raises(ValueError, match="vacía"):
        consolidar_ids_unicos([])
    with pytest.raises(KeyError, match="ID"):
        consolidar_ids_unicos([pd.DataFrame({"otra": [1]})])
    with pytest.raises(TypeError, match="mezcla texto y números"):
        consolidar_ids_unicos([pd.DataFrame({"ID": [1]}), pd.DataFrame({"ID": ["1"]})])
