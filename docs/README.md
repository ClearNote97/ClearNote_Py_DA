# `docs/` — project documentation

Project documentation, readable by your future selves and by the agent (Claude Code / OpenCode / Helix).

**Standard contents:**
- [`decision-log.md`](./decision-log.md) — the *why* of every non-trivial decision.
  Exceptions to the [standard](./standard/START.md) also go here, with the rule code (`CB-NNN`).
  **Single source of truth** for decisions; the agent's memory points here (see
  [`folders-and-docs.md`](./contract/folders-and-docs.md)).
- [`data-dictionary.md`](./data-dictionary.md) — what each field means, what each row is and how each **metric** is defined.
- **Glossary**, if the project has its own terms: it goes at the start of the data dictionary.
- [`contract/`](./contract/README.md) — how we work, by topic. The start page is [`README_AGENTS.md`](../README_AGENTS.md).
- [`standard/`](./standard/START.md) — good practices with their source. Like `contract/`, it gives rules and is an identical
  copy.
- [`agents/`](./agents/README.md) — the AI agents the project uses and the audit boards.
- [`audit/`](./audit/) — reports from the audit boards.

**Notes:**
- The **goal of the requirement does NOT live here**: it lives in the `README.md` at the project root, which is
  a **living document**. Once the requirement is planned, that README **is rewritten from scratch**
  (the template content is removed) and then updated as the work moves on.
- If the project is **academic research**, the manuscript, the references and the literature review also live here.
