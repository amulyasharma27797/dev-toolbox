# Harness — Backend lifecycle (native Python / uvicorn)

harness_backend_venv() {
  echo "$HARNESS_REPO_ROOT/apps/backend/.venv"
}

harness_backend_rebuild() {
  local be_dir="$HARNESS_REPO_ROOT/apps/backend"
  if [[ ! -d "$be_dir" ]]; then
    harness_err "backend not scaffolded yet: $be_dir"
    return 1
  fi

  harness_require_cmd python3
  harness_log "rebuilding backend virtualenv and dependencies"
  (
    cd "$be_dir"
    python3 -m venv .venv
    # shellcheck disable=SC1091
    source .venv/bin/activate
    pip install --upgrade pip
    if [[ -f requirements.txt ]]; then
      pip install -r requirements.txt
    fi
    if [[ -f requirements-dev.txt ]]; then
      pip install -r requirements-dev.txt
    fi
    if command -v alembic >/dev/null 2>&1 && [[ -f alembic.ini ]]; then
      export DATABASE_URL="${DATABASE_URL:-postgresql://devtoolbox:change_me_in_production@localhost:5432/devtoolbox}"
      alembic upgrade head || harness_log "alembic upgrade skipped or failed (app may not be ready)"
    fi
  )
}

harness_backend_up() {
  harness_load_env_files "$(cat "$HARNESS_ACTIVE_PRESET_FILE")"
  local be_dir="$HARNESS_REPO_ROOT/apps/backend"
  if [[ ! -d "$be_dir" ]]; then
    harness_err "backend not scaffolded yet: $be_dir"
    return 1
  fi

  if harness_is_running backend; then
    harness_log "backend already running (pid $(cat "$(harness_pid_file backend)"))"
    return 0
  fi

  local venv
  venv="$(harness_backend_venv)"
  if [[ ! -d "$venv" ]]; then
    harness_backend_rebuild
  fi

  harness_log "starting backend on port ${BACKEND_PORT:-8000}"
  (
    cd "$be_dir"
    # shellcheck disable=SC1091
    source .venv/bin/activate
    export DATABASE_URL="${DATABASE_URL:-postgresql://devtoolbox:change_me_in_production@localhost:5432/devtoolbox}"
    export JWT_SECRET="${JWT_SECRET:-dev-secret-change-me}"
    export CORS_ORIGINS="${CORS_ORIGINS:-http://localhost:5173}"
    nohup uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT:-8000}" \
      >"$HARNESS_LOG_DIR/backend.log" 2>&1 &
    echo $! >"$HARNESS_PID_DIR/backend.pid"
  )
  harness_log "backend logs: $HARNESS_LOG_DIR/backend.log"
}

harness_backend_down() {
  harness_stop_process backend
}

harness_backend_restart() {
  harness_backend_down
  harness_backend_up
}

harness_backend_logs() {
  tail -f "$HARNESS_LOG_DIR/backend.log"
}
