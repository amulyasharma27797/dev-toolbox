#!/usr/bin/env bash
# Load gitignored GitHub credentials for push/fetch/PR operations.
# Usage:
#   source scripts/github-auth.sh
#   github_push my-branch
#   github_pr_create main my-branch "title" "body"
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CREDS_FILE="${GITHUB_CREDENTIALS_FILE:-$ROOT/.github/git-credentials.local}"

if [[ ! -f "$CREDS_FILE" ]]; then
  echo "[github-auth] missing $CREDS_FILE" >&2
  echo "[github-auth] copy .github/git-credentials.example to .github/git-credentials.local" >&2
  return 1 2>/dev/null || exit 1
fi

# shellcheck disable=SC1090
source "$CREDS_FILE"

: "${GITHUB_USERNAME:?GITHUB_USERNAME not set in $CREDS_FILE}"
: "${GITHUB_TOKEN:?GITHUB_TOKEN not set in $CREDS_FILE}"
: "${GITHUB_REPO:?GITHUB_REPO not set in $CREDS_FILE}"

export GH_TOKEN="$GITHUB_TOKEN"
export GITHUB_USERNAME GITHUB_TOKEN GITHUB_REPO

github_remote_url() {
  printf 'https://%s:%s@github.com/%s.git' \
    "$GITHUB_USERNAME" "$GITHUB_TOKEN" "$GITHUB_REPO"
}

github_push() {
  local branch="${1:-$(git -C "$ROOT" branch --show-current)}"
  git -C "$ROOT" -c credential.helper= push "$(github_remote_url)" "$branch"
}

github_fetch() {
  local ref="${1:-+refs/heads/main:refs/remotes/origin/main}"
  git -C "$ROOT" -c credential.helper= fetch "$(github_remote_url)" "$ref"
}

github_pr_create() {
  local base="${1:?base branch required}"
  local head="${2:?head branch required}"
  local title="${3:?PR title required}"
  local body="${4:-}"
  GH_TOKEN="$GITHUB_TOKEN" gh pr create --base "$base" --head "$head" --title "$title" --body "$body"
}
