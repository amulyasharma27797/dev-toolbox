---
name: pr-description
description: Generate concise pull request descriptions in Markdown. Run lint-checks before drafting PRs. Use when the user asks for a PR description, pull request summary, or help opening a PR.
---

# PR Description

Generate a concise PR description.

## Prerequisite

Run `./scripts/lint.sh` before drafting a PR. Note lint/test status in **Testing performed**.

When closing a **phase**, include the phase verification checklist from `phase-verification` skill.

## Include

- Summary
- Changes made
- Testing performed
- Screenshots (if UI changes)
- Breaking changes
- Related issues

Use Markdown.

## Workflow

1. Inspect the branch: `git log main...HEAD --oneline` and `git diff main...HEAD`.
2. Identify the primary purpose of the PR (one sentence).
3. List concrete changes — files/areas affected, not vague statements.
4. Document what was actually tested (commands run, manual steps).
5. Note breaking changes or migrations required.
6. Link related issues (`Closes #123`) when issue numbers are known.

## Template

```markdown
## Summary

<1-3 sentences: what this PR accomplishes and why>

## Changes made

- <specific change>
- <specific change>

## Testing performed

- [ ] <command or manual step>
- [ ] <command or manual step>

## Screenshots

<!-- Include only for UI changes; otherwise omit this section -->

| Before | After |
|--------|-------|
| <!-- screenshot or N/A --> | <!-- screenshot or N/A --> |

## Breaking changes

<!-- None, or describe impact and migration steps -->

## Related issues

<!-- Closes #123 / Relates to #456 — omit if none -->
```

## Guidelines

- Keep the summary scannable; bullets over long paragraphs.
- Testing section must reflect reality — do not claim tests passed if they were not run.
- Omit empty sections (e.g. skip Screenshots for backend-only PRs).
- Align scope description with Conventional Commit style used on the branch.
