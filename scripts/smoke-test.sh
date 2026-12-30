#!/usr/bin/env bash
# =============================================================================
# smoke-test.sh — ¿Está sano el proyecto? Rápido, sin red, no modifica nada.
# =============================================================================
#   Uso:  bash scripts/smoke-test.sh
#
# Corre en el host o dentro del devcontainer. Lo invoca init.sh (vía el postCreateCommand) al final
# (sin bloquear) y es parte del ritual de arranque (docs/contrato/sesion.md).
#
# Salida: ✅ ok · ⚠️ aviso (no falla) · ❌ falla (exit 1).
# =============================================================================
set -uo pipefail
cd "$(dirname "$0")/.."

pass=0; warn=0; fail=0
ok() { echo "  ✅ $*"; pass=$((pass + 1)); }
wa() { echo "  ⚠️  $*"; warn=$((warn + 1)); }
ko() { echo "  ❌ $*"; fail=$((fail + 1)); }
env_get() { grep -E "^$1=" "$2" 2>/dev/null | cut -d= -f2- | sed 's/#.*//' | tr -d '[:space:]'; }

# Intérprete: el .venv del proyecto si existe (dentro del contenedor tras uv sync).
PY=""
for c in .venv/bin/python python3 python; do
  command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
done

echo "▶ smoke-test — $(basename "$PWD")"

# --- 1. Configuración ----------------------------------------------------------
echo "· Configuración"
if grep -qE '"name": *"clearnote' .devcontainer/devcontainer.json 2>/dev/null; then
  wa "devcontainer.json trae un nombre fijo de plantilla (debería tomar el de la carpeta)"
fi
case "$(basename "$PWD")" in
  *" "*) wa "la carpeta tiene espacios: Docker no podrá nombrar el contenedor (usa _ o -)" ;;
  *) ok "nombre de carpeta válido para el contenedor" ;;
esac

# Grupos encendidos (default-groups de pyproject.toml) y lo que cada motor necesita.
if [ -n "$PY" ] && grupos="$("$PY" -c '
import tomllib
cfg = tomllib.load(open("pyproject.toml", "rb"))
g = cfg["tool"]["uv"]["default-groups"]
print(" ".join(cfg["dependency-groups"] if g == "all" else g))
' 2>/dev/null)"; then
  ok "grupos encendidos: ${grupos:-ninguno}"
  for par in mssql:MSSQL_HOST postgres:PG_HOST oracle:ORACLE_HOST; do
    [[ " $grupos " == *" ${par%%:*} "* ]] || continue
    [ -n "$(env_get "${par#*:}" .env)" ] || wa "grupo ${par%%:*}: falta ${par#*:} en .env (cp .env.example .env)"
  done
  if [[ " $grupos " == *" mssql "* ]] && [ -f /.dockerenv ] && ! odbcinst -q -d 2>/dev/null | grep -q 'SQL Server'; then
    ko "grupo mssql sin driver ODBC en la imagen → Rebuild Container"
  fi
else
  wa "no pude leer los grupos de pyproject.toml (se necesita Python 3.11+)"
fi

# --- 2. Sintaxis ----------------------------------------------------------------
echo "· Sintaxis"
bad=0
for f in init.sh scripts/*.sh; do
  [ -f "$f" ] || continue
  bash -n "$f" 2>/dev/null || { ko "bash: $f"; bad=1; }
done
[ "$bad" = 0 ] && ok "scripts bash"

if [ -n "$PY" ]; then
  # ast.parse no escribe __pycache__ (py_compile sí).
  if out="$(find src scripts sandbox/notebooks tests -name '*.py' -print0 2>/dev/null | xargs -0 "$PY" -c '
import ast, sys
for f in sys.argv[1:]:
    try:
        ast.parse(open(f, encoding="utf-8").read(), f)
    except SyntaxError as e:
        print(f"{f}:{e.lineno}: {e.msg}")
' 2>&1)" && [ -z "$out" ]; then
    ok "código Python"
  else
    ko "Python con errores de sintaxis:"; echo "$out" | sed 's/^/       /'
  fi
else
  wa "sin intérprete Python → se omite la sintaxis"
fi

# --- 3. Pruebas -----------------------------------------------------------------
# Las pruebas de tests/ corren sin red ni base de datos (las de servidor real se omiten).
# Sin el entorno instalado (¿aún sin init.sh?) solo avisa.
echo "· Pruebas"
if [ -n "$PY" ] && "$PY" -c "import pandas, pytest" 2>/dev/null; then
  if out="$(env -u PROBAR_SQL PYTHONDONTWRITEBYTECODE=1 "$PY" -m pytest -q -p no:cacheprovider 2>&1)"; then
    ok "pytest: $(echo "$out" | tail -1)"
  else
    ko "pytest:"; echo "$out" | grep -E '^(FAILED|ERROR)|passed|failed|error' | sed 's/^/       /'
  fi
else
  wa "entorno sin instalar (corre init.sh dentro del contenedor) → se omiten las pruebas"
fi

# --- Resumen ----------------------------------------------------------------
echo "▶ $pass ok · $warn avisos · $fail fallas"
[ "$fail" -eq 0 ]
