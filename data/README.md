# `data/` — datos del proyecto

Raíz de los insumos de datos del análisis.

- **`other/`** → los **archivos de datos** (`.csv`, `.parquet`, `.xlsx`, `.json`, …): los microdatos de entrada.
- **`sql/`** → el **catálogo de consultas** (`.sql`), si tus datos vienen de una base. Nada de código Python.
- El **diccionario de datos** no vive aquí, sino en `docs/`.

> **Una carga verde no es una carga buena.** Después de cada lectura o consulta, valida **conteos y
> cobertura** (filas esperadas, columnas con datos, rango de fechas): un `.xlsx` que entra con 0 filas o
> con columnas vacías "sin error" es una bandera roja (hoja equivocada, filtro mal puesto, formato
> nuevo del proveedor), y un `try/except` que no explota no prueba nada. Antes de dar una fuente por
> lista, haz un **piloto con datos reales**, no solo con ejemplos de juguete.
