# Harness — shared helpers for Dev Toolbox local development

set -euo pipefail

harness_resolve_paths() {
  local script_path="${BASH_SOURCE[1]:-${BASH_SOURCE[0]}}"
  while [[ -L "$script_path" ]]; do
    script_path="$(readlink -f "$script_path")"
  done
  local script_dir
  script_dir="$(cd "$(dirname "$script_path")" && pwd)"

  if [[ "$(basename "$script_dir")" == "harness.example" ]]; then
    HARNESS_REPO_ROOT="$(dirname "$script_dir")"
    HARNESS_LIB_DIR="$script_dir/lib"
    HARNESS_TEMPLATE_DIR="$script_dir"
  else
    HARNESS_REPO_ROOT="$script_dir"
    HARNESS_LIB_DIR="$HARNESS_REPO_ROOT/harness.example/lib"
    HARNESS_TEMPLATE_DIR="$HARNESS_REPO_ROOT/harness.example"
  fi

  HARNESS_STATE_DIR="$HARNESS_REPO_ROOT/.harness"
  HARNESS_PRESETS_DIR="$HARNESS_STATE_DIR/presets"
  HARNESS_PID_DIR="$HARNESS_STATE_DIR/pids"
  HARNESS_LOG_DIR="$HARNESS_STATE_DIR/logs"
  HARNESS_ACTIVE_PRESET_FILE="$HARNESS_STATE_DIR/active-preset"
}

harness_init_dirs() {
  mkdir -p "$HARNESS_PRESETS_DIR" "$HARNESS_PID_DIR" "$HARNESS_LOG_DIR"
  if [[ ! -f "$HARNESS_ACTIVE_PRESET_FILE" ]]; then
    echo "default" >"$HARNESS_ACTIVE_PRESET_FILE"
  fi
  # Seed local presets from template (never overwrite existing local copies)
  for preset in "$HARNESS_TEMPLATE_DIR/presets/"*.env; do
    [[ -f "$preset" ]] || continue
    local name
    name="$(basename "$preset")"
    [[ -f "$HARNESS_PRESETS_DIR/$name" ]] || cp "$preset" "$HARNESS_PRESETS_DIR/$name"
  done
}

harness_load_env_files() {
  # Repo .env first, then harness preset
  if [[ -f "$HARNESS_REPO_ROOT/.env" ]]; then
    set -a
    # shellcheck disable=SC1091
    source "$HARNESS_REPO_ROOT/.env"
    set +a
  fi

  local preset_name="${1:-$(cat "$HARNESS_ACTIVE_PRESET_FILE")}"
  local preset_file="$HARNESS_PRESETS_DIR/${preset_name}.env"
  if [[ ! -f "$preset_file" ]]; then
    preset_file="$HARNESS_TEMPLATE_DIR/presets/${preset_name}.env"
  fi
  if [[ ! -f "$preset_file" ]]; then
    echo "error: preset not found: $preset_name" >&2
    exit 1
  fi
  set -a
  # shellcheck disable=SC1090
  source "$preset_file"
  set +a
  export PRESET_NAME="$preset_name"
}

harness_log() {
  echo "[harness] $*"
}

harness_err() {
  echo "[harness] error: $*" >&2
}

harness_pid_file() {
  echo "$HARNESS_PID_DIR/$1.pid"
}

harness_is_running() {
  local name="$1"
  local pf
  pf="$(harness_pid_file "$name")"
  [[ -f "$pf" ]] || return 1
  local pid
  pid="$(cat "$pf")"
  kill -0 "$pid" 2>/dev/null
}

harness_write_pid() {
  local name="$1"
  local pid="$2"
  echo "$pid" >"$(harness_pid_file "$name")"
}

harness_remove_pid() {
  local name="$1"
  rm -f "$(harness_pid_file "$name")"
}

harness_stop_process() {
  local name="$1"
  local pf
  pf="$(harness_pid_file "$name")"
  if [[ ! -f "$pf" ]]; then
    return 0
  fi
  local pid
  pid="$(cat "$pf")"
  if kill -0 "$pid" 2>/dev/null; then
    harness_log "stopping $name (pid $pid)"
    kill "$pid" 2>/dev/null || true
    sleep 1
    kill -0 "$pid" 2>/dev/null && kill -9 "$pid" 2>/dev/null || true
  fi
  rm -f "$pf"
}

harness_wait_http() {
  local url="$1"
  local timeout="${2:-30}"
  local elapsed=0
  while (( elapsed < timeout )); do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
    elapsed=$((elapsed + 1))
  done
  return 1
}

harness_require_cmd() {
  local cmd="$1"
  command -v "$cmd" >/dev/null 2>&1 || {
    harness_err "required command not found: $cmd"
    exit 1
  }
}

harness_ensure_env() {
  if [[ ! -f "$HARNESS_REPO_ROOT/.env" ]]; then
    if [[ -f "$HARNESS_REPO_ROOT/.env.example" ]]; then
      harness_log "creating .env from .env.example"
      cp "$HARNESS_REPO_ROOT/.env.example" "$HARNESS_REPO_ROOT/.env"
      harness_log "review $HARNESS_REPO_ROOT/.env before production use"
    else
      harness_err "missing .env — copy .env.example to .env"
      exit 1
    fi
  fi
}
