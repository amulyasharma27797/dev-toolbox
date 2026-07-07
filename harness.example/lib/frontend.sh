# Harness — Frontend lifecycle (Vite dev server)

harness_frontend_rebuild() {
  local fe_dir="$HARNESS_REPO_ROOT/apps/frontend"
  if [[ ! -d "$fe_dir" ]]; then
    harness_err "frontend not scaffolded yet: $fe_dir"
    return 1
  fi

  harness_require_cmd npm
  harness_log "rebuilding frontend dependencies"
  (
    cd "$fe_dir"
    if [[ "${FE_INSTALL_ON_REBUILD:-true}" == "true" ]]; then
      rm -rf node_modules
      npm install
    else
      npm install
    fi
  )
}

harness_frontend_up() {
  harness_load_env_files "$(cat "$HARNESS_ACTIVE_PRESET_FILE")"
  local fe_dir="$HARNESS_REPO_ROOT/apps/frontend"
  if [[ ! -d "$fe_dir" ]] || [[ ! -f "$fe_dir/package.json" ]]; then
    harness_err "frontend not scaffolded yet: $fe_dir"
    return 1
  fi

  if harness_is_running frontend; then
    harness_log "frontend already running (pid $(cat "$(harness_pid_file frontend)"))"
    return 0
  fi

  if [[ ! -d "$fe_dir/node_modules" ]]; then
    harness_frontend_rebuild
  fi

  local host="${FRONTEND_HOST:-localhost}"
  local port="${FRONTEND_PORT:-5173}"
  local strict_flag=""
  if [[ "${FE_STRICT_PORT:-false}" == "true" ]]; then
    strict_flag="--strictPort"
  fi

  harness_log "starting frontend (Vite) at http://${host}:${port}"
  (
    cd "$fe_dir"
    export VITE_API_BASE_URL="${VITE_API_BASE_URL:-http://localhost:8000/api/v1}"
    export VITE_DEV_API_PROXY="http://localhost:${BACKEND_PORT:-8000}"
    nohup npm run dev -- --host "$host" --port "$port" $strict_flag \
      >"$HARNESS_LOG_DIR/frontend.log" 2>&1 &
    echo $! >"$HARNESS_PID_DIR/frontend.pid"
  )
  harness_log "frontend logs: $HARNESS_LOG_DIR/frontend.log"
}

harness_frontend_down() {
  harness_stop_process frontend
  # Vite may spawn child processes; best-effort cleanup on the port
  local port="${FRONTEND_PORT:-5173}"
  if command -v lsof >/dev/null 2>&1; then
    local pids
    pids="$(lsof -ti :"$port" 2>/dev/null || true)"
    if [[ -n "$pids" ]]; then
      harness_log "freeing port $port"
      kill $pids 2>/dev/null || true
    fi
  fi
}

harness_frontend_restart() {
  harness_frontend_down
  sleep 1
  harness_frontend_up
}

harness_frontend_logs() {
  tail -f "$HARNESS_LOG_DIR/frontend.log"
}

# Dedicated FE lifecycle subcommands for ./harness fe <action>
harness_fe_cmd() {
  local action="${1:-status}"
  case "$action" in
    start) harness_frontend_up ;;
    stop) harness_frontend_down ;;
    restart) harness_frontend_restart ;;
    rebuild)
      harness_frontend_down
      harness_frontend_rebuild
      harness_frontend_up
      ;;
    logs) harness_frontend_logs ;;
    status)
      if harness_is_running frontend; then
        harness_log "frontend running (pid $(cat "$(harness_pid_file frontend)"))"
      else
        harness_log "frontend stopped"
      fi
      ;;
    *)
      harness_err "unknown fe action: $action (start|stop|restart|rebuild|logs|status)"
      return 1
      ;;
  esac
}
