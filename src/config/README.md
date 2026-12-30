# src/config — Settings

Reads credentials and parameters from `.env` (`python-dotenv`). One **prefix per engine**
(`MSSQL_`, `PG_`, `ORACLE_`), never a generic `DB_`. Zero credentials in the code.
