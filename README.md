# Dev Toolbox

A production-ready developer utilities monorepo with authentication, persistent sessions, and tool execution history.

## Features

- **Authentication** — Register, login, logout, and profile (`/me`) with JWT access tokens and DB-backed refresh sessions
- **Developer tools**
  - JSON Formatter (format / minify / validate)
  - JWT Decoder
  - Base64 Encode / Decode
  - Regex Tester
  - UUID v4 Generator (single or batch)
- **History** — Paginated tool execution history per user
- **UI** — Responsive layout, sidebar navigation, dark mode

## Tech stack

| Layer    | Technology |
|----------|------------|
| Frontend | React, Vite, TypeScript, Tailwind CSS, shadcn/ui, React Router, TanStack Query |
| Backend  | Python, FastAPI, SQLAlchemy, Alembic, Pydantic |
| Database | PostgreSQL |
| Infra    | Docker Compose |

## Project structure

```text
dev-toolbox/
├── apps/
│   ├── frontend/          # React + Vite app
│   └── backend/           # FastAPI app
├── docker/
│   └── postgres/          # DB init scripts
├── .cursor/
│   ├── rules/             # Cursor AI project rules
│   └── skills/            # Commit, PR, review, refactor skills
├── docker-compose.yml     # Postgres + backend + frontend
├── harness.example/       # Committed harness template (install → ./harness)
├── .harness/              # Gitignored — PIDs, logs, local presets
├── .env.example           # Environment variable template
└── README.md
```

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose v2
- Optional local development:
  - Node.js 20+
  - Python 3.12+
  - npm or pnpm

## Quick start

```bash
cp .env.example .env
# Edit .env — set POSTGRES_PASSWORD and JWT_SECRET

docker compose up --build
```

If port `5432` is already in use, set `POSTGRES_PORT=5433` in `.env` and update `DATABASE_URL` accordingly.

| Service  | URL |
|----------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000/api/v1 |
| Swagger docs | http://localhost:8000/docs |

## Environment variables

Copy [`.env.example`](.env.example) to `.env` and configure:

| Variable | Description |
|----------|-------------|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `DATABASE_URL` | SQLAlchemy connection string |
| `JWT_SECRET` | Signing key for access tokens |
| `JWT_ACCESS_EXPIRE_MINUTES` | Access token TTL (default: 15) |
| `JWT_REFRESH_EXPIRE_DAYS` | Refresh session TTL (default: 7) |
| `CORS_ORIGINS` | Allowed frontend origins |
| `VITE_API_BASE_URL` | Frontend API base path |

Never commit `.env` or secrets to the repository.

## Local development with harness (recommended)

**Harness** runs backend, frontend, and Postgres together for local integration testing.

The root `./harness` command is **gitignored** (local infra). Install once from the committed template:

```bash
./harness.example/install.sh
cp .env.example .env   # if not already done

./harness up                    # start postgres + BE + FE
./harness status                # check running services
./harness smoke                 # HTTP health checks
./harness fe restart            # frontend lifecycle
./harness rebuild all           # reinstall deps and restart
./harness down                  # stop everything
```

### Presets

| Preset | Use case |
|--------|----------|
| `default` | Day-to-day dev — native BE/FE, Docker Postgres, smoke on up |
| `rebuild` | Clean dependency reinstall before start |
| `fe-hot` | Frontend-focused work — strict Vite port |

```bash
./harness preset list
./harness preset use fe-hot
./harness up --preset rebuild
```

Local overrides live in `.harness/presets/` (gitignored). See [harness.example/README.md](harness.example/README.md).

| Service (harness default) | URL |
|---------------------------|-----|
| Frontend (Vite) | http://localhost:5173 |
| Backend API | http://localhost:8000/api/v1 |
| Swagger | http://localhost:8000/docs |

## Local development (manual)

### Database only

```bash
docker compose up postgres -d
```

### Backend only

```bash
cd apps/backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend only

```bash
cd apps/frontend
npm install
npm run dev
```

## API overview

Base path: `/api/v1`

| Group | Endpoints |
|-------|-----------|
| Auth | `POST /auth/register`, `/login`, `/logout`, `/refresh` · `GET /me` |
| Tools | `POST /tools/json`, `/tools/jwt/decode`, `/tools/base64`, `/tools/regex`, `/tools/uuid` |
| History | `GET /history`, `GET /history/{id}`, `DELETE /history`, `DELETE /history/{id}` |

All responses use a consistent envelope: `{ success, data, error, meta }`.

## Testing

### Lint (required before commit/push)

```bash
./scripts/install-git-hooks.sh   # once per clone
./scripts/lint.sh                # full check
./scripts/lint-staged.sh         # staged files only
```

| Tool | Scope | Fix |
|------|-------|-----|
| Ruff | `apps/backend/**/*.py` | `cd apps/backend && ruff check --fix . && ruff format .` |
| ESLint | `apps/frontend/**/*.{ts,tsx}` | `cd apps/frontend && npm run lint:fix` |

Git hooks run lint automatically: **pre-commit** (staged), **pre-push** (full).

### Backend tests

```bash
cd apps/backend
pytest
pytest --cov=app --cov-report=term-missing
```

### Frontend

```bash
cd apps/frontend
npm run test:ci
```

## Implementation phases

Development follows a phased plan. **Each phase must pass thorough verification before the next begins:**

1. `./scripts/lint.sh`
2. Phase automated tests (`pytest` / `npm run test:ci`)
3. `./harness smoke` + manual exploratory testing
4. Regression check on prior phases

| Phase | Focus |
|-------|-------|
| 1 | Monorepo and Docker |
| 2 | Backend and database |
| 3 | Authentication |
| 4 | Frontend shell |
| 5 | Developer tools |
| 6 | History |
| 7 | Polish, testing, and CI |

See `.cursor/skills/phase-verification/` for the full checklist.

## Git workflow

- Branch naming: `cursor/<ticket>-<summary>`
- Commits: [Conventional Commits](https://www.conventionalcommits.org/) — see `.cursor/skills/git-commit-messages/`
- Do not push directly to `main`

## Cursor rules and skills

This repo includes Cursor configuration under `.cursor/`:

- **Rules** — architecture, API, security, testing, and Docker conventions
- **Skills** — commit messages, PR descriptions, code review, refactoring, code generation

## License

TBD
