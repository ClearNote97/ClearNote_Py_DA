<div align="center">

<img src="./assets/diagrams/banner.svg" alt="ClearNote Py DA — Dev Container template for data analysis in Python" width="100%">

<p>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/uv-package%20manager-DE5FE9" alt="uv">
  <img src="https://img.shields.io/badge/Dev_Container-Docker-2496ED?logo=docker&logoColor=white" alt="Dev Container">
  <img src="https://img.shields.io/badge/pandas-3-150458?logo=pandas&logoColor=white" alt="pandas 3">
  <img src="https://img.shields.io/badge/SQL-SQL_Server_·_PostgreSQL_·_Oracle-blue" alt="Optional SQL: SQL Server, PostgreSQL and Oracle">
  <img src="https://img.shields.io/badge/AI_agent-ready-10A37F" alt="AI agent ready">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT">
</p>

<p><em>Data analysis and data science in Python, with or without SQL — from raw data to findings.</em></p>

<a href="#-installation-and-usage"><b>Installation</b></a> &nbsp;·&nbsp; <a href="#%EF%B8%8F-turn-on-only-what-you-use"><b>What it installs</b></a> &nbsp;·&nbsp; <a href="#%EF%B8%8F-sql-connection"><b>SQL</b></a> &nbsp;·&nbsp; <a href="#-project-structure"><b>Structure</b></a> &nbsp;·&nbsp; <a href="#-what-is-committed-and-what-is-not"><b>What is committed</b></a> &nbsp;·&nbsp; <a href="./README_AGENTS.md"><b>Working contract</b></a>

</div>

<div align="center">

**English** · [Español](./README.es.md)

</div>

<br>

**Reproducible, lightweight and portable** template for analytics and data science in Python on
**VS Code + Dev Containers + Docker + `uv`**, in an **isolated, consistent** environment, without installing the
project toolchain on your machine.

**One template for everything:** it starts with the basics (pandas and Excel) and the rest —SQL Server, PostgreSQL,
Oracle, visualization, statistics, machine learning— comes ready but **off**. You turn on what you use
in [one line](#%EF%B8%8F-turn-on-only-what-you-use); the rest is not installed.

Three principles guide it: **"Claridad es Cariño"** (*Clarity is Care*: what you deliver is understood on first read),
**hypermodularity** (small, single-purpose pieces, each with its test) and **"Espera lo mejor y prepárate para lo peor"**
(*Expect the Best, Prepare for the Worst*: the everyday path is easy, and each failure covered is tested by provoking it). They are in
[`principles.md`](./docs/contract/principles.md). How to apply them, with the source of each rule,
is in [`docs/standard/`](./docs/standard/START.md).

> **Looking for how we work day to day (the agent ⇄ you dynamic)?** That lives in **[`README_AGENTS.md`](./README_AGENTS.md)**.
> This file is *what it is and how to install it*; that one is *how we collaborate*.

---

## 🔄 Workflow

From input to deliverable, with a single gate in the middle: nothing reaches `output/` without going through `tests/`.
The path is the same wherever the data comes from: a **file** (`data/other/`), a **SQL query**
(`data/sql/`, with the connection from `src/db/`) or both at once. Only the input step changes. The bottom lane shows **what gets documented** at each step, following the documentation standard ([folders and documentation](./docs/contract/folders-and-docs.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/diagrams/workflow-dark.svg">
  <img alt="Diagram of the template workflow" src="./assets/diagrams/workflow-light.svg" width="100%">
</picture>

---

## ✅ Prerequisites

- **Docker** running (on Windows, through **WSL2**).
- **Visual Studio Code** with the **Dev Containers** extension (`ms-vscode-remote.remote-containers`).
- **Git**.

You don't need Python, `uv` or database drivers on the host: they live inside the container.

---

## 🚀 Installation and usage

### 1. Clone the repository

**Over HTTPS:**

```bash
git clone https://github.com/ClearNote97/ClearNote_Py_DA.git
cd ClearNote_Py_DA
```

**Over SSH:**

```bash
git clone git@github.com:ClearNote97/ClearNote_Py_DA.git
cd ClearNote_Py_DA
```

### 2. Delete the template history

This is a **template, not a project**: dropping the git history it comes with is **mandatory**.

```bash
rm -rf .git
```

### 3. Rename the folder

Give it your project's name (replace `new_name`):

```bash
cd ..
mv ClearNote_Py_DA new_name
cd new_name
```

> The folder name is also the name of the devcontainer and of the container (`<folder>_dev`):
> **no spaces** (use `_` or `-`), because Docker does not allow them in container names.

### 4. Initialize your own repository *(optional)*

```bash
git init -b main
git add .
git commit -m "Initial project based on the ClearNote Py DA template"
```

And, if you want to connect it to a remote:

```bash
git remote add origin https://github.com/your_user/your_repository.git
git push -u origin main
```

### 5. Choose what your project uses

In `pyproject.toml`, add the groups you need to `default-groups` (see
[the table](#%EF%B8%8F-turn-on-only-what-you-use)). If you are going to use SQL, copy `.env.example` to `.env` and fill in the
variables for your engine. If you only work with files, change nothing.

### 6. Open in the container

In VS Code: **Ctrl+Shift+P → Reopen in Container**. Wait for `postCreateCommand` to finish: it runs
`init.sh`, which prepares `.venv`, installs what is turned on and at the end runs the **smoke test** (configuration, syntax
and tests). **Don't run `pip install` by hand.** You can repeat the check with `bash scripts/smoke-test.sh`.

**See it work** with the synthetic data example (it needs no files and no database):

```bash
uv run python -m scripts.run_pipeline     # → output/example/sales_by_month.csv
```

Next to it you get `sales_by_month.csv.origin.json`, which says which input, cutoff date, run and code version it came from.
With `--cutoff 2026-02-28` it runs up to a different date.

> **When you start your own work**, replace `src/pipelines/main_pipeline.py` and delete `tests/test_pipeline.py`,
> `tests/test_sql_real.py`, `data/sql/sales_by_period.sql` and the `all-groups` job in
> `.github/workflows/tests.yml`: they are the example. In your pipeline keep the names `CUTOFF` and `main(cutoff=…)`, which
> `scripts/run_pipeline.py` uses. If you connect to a database, test the connection before you delete `test_sql_real.py`.

---

## 🎚️ Turn on only what you use

One line in `pyproject.toml` decides what gets installed:

```toml
[tool.uv]
default-groups = ["dev", "mssql", "viz"]
```

| Group | Brings | Approx. size |
|---|---|---|
| *(base, always)* + `dev` | `pandas`, `numpy`, `pyarrow`, Excel reading and writing · `pytest`, `ruff`, Jupyter | 400 MB |
| `mssql` | SQL Server: `sqlalchemy`, `pyodbc` and the ODBC driver in the image | + 30 MB |
| `postgres` | PostgreSQL: `sqlalchemy`, `psycopg` | + 30 MB |
| `oracle` | Oracle: `sqlalchemy`, `oracledb` (no Instant Client) | + 40 MB |
| `viz` | `matplotlib`, `seaborn` | + 80 MB |
| `stats` | `scipy`, `statsmodels` | + 160 MB |
| `ml` | `scikit-learn`, `xgboost` | + 450 MB |
| `mlflow` | `mlflow`: saves each experiment so you can compare and repeat it. Local, no server | + 280 MB |
| `synthetic` | `faker`: fake but realistic data for tests and demos | — |

- **After changing the line:** `bash init.sh` inside the container, and commit `pyproject.toml` and `uv.lock`.
- **With `mssql`, also:** *Rebuild Container*, because the ODBC driver goes in the image.
- **Missing a library?** `uv add <package>` adds it to the base; `uv add --group viz <package>`, to a group.

---

## ⚙️ Technical specifications

### Container

| | |
|---|---|
| Base image | `python:3.14.5-slim-bookworm` |
| System packages | `build-essential`, `ca-certificates`, `git` · with the `mssql` group: `unixodbc-dev`, `msodbcsql17` |
| Dependency manager | `uv` `0.11.13` (copied from `ghcr.io/astral-sh/uv`) |
| User | `root` |
| Workspace | `/workspaces/<folder-name>` |
| Virtual environment | `.venv/` (interpreter: `${workspaceFolder}/.venv/bin/python`) |

### Dependency management with `uv`

`uv` replaces `pip` as the working tool (faster, reproducible lockfiles). When the container is created,
`postCreateCommand` calls **`init.sh`**, which detects the state of the project and acts on its own:

| Repo state | What it runs |
|---|---|
| Without `uv.lock` (State 0: how the template is born) | `uv lock` + `uv sync --locked`: pins the versions current that day |
| With `uv.lock` (State N) | `uv sync --locked`: identical, reproducible environment |
| With `uv.lock`, but you changed `pyproject.toml` | Updates the lock without moving what was already pinned, and syncs |

> **When `uv.lock` is generated or changes, commit it** — it is the guarantee of reproducibility.

### Editor (VS Code)

- **Formatting and linting with Ruff**: format on save + `fixAll` and `organizeImports` on every save.
- **Type checking**: Pylance in `basic` mode, with type *inlay hints* for variables and return values.
- **Preinstalled extensions**: Python, Pylance, Ruff, Jupyter, Even Better TOML,
  Path Intellisense, Material Icon Theme.

### Continuous integration

`.github/workflows/tests.yml` builds this same container on GitHub and runs lint, format and tests on every
`push` to `main` and on every PR. A second job turns on all the groups and tests against real SQL Server and PostgreSQL:
it is the test of the template, delete it in your project.

---

## 🗄️ SQL connection

Optional: only if your data comes from a database. The full standard is in
[`docs/contract/sql.md`](./docs/contract/sql.md).

1. **Turn on the group** for your database engine in `pyproject.toml`.
2. **Credentials in `.env`**, with a prefix per database engine (`MSSQL_`, `PG_`, `ORACLE_`).
3. **Queries in `data/sql/*.sql`**, with `:name` placeholders; never SQL embedded in Python.
4. **Run** with the SQLAlchemy engine for your database:

```python
from datetime import date

from src.db.connection import get_engine_mssql  # or get_engine_postgres / get_engine_oracle
from src.db.queries import run_query

df = run_query(
    "sales_by_period.sql",
    get_engine_mssql(),
    start=date(2026, 1, 1),
    end=date(2026, 2, 1),
    cities=["Cali", "Neiva"],
)
```

Values travel **bound**, separate from the query text: an apostrophe does not break it and malicious text
does not rewrite it. Don't use `.format()` or f-strings to put values into the SQL.

**To test the connection** against your server (it only creates a temporary table):
`RUN_SQL_TESTS=mssql uv run pytest tests/test_sql_real.py`

### 🔧 If the connection fails

| Symptom | Cause | Fix |
|---|---|---|
| *"'pyodbc' is missing: add "mssql"…"* | The group is off | Add it to `default-groups` and run `bash init.sh` |
| *"Can't open lib 'ODBC Driver 17…'"* | The image was built without the driver, or `MSSQL_DRIVER` names another one | *Rebuild Container*; leave `MSSQL_DRIVER` empty |
| *"Cannot open database …"* without having given a database | The login's **default** database is not accessible | `MSSQL_NAME=master` (or a database you have access to) |
| **`IM002`** *"data source name not found"* | Someone replaced `creator=` with `URL.create()` for SQL Server: without a database it falls into DSN mode and drops the driver | Go back to `mssql_connection_string()` + `creator=` in `src/db/connection.py` |
| **TLS / certificate** error (typical of Driver 18) | Mandatory encryption against a self-signed certificate | `MSSQL_ENCRYPT=yes` and `MSSQL_TRUST_SERVER_CERT=yes` |
| *"It works in pyodbc but not here"* | Your string had a parameter that ours does not | Add it to `parts` in `mssql_connection_string()` |

If the database is only reachable through an **SSH tunnel**, see [`ssh-tunnel.md`](./docs/contract/sql/ssh-tunnel.md).

---

## 📂 Project structure

```
.
├── .devcontainer/      # Dockerfile + devcontainer.json (environment definition)
├── .github/workflows/  # automated tests on GitHub
├── data/               # project inputs
│   ├── other/          # files (.csv, .parquet, .xlsx, …)
│   └── sql/            # catalog of .sql queries (if you use SQL)
├── assets/             # the project's visuals: brand · images · icons · fonts · diagrams
├── docs/               # documentation: decision log, data dictionary, audit reports
│   ├── agents/         #   AI agent roster, tool-agnostic · audit boards
│   ├── contract/       #   how we work, by topic (the start page is README_AGENTS.md)
│   └── standard/       #   good practices with their source: START.md → topic → rule (open only what you need)
├── sandbox/            # throwaway experiments — contents NOT committed
│   └── notebooks/      #   exploration worth keeping: these do go into git
├── tests/              # formal verification (pytest) — the gate
├── output/             # final deliverable, already verified
├── scripts/            # run_pipeline.py (pipeline entry point) · smoke-test.sh (project health)
├── src/                # reusable code
│   ├── config/         # reads the .env
│   ├── db/             # connection per database engine and run_query() (if you use SQL)
│   ├── pipelines/      # the flow: extract → transform → validate → save
│   └── utils/          # cleaning, dates, numbers, identifiers
├── init.sh             # gets the environment ready (uv + smoke-test); postCreateCommand runs it
├── .env.example        # environment variables template (copy to .env)
├── pyproject.toml      # dependencies, groups turned on, and ruff and pytest configuration
├── AGENTS.md           # entry point AI agents read on their own (CLAUDE.md points here)
├── README.md           # this file (what it is and how to install it)
└── README_AGENTS.md     # the working contract, start page (details in docs/contract/)
```

**Workflow:** `sandbox/` (rough exploration) → `tests/` (the gate that verifies) → `output/` (only what was
checked). Each folder has its own `README.md` explaining its role. The full dynamic is in
**[`README_AGENTS.md`](./README_AGENTS.md)**.

---

## 🧹 What is committed and what is not

**Committed:** `README.md`, `README_AGENTS.md`, `.devcontainer/*`, `pyproject.toml`,
`uv.lock` when it exists, `data/sql/*.sql`, `docs/`, `tests/`, `output/`, the `README.md` of each folder.

**Not committed:** `.venv/`, caches, `.env`, `output/example/`, `output/experiments/` (runs and trained models) and the **contents** of `sandbox/`, except its notebooks. Details in
[`.gitignore`](./.gitignore).

> `.env` is **never** committed. Use `.env.example` as a reference and create your local `.env`.

---

<div align="center">

<sub>Distributed under the <a href="https://opensource.org/license/MIT">MIT</a> license · You may copy, modify and reuse this template freely.</sub><br>
<sub>Made by <b>MSc. Nicolás Enrique Valencia Santiago</b> · Enriched with <a href="https://github.com/ftuga/helix_asisten">Helix</a>, the AI agent by <a href="https://github.com/ftuga">ftuga</a>.</sub>

</div>
