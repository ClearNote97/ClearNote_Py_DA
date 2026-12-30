# `scripts/` — operación

- `run_pipeline.py` — punto de entrada del pipeline: `uv run python -m scripts.run_pipeline --corte 2026-03-31`. Solo arranca;
  la lógica vive en `src/pipelines/`.
- `smoke-test.sh` — ¿está sano el proyecto? Configuración, sintaxis y pruebas. Lo corre `init.sh` al final.
