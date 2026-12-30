# `output/` — the final deliverable

**Only** final results that are **already verified**: clean datasets, reports, figures. The real product.

- It is sacred: **nothing enters here without passing the gate** — `tests/` (pytest) for computed work, your **review** for
  written or visual work.
- The last link in the flow **`sandbox/` → `tests/` → `output/`**.
- Every deliverable **says where it came from**: input, cutoff date, time of the run and code version
  ([CB-017](../docs/standard/rules/CB-017.md)). `src/utils/provenance.py` does it; the `.origin.json` travels with the
  deliverable.
- **A model is delivered with its model card** ([CB-035](../docs/standard/rules/CB-035.md)). `experiments/` keeps the MLflow
  runs: it does not go into git, so include it in your backups.
