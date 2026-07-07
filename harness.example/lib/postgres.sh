# Harness — Postgres lifecycle (Docker Compose)

harness_postgres_up() {
  harness_require_cmd docker
  harness_ensure_env
  harness_load_env_files "${PRESET_NAME:-}"

  if [[ "${POSTGRES_MODE:-docker}" != "docker" ]]; then
    harness_log "postgres mode is ${POSTGRES_MODE:-off}, skipping"
    return 0
  fi

  harness_log "starting postgres (docker compose)"
  (
    cd "$HARNESS_REPO_ROOT"
    docker compose up postgres -d
  )

  harness_log "waiting for postgres healthcheck"
  local elapsed=0
  while (( elapsed < 60 )); do
    if docker compose -f "$HARNESS_REPO_ROOT/docker-compose.yml" ps postgres 2>/dev/null | grep -q healthy; then
      harness_log "postgres is healthy"
      return 0
    fi
    sleep 2
    elapsed=$((elapsed + 2))
  done
  harness_err "postgres did not become healthy in time"
  return 1
}

harness_postgres_down() {
  if [[ "${POSTGRES_MODE:-docker}" != "docker" ]]; then
    return 0
  fi
  harness_log "stopping postgres"
  (
    cd "$HARNESS_REPO_ROOT"
    docker compose stop postgres
  )
}

harness_postgres_logs() {
  (
    cd "$HARNESS_REPO_ROOT"
    docker compose logs -f postgres
  )
}
