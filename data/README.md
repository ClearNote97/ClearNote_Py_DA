# `data/` — project data

Root folder for the data inputs of the analysis.

- **`other/`** → the **data files** (`.csv`, `.parquet`, `.xlsx`, `.json`, …): the input microdata.
- **`sql/`** → the **query catalog** (`.sql`), if your data comes from a database. No Python code here.
- The **data dictionary** does not live here, but in `docs/`.

> **A load that passes is not a good load.** After every read or query, check **counts and coverage**
> (expected rows, columns with data, date range): an `.xlsx` that comes in with 0 rows or empty columns
> "with no error" is a red flag (wrong sheet, badly set filter, new format from the provider), and a
> `try/except` that doesn't blow up proves nothing. Before you call a source ready, run a **pilot with
> real data**, not only with toy examples.
