---
name: git-commit-messages
description: Generate Conventional Commit messages from staged or recent changes. Always run lint-checks first. Use when the user asks for a commit message, conventional commit, or help writing git commits.
---

# Git Commit Messages

Generate Conventional Commit messages.

## Prerequisite — lint must pass

**Before generating any commit message:**

1. Run `./scripts/lint.sh` (or `./scripts/lint-staged.sh` if only staged files changed)
2. If lint fails, apply `ruff-lint` and/or `eslint-check` skills to fix issues
3. Re-run lint until it passes
4. Only then inspect the diff and write the commit message

Do not suggest committing while lint is failing.

## Format

```
<type>(scope): <summary>
```

## Types

- feat
- fix
- refactor
- docs
- style
- test
- perf
- build
- ci
- chore

## Rules

- Imperative mood
- Max 72 characters
- No trailing period
- Include breaking change footer if applicable
- Add a short body only if necessary

## Workflow

0. **Lint gate** — `./scripts/lint.sh` must pass (see `lint-checks` skill)
1. Run `git diff --staged` (or `git diff` if nothing staged) to inspect changes.
2. Pick the **type** that best matches the primary intent of the change.
3. Pick a **scope** when obvious (`auth`, `tools`, `frontend`, `backend`, `docker`, `history`).
4. Write a **summary** in imperative mood — what the commit does, not what you did.
5. Add a body only when the summary alone is insufficient (multi-area changes, non-obvious why).
6. Add breaking change footer when API or behavior breaks backward compatibility:

```
BREAKING CHANGE: <description of what broke and migration path>
```

## Examples

```
feat(auth): add refresh token rotation on login
```

```
fix(tools): handle invalid base64 input without 500
```

```
test(backend): add integration tests for history pagination
```

```
feat(api)!: rename tool endpoints to plural paths

BREAKING CHANGE: /tools/jwt/decode moved to /tools/jwt/decodes
```
