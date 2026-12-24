# src/ — Código del proyecto

Código Python reutilizable del análisis, separado por responsabilidad. Los notebooks y `sandbox/` consumen esto.

| Carpeta | Rol |
|---|---|
| `config/` | Lee credenciales y parámetros del `.env` (prefijo por motor). |
| `db/` | Un engine **SQLAlchemy** por motor y `consultar()` para los `.sql`. Solo si usas SQL. |
| `pipelines/` | El flujo: extraer → transformar → validar → guardar. |
| `utils/` | Limpieza, fechas, números e identificadores sobre **pandas**. |
