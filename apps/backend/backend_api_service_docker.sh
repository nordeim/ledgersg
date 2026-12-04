#!/bin/bash

# ============================================================================
# LedgerSG Backend Contained-Stack Orchestrator (Docker Compose)
# ============================================================================
# Purpose : boot, verify and manage the CONTAINED backend environment —
#           PostgreSQL (ledgersg_dev + test_ledgersg_dev) + Redis + the
#           Django API + the celery serving pair (worker + beat, P94),
#           per apps/backend/docker-compose.yml — for AI agents and
#           operators that interact with the API directly (the frontend
#           apps/web is deliberately excluded).
# Version : 2.1.0 (P94 — the P93 rewrite made this file the compose
#           wrapper it was named to be [the v1.0.0 file managed a
#           bare-metal /opt/venv service without invoking docker once];
#           P94 adds reinit [the down -v footgun made deliberate], db
#           [the psql exec the docs teach], and env-overridable smoke
#           credentials. The non-Docker serving path remains
#           docs/DEPLOYMENT.md §12.1 systemd/gunicorn.)
# Last Updated: 2026-12-04
# ============================================================================

set -euo pipefail  # Exit on error, undefined variables, and pipe failures

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_NAME="$(basename "$0")"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose.yml"
HEALTH_CHECK="$SCRIPT_DIR/tests/check_docker_health.py"
API_URL="http://127.0.0.1:8000/api/v1/health/"
SMOKE_LOGIN_URL="http://127.0.0.1:8000/api/v1/auth/login/"
# P94: the smoke credentials are ENV-OVERRIDABLE with the canonical demo
# defaults (the bootstrap substrate; see scripts/bootstrap_demo_substrate.py)
# — a container stack seeded with different credentials needs no script
# edit. The smoke test is decisive: a 401 here means the substrate is
# not seeded (or the override is wrong).
SMOKE_EMAIL="${SMOKE_EMAIL:-demo@ledgersg.sg}"
SMOKE_PASSWORD="${SMOKE_PASSWORD:-demo1234pass}"
SMOKE_LOGIN_BODY="$(printf '{"email":"%s","password":"%s"}' "$SMOKE_EMAIL" "$SMOKE_PASSWORD")"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m'

log_info()    { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error()   { echo -e "${RED}[ERROR]${NC} $1"; }
log_header()  { echo -e "${PURPLE}============================================${NC}"; echo -e "${PURPLE}$1${NC}"; echo -e "${PURPLE}============================================${NC}"; }

# ============================================================================
# P93 EXIT CONTRACT: 0 ok · 1 failed · 2 skipped (no docker daemon)
# The same contract tests/check_docker_health.py carries — a daemonless
# environment is NOT a failure, but it is also not a pass.
# ============================================================================

require_daemon() {
    if ! docker info >/dev/null 2>&1; then
        log_warning "SKIP — no docker daemon available; the contained stack cannot be managed here"
        exit 2
    fi
    if ! docker compose version >/dev/null 2>&1; then
        log_error "docker compose (v2 plugin) is required — install docker-compose-plugin"
        exit 1
    fi
}

compose_cmd() {
    docker compose -f "$COMPOSE_FILE" "$@"
}

# ============================================================================
# SERVICE COMMANDS
# ============================================================================

stack_up() {
    require_daemon
    log_header "BOOTING THE CONTAINED BACKEND STACK"
    log_info "compose file: $COMPOSE_FILE"
    log_info "services: db (ledgersg_dev + test_ledgersg_dev) · redis · api · celery"
    compose_cmd up -d --wait
    log_success "the stack is up and healthy"
    log_info "API:        http://127.0.0.1:8000/api/v1/"
    log_info "Health:     $API_URL"
    log_info "PostgreSQL: localhost:5432 (ledgersg / ledgersg_secret_to_change)"
    log_info "Redis:      localhost:6379"
    log_info "Verify with: $SCRIPT_NAME health ; $SCRIPT_NAME smoke"
}

stack_down() {
    require_daemon
    log_header "STOPPING THE CONTAINED BACKEND STACK"
    compose_cmd down
    log_success "the stack is down (volumes kept — a full re-provision is: $SCRIPT_NAME reinit)"
}

# P94: the documented re-provision footgun (down -v destroys the data
# volumes and the initdb hook re-lands the schema on the next boot) made
# DELIBERATE — one named command instead of a raw compose invocation an
# agent must know to type.
stack_reinit() {
    require_daemon
    log_header "RE-PROVISIONING THE CONTAINED BACKEND STACK (down -v + up)"
    log_warning "this DESTROYS the postgres_data/redis_data volumes — the initdb hook re-lands the schema on boot"
    compose_cmd down -v
    compose_cmd up -d --wait
    log_success "the stack is re-provisioned from database_schema.sql (both dev databases)"
    log_info "Verify with: $SCRIPT_NAME health ; $SCRIPT_NAME smoke"
}

# P94: the database interaction path the docs teach, as a command.
stack_db() {
    require_daemon
    local database="${1:-ledgersg_dev}"
    log_info "psql into ledgersg_db — database: $database (Ctrl-D to exit)"
    docker exec -it ledgersg_db psql -U ledgersg -d "$database"
}

stack_restart() {
    require_daemon
    log_header "RESTARTING THE CONTAINED BACKEND STACK"
    compose_cmd restart
    log_success "the stack restarted (waiting for health...)"
    sleep 3
    run_health || true
}

stack_status() {
    require_daemon
    log_header "CONTAINED BACKEND STACK STATUS"
    compose_cmd ps
    echo ""
    run_health || true
}

stack_logs() {
    require_daemon
    local service="${1:-}"
    local lines="${2:-50}"
    if [[ -n "$service" ]]; then
        compose_cmd logs --tail "$lines" "$service"
    else
        compose_cmd logs --tail "$lines"
    fi
}

run_health() {
    require_daemon
    log_header "CONTAINED BACKEND STACK HEALTH"
    local python_bin="python3"
    if [[ -x "$SCRIPT_DIR/.venv/bin/python" ]]; then
        python_bin="$SCRIPT_DIR/.venv/bin/python"
    fi
    "$python_bin" "$HEALTH_CHECK"
}

run_smoke() {
    require_daemon
    log_header "CONTAINED BACKEND STACK SMOKE TEST"
    local health_code
    health_code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL" || echo "000")
    if [[ "$health_code" != "200" ]]; then
        log_error "health endpoint: $health_code (expected 200) — see: $SCRIPT_NAME logs api"
        exit 1
    fi
    log_success "health endpoint: 200"
    local login_code
    login_code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$SMOKE_LOGIN_URL" \
        -H "Content-Type: application/json" -d "$SMOKE_LOGIN_BODY" || echo "000")
    if [[ "$login_code" != "200" ]]; then
        log_error "login roundtrip: $login_code (expected 200)"
        log_warning "the demo substrate may not be seeded inside the container — the stack itself is healthy (exit 1 keeps the smoke decisive)"
        exit 1
    fi
    log_success "login roundtrip: 200 — an agent can interact with the API end-to-end"
}

show_help() {
    cat << EOF
LedgerSG Backend Contained-Stack Orchestrator (Docker Compose) — v2.1.0

USAGE:
    $SCRIPT_NAME [COMMAND]

COMMANDS:
    up                Boot the stack (db + redis + api + celery worker + beat), --wait for health
    down              Stop the stack (volumes kept)
    reinit            DESTROY the volumes and re-provision from database_schema.sql (down -v + up --wait)
    db [DATABASE]     psql into ledgersg_db (default: ledgersg_dev; test_ledgersg_dev for the suite's DB)
    restart           Restart the services
    status            docker compose ps + the health check
    logs [SVC] [N]    Tail logs (default: all services, 50 lines)
    health            tests/check_docker_health.py — all five services (exit 0/1/2)
    smoke             health 200 + a login roundtrip (SMOKE_EMAIL/SMOKE_PASSWORD override the demo credentials)
    help              This help message

CONTAINED SERVICES (frontend apps/web excluded — run it natively per DEPLOYMENT.md §9):
    db      postgres:16-alpine   ledgersg_dev + test_ledgersg_dev (the SQL-First
                                 schema loads via the initdb hook, BOTH databases)
    redis   redis:7-alpine       cache + the celery queue
    api     built Dockerfile     Django on :8000 (manage.py check first — never migrate)
    celery  built Dockerfile     the task worker
    beat    built Dockerfile     the DatabaseScheduler (the serving pair's other half, P94)

EXIT CONTRACT (health/smoke):
    0 ok · 1 failed · 2 skipped (no docker daemon — not a failure, not a pass)

EXAMPLES (the AI-agent path):
    $SCRIPT_NAME up
    $SCRIPT_NAME health && $SCRIPT_NAME smoke
    $SCRIPT_NAME logs api 100
    $SCRIPT_NAME db test_ledgersg_dev        # inspect the suite's database
    $SCRIPT_NAME reinit                      # re-provision from the schema (DESTROYS data)
    $SCRIPT_NAME down

FILES:
    Compose:      $COMPOSE_FILE
    Health check: $HEALTH_CHECK
    Schema init:  $SCRIPT_DIR/database_schema.sql (01) + docker-initdb/02-test-db.sh (the test DB)

EOF
}

# ============================================================================
# MAIN SCRIPT LOGIC
# ============================================================================

case "${1:-}" in
    up)      stack_up ;;
    down)    stack_down ;;
    reinit)  stack_reinit ;;
    db)      shift; stack_db "${1:-}" ;;
    restart) stack_restart ;;
    status)  stack_status ;;
    logs)    stack_logs "${2:-}" "${3:-50}" ;;
    health)  run_health ;;
    smoke)   run_smoke ;;
    help|--help|-h) show_help ;;
    "")
        log_error "No command specified"
        echo ""
        show_help
        exit 1
        ;;
    *)
        log_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
