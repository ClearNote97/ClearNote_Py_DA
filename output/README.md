# `output/` — el entregable final

**Solo** resultados finales **ya verificados**: datasets limpios, reportes, figuras. El producto real.

- Es sagrado: **nada entra aquí sin pasar el gate** — `tests/` (pytest) para lo computacional, tu **revisión** para lo escrito/visual.
- Último eslabón del flujo **`sandbox/` → `tests/` → `output/`**.
- Cada entregable **dice de dónde salió**: insumo, fecha de corte, momento de la corrida y versión del código
  ([CB-017](../docs/estandar/reglas/CB-017.md)). Lo hace `src/utils/procedencia.py`; el `.origen.json` viaja con el entregable.
- **Un modelo se entrega con su ficha** ([CB-035](../docs/estandar/reglas/CB-035.md)). `experimentos/` guarda las corridas de MLflow: no
  va a git, así que inclúyela en tus respaldos.
