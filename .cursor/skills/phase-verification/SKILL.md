---
name: phase-verification
description: Run thorough phase completion testing before marking a phase done or starting the next phase. Use when completing a phase, signing off implementation, or before merging phase work.
---

# Phase Verification

**No phase is complete until the application is tested thoroughly.**

## Universal gate (every phase)

Run in order; all must pass before proceeding:

```bash
./scripts/lint.sh
# phase-specific pytest / vitest (see plan)
./harness smoke          # when stack is runnable
```

Then:

1. **Manual exploratory** — walk through new features in browser and Swagger
2. **Regression** — spot-check prior-phase features still work
3. **Docker** — `docker compose up --build` when phase includes services
4. **Document** — record test results in PR description (Testing performed section)

## Phase-specific commands

| Phase | Automated | Manual focus |
|-------|-----------|--------------|
| 1 | `pytest tests/test_health.py` | Containers, `/health`, `./harness up` |
| 2 | `pytest` | `/docs`, migrations, API envelope |
| 3 | `pytest tests/unit/test_security.py tests/integration/test_auth.py` | Full auth flow curl + Swagger |
| 4 | `npm run test:ci` | Login/register/logout UI, dark mode, mobile |
| 5 | `pytest` (tools) + `npm run test:ci` | All 5 tools valid + invalid input |
| 6 | `pytest tests/integration/test_history.py` | History CRUD, pagination, dashboard |
| 7 | lint + full pytest --cov + test:ci + build | Fresh-clone Docker, end-to-end journey |

## On failure

Do not start the next phase. Fix issues, re-run the full gate from lint.

## PR sign-off template

```markdown
## Phase N verification

- [ ] `./scripts/lint.sh`
- [ ] Automated tests (list commands run)
- [ ] `./harness smoke`
- [ ] Manual testing (what was exercised)
- [ ] Regression (prior phases checked)
- [ ] `docker compose up --build` (if applicable)
```
