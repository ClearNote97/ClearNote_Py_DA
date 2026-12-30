import json
from datetime import date

import pandas as pd
import pytest

from src.pipelines import main_pipeline as p


def test_de_punta_a_punta(tmp_path):
    salida = p.main(tmp_path / "nueva" / "resumen.csv")
    out = pd.read_csv(salida)
    assert out["ventas"].sum() == 200  # la fila vacía se descarta, ninguna venta se pierde
    assert set(out["ciudad"]) == {"Bogotá", "Cali", "Neiva", "Santa Marta"}
    assert set(out["mes"]) == {"2026-01", "2026-02", "2026-03"}
    assert out["total"].min() > 10_000


def test_el_resultado_dice_de_donde_salio(tmp_path):
    salida = p.main(tmp_path / "resumen.csv", corte=date(2026, 2, 28))
    origen = json.loads((tmp_path / "resumen.csv.origen.json").read_text(encoding="utf-8"))
    assert origen["entregable"] == salida.name
    assert origen["insumo"] == p.INSUMO
    assert origen["fecha_de_corte"] == "2026-02-28"
    assert origen["corrida"] and origen["version_del_codigo"]


def test_el_corte_se_aplica_y_repetirlo_da_lo_mismo(tmp_path):
    primera = p.main(tmp_path / "a.csv", corte=date(2026, 2, 28)).read_bytes()
    assert set(pd.read_csv(tmp_path / "a.csv")["mes"]) == {"2026-01", "2026-02"}
    assert p.main(tmp_path / "a.csv", corte=date(2026, 2, 28)).read_bytes() == primera


def test_el_dia_del_corte_entra_completo():
    ventas = pd.DataFrame({"fecha": pd.to_datetime(["2026-02-28 18:30", "2026-03-01 00:00"])})
    assert len(p.hasta_corte(ventas, date(2026, 2, 28))) == 1


def test_un_corte_sin_ventas_se_dice_y_no_deja_archivo(tmp_path):
    with pytest.raises(ValueError, match="No hay ventas hasta 2025-12-31"):
        p.main(tmp_path / "a.csv", corte=date(2025, 12, 31))
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    ("dano", "mensaje"),
    [
        (lambda d: d.iloc[0:0], "vacía"),
        (lambda d: d.assign(monto=None), "monto"),
        (lambda d: pd.concat([d, d]), "repetidos"),
    ],
)
def test_el_gate_detiene_datos_malos(dano, mensaje):
    bueno = p.transformar(p.extraer())
    with pytest.raises(ValueError, match=mensaje):
        p.validar(dano(bueno))
