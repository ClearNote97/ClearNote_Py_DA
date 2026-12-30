# Agent roster — master index (ClearNote_Py_DA · Data analysis)

Roster **adapted to a data template** (propagated from `ClearNote_Dev`). Here the **data family** dominates;
the app core does not apply. The *how* of the format and the materialization is in [`README.md`](./README.md).

> **Activation on demand:** the `lead-architect` decides which agents are materialized according to the real work;
> not all by default.

## Coordination

| Agent | Role | `model_hint` | Tools |
|---|---|---|---|
| [`lead-architect`](./lead-architect.yaml) | Decides the active roster + guards the coherence. Closing gate. | `frontier` | read, grep, glob |
| [`analytics-lead`](./analytics-lead.yaml) | Coordinates the data pipeline and frames the analytical question. | `frontier` | read, grep, glob |

## Data family (the core of this template) — pipeline in phases

Flow: **ingestion → (SQL) → cleaning → stats/ML → visualization → report.** `sql-analyst` only comes in if the project queries a database.

| Agent | Phase / role | `model_hint` | Tools |
|---|---|---|---|
| [`data-ingestor`](./data-ingestor.yaml) | Acquires data into the raw layer (immutable). | `balanced` | read, grep, glob, edit, write, bash, web |
| [`data-cleaner`](./data-cleaner.yaml) | Cleans/normalizes/validates (pandas; `src/utils`). | `balanced` | read, grep, glob, edit, write, bash |
| [`sql-analyst`](./sql-analyst.yaml) | Writes and optimizes queries (`data/sql/`, `src/db`). | `balanced` | read, grep, glob, edit, write, bash |
| [`stats-analyst`](./stats-analyst.yaml) | EDA, metrics and statistical tests, with rigor. | `frontier` | read, grep, glob, edit, write, bash |
| [`ml-engineer`](./ml-engineer.yaml) | Reproducible ML modeling, no leakage. | `frontier` | read, grep, glob, edit, write, bash |
| [`viz-specialist`](./viz-specialist.yaml) | Clear, accessible and honest analytical visuals. | `balanced` | read, grep, glob, edit, write, bash |
| [`insight-reporter`](./insight-reporter.yaml) | Translates results into actionable findings (business). | `balanced` | read, grep, glob, write, edit |

## Academic research (opt-in)

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`literature-reviewer`](./literature-reviewer.yaml) | Search for, read and synthesize sources with traceable citations. | `frontier` | read, grep, glob, web |
| [`academic-writer`](./academic-writer.yaml) | Write the manuscript and the research in `docs/`. | `frontier` | read, grep, glob, write, edit |

## Cross-cutting core (applies to any work)

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`test-writer`](./test-writer.yaml) | Tests (test-first): happy + edge + empty. | `balanced` | read, grep, glob, write, edit, bash |
| [`code-reviewer`](./code-reviewer.yaml) | Quality, bugs, performance — pre-close gate. | `balanced` | read, grep, glob |
| [`security-auditor`](./security-auditor.yaml) | Connection secrets, privacy/PII of the data. | `frontier` | read, grep, glob |
| [`doc-writer`](./doc-writer.yaml) | Keep `docs/` and the data dictionary in sync. | `balanced` | read, grep, glob, edit, write |

## Audit boards (convened with your approval)

Procedure: [`audit-boards.md`](./audit-boards.md).

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`board-auditor`](./board-auditor.yaml) | Reviews finished work through a single lens, without having taken part. | `frontier` | read, grep, glob, bash, write |
| [`board-conciliator`](./board-conciliator.yaml) | Verifies, orders and synthesizes what the board found. | `frontier` | read, grep, glob, bash, write |
