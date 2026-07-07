#!/usr/bin/env bash
# Install git hooks from .githooks/ into .git/hooks/
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOOKS_SRC="$ROOT/.githooks"
HOOKS_DST="$ROOT/.git/hooks"

if [[ ! -d "$ROOT/.git" ]]; then
  echo "error: not a git repository"
  exit 1
fi

chmod +x "$ROOT/scripts/"*.sh 2>/dev/null || true

for hook in pre-commit pre-push; do
  if [[ -f "$HOOKS_SRC/$hook" ]]; then
    cp "$HOOKS_SRC/$hook" "$HOOKS_DST/$hook"
    chmod +x "$HOOKS_DST/$hook"
    echo "installed: .git/hooks/$hook"
  fi
done

echo "Git hooks installed. Lint runs automatically on commit (staged) and push (full)."
