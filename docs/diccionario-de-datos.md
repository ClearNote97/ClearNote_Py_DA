# 📖 Diccionario de datos

> Describe **qué significa cada variable** de los datos del proyecto: nombre, tipo, significado, dominio y origen.
> Se organiza **un bloque por dataset** (archivo o tabla) y se llena a medida que se incorporan datos.
>
> **Cómo se usa:** por cada dataset, una breve descripción + una tabla de variables. Copia la plantilla del
> final para agregar un dataset nuevo. Los tipos se escriben en lenguaje llano (`entero`, `decimal`,
> `texto`, `fecha`, `booleano`, `categórico`), no en el tipo interno de pandas.

---

## Glosario

**Un término, un significado**, y el mismo en columnas, código, gráficos e informes
([CB-004](./estandar/reglas/CB-004.md)). Solo los términos propios del tema.

| Término | Qué significa aquí | No usar |
|---|---|---|
| _cliente_ | _Persona o empresa con al menos una compra._ | _usuario, cuenta_ |

---

## Indicadores

**Cada indicador se define una sola vez**, aquí, y todos los informes lo toman de aquí
([CB-020](./estandar/reglas/CB-020.md)). Un porcentaje se calcula sobre los totales, nunca promediando
([CB-021](./estandar/reglas/CB-021.md)).

| Indicador | Fórmula | Qué incluye y qué no | Unidad | Se calcula en |
|---|---|---|---|---|
| _Margen_ | _ganancia total ÷ ventas totales_ | _Sin devoluciones ni impuestos_ | _%_ | _`src/pipelines/ventas.py`_ |

---

## `<nombre_del_dataset>` — `data/other/<archivo>`

- **Cada fila es:** _una venta_ ([CB-018](./estandar/reglas/CB-018.md)). **Se identifica por:** _`id`, sin repetir_.
- **Periodo y fuente:** _enero a marzo de 2026, archivo del área comercial_.

| Variable | Tipo | Descripción | Dominio / valores | Fuente | Si cambia |
|---|---|---|---|---|---|
| `id` | texto | Identificador único del registro | único | — | — |
| `fecha` | fecha (`YYYY-MM-DD`) | Cuándo ocurrió la venta | — | — | se corrige |
| `fecha_llegada` | fecha (`YYYY-MM-DD`) | Cuándo llegó el dato ([CB-016](./estandar/reglas/CB-016.md)) | — | — | — |
| `categoria` | categórico | Clasificación del registro | `A`, `B`, `C` | — | se conserva |
| `monto` | decimal | Valor monetario asociado | `>= 0` (COP) | — | se corrige |

**Si cambia:** «se corrige» reemplaza un error; «se conserva» guarda la versión anterior con sus fechas, porque alguien
preguntará por el pasado ([CB-019](./estandar/reglas/CB-019.md)).

**Datos personales:** en la descripción se dice para qué se usa y cuándo se borra; sin un para qué, no entra
([CB-024](./estandar/reglas/CB-024.md)).

> _Las filas de arriba son un ejemplo ilustrativo. Reemplázalas por las variables reales del dataset._

---

<!-- ─────────────────────────────────────────────────────────────────────────────
PLANTILLA PARA UN NUEVO DATASET (copia este bloque y quítale el comentario)

## `<nombre_del_dataset>` — `ruta/al/archivo`

- **Cada fila es:** <una frase>. **Se identifica por:** <columnas que no se repiten>.
- **Periodo y fuente:** <qué cubre y de dónde viene>.

| Variable | Tipo | Descripción | Dominio / valores | Fuente | Si cambia |
|---|---|---|---|---|---|
| `<variable>` | <tipo> | <qué es> | <valores posibles> | <origen> | <se corrige / se conserva / —> |

───────────────────────────────────────────────────────────────────────────── -->
