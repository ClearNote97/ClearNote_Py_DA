# AGENTS.md — ClearNote_Py_DA

> **Standard entry file that AI agents auto-read.** The **working contract** (how we collaborate,
> tool-agnostic) lives in **[`README_AGENTS.md`](./README_AGENTS.md)** — read it **first**
> (it is one page), and from `docs/contract/` open only the topic your task needs.
> This file adds only what is **specific to this project**.

## The three principles (they govern everything)

- **💛 "Claridad es Cariño"** (*Clarity is Care*) is the guiding principle: if something isn't understood on first read, it is
  unfinished.
- **🧩 Hypermodularity** is the way to build: small pieces, each with a single purpose and its own test. Files of
  200 lines (cap 250); `tests/test_structure.py` watches this.
- **🌤️ "Espera lo mejor y prepárate para lo peor"** (*Expect the Best, Prepare for the Worst*) is for when something fails: the
  everyday path is easy, and each failure covered has a test that provokes it.

The concrete rules are in [`principles.md`](./docs/contract/principles.md). Three more from the contract that are worth
keeping in mind from the start:

- **Before loading data, designing tables, calculating metrics, granting access, handling personal data, training models,
  splitting modules, naming, or designing screens, charts and messages, read [`docs/standard/START.md`](./docs/standard/START.md)**
  and open only the topic that helps you.
- **A "go ahead" authorizes a single stage**, unless the user expressly says otherwise.
- **Before delivering or closing a version, propose an audit board** ([when and how](./docs/contract/audits.md)).

## What this project is

Single template for **analytics and data science in Python**, with or without SQL. See [`README.md`](./README.md).

## What is on

`default-groups` in `pyproject.toml` says what this project uses (SQL, visualization, statistics, ML). Do not install
or import anything from a group that is off: propose turning it on and wait for approval.

## Specific rules when working here

- **Flow:** `sandbox/` → `tests/` → `output/`. Nothing goes into `output/` without passing the gate.
- **Conversions with `src/utils`**, with date and decimal formats **declared**. `errors="null"` only by explicit
  decision, and it is recorded in the decision log.
- **SQL:** one `.sql` per purpose in `data/sql/`, run with `run_query()`. Values always bound. In SQL Server,
  do not change `creator=` to `URL.create()`: error IM002 comes back.
- **Loads:** [`docs/standard/topics/data-flows.md`](./docs/standard/topics/data-flows.md). **Tables and metrics:**
  [`docs/standard/topics/data-model.md`](./docs/standard/topics/data-model.md).
- **Secrets, access and personal data:** [`docs/standard/topics/security.md`](./docs/standard/topics/security.md). **Predictive
  models:** [`docs/standard/topics/predictive-models.md`](./docs/standard/topics/predictive-models.md); every run, with `src/utils/experiments.py`.
- **Charts, dashboards and reports:** [`docs/standard/topics/screens.md`](./docs/standard/topics/screens.md) before designing them.
- **Decisions** in `docs/decision-log.md`; **columns and provenance** in `docs/data-dictionary.md`.

## Agent roster

Declared in a tool-agnostic way in **[`docs/agents/`](./docs/agents/)**. If you are going to work with subagents, materialize
them following `docs/agents/README.md`; if one already exists for that role, **ask** before creating it.

## How to run (inside the container)

```bash
bash init.sh                              # installs what is on (repeatable)
bash scripts/smoke-test.sh                # project health
uv run pytest                             # tests
uv run python -m scripts.run_pipeline     # pipeline
```
