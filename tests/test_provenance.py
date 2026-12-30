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
    with pytest.warns(UserWarning, match="code version"):
        assert prov.code_version() == "unknown: git is not installed"


@pytest.fixture()
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(prov, "ROOT", tmp_path)
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
    return tmp_path


@pytest.mark.parametrize(
    ("new_file", "dirty"), [(None, False), ("src/new.py", True), ("output/sales.csv", False)]
)
def test_a_file_outside_git_counts_as_a_change(repo, new_file, dirty):
    """Regression: a new module was not noticed. The deliverables themselves do not count."""
    if new_file:
        (repo / new_file).parent.mkdir()
        (repo / new_file).write_text("x", encoding="utf-8")
    assert prov.code_version().endswith("-dirty") is dirty


def test_if_git_refuses_its_reason_is_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(prov, "ROOT", tmp_path)
    with pytest.warns(UserWarning, match="code version"):
        assert "not a git repository" in prov.code_version()


def test_the_origin_stays_next_to_the_deliverable(tmp_path):
    deliverable = tmp_path / "report.xlsx"
    path = prov.save_origin(deliverable, prov.describe_origin("Año.sql", date(2026, 3, 31)))
    assert path.name == "report.xlsx.origin.json"
    assert json.loads(path.read_text(encoding="utf-8"))["deliverable"] == "report.xlsx"
    assert "Año.sql" in path.read_text(encoding="utf-8")


def test_a_newborn_project_is_told_what_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(prov, "ROOT", tmp_path)
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True)
    with pytest.warns(UserWarning, match="code version"):
        assert prov.code_version() == "unknown: the project has no commits yet"
