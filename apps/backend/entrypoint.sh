#!/bin/bash
set -euo pipefail

echo "[entrypoint] waiting for postgres..."
until pg_isready -h "${POSTGRES_HOST:-postgres}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-devtoolbox}"; do
  sleep 1
done
echo "[entrypoint] postgres is ready"

echo "[entrypoint] running migrations..."
alembic upgrade head

echo "[entrypoint] starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${BACKEND_PORT:-8000}"
