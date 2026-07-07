---
name: eslint-check
description: Run ESLint on TypeScript and JavaScript files in apps/frontend. Use before commits, pushes, or when editing TS/TSX files. Auto-run before generating commit messages or suggesting git push.
---

# ESLint Check (Frontend)

## When to run

- Before **any commit** or **push**
- After editing `apps/frontend/**/*.{ts,tsx,js,jsx}`
- Before generating commit messages (must pass first)

## Commands

```bash
# Full frontend check
cd apps/frontend && npm run lint

# Auto-fix
cd apps/frontend && npm run lint:fix

# Via monorepo script (preferred)
./scripts/lint.sh
```

## Prerequisites

```bash
cd apps/frontend && npm install
```

## Config

[`apps/frontend/eslint.config.js`](../../apps/frontend/eslint.config.js) — flat config, TypeScript ESLint, React Hooks, React Refresh.

## On failure

1. Run `npm run lint:fix` in `apps/frontend`
2. Fix remaining errors manually
3. Re-run `./scripts/lint.sh`
4. Do not suggest commit or push until checks pass

## Agent workflow

When preparing a commit or finishing frontend changes:

1. Run `./scripts/lint.sh` or `./scripts/lint-staged.sh`
2. Fix all ESLint errors (max-warnings 0)
3. Only then stage files and write the commit message
