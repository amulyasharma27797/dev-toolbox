# Harness — Smoke tests for local stack

harness_smoke_run() {
  harness_load_env_files "${PRESET_NAME:-}"
  local timeout="${SMOKE_TIMEOUT_SEC:-60}"
  local failed=0

  harness_log "running smoke tests (timeout ${timeout}s per check)"

  if [[ -n "${SMOKE_BACKEND_URL:-}" ]]; then
    harness_log "checking backend: $SMOKE_BACKEND_URL"
    if harness_wait_http "$SMOKE_BACKEND_URL" "$timeout"; then
      harness_log "  OK backend health"
    else
      harness_err "  FAIL backend health: $SMOKE_BACKEND_URL"
      failed=1
    fi
  fi

  if [[ -n "${SMOKE_API_URL:-}" ]]; then
    harness_log "checking API: $SMOKE_API_URL"
    if harness_wait_http "$SMOKE_API_URL" "$timeout"; then
      harness_log "  OK API health"
    else
      harness_err "  FAIL API health: $SMOKE_API_URL (may not exist until Phase 1 backend)"
      failed=1
    fi
  fi

  if [[ -n "${SMOKE_FRONTEND_URL:-}" ]]; then
    harness_log "checking frontend: $SMOKE_FRONTEND_URL"
    if harness_wait_http "$SMOKE_FRONTEND_URL" "$timeout"; then
      harness_log "  OK frontend"
    else
      harness_err "  FAIL frontend: $SMOKE_FRONTEND_URL"
      failed=1
    fi
  fi

  if [[ "$failed" -eq 0 ]]; then
    harness_log "smoke tests passed"
    return 0
  fi
  harness_err "smoke tests failed"
  return 1
}
