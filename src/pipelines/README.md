# src/pipelines — Flujos de datos

Extraer (archivo o `consultar()`) → transformar (`utils/`) → validar → aplicar la fecha de corte → guardar en `output/`, con su
origen al lado.
`main_pipeline.py` es un **ejemplo que corre** con datos sintéticos: reemplázalo por el tuyo.
Lo estable vive aquí; el tanteo, en `sandbox/`.

Antes de escribir una carga, lee [flujos de datos](../../docs/estandar/temas/flujos.md): repetir sin duplicar, qué hacer con las
filas malas o tardías y cómo dejar anotado el origen.
