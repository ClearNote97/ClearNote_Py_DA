# AGENTS.md — ClearNote_Py_DA

> **Entrada estándar que los agentes de IA auto-leen.** El **contrato de trabajo** (cómo colaboramos,
> agnóstico de herramienta) vive en **[`README_AGENTS.md`](./README_AGENTS.md)** — léelo **primero**
> (es una página) y de `docs/contrato/` abre solo el tema que tu tarea necesite.
> Este archivo suma solo lo **específico de este proyecto**.

## Los dos principios (rigen todo)

- **💛 «Claridad es Cariño»** es el principio rector: si algo no se entiende a la primera, está sin terminar.
- **🧩 Hipermodularidad** es la forma de construir: piezas pequeñas, de un solo propósito, con su prueba. Archivos de
  200 líneas (tope 250); lo vigila `tests/test_estructura.py`.

Las reglas concretas están en [`principios.md`](./docs/contrato/principios.md). Tres más del contrato que conviene
tener presentes desde el inicio:

- **Antes de cargar datos, diseñar tablas, calcular indicadores, dar accesos, manejar datos personales, entrenar modelos,
  partir módulos, nombrar, o diseñar pantallas, gráficos y mensajes, lee [`docs/estandar/INICIO.md`](./docs/estandar/INICIO.md)**
  y abre solo el tema que te sirva.
- **Un «procede» autoriza una sola etapa**, salvo que el usuario diga expresamente lo contrario.
- **Antes de entregar o cerrar versión, propón una junta de auditoría** ([cuándo y cómo](./docs/contrato/auditorias.md)).

## Qué es este proyecto

Plantilla única para **analítica y ciencia de datos en Python**, con o sin SQL. Ver [`README.md`](./README.md).

## Qué está encendido

`default-groups` en `pyproject.toml` dice qué usa este proyecto (SQL, visualización, estadística, ML). No instales
ni importes algo de un grupo apagado: propón encenderlo y espera el visto bueno.

## Reglas específicas al trabajar aquí

- **Flujo:** `sandbox/` → `tests/` → `output/`. Nada entra a `output/` sin pasar el gate.
- **Conversiones con `src/utils`**, con formato de fecha y decimal **declarados**. `errores="nulo"` solo por decisión
  explícita, y se anota en la bitácora.
- **SQL:** un `.sql` por propósito en `data/sql/`, ejecutado con `consultar()`. Valores siempre enlazados. En SQL Server
  no cambies `creator=` por `URL.create()`: vuelve el error IM002.
- **Cargas:** [`docs/estandar/temas/flujos.md`](./docs/estandar/temas/flujos.md). **Tablas e indicadores:**
  [`docs/estandar/temas/modelo.md`](./docs/estandar/temas/modelo.md).
- **Claves, accesos y datos personales:** [`docs/estandar/temas/seguridad.md`](./docs/estandar/temas/seguridad.md). **Modelos que
  predicen:** [`docs/estandar/temas/modelos.md`](./docs/estandar/temas/modelos.md); cada corrida, con `src/utils/experimentos.py`.
- **Gráficos, tableros e informes:** [`docs/estandar/temas/pantallas.md`](./docs/estandar/temas/pantallas.md) antes de diseñarlos.
- **Decisiones** en `docs/bitacora-decisiones.md`; **columnas y procedencia** en `docs/diccionario-de-datos.md`.

## Roster de agentes

Declarado de forma agnóstica en **[`docs/agentes/`](./docs/agentes/)**. Si vas a trabajar con subagentes, materialízalos
según `docs/agentes/README.md`; si ya existe uno para ese rol, **pregunta** antes de crearlo.

## Cómo correr (dentro del contenedor)

```bash
bash init.sh                              # instala lo encendido (repetible)
bash scripts/smoke-test.sh                # salud del proyecto
uv run pytest                             # pruebas
uv run python -m scripts.run_pipeline     # pipeline
```
