#!/usr/bin/env bash
# =============================================================================
# init.sh — Gets the environment READY to work (idempotent).
# =============================================================================
# The devcontainer's `postCreateCommand` runs it when the container is created. Run it by hand too,
# inside the container, every time you change pyproject.toml (dependencies or groups).
#
# Installs the base + the groups in `default-groups` (pyproject.toml):
#   • no uv.lock (State 0)   → generates it with the current versions; commit it
#   • with uv.lock (State N) → installs exactly those versions; if pyproject.toml changed,
#                              updates the lock without moving what was already pinned
# At the end it runs the smoke test, which reports but does not block.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  echo "✋ I can't find uv. init.sh runs INSIDE the container (Reopen in Container)." >&2
  exit 1
fi

echo "▶ Dependencies (uv)"
if [ -f uv.lock ] && uv lock --check >/dev/null 2>&1; then
  uv sync --locked
else
  uv lock
  uv sync --locked
  echo "  ℹ️  uv.lock is new or changed: commit it together with pyproject.toml."
fi

echo "▶ Project health"
bash scripts/smoke-test.sh || echo "⚠️  smoke test has findings (does not block)"
