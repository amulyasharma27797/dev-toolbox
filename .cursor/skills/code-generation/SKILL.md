---
name: code-generation
description: Generate new code following Dev Toolbox architecture and senior engineering standards. Use when implementing features, scaffolding modules, endpoints, components, or tests.
disable-model-invocation: true
---

# Code Generation

Generate production-quality code that fits the existing codebase.

## Before writing anything

1. **Explore the codebase** — read related routers, services, components, tests, and `.cursor/rules/`.
2. **Find precedents** — copy patterns from similar existing modules; do not invent new architecture.
3. **Define minimal scope** — only what the task requires; no speculative features.

## Goals

- Match project architecture (backend: routers → services → repositories; frontend: pages → api hooks → components)
- Follow naming, formatting, and error-handling conventions already in the repo
- Use the API response envelope, Pydantic schemas, and TanStack Query patterns
- Include validation and error handling at boundaries
- Add or update tests when behavior is new or changed
- Keep diffs small and reviewable

## Backend checklist

- [ ] Pydantic schema for request and response
- [ ] Router delegates to service; service delegates to repository
- [ ] Consistent `{ success, data, error, meta }` response
- [ ] Auth dependency on protected routes
- [ ] Alembic migration if models change

## Frontend checklist

- [ ] API hook in `src/api/`, not inline fetch in page
- [ ] shadcn/ui + Tailwind for UI
- [ ] Form validation with zod + react-hook-form where applicable
- [ ] Loading, error, and empty states
- [ ] Component test for non-trivial UI logic

## After generating code

- Run `./scripts/lint.sh` and fix all issues before suggesting commit
- Summarize what was added and why
- List affected files
- Note edge cases and security considerations
- State which tests were added and whether they were run

## Anti-patterns

- Guessing file locations without reading the tree
- New dependencies without justification
- Business logic in routers or React components
- Hardcoded secrets or permissive CORS
- Large monolithic files when the codebase uses layered modules
