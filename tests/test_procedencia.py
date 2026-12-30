import hashlib
import json
import subprocess
from datetime import date

import pytest

from src.utils import procedencia as proc


def test_un_archivo_queda_identificado_por_su_huella(tmp_path):
    insumo = tmp_path / "ventas.csv"
    insumo.write_text("a,b\n1,2\n", encoding="utf-8")
    origen = proc.describir_origen(insumo, date(2026, 3, 31))
    assert origen["insumo"] == "ventas.csv"  # el nombre, no la ruta de quien lo corrió
    assert origen["huella_sha256"] == hashlib.sha256(insumo.read_bytes()).hexdigest()


def test_un_insumo_que_no_existe_falla(tmp_path):
    with pytest.raises(FileNotFoundError):
        proc.describir_origen(tmp_path / "no_esta.csv", date(2026, 3, 31))


def test_la_corrida_lleva_zona_horaria():
    assert proc.describir_origen("consulta.sql", date(2026, 3, 31))["corrida"].endswith("+00:00")


def test_sin_git_lo_dice(monkeypatch):
    def falla(*_, **__):
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", falla)
    assert proc.version_del_codigo() == proc.SIN_VERSION


def test_el_origen_queda_junto_al_entregable(tmp_path):
    entregable = tmp_path / "informe.xlsx"
    ruta = proc.guardar_origen(entregable, proc.describir_origen("Año.sql", date(2026, 3, 31)))
    assert ruta.name == "informe.xlsx.origen.json"
    assert json.loads(ruta.read_text(encoding="utf-8"))["entregable"] == "informe.xlsx"
    assert "Año.sql" in ruta.read_text(encoding="utf-8")
