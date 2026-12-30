# 📖 Data dictionary

> Describes **what each variable** in the project's data means: name, type, meaning, domain and origin.
> It is organized as **one block per dataset** (file or table) and is filled in as data comes in.
>
> **How to use it:** for each dataset, a short description + a table of variables. Copy the template at the
> end to add a new dataset. Types are written in plain language (`integer`, `decimal`,
> `text`, `date`, `boolean`, `categorical`), not as pandas internal types.

---

## Glossary

**One term, one meaning**, and the same one in columns, code, charts and reports
([CB-004](./standard/rules/CB-004.md)). Only terms specific to the subject.

| Term | What it means here | Don't use |
|---|---|---|
| _customer_ | _Person or company with at least one purchase._ | _user, account_ |

---

## Metrics

**Each metric is defined only once**, here, and every report takes it from here
([CB-020](./standard/rules/CB-020.md)). A percentage is computed over the totals, never by averaging
([CB-021](./standard/rules/CB-021.md)).

| Metric | Formula | What it includes and what it doesn't | Unit | Computed in |
|---|---|---|---|---|
| _Margin_ | _total profit ÷ total sales_ | _No returns, no taxes_ | _%_ | _`src/pipelines/sales.py`_ |

---

## `<dataset_name>` — `data/other/<file>`

- **Each row is:** _one sale_ ([CB-018](./standard/rules/CB-018.md)). **Identified by:** _`id`, never repeated_.
- **Period and source:** _January to March 2026, file from the sales department_.

| Variable | Type | Description | Domain / values | Source | If it changes |
|---|---|---|---|---|---|
| `id` | text | Unique identifier of the record | unique | — | — |
| `date` | date (`YYYY-MM-DD`) | When the sale happened | — | — | corrected |
| `arrival_date` | date (`YYYY-MM-DD`) | When the data arrived ([CB-016](./standard/rules/CB-016.md)) | — | — | — |
| `category` | categorical | Classification of the record | `A`, `B`, `C` | — | kept |
| `amount` | decimal | Associated money value | `>= 0` (COP) | — | corrected |

**If it changes:** "corrected" replaces an error; "kept" saves the previous version with its dates, because someone
will ask about the past ([CB-019](./standard/rules/CB-019.md)).

**Personal data:** the description says what it is used for and when it is deleted; without a purpose, it does not come in
([CB-024](./standard/rules/CB-024.md)).

> _The rows above are an illustrative example. Replace them with the real variables of the dataset._

---

<!-- ─────────────────────────────────────────────────────────────────────────────
TEMPLATE FOR A NEW DATASET (copy this block and remove the comment)

## `<dataset_name>` — `path/to/file`

- **Each row is:** <one sentence>. **Identified by:** <columns that don't repeat>.
- **Period and source:** <what it covers and where it comes from>.

| Variable | Type | Description | Domain / values | Source | If it changes |
|---|---|---|---|---|---|
| `<variable>` | <type> | <what it is> | <possible values> | <origin> | <corrected / kept / —> |

───────────────────────────────────────────────────────────────────────────── -->
