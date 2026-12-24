#!/usr/bin/env bash
# =============================================================================
# init.sh — Deja el entorno LISTO para trabajar (idempotente).
# =============================================================================
# Lo dispara el `postCreateCommand` del devcontainer al crear el contenedor. Córrelo también
# a mano, dentro del contenedor, cada vez que cambies pyproject.toml (dependencias o grupos).
#
# Instala la base + los grupos de `default-groups` (pyproject.toml):
#   • sin uv.lock (Estado 0) → lo genera con las versiones vigentes; commitéalo
#   • con uv.lock (Estado N) → instala exactamente esas versiones; si pyproject.toml cambió,
#                              actualiza el lock sin mover lo que ya estaba fijado
# Al final corre el smoke-test, que informa pero no bloquea.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  echo "✋ No encuentro uv. init.sh se corre DENTRO del contenedor (Reopen in Container)." >&2
  exit 1
fi

echo "▶ Dependencias (uv)"
if [ -f uv.lock ] && uv lock --check >/dev/null 2>&1; then
  uv sync --locked
else
  uv lock
  uv sync --locked
  echo "  ℹ️  uv.lock es nuevo o cambió: commitéalo junto con pyproject.toml."
fi

echo "▶ Salud del proyecto"
bash scripts/smoke-test.sh || echo "⚠️  smoke-test con hallazgos (no bloquea)"
