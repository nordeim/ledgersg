#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# z-dev-sandbox.sh — one entry point for the dev-sandbox compose stack.
#
#   ./z-dev-sandbox.sh up        build --no-cache, then `up -d --wait`, then ps
#   ./z-dev-sandbox.sh build     build only (--no-cache)
#   ./z-dev-sandbox.sh down      `down -v`   (DELETES the named volumes; -v implied)
#   ./z-dev-sandbox.sh stop      `stop`
#   ./z-dev-sandbox.sh start     `start`
#   ./z-dev-sandbox.sh restart   `restart`
#   ./z-dev-sandbox.sh ps        container table (running + stopped)
#   ./z-dev-sandbox.sh logs [-f] [service...]
#
# Environment comes from ./z-dev-sandbox.env (same directory as this script),
# so there is no `sudo env VAR=... \` chain to mangle.  The script re-executes
# itself under sudo when it is not already root.
# ---------------------------------------------------------------------------
set -euo pipefail

SCRIPT_PATH="$(readlink -f -- "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname -- "$SCRIPT_PATH")"
ENV_FILE="$SCRIPT_DIR/z-dev-sandbox.env"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose-z-dev-sandbox.yml"
BUILD_LOG="$SCRIPT_DIR/z-dev-sandbox-build.log"
UP_LOG="$SCRIPT_DIR/z-dev-sandbox-up.log"
NAME_FILTER="z_sandbox"

log()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }

# --- root? (docker needs it on this box) -----------------------------------
# Done BEFORE loading the env file, so the secrets are read by root directly
# instead of being passed through `sudo env`.
if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
  log "docker needs root — re-running this script with sudo"
  exec sudo -- bash "$SCRIPT_PATH" "$@"
fi

cd "$SCRIPT_DIR"

[[ -f "$ENV_FILE"     ]] || die "missing env file:     $ENV_FILE"
[[ -f "$COMPOSE_FILE" ]] || die "missing compose file: $COMPOSE_FILE"

# --- load env ---------------------------------------------------------------
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

compose() { docker compose -f "$COMPOSE_FILE" "$@"; }

missing=()
for v in Z_SANDBOX_SECRET_KEY Z_SANDBOX_DB_PASSWORD Z_SANDBOX_APP_PASSWORD \
         Z_SANDBOX_REDIS_PASSWORD NEXT_PUBLIC_API_URL Z_SANDBOX_CORS_ORIGINS \
         Z_SANDBOX_SESSION_HINT_DOMAIN; do
  [[ -n "${!v:-}" ]] || missing+=("$v")
done
(( ${#missing[@]} == 0 )) || warn "not set in ${ENV_FILE}: ${missing[*]}"

# --- actions ----------------------------------------------------------------
do_build() {
  log "building images (--no-cache) … full log: $BUILD_LOG"
  local rc=0
  compose build --no-cache >"$BUILD_LOG" 2>&1 || rc=$?

  # same 4-line summary as the original one-liner
  grep -E 'writing image|naming to|ERROR|CANCELED' "$BUILD_LOG" | tail -4 || true

  if (( rc != 0 )); then
    warn "build FAILED (exit $rc) — last 40 lines of $BUILD_LOG:"
    tail -40 "$BUILD_LOG" >&2
    return "$rc"
  fi
  log "build OK"
}

do_up() {
  log "starting stack (up -d --wait) … full log: $UP_LOG"
  local rc=0
  compose up -d --wait >"$UP_LOG" 2>&1 || rc=$?

  tail -5 "$UP_LOG" || true

  if (( rc != 0 )); then
    warn "up FAILED (exit $rc) — last 40 lines of $UP_LOG:"
    tail -40 "$UP_LOG" >&2
    return "$rc"
  fi
  log "stack is up and healthy"
}

do_ps() {
  echo
  docker ps -a --filter "name=$NAME_FILTER" \
    --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
}

usage() {
  sed -n '3,16p' "$SCRIPT_PATH" | sed 's/^# \{0,1\}//'
  exit "${1:-1}"
}

# --- dispatch ---------------------------------------------------------------
cmd="${1:-}"
shift || true

case "$cmd" in
  up)
    do_build || exit $?
    do_up    || exit $?
    do_ps
    ;;
  build)   do_build ;;
  down)
    log "docker compose down -v  (this DELETES the stack's named volumes)"
    # -v is already included; drop it if the caller passes it again
    extra=()
    for a in "$@"; do
      [[ "$a" == "-v" || "$a" == "--volumes" ]] || extra+=("$a")
    done
    compose down -v ${extra[@]+"${extra[@]}"}
    ;;
  stop)    compose stop "$@" ;;
  start)   compose start "$@" ;;
  restart) compose restart "$@" ;;
  ps)      do_ps ;;
  logs)    compose logs -f --tail=100 "$@" ;;
  -h|--help|help) usage 0 ;;
  *) usage 1 ;;
esac
