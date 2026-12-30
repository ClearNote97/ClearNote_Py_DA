"""De dónde salió un resultado: insumo, fecha de corte, corrida y versión del código (CB-017).

Queda en un archivo junto al entregable: `ventas.csv` → `ventas.csv.origen.json`.
"""

import hashlib
import json
import subprocess
from datetime import UTC, date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SIN_VERSION = "desconocida: git no respondió"


def version_del_codigo() -> str:
    """El commit actual. Termina en `-dirty` si había cambios sin guardar en git."""
    try:
        orden = ["git", "-C", str(RAIZ), "describe", "--always", "--dirty"]
        return subprocess.run(orden, capture_output=True, text=True, check=True).stdout.strip()
    except OSError, subprocess.CalledProcessError:
        return SIN_VERSION


def describir_origen(insumo: str | Path, corte: date) -> dict[str, str]:
    """Un `Path` se identifica por nombre y huella; un texto (una consulta), tal cual."""
    origen = {"insumo": insumo.name if isinstance(insumo, Path) else insumo}
    if isinstance(insumo, Path):
        origen["huella_sha256"] = hashlib.sha256(insumo.read_bytes()).hexdigest()
    return origen | {
        "fecha_de_corte": corte.isoformat(),
        "corrida": datetime.now(UTC).isoformat(timespec="seconds"),
        "version_del_codigo": version_del_codigo(),
    }


def guardar_origen(entregable: Path, origen: dict[str, str]) -> Path:
    ruta = entregable.with_name(f"{entregable.name}.origen.json")
    contenido = {"entregable": entregable.name} | origen
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ruta
