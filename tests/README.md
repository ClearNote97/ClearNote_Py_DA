# `tests/` — verificación formal (el gate)

Pruebas con **pytest** que demuestran que algo funciona **antes** de darlo por bueno.

- **Sí se versiona.** Es la puerta entre el tanteo (`sandbox/`) y el entregable (`output/`).
- Todo bug corregido lleva un test que lo **reproduce antes del fix**; cubrir happy path + edge + caso vacío.
- Corren sin red ni base de datos: `uv run pytest`. La excepción es `test_sql_real.py`, que se omite salvo que
  lo pidas (`PROBAR_SQL=mssql`) y usa las credenciales del `.env`.
- `test_experimentos.py` necesita el grupo `mlflow`; si está apagado, se omite.
- `test_estructura.py` vigila el tamaño de archivos y clases. Si adoptas la plantilla en un proyecto con archivos
  largos, anótalos en `HEREDADOS`: desde ahí solo pueden encogerse.
- `test_contrato.py` vigila `README_AGENTS.md` y `docs/contrato/`: enlaces, tamaño y que las reglas de siempre estén a la vista.
- `test_estandar.py` vigila `docs/estandar/`: sin enlaces rotos, reglas sueltas ni archivos largos.
