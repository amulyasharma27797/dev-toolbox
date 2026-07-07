# Harness template (committed)

This directory is the **committed template** for local development orchestration.

The repo-root `./harness` command is **gitignored** — each developer installs it locally:

```bash
./harness.example/install.sh
# or
./harness.example/harness install
```

## What harness does

- Starts **Postgres** (Docker Compose), **backend** (uvicorn), and **frontend** (Vite) together
- Manages **presets** for ports, rebuild behavior, and smoke-test URLs
- Runs **smoke tests** after `up` (configurable per preset)
- Provides **frontend lifecycle** commands: `./harness fe restart`, `rebuild`, etc.

## Gitignored local state

```
.harness/
  active-preset      # current preset name
  presets/           # local preset overrides (seeded from harness.example/presets/)
  pids/              # backend + frontend process IDs
  logs/              # backend.log, frontend.log
```

## Presets

| Preset | Description |
|--------|-------------|
| `default` | Native BE + FE, Docker Postgres, smoke on up |
| `rebuild` | Reinstall deps before starting |
| `fe-hot` | Frontend-focused; strict Vite port |

Override any preset by copying to `.harness/presets/<name>.env`.

## Commands

See `./harness help` after install.
