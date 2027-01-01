<div align="center">

<img src="./assets/diagrams/banner.svg" alt="ClearNote Py DA — Plantilla Dev Container para análisis de datos en Python" width="100%">

<p>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/uv-package%20manager-DE5FE9" alt="uv">
  <img src="https://img.shields.io/badge/Dev_Container-Docker-2496ED?logo=docker&logoColor=white" alt="Dev Container">
  <img src="https://img.shields.io/badge/pandas-3-150458?logo=pandas&logoColor=white" alt="pandas 3">
  <img src="https://img.shields.io/badge/SQL-SQL_Server_·_PostgreSQL_·_Oracle-blue" alt="SQL opcional: SQL Server, PostgreSQL y Oracle">
  <img src="https://img.shields.io/badge/AI_agent-ready-10A37F" alt="AI agent ready">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT">
</p>

<p><em>Análisis y ciencia de datos en Python, con o sin SQL — del dato crudo al hallazgo.</em></p>

<a href="#-instalación-y-uso"><b>Instalación</b></a> &nbsp;·&nbsp; <a href="#%EF%B8%8F-enciende-solo-lo-que-uses"><b>Qué instala</b></a> &nbsp;·&nbsp; <a href="#%EF%B8%8F-conexión-a-sql"><b>SQL</b></a> &nbsp;·&nbsp; <a href="#-estructura-del-proyecto"><b>Estructura</b></a> &nbsp;·&nbsp; <a href="#-qué-se-versiona-y-qué-no"><b>Qué se versiona</b></a> &nbsp;·&nbsp; <a href="./README_AGENTS.md"><b>Contrato de trabajo</b></a>

<a href="./README.md">English</a> &nbsp;·&nbsp; <b>Español</b>

<sub>El resto de la documentación está en inglés.</sub>

</div>

<br>

Plantilla **reproducible, ligera y portable** para analítica y ciencia de datos en Python sobre
**VS Code + Dev Containers + Docker + `uv`**, en un entorno **aislado y consistente**, sin instalar el
toolchain del proyecto en tu máquina.

**Una sola plantilla para todo:** nace con lo básico (pandas y Excel) y el resto —SQL Server, PostgreSQL,
Oracle, visualización, estadística, machine learning— viene listo pero **apagado**. Enciendes lo que uses
en [una línea](#%EF%B8%8F-enciende-solo-lo-que-uses); lo demás no se instala.

Tres principios la orientan: **«Claridad es Cariño»** (lo que se entrega se entiende a la primera),
**hipermodularidad** (piezas pequeñas, de un solo propósito, con su prueba) y **«Espera lo mejor y prepárate para lo peor»**
(lo de todos los días es fácil, y cada falla cubierta se prueba provocándola). Están en
[`principles.md`](./docs/contract/principles.md). El detalle de cómo aplicarlos,
con la fuente de cada regla, está en [`docs/standard/`](./docs/standard/START.md).

> **¿Buscas cómo trabajamos día a día (la dinámica agente ⇄ tú)?** Eso vive en **[`README_AGENTS.md`](./README_AGENTS.md)**.
> Este archivo es el *qué es y cómo se instala*; ese otro es el *cómo colaboramos*.

---

## 🔄 Flujo de trabajo

Del insumo al entregable, con un solo gate en el medio: nada llega a `output/` sin pasar por `tests/`.
El recorrido es el mismo venga el dato de donde venga: un **archivo** (`data/other/`), una **consulta SQL**
(`data/sql/`, con la conexión de `src/db/`) o ambos a la vez. Solo cambia el paso de insumos. El carril de abajo muestra **qué queda documentado** en cada paso, según el estándar de documentación ([carpetas y documentación](./docs/contract/folders-and-docs.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/diagrams/workflow-dark.svg">
  <img alt="Diagrama del flujo de trabajo de la plantilla" src="./assets/diagrams/workflow-light.svg" width="100%">
</picture>

---

## ✅ Requisitos previos

- **Docker** en ejecución (en Windows, vía **WSL2**).
- **Visual Studio Code** con la extensión **Dev Containers** (`ms-vscode-remote.remote-containers`).
- **Git**.

No necesitas Python, `uv` ni drivers de bases de datos en el host: viven dentro del contenedor.

---

## 🚀 Instalación y uso

### 1. Clona el repositorio

**Por HTTPS:**

```bash
git clone https://github.com/ClearNote97/ClearNote_Py_DA.git
cd ClearNote_Py_DA
```

**Por SSH:**

```bash
git clone git@github.com:ClearNote97/ClearNote_Py_DA.git
cd ClearNote_Py_DA
```

### 2. Elimina el historial de la plantilla

Esto es una **plantilla, no un proyecto en sí**: soltar el historial git que trae es **obligatorio**.

```bash
rm -rf .git
```

### 3. Renombra la carpeta

Ponle el nombre de tu proyecto (reemplaza `nuevo_nombre`):

```bash
cd ..
mv ClearNote_Py_DA nuevo_nombre
cd nuevo_nombre
```

> El nombre de la carpeta es también el del devcontainer y el del contenedor (`<carpeta>_dev`):
> **sin espacios** (usa `_` o `-`), porque Docker no los admite en nombres de contenedor.

### 4. Inicializa tu propio repositorio *(opcional)*

```bash
git init -b main
git add .
git commit -m "Proyecto inicial basado en la plantilla ClearNote Py DA"
```

Y, si quieres conectarlo a un remoto:

```bash
git remote add origin https://github.com/tu_usuario/tu_repositorio.git
git push -u origin main
```

### 5. Elige qué usa tu proyecto

En `pyproject.toml`, agrega a `default-groups` los grupos que necesites (ver
[la tabla](#%EF%B8%8F-enciende-solo-lo-que-uses)). Si vas a usar SQL, copia `.env.example` a `.env` y llena las
variables de tu motor. Si solo trabajas con archivos, no cambies nada.

### 6. Abre en el contenedor

En VS Code: **Ctrl+Shift+P → Reopen in Container**. Espera a que termine el `postCreateCommand`: corre
`init.sh`, que prepara `.venv`, instala lo encendido y al final hace el **smoke test** (configuración, sintaxis
y pruebas). **No corras `pip install` a mano.** Puedes repetir el chequeo con `bash scripts/smoke-test.sh`.

**Míralo funcionar** con el ejemplo de datos sintéticos (no necesita archivos ni base de datos):

```bash
uv run python -m scripts.run_pipeline     # → output/example/sales_by_month.csv
```

Al lado queda `sales_by_month.csv.origin.json`, que dice de qué insumo, fecha de corte, corrida y versión del código salió.
Con `--cutoff 2026-02-28` se corre hasta otra fecha.

> **Al empezar lo tuyo**, reemplaza `src/pipelines/main_pipeline.py` y borra `tests/test_pipeline.py`,
> `tests/test_sql_real.py`, `data/sql/sales_by_period.sql` y el job `all-groups` de
> `.github/workflows/tests.yml`: son el ejemplo. En tu pipeline conserva los nombres `CUTOFF` y `main(cutoff=…)`, que usa
> `scripts/run_pipeline.py`. Si te conectas a una base, prueba la conexión antes de borrar `test_sql_real.py`.

---

## 🎚️ Enciende solo lo que uses

Una línea de `pyproject.toml` decide qué se instala:

```toml
[tool.uv]
default-groups = ["dev", "mssql", "viz"]
```

| Grupo | Trae | Peso aprox. |
|---|---|---|
| *(base, siempre)* + `dev` | `pandas`, `numpy`, `pyarrow`, lectura y escritura de Excel · `pytest`, `ruff`, Jupyter | 400 MB |
| `mssql` | SQL Server: `sqlalchemy`, `pyodbc` y el driver ODBC en la imagen | + 30 MB |
| `postgres` | PostgreSQL: `sqlalchemy`, `psycopg` | + 30 MB |
| `oracle` | Oracle: `sqlalchemy`, `oracledb` (sin Instant Client) | + 40 MB |
| `viz` | `matplotlib`, `seaborn` | + 80 MB |
| `stats` | `scipy`, `statsmodels` | + 160 MB |
| `ml` | `scikit-learn`, `xgboost` | + 450 MB |
| `mlflow` | `mlflow`: guarda cada experimento para compararlo y repetirlo. Local, sin servidor | + 280 MB |
| `synthetic` | `faker`: datos falsos pero realistas para pruebas y demos | — |

- **Después de cambiar la línea:** `bash init.sh` dentro del contenedor, y haz commit de `pyproject.toml` y `uv.lock`.
- **Con `mssql`, además:** *Rebuild Container*, porque el driver ODBC va en la imagen.
- **¿Falta una librería?** `uv add <paquete>` la suma a la base; `uv add --group viz <paquete>`, a un grupo.

---

## ⚙️ Especificaciones técnicas

### Contenedor

| | |
|---|---|
| Imagen base | `python:3.14.5-slim-bookworm` |
| Paquetes de sistema | `build-essential`, `ca-certificates`, `git` · con el grupo `mssql`: `unixodbc-dev`, `msodbcsql17` |
| Gestor de dependencias | `uv` `0.11.13` (copiado desde `ghcr.io/astral-sh/uv`) |
| Usuario | `root` |
| Workspace | `/workspaces/<nombre-de-la-carpeta>` |
| Entorno virtual | `.venv/` (intérprete: `${workspaceFolder}/.venv/bin/python`) |

### Gestión de dependencias con `uv`

`uv` reemplaza a `pip` como herramienta de trabajo (más rápido, lockfiles reproducibles). Al crear el
contenedor, el `postCreateCommand` llama a **`init.sh`**, que detecta el estado del proyecto y actúa solo:

| Estado del repo | Qué ejecuta |
|---|---|
| Sin `uv.lock` (Estado 0: así nace la plantilla) | `uv lock` + `uv sync --locked`: fija las versiones vigentes ese día |
| Con `uv.lock` (Estado N) | `uv sync --locked`: entorno idéntico y reproducible |
| Con `uv.lock`, pero cambiaste `pyproject.toml` | Actualiza el lock sin mover lo que ya estaba fijado, y sincroniza |

> **Cuando `uv.lock` se genere o cambie, se versiona** — es la garantía de reproducibilidad.

### Editor (VS Code)

- **Formateo y linting con Ruff**: formateo al guardar + `fixAll` y `organizeImports` en cada guardado.
- **Type checking**: Pylance en modo `basic`, con *inlay hints* de tipos de variables y retornos.
- **Extensiones preinstaladas**: Python, Pylance, Ruff, Jupyter, Even Better TOML,
  Path Intellisense, Material Icon Theme.

### Integración continua

`.github/workflows/tests.yml` construye este mismo contenedor en GitHub y corre lint, formato y pruebas en cada
`push` a `main` y en cada PR. Un segundo job enciende todos los grupos y prueba contra SQL Server y PostgreSQL
reales: es la prueba de la plantilla, bórralo en tu proyecto.

---

## 🗄️ Conexión a SQL

Opcional: solo si tus datos vienen de una base. El estándar completo está en
[`docs/contract/sql.md`](./docs/contract/sql.md).

1. **Enciende el grupo** del motor en `pyproject.toml`.
2. **Credenciales en `.env`**, con prefijo por motor (`MSSQL_`, `PG_`, `ORACLE_`).
3. **Consultas en `data/sql/*.sql`**, con marcadores `:nombre`; nunca SQL embebido en Python.
4. **Ejecuta** con el engine de tu motor:

```python
from datetime import date

from src.db.connection import get_engine_mssql  # o get_engine_postgres / get_engine_oracle
from src.db.queries import run_query

df = run_query(
    "sales_by_period.sql",
    get_engine_mssql(),
    start=date(2026, 1, 1),
    end=date(2026, 2, 1),
    cities=["Cali", "Neiva"],
)
```

Los valores viajan **enlazados**, aparte del texto de la consulta: un apóstrofo no la rompe y un texto
malicioso no la reescribe. No uses `.format()` ni f-strings para meter valores en el SQL.

**Para probar la conexión** contra tu servidor (solo crea una tabla temporal):
`RUN_SQL_TESTS=mssql uv run pytest tests/test_sql_real.py`

### 🔧 Si la conexión falla

| Síntoma | Causa | Solución |
|---|---|---|
| *"'pyodbc' is missing: add…"* | El grupo está apagado | Agrégalo a `default-groups` y corre `bash init.sh` |
| *"Can't open lib 'ODBC Driver 17…'"* | La imagen se construyó sin el driver, o `MSSQL_DRIVER` nombra otro | *Rebuild Container*; deja `MSSQL_DRIVER` vacío |
| *"Cannot open database …"* sin haber dado base | La base **por defecto** del login no es accesible | `MSSQL_NAME=master` (o una base a la que tengas acceso) |
| **`IM002`** *"data source name not found"* | Alguien cambió `creator=` por `URL.create()` para SQL Server: sin base cae en modo DSN y descarta el driver | Vuelve a `mssql_connection_string()` + `creator=` en `src/db/connection.py` |
| Error **TLS / certificado** (típico del Driver 18) | Cifrado obligatorio contra un certificado autofirmado | `MSSQL_ENCRYPT=yes` y `MSSQL_TRUST_SERVER_CERT=yes` |
| *"En pyodbc funciona pero aquí no"* | Tu string traía un parámetro que el nuestro no | Agrégalo a `parts` en `mssql_connection_string()` |

Si el motor solo se alcanza por un **túnel SSH**, ver [`ssh-tunnel.md`](./docs/contract/sql/ssh-tunnel.md).

---

## 📂 Estructura del proyecto

```
.
├── .devcontainer/      # Dockerfile + devcontainer.json (definición del entorno)
├── .github/workflows/  # pruebas automáticas en GitHub
├── data/               # insumos del proyecto
│   ├── other/          # archivos (.csv, .parquet, .xlsx, …)
│   └── sql/            # catálogo de consultas .sql (si usas SQL)
├── assets/             # lo visual del proyecto: marca · imagenes · iconos · fuentes · diagramas
├── docs/               # documentación: bitácora de decisiones, diccionario de datos, informes de auditoría
│   ├── agents/         #   roster de agentes de IA, agnóstico de herramienta · juntas de auditoría
│   ├── contract/       #   cómo trabajamos, por temas (el inicio es README_AGENTS.md)
│   └── standard/       #   buenas prácticas con su fuente: START.md → tema → regla (se abre solo lo necesario)
├── sandbox/            # experimentos desechables — su contenido NO se versiona
│   └── notebooks/      #   exploración que se conserva: estos sí van a git
├── tests/              # verificación formal (pytest) — el gate
├── output/             # entregable final, ya verificado
├── scripts/            # run_pipeline.py (entrada del pipeline) · smoke-test.sh (salud del proyecto)
├── src/                # código reutilizable
│   ├── config/         # lee el .env
│   ├── db/             # conexión por motor y run_query() (si usas SQL)
│   ├── pipelines/      # el flujo: extraer → transformar → validar → guardar
│   └── utils/          # limpieza, fechas, números, identificadores
├── init.sh             # deja el entorno listo (uv + smoke-test); lo corre el postCreateCommand
├── .env.example        # plantilla de variables de entorno (copiar a .env)
├── pyproject.toml      # dependencias, grupos encendidos y configuración de ruff y pytest
├── AGENTS.md           # entrada que los agentes de IA leen solos (CLAUDE.md apunta aquí)
├── README.md           # este archivo (qué es y cómo se instala)
└── README_AGENTS.md    # el contrato de trabajo, página de inicio (el detalle, en docs/contract/)
```

**Flujo de trabajo:** `sandbox/` (tanteo sucio) → `tests/` (gate que verifica) → `output/` (solo lo
comprobado). Cada carpeta tiene su propio `README.md` explicando su rol. La dinámica completa está en
**[`README_AGENTS.md`](./README_AGENTS.md)**.

---

## 🧹 Qué se versiona y qué no

**Se versiona:** `README.md`, `README_AGENTS.md`, `.devcontainer/*`, `pyproject.toml`,
`uv.lock` cuando exista, `data/sql/*.sql`, `docs/`, `tests/`, `output/`, los `README.md` de cada carpeta.

**No se versiona:** `.venv/`, cachés, `.env`, `output/example/`, `output/experiments/` (corridas y modelos entrenados) y el **contenido** de `sandbox/`, salvo sus notebooks. El detalle está en
[`.gitignore`](./.gitignore).

> El `.env` **nunca** se versiona. Usa `.env.example` como referencia y crea tu `.env` local.

---

<div align="center">

<sub>Distribuido bajo licencia <a href="https://opensource.org/license/MIT">MIT</a> · Puedes copiar, modificar y reutilizar libremente esta plantilla.</sub><br>
<sub>Hecho por <b>MSc. Nicolás Enrique Valencia Santiago</b> · Enriquecido con <a href="https://github.com/ftuga/helix_asisten">Helix</a>, el agente de IA de <a href="https://github.com/ftuga">ftuga</a>.</sub>

</div>
