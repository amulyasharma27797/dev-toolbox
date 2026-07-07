---
name: refactoring
description: Refactor code without changing behavior — reduce duplication, improve naming, and follow SOLID. Use when the user asks to refactor, clean up, or simplify existing code.
disable-model-invocation: true
---

# Refactoring

Refactor without changing behavior.

## Goals

- Remove duplication
- Improve naming
- Reduce complexity
- Follow SOLID
- Improve readability
- Preserve existing functionality

## Workflow

1. **Read the codebase** — understand callers, tests, and conventions before touching code.
2. **Establish a safety net** — run existing tests; add missing tests for behavior you are about to preserve.
3. **Refactor in small steps** — one concern per commit-sized change.
4. **Verify after each step** — tests pass; no public API or observable behavior change unless explicitly requested.
5. **Stop when done** — do not expand scope into new features or unrelated cleanup.

## Rules

- **No behavior changes** — same inputs produce same outputs, same HTTP status codes, same side effects.
- **No drive-by changes** — do not rename unrelated symbols or reformat whole files.
- **Match existing patterns** — follow `.cursor/rules/` for backend layering and frontend structure.
- **Prefer extraction over abstraction** — inline helpers beat premature frameworks.
- **Delete dead code** only when you can prove it is unused.

## Common moves

| Smell | Refactor |
|-------|----------|
| Duplicated validation | Shared Pydantic schema or zod schema |
| Fat router | Move logic to service |
| Fat service | Extract repository method or pure function |
| Repeated UI markup | Shared component in `components/` |
| Magic strings | Named constant or enum |

## After refactoring

- List files changed and what was improved.
- Confirm tests still pass (or note if not run).
- Explicitly state: **no behavior change** unless you documented an intentional fix.
