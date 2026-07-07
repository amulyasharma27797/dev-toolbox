---
name: lint-checks
description: Run full monorepo lint (Ruff + ESLint) before git commit or push. Use automatically before creating commit messages, before push, or when the user asks to commit or push code.
---

# Lint Checks (Pre-Commit / Pre-Push)

## Mandatory gate

**Lint must pass before any commit message is written or push is suggested.**

## Commands

| When | Command |
|------|---------|
| Pre-commit (staged files) | `./scripts/lint-staged.sh` |
| Pre-push (full repo) | `./scripts/lint.sh` |
| Manual full check | `./scripts/lint.sh` |

## Workflow

1. Run `./scripts/lint.sh`
2. If failures:
   - Python → apply **ruff-lint** skill (`ruff check --fix`, `ruff format`)
   - Frontend → apply **eslint-check** skill (`npm run lint:fix`)
3. Re-run `./scripts/lint.sh` until exit 0
4. Then proceed with commit message or push

## Git hooks (automatic)

Install once after clone:

```bash
./scripts/install-git-hooks.sh
```

| Hook | Runs |
|------|------|
| `pre-commit` | `./scripts/lint-staged.sh` |
| `pre-push` | `./scripts/lint.sh` |

Bypass hooks only if user explicitly requests `--no-verify` (discourage).

## Skip conditions

Scripts skip gracefully when no `.py` or `.ts` source files exist yet.

## Agent checklist

- [ ] `./scripts/lint.sh` passes
- [ ] Staged files linted via `./scripts/lint-staged.sh` before commit
- [ ] No `--no-verify` unless user explicitly asked
