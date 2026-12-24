# src/db — Conexión a bases de datos

- `connection.py` — un engine por motor (`get_engine_mssql()`, `get_engine_postgres()`, `get_engine_oracle()`). Cada
  función carga su driver al usarla, así que solo necesitas encendido el grupo de tu motor. SQL Server le entrega a
  pyodbc el string ODBC exacto con `creator=` (evita el `IM002` sin base); los demás usan `URL.create()`.
- `consultas.py` — `consultar()` ejecuta un `.sql` de `data/sql/` con los valores enlazados.

Ver "Conexión a SQL" en el README de la raíz (incluye solución de problemas).
