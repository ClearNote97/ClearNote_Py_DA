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
