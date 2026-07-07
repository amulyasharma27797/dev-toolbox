#!/usr/bin/env bash
# Run Ruff (Python) and ESLint (TypeScript/JavaScript) across the monorepo.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

FAILED=0

run_ruff() {
  local be="$ROOT/apps/backend"
  if [[ ! -f "$be/pyproject.toml" ]]; then
    echo "[lint] skip ruff — no apps/backend/pyproject.toml"
    return 0
  fi

  local py_files
  py_files="$(find "$be" -name '*.py' \
    -not -path '*/.venv/*' \
    -not -path '*/__pycache__/*' 2>/dev/null || true)"

  if [[ -z "$py_files" ]]; then
    echo "[lint] skip ruff — no Python files yet"
    return 0
  fi

  echo "[lint] ruff check + format (apps/backend)"
  local ruff_cmd=""
  if [[ -x "$be/.venv/bin/ruff" ]]; then
    ruff_cmd="$be/.venv/bin/ruff"
  elif command -v ruff >/dev/null 2>&1; then
    ruff_cmd="ruff"
  else
    echo "[lint] error: ruff not found — pip install -r apps/backend/requirements-dev.txt"
    return 1
  fi

  (cd "$be" && "$ruff_cmd" check . && "$ruff_cmd" format --check .) || return 1
}

run_eslint() {
  local fe="$ROOT/apps/frontend"
  if [[ ! -f "$fe/package.json" ]]; then
    echo "[lint] skip eslint — no apps/frontend/package.json"
    return 0
  fi

  local js_files
  if [[ ! -d "$fe/src" ]]; then
    echo "[lint] skip eslint — no apps/frontend/src yet"
    return 0
  fi

  js_files="$(find "$fe/src" \( -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' \) \
    -not -path '*/node_modules/*' \
    -not -path '*/dist/*' 2>/dev/null || true)"

  if [[ -z "$js_files" ]]; then
    echo "[lint] skip eslint — no TypeScript/JavaScript source files yet"
    return 0
  fi

  if [[ ! -d "$fe/node_modules" ]]; then
    echo "[lint] error: run npm install in apps/frontend first"
    return 1
  fi

  echo "[lint] eslint (apps/frontend)"
  (cd "$fe" && npm run lint) || return 1
}

run_ruff || FAILED=1
run_eslint || FAILED=1

if [[ "$FAILED" -ne 0 ]]; then
  echo "[lint] FAILED — fix issues before commit or push"
  exit 1
fi

echo "[lint] all checks passed"
