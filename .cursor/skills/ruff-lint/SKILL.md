---
name: ruff-lint
description: Run Ruff linter and formatter on Python files in apps/backend. Use before commits, pushes, or when editing Python code. Auto-run before generating commit messages or suggesting git push.
---

# Ruff Lint (Python)

## When to run

- Before **any commit** or **push**
- After editing `apps/backend/**/*.py`
- Before generating commit messages (must pass first)

## Commands

```bash
# Full backend check
cd apps/backend && ruff check . && ruff format --check .

# Auto-fix
cd apps/backend && ruff check --fix . && ruff format .

# Via monorepo script (preferred)
./scripts/lint.sh
```

## Tool location

Prefer `apps/backend/.venv/bin/ruff` after `pip install -r requirements-dev.txt`.

## Config

[`apps/backend/pyproject.toml`](../../apps/backend/pyproject.toml) — rules, line length (100), isort first-party `app`.

## On failure

1. Run `ruff check --fix .` and `ruff format .` in `apps/backend`
2. Re-run `./scripts/lint.sh`
3. Do not suggest commit or push until checks pass

## Agent workflow

When preparing a commit or finishing Python changes:

1. Run `./scripts/lint.sh` or staged equivalent
2. Fix all Ruff errors
3. Only then stage files and write the commit message
