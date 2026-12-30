"""Guarda cada experimento con MLflow, en este equipo, para poder compararlo y repetirlo (CB-034).

Necesita el grupo `mlflow` encendido en pyproject.toml. Todo queda en `output/experimentos/`, fuera
de git: la base `mlflow.db` y, en `archivos/`, los modelos.
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from types import ModuleType

from src.utils.procedencia import RAIZ, describir_origen

CARPETA = RAIZ / "output" / "experimentos"
# Sin esto, MLflow envía estadísticas de uso a sus autores. Va antes de importarlo.
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")


@contextmanager
def experimento(
    nombre: str,
    *,
    insumo: str | Path,
    corte: date,
    semilla: int,
    parametros: dict[str, object],
    carpeta: Path = CARPETA,
) -> Iterator[ModuleType]:
    """Abre una corrida con su origen, semilla y parámetros ya anotados, y entrega `mlflow`.

    Si el entrenamiento falla, la corrida también queda, marcada como fallida.
    """
    import mlflow  # aquí y no arriba: el grupo puede estar apagado

    carpeta.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{carpeta / 'mlflow.db'}")
    if mlflow.get_experiment_by_name(nombre) is None:
        mlflow.create_experiment(nombre, artifact_location=(carpeta / "archivos").as_uri())
    mlflow.set_experiment(nombre)
    with mlflow.start_run():
        mlflow.set_tags(describir_origen(insumo, corte))
        mlflow.log_params(parametros | {"semilla": semilla})
        yield mlflow
