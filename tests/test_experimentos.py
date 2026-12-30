"""Cada corrida queda guardada con lo necesario para repetirla. Se omite si `mlflow` está apagado."""

import os
from datetime import date

import pytest

from src.utils.experimentos import experimento

mlflow = pytest.importorskip("mlflow")
DATOS = {"insumo": "datos sintéticos", "corte": date(2026, 3, 31), "semilla": 7}


def correr(carpeta, falla=False):
    with experimento("prueba", **DATOS, parametros={"profundidad": 4}, carpeta=carpeta) as registro:
        registro.log_metric("casos_que_se_escapan", 12)
        if falla:
            raise RuntimeError("no entrenó")


def test_guarda_origen_parametros_y_resultado(tmp_path):
    correr(tmp_path)
    [corrida] = mlflow.search_runs(experiment_names=["prueba"], output_format="list")
    assert corrida.data.params == {"profundidad": "4", "semilla": "7"}
    assert corrida.data.metrics == {"casos_que_se_escapan": 12}
    assert corrida.data.tags["fecha_de_corte"] == "2026-03-31"
    assert corrida.data.tags["version_del_codigo"]
    assert corrida.info.artifact_uri.startswith((tmp_path / "archivos").as_uri())


def test_una_corrida_fallida_tambien_queda(tmp_path):
    with pytest.raises(RuntimeError, match="no entrenó"):
        correr(tmp_path, falla=True)
    correr(tmp_path)
    corridas = mlflow.search_runs(experiment_names=["prueba"], output_format="list")
    assert sorted(c.info.status for c in corridas) == ["FAILED", "FINISHED"]


def test_no_envia_estadisticas_de_uso():
    assert os.environ["MLFLOW_DISABLE_TELEMETRY"] == "true"
