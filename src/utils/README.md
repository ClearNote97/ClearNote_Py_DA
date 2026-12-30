# src/utils — Utilidades transversales (pandas)

- `clean_whitespace.py` — normaliza espacios, vacíos → nulo, descarta filas vacías.
- `format_variables.py` — fechas, enteros y decimales. Pide el formato (`date_format`, `timestamp_unit`, `decimal`) y
  **falla si algo no convierte**; con `errores="nulo"` lo deja vacío y avisa cuántos fueron.
- `index_management.py` — consolida identificadores únicos entre varios DataFrames.
- `procedencia.py` — deja junto a cada entregable un `.origen.json`: insumo (con su huella, si es un archivo), fecha de corte,
  corrida y versión del código. Si esa versión termina en `-dirty`, había cambios sin guardar en git.
- `experimentos.py` — guarda cada corrida de un modelo en MLflow, con su origen, semilla y parámetros, también si falla. Grupo
  `mlflow`. Para verlas: `uv run mlflow ui --backend-store-uri sqlite:///output/experimentos/mlflow.db`.

```python
datos = {"insumo": ruta, "corte": corte, "semilla": 7, "parametros": {"profundidad": 4}}
with experimento("riesgo", **datos) as mlflow:
    modelo = entrenar(...)
    mlflow.log_metric("casos_que_se_escapan", 12)
    mlflow.sklearn.log_model(modelo, name="modelo")
```

El modelo se guarda sin ejemplos con datos reales de personas ([CB-025](../../docs/estandar/reglas/CB-025.md)).

**No vigila un modelo en uso** ([CB-036](../../docs/estandar/reglas/CB-036.md)): guarda las medidas, pero comparar y avisar se
programa aparte. Si son muchas columnas, existe Evidently, una librería que compara los datos nuevos con los de entrenamiento.

Ninguna modifica el DataFrame que recibe.
