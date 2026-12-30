# `scripts/` — operations

- `run_pipeline.py` — pipeline entry point: `uv run python -m scripts.run_pipeline --cutoff 2026-03-31`. It only starts
  things; the logic lives in `src/pipelines/`.
- `smoke-test.sh` — is the project healthy? Configuration, syntax and tests. `init.sh` runs it at the end.
