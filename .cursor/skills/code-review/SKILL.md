---
name: code-review
description: Review code changes like a senior engineer for bugs, security, performance, and maintainability. Use when reviewing pull requests, diffs, staged changes, or when the user asks for a code review.
disable-model-invocation: true
---

# Code Review

Review the current changes like a senior engineer.

## Focus on

- Bugs
- Security
- Performance
- Readability
- Maintainability
- Edge cases
- API design
- Error handling
- Test coverage

Suggest improvements with code examples where useful.

## Workflow

1. **Read first** — understand the full diff and surrounding files, not just changed lines.
2. **Check project rules** — `.cursor/rules/` for architecture, API, security, and testing conventions.
3. **Trace behavior** — follow request flow (router → service → repository) or component → hook → API.
4. **Verify tests** — new behavior should have tests; gaps are review findings.
5. **Prioritize findings** — critical before nitpicks.

## Output format

```markdown
## Summary

<overall assessment: approve / approve with suggestions / request changes>

## Findings

### Critical
- <issue> — <why it matters> — <suggested fix with code example if useful>

### Suggestions
- <issue> — <improvement>

### Nice to have
- <optional polish>

## Test coverage

<what is covered, what is missing>

## Security notes

<any auth, input validation, secret handling concerns — or "None identified">
```

## Severity guide

| Level | When |
|-------|------|
| **Critical** | Bugs, security holes, data loss, broken auth, missing validation on user input |
| **Suggestion** | Readability, naming, minor perf, missing edge-case tests |
| **Nice to have** | Style consistency, docs, optional refactors |

## Dev Toolbox specifics

- API responses must use the `{ success, data, error, meta }` envelope.
- Backend: no business logic in routers; no HTTP in services.
- Frontend: no raw `fetch` in components; use `src/api/` hooks.
- Auth: access Bearer + httpOnly refresh cookie; never log tokens.
- Tool history: truncate previews before persist.
