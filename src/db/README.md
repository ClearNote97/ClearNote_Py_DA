# src/db — Database connections

- `connection.py` — one SQLAlchemy engine per database (`get_engine_mssql()`, `get_engine_postgres()`, `get_engine_oracle()`).
  Each function loads its driver when you use it, so you only need your engine's group turned on. SQL Server hands pyodbc
  the exact ODBC string through `creator=` (avoids `IM002` when there is no database); the others use `URL.create()`.
- `queries.py` — `run_query()` runs a `.sql` file from `data/sql/` with bound values.

See "SQL connection" in the root README (includes troubleshooting).
