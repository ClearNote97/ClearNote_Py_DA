#!/usr/bin/env bash
# =============================================================================
# smoke-test.sh — Is the project healthy? Fast, no network, changes nothing.
# =============================================================================
#   Usage:  bash scripts/smoke-test.sh
#
# Runs on the host or inside the devcontainer. init.sh calls it (through postCreateCommand) at the end
# (without blocking), and it is part of the start-up ritual (docs/contract/session.md).
#
# Output: ✅ ok · ⚠️ warning (does not fail) · ❌ failure (exit 1).
# =============================================================================
set -uo pipefail
cd "$(dirname "$0")/.."

pass=0; warn=0; fail=0
ok() { echo "  ✅ $*"; pass=$((pass + 1)); }
wa() { echo "  ⚠️  $*"; warn=$((warn + 1)); }
ko() { echo "  ❌ $*"; fail=$((fail + 1)); }
env_get() { grep -E "^$1=" "$2" 2>/dev/null | cut -d= -f2- | sed 's/#.*//' | tr -d '[:space:]'; }

# Interpreter: the project's .venv if it exists (inside the container after uv sync).
PY=""
for c in .venv/bin/python python3 python; do
  command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
done

echo "▶ smoke-test — $(basename "$PWD")"

# --- 1. Configuration ----------------------------------------------------------
echo "· Configuration"
if grep -qE '"name": *"clearnote' .devcontainer/devcontainer.json 2>/dev/null; then
  wa "devcontainer.json has a fixed template name (it should take the folder name)"
fi
case "$(basename "$PWD")" in
  *" "*) wa "the folder name has spaces: Docker will not be able to name the container (use _ or -)" ;;
  *) ok "folder name is valid for the container" ;;
esac

# Groups turned on (default-groups in pyproject.toml) and what each engine needs.
if [ -n "$PY" ] && groups="$("$PY" -c '
import tomllib
cfg = tomllib.load(open("pyproject.toml", "rb"))
g = cfg["tool"]["uv"]["default-groups"]
print(" ".join(cfg["dependency-groups"] if g == "all" else g))
' 2>/dev/null)"; then
  ok "groups on: ${groups:-none}"
  for pair in mssql:MSSQL_HOST postgres:PG_HOST oracle:ORACLE_HOST; do
    [[ " $groups " == *" ${pair%%:*} "* ]] || continue
    [ -n "$(env_get "${pair#*:}" .env)" ] || wa "group ${pair%%:*}: ${pair#*:} is missing in .env (cp .env.example .env)"
  done
  if [[ " $groups " == *" mssql "* ]] && [ -f /.dockerenv ] && ! odbcinst -q -d 2>/dev/null | grep -q 'SQL Server'; then
    ko "group mssql: no ODBC driver in the image → Rebuild Container"
  fi
else
  wa "could not read the groups from pyproject.toml (Python 3.11+ is needed)"
fi

# --- 2. Syntax ----------------------------------------------------------------
echo "· Syntax"
bad=0
for f in init.sh scripts/*.sh; do
  [ -f "$f" ] || continue
  bash -n "$f" 2>/dev/null || { ko "bash: $f"; bad=1; }
done
[ "$bad" = 0 ] && ok "bash scripts"

if [ -n "$PY" ]; then
  # ast.parse does not write __pycache__ (py_compile does).
  dirs=(); for d in src scripts sandbox/notebooks tests; do [ -d "$d" ] && dirs+=("$d"); done
  if out="$(find "${dirs[@]}" -name '*.py' -print0 | xargs -0 "$PY" -c '
import ast, sys
for f in sys.argv[1:]:
    try:
        ast.parse(open(f, encoding="utf-8").read(), f)
    except SyntaxError as e:
        print(f"{f}:{e.lineno}: {e.msg}")
' 2>&1)" && [ -z "$out" ]; then
    ok "Python code"
  else
    ko "Python with syntax errors:"; echo "$out" | sed 's/^/       /'
  fi
else
  wa "no Python interpreter → syntax check skipped"
fi

# --- 3. Tests -----------------------------------------------------------------
# The tests in tests/ run with no network or database (real-server tests are skipped).
# If the environment is not installed (no init.sh yet?), it only warns.
echo "· Tests"
if [ -n "$PY" ] && "$PY" -c "import pandas, pytest" 2>/dev/null; then
  if out="$(env -u RUN_SQL_TESTS PYTHONDONTWRITEBYTECODE=1 "$PY" -m pytest -q -p no:cacheprovider 2>&1)"; then
    ok "pytest: $(echo "$out" | tail -1)"
  else
    ko "pytest:"; echo "$out" | grep -E '^(FAILED|ERROR)|passed|failed|error' | sed 's/^/       /'
  fi
else
  wa "environment not installed (run init.sh inside the container) → tests skipped"
fi

# --- Summary ----------------------------------------------------------------
echo "▶ $pass ok · $warn warnings · $fail failures"
[ "$fail" -eq 0 ]
