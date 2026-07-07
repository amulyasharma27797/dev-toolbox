#!/usr/bin/env bash
# Lint only git-staged Python and JS/TS files (used by pre-commit hook).
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

FAILED=0

STAGED_PY="$(git diff --cached --name-only --diff-filter=ACM | grep -E '^apps/backend/.*\.py$' || true)"
STAGED_JS="$(git diff --cached --name-only --diff-filter=ACM | grep -E '^apps/frontend/src/.*\.(ts|tsx|js|jsx)$' || true)"

if [[ -n "$STAGED_PY" ]]; then
  echo "[lint-staged] ruff on staged Python files"
  BE="$ROOT/apps/backend"
  RUFF=""
  if [[ -x "$BE/.venv/bin/ruff" ]]; then
    RUFF="$BE/.venv/bin/ruff"
  elif command -v ruff >/dev/null 2>&1; then
    RUFF="ruff"
  else
    echo "[lint-staged] error: ruff not found"
    exit 1
  fi
  # shellcheck disable=SC2086
  (cd "$BE" && $RUFF check $STAGED_PY && $RUFF format --check $STAGED_PY) || FAILED=1
fi

if [[ -n "$STAGED_JS" ]]; then
  echo "[lint-staged] eslint on staged JS/TS files"
  FE="$ROOT/apps/frontend"
  if [[ ! -d "$FE/node_modules" ]]; then
    echo "[lint-staged] error: npm install required in apps/frontend"
    exit 1
  fi
  # Convert to paths relative to apps/frontend
  REL_FILES=()
  while IFS= read -r f; do
    REL_FILES+=("${f#apps/frontend/}")
  done <<< "$STAGED_JS"
  (cd "$FE" && npx eslint --max-warnings 0 "${REL_FILES[@]}") || FAILED=1
fi

if [[ "$FAILED" -ne 0 ]]; then
  echo "[lint-staged] FAILED"
  exit 1
fi

if [[ -z "$STAGED_PY" && -z "$STAGED_JS" ]]; then
  echo "[lint-staged] no staged Python or JS/TS files — skipped"
fi
