import hashlib
import json
import subprocess
from datetime import date

import pytest

from src.utils import provenance as prov


def test_a_file_is_identified_by_its_hash(tmp_path):
    source = tmp_path / "sales.csv"
    source.write_text("a,b\n1,2\n", encoding="utf-8")
    origin = prov.describe_origin(source, date(2026, 3, 31))
    assert origin["source"] == "sales.csv"  # the name, not the path of whoever ran it
    assert origin["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()


def test_a_missing_input_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        prov.describe_origin(tmp_path / "not_there.csv", date(2026, 3, 31))


def test_the_run_time_has_a_time_zone():
    assert prov.describe_origin("query.sql", date(2026, 3, 31))["run_at"].endswith("+00:00")


def test_without_git_it_says_so(monkeypatch):
    def fail(*_, **__):
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", fail)
    assert prov.code_version() == prov.NO_VERSION


def test_the_origin_stays_next_to_the_deliverable(tmp_path):
    deliverable = tmp_path / "report.xlsx"
    path = prov.save_origin(deliverable, prov.describe_origin("Año.sql", date(2026, 3, 31)))
    assert path.name == "report.xlsx.origin.json"
    assert json.loads(path.read_text(encoding="utf-8"))["deliverable"] == "report.xlsx"
    assert "Año.sql" in path.read_text(encoding="utf-8")
