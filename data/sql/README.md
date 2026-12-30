# `data/sql/` — query catalog

Only **`.sql` files** live here (SQL is *data*, not Python code). One query per file, with a
self-descriptive name (`snake_case`, action + object), so that listing the folder shows what you have
without opening anything. If your project doesn't use SQL, delete the folder.

- Variable values are `:name` markers, documented in the comment at the top of the file.
- They run with `run_query()` (`src/db/queries.py`). See [`docs/contract/sql.md`](../../docs/contract/sql.md).
