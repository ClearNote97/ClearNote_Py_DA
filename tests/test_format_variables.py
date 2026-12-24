import pandas as pd
import pytest

from src.utils.format_variables import format_dates, format_datetime, format_flt, format_int


def col(valores, **kw):
    return pd.DataFrame({"x": pd.Series(valores, **kw)})


# --- Fechas -------------------------------------------------------------------
def test_fecha_colombiana_no_se_invierte():
    """Regresión: sin formato, 03/04/2026 quedaba como 4 de marzo, sin aviso."""
    out = format_dates(col(["03/04/2026"]), ["x"], date_format="%d/%m/%Y")
    assert out["x"].tolist() == [pd.Timestamp(2026, 4, 3)]


def test_texto_sin_formato_se_rechaza():
    with pytest.raises(ValueError, match="date_format"):
        format_dates(col(["03/04/2026"]), ["x"])


def test_numero_sin_unidad_se_rechaza():
    """Regresión: un serial de Excel sin unidad quedaba en 1970."""
    with pytest.raises(ValueError, match="timestamp_unit"):
        format_dates(col([46000]), ["x"])


@pytest.mark.parametrize(
    ("valor", "unidad"),
    [(46000.5, "excel"), (1765281600, "s"), (1765281600000, "ms")],
)
def test_numericos_con_unidad(valor, unidad):
    out = format_datetime(col([valor]), ["x"], timestamp_unit=unidad)
    assert out["x"].iloc[0] == pd.Timestamp("2025-12-09 12:00")
    assert format_dates(col([valor]), ["x"], timestamp_unit=unidad)["x"].iloc[0] == pd.Timestamp(
        "2025-12-09"
    )


def test_fecha_invalida_dice_cual_es():
    with pytest.raises(ValueError, match="1 de 3.*31/02/2026"):
        format_dates(col(["01/02/2026", "31/02/2026", None]), ["x"], date_format="%d/%m/%Y")


def test_fecha_invalida_a_nulo_avisa():
    with pytest.warns(UserWarning, match="quedan vacíos"):
        out = format_dates(
            col(["01/02/2026", "ayer"]), ["x"], date_format="%d/%m/%Y", errores="nulo"
        )
    assert out["x"].isna().tolist() == [False, True]


def test_iso_y_columna_que_ya_es_fecha():
    out = format_datetime(col(["2026-01-05", "2026-01-05T08:30"]), ["x"], date_format="ISO8601")
    assert out["x"].iloc[1] == pd.Timestamp("2026-01-05 08:30")
    assert format_datetime(out, ["x"])["x"].equals(out["x"])


# --- Números --------------------------------------------------------------------
def test_entero_con_vacios():
    out = format_int(col(["1", " 2 ", None]), ["x"])
    assert str(out["x"].dtype) == "Int64"
    assert out["x"].tolist() == [1, 2, pd.NA]


@pytest.mark.parametrize("malo", ["x", "1.5", "", "inf"])
def test_un_entero_malo_no_pasa_en_silencio(malo):
    """Regresión: con un solo valor malo, toda la columna quedaba como texto."""
    with pytest.raises(ValueError, match="1 de 2"):
        format_int(col(["1", malo]), ["x"])
    with pytest.warns(UserWarning):
        out = format_int(col(["1", malo]), ["x"], errores="nulo")
    assert out["x"].tolist() == [1, pd.NA]


@pytest.mark.parametrize("resto", [[], [None], ["x"]])
def test_entero_largo_no_pierde_digitos(resto):
    grande = 2**60 + 1
    with pytest.warns(UserWarning) if resto == ["x"] else _sin_avisos():
        out = format_int(col([str(grande), *resto]), ["x"], errores="nulo")
    assert out["x"].iloc[0] == grande


def test_decimal_con_coma():
    out = format_flt(col(["1.234,56", "0,5", "-10", None]), ["x"], decimal=",")
    assert out["x"].dtype == "float64"
    assert out["x"].iloc[:3].tolist() == [1234.56, 0.5, -10.0]
    assert pd.isna(out["x"].iloc[3])


@pytest.mark.parametrize(("valor", "decimal"), [("1,5", "."), ("1.5", ","), ("1.23,4", ",")])
def test_decimal_ambiguo_se_rechaza(valor, decimal):
    with pytest.raises(ValueError, match="no convierten a decimal"):
        format_flt(col([valor]), ["x"], decimal=decimal)


# --- Común ------------------------------------------------------------------------
CASOS = [
    (format_dates, {"date_format": "%d/%m/%Y"}),
    (format_datetime, {"date_format": "%d/%m/%Y"}),
    (format_int, {}),
    (format_flt, {}),
]


@pytest.mark.parametrize(("funcion", "kw"), CASOS)
def test_columna_inexistente(funcion, kw):
    with pytest.raises(KeyError, match="no_existe"):
        funcion(col(["1"]), ["no_existe"], **kw)


@pytest.mark.parametrize(("funcion", "kw"), CASOS)
@pytest.mark.parametrize("valores", [[], [None, None]])
def test_vacio(funcion, kw, valores):
    out = funcion(col(valores, dtype="object"), ["x"], **kw)
    assert len(out) == len(valores)
    assert out["x"].isna().all()


@pytest.mark.parametrize(("funcion", "kw"), CASOS)
def test_no_modifica_el_original(funcion, kw):
    df = col(["01/02/2026"]) if kw else col(["1"])
    copia = df.copy()
    funcion(df, ["x"], **kw)
    pd.testing.assert_frame_equal(df, copia)


def test_opcion_de_errores_invalida():
    with pytest.raises(ValueError, match="errores"):
        format_int(col(["1"]), ["x"], errores="ignorar")


def _sin_avisos():
    import contextlib

    return contextlib.nullcontext()
