#!/usr/bin/env bash
# Bootstrap local ./harness symlink and .harness/ state directory.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
chmod +x harness.example/harness
ln -sf harness.example/harness ./harness
mkdir -p .harness/{pids,logs,presets}
echo "default" > .harness/active-preset
for f in harness.example/presets/*.env; do
  [[ -f "$f" ]] || continue
  cp -n "$f" ".harness/presets/$(basename "$f")"
done
chmod +x scripts/*.sh 2>/dev/null || true
./scripts/install-git-hooks.sh 2>/dev/null || bash scripts/install-git-hooks.sh
echo "Harness installed. Run: ./harness up"
