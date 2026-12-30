"""Where a result came from: input, cutoff date, run and code version (CB-017).

It is saved in a file next to the deliverable: `sales.csv` → `sales.csv.origin.json`.
"""

import hashlib
import json
import subprocess
from datetime import UTC, date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NO_VERSION = "unknown: git did not respond"


def code_version() -> str:
    """The current commit. Ends in `-dirty` if there were changes not yet committed to git."""
    try:
        command = ["git", "-C", str(ROOT), "describe", "--always", "--dirty"]
        return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()
    except OSError, subprocess.CalledProcessError:
        return NO_VERSION


def describe_origin(source: str | Path, cutoff: date) -> dict[str, str]:
    """A `Path` is identified by name and hash; a text (a query), as it is."""
    origin = {"source": source.name if isinstance(source, Path) else source}
    if isinstance(source, Path):
        origin["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    return origin | {
        "cutoff_date": cutoff.isoformat(),
        "run_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "code_version": code_version(),
    }


def save_origin(deliverable: Path, origin: dict[str, str]) -> Path:
    path = deliverable.with_name(f"{deliverable.name}.origin.json")
    content = {"deliverable": deliverable.name} | origin
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
