# `data/sql/` — catálogo de consultas

Aquí viven **solo archivos `.sql`** (el SQL es *dato*, no código Python). Una consulta por archivo,
con nombre autodescriptivo (`snake_case`, acción + objeto), para que listar la carpeta revele el
repertorio sin abrir nada. Si tu proyecto no usa SQL, borra la carpeta.

- Los valores variables son marcadores `:nombre`, documentados en la primera línea del archivo.
- Se ejecutan con `consultar()` (`src/db/consultas.py`). Ver [`docs/contrato/sql.md`](../../docs/contrato/sql.md).
