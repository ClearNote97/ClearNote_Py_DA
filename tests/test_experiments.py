"""Every run is saved with what is needed to repeat it. Skipped if `mlflow` is off."""

import os
from datetime import date

import pytest

from src.utils.experiments import experiment

mlflow = pytest.importorskip("mlflow")
DATA = {"source": "synthetic data", "cutoff": date(2026, 3, 31), "seed": 7}


def do_run(folder, fails=False):
    with experiment("trial", **DATA, params={"depth": 4}, folder=folder) as tracker:
        tracker.log_metric("missed_cases", 12)
        if fails:
            raise RuntimeError("did not train")


def test_saves_origin_parameters_and_result(tmp_path):
    do_run(tmp_path)
    [run] = mlflow.search_runs(experiment_names=["trial"], output_format="list")
    assert run.data.params == {"depth": "4", "seed": "7"}
    assert run.data.metrics == {"missed_cases": 12}
    assert run.data.tags["cutoff_date"] == "2026-03-31"
    assert run.data.tags["code_version"]
    assert run.info.artifact_uri.startswith((tmp_path / "artifacts").as_uri())


def test_a_failed_run_is_also_kept(tmp_path):
    with pytest.raises(RuntimeError, match="did not train"):
        do_run(tmp_path, fails=True)
    do_run(tmp_path)
    runs = mlflow.search_runs(experiment_names=["trial"], output_format="list")
    assert sorted(r.info.status for r in runs) == ["FAILED", "FINISHED"]


def test_sends_no_usage_statistics():
    assert os.environ["MLFLOW_DISABLE_TELEMETRY"] == "true"
