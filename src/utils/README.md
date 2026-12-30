# src/utils — Utilidades transversales (pandas)

- `clean_whitespace.py` — normaliza espacios, vacíos → nulo, descarta filas vacías.
- `format_variables.py` — fechas, enteros y decimales. Pide el formato (`date_format`, `timestamp_unit`, `decimal`) y
  **falla si algo no convierte**; con `errores="nulo"` lo deja vacío y avisa cuántos fueron.
- `index_management.py` — consolida identificadores únicos entre varios DataFrames.
- `procedencia.py` — deja junto a cada entregable un `.origen.json`: insumo (con su huella, si es un archivo), fecha de corte,
  corrida y versión del código. Si esa versión termina en `-dirty`, había cambios sin guardar en git.

Ninguna modifica el DataFrame que recibe.
