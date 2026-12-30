# `docs/` — documentación del proyecto

Documentación del proyecto, legible para tus yos futuros y para el agente (Claude Code / OpenCode / Helix).

**Contenido estándar:**
- [`bitacora-decisiones.md`](./bitacora-decisiones.md) — el *por qué* de cada decisión no trivial.
  Aquí van también las excepciones al [estándar](./estandar/INICIO.md), con el código de la regla (`CB-NNN`).
  **Fuente única de verdad** de las decisiones; la memoria del agente apunta aquí (ver [`carpetas-y-docs.md`](./contrato/carpetas-y-docs.md)).
- [`diccionario-de-datos.md`](./diccionario-de-datos.md) — qué significa cada campo, qué es cada fila y cómo se define cada **indicador**.
- **Glosario**, si el proyecto tiene términos propios: va al inicio del diccionario de datos.
- [`contrato/`](./contrato/README.md) — cómo trabajamos, por temas. El inicio es [`README_AGENTS.md`](../README_AGENTS.md).
- [`estandar/`](./estandar/INICIO.md) — buenas prácticas con su fuente. Como `contrato/`, da reglas y es copia idéntica.
- [`agentes/`](./agentes/README.md) — los agentes de IA que usa el proyecto y las juntas de auditoría.
- [`audit/`](./audit/) — informes de las juntas de auditoría.

**Notas:**
- El **objetivo del requerimiento NO vive aquí**: vive en el `README.md` de la raíz del proyecto, que es
  un **documento vivo**. Cuando el requerimiento está planificado, ese README **se reescribe desde cero**
  (se elimina lo de la plantilla) y luego se actualiza a medida que el trabajo avanza.
- Si el proyecto es **investigación académica**, aquí vive además el manuscrito, las referencias y la revisión de literatura.
