"""Saves every experiment with MLflow, on this computer, so you can compare and repeat it (CB-034).

Needs the `mlflow` group turned on in pyproject.toml. Everything stays in `output/experiments/`,
outside git: the `mlflow.db` database and, in `artifacts/`, the models.
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from types import ModuleType

from src.utils.provenance import ROOT, describe_origin

FOLDER = ROOT / "output" / "experiments"
# Without this, MLflow sends usage statistics to its authors. It goes before importing it.
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")


@contextmanager
def experiment(
    name: str,
    *,
    source: str | Path,
    cutoff: date,
    seed: int,
    params: dict[str, object],
    folder: Path = FOLDER,
) -> Iterator[ModuleType]:
    """Opens a run with its origin, seed and parameters already logged, and yields `mlflow`.

    If training fails, the run is kept too, marked as failed.
    """
    import mlflow  # here and not at the top: the group may be off

    folder.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{folder / 'mlflow.db'}")
    if mlflow.get_experiment_by_name(name) is None:
        mlflow.create_experiment(name, artifact_location=(folder / "artifacts").as_uri())
    mlflow.set_experiment(name)
    with mlflow.start_run():
        mlflow.set_tags(describe_origin(source, cutoff))
        mlflow.log_params(params | {"seed": seed})
        yield mlflow
