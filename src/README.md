# src/ — Project code

Reusable Python code for the analysis, split by responsibility. `sandbox/` uses it.

| Folder | Role |
|---|---|
| `config/` | Reads credentials and parameters from `.env` (one prefix per engine). |
| `db/` | One **SQLAlchemy** engine per database engine, and `run_query()` for `.sql` files. Only if you use SQL. |
| `pipelines/` | The flow: extract → transform → validate → save. |
| `utils/` | Cleaning, dates, numbers and identifiers on top of **pandas**. |
