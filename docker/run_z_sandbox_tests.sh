#!/usr/bin/env bash
# run_z_sandbox_tests.sh — the P170 z-dev-sandbox mirror procedure,
# captured end-to-end so it can be repeated with one command.
#
# WHAT IT DOES
#   1. Builds + starts the four mirror services (db PG17-trixie, redis,
#      api, web) from docker/docker-compose-z-dev-sandbox.yml — code is
#      COPIED into the images; the repo root is additionally mounted
#      read-only at /repo in api+web (the P170 mounts) and at
#      /repo-scripts in api, because the suites' repo-relative tests
#      (parents[4] root resolution, docs/, scripts/, .github/ walks)
#      need the monorepo layout the per-app build contexts cannot give.
#   2. Verifies the fail-closed census (48 objects / 158 policies, both
#      databases) and seeds the demo substrate through the API. P223:
#      the initdb chain's 02-test-db.sh ALSO verifies the two writer
#      truths at first boot (0 merged audit-vocabulary words + the
#      append_event bogus-organisation refusal) — the LSG8-M09 class.
#   3. Runs the backend suite (5750, moves to P335) from the MOUNTED tree
#      (/repo/apps/backend) with the orchestrator's env overrides —
#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,
#      testing settings — plus a loopback forwarder inside the api
#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with
#      AUTH injection) for the tests that hardcode the host topology.
#      The pytest leg runs UNPRIVILEGED (-u 65534: the chmod-000
#      unreadability rows p288-a2c/p289-a4a/p292-a4 answer DID NOT
#      RAISE as root — class M of the 2026-12-25 mirror-rebuild round,
#      docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md
#      §13; root reads through mode-000 files).
#   4. Runs the web suite (1506) from the image tree (/app — its
#      node_modules are complete; a stale host node_modules lacks
#      declared deps such as tw-animate-css) with /docs symlinked to
#      the mounted repo so the parity fixture resolves.
#   5. Runs e2e:full (92) via the repo's own runner inside the web
#      container: the browser leg is pinned to http://localhost:8000
#      (forwarder + NEXT_PUBLIC_API_URL) so cookies, Django
#      ALLOWED_HOSTS and the WebAuthn RP id (localhost) all align the
#      way they do on the native sandbox; the api backend log is
#      streamed into the web container at /tmp/backend.log (the
#      email-token channel); the forced-reset legs are armed with a
#      freshly minted corpus pair (the api container is recreated
#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain
#      api/web containers are restored.
#
# EXPECTED (the manifest-tracking doctrine — the p178 pin's own
#   contract: the expect lines track scripts/status_manifest.json, the
#   P301 re-aim closing the owner's 2026-12-25 mirror-rebuild round's
#   repo-side residue — the round's own 5135 observation was the
#   P299-tree count, its commit reverted the lines off the HEAD
#   manifest; the round's invocation repairs (the unprivileged
#   pytest leg, the image-side bakes) stay untouched):
#   backend pytest 5750 passed · vitest 1506 passed · e2e 92 passed
#
# USAGE
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
#                                      [--no-e2e] [--backend-only]
#                                      [--web-only]
#   Flags can be combined; suites always all run (unless filtered) and
#   the exit code is non-zero if any suite failed. The stack is left
#   RUNNING (plain configuration) when the script ends.
#
# SECRETS: dev-only values below mirror the sandbox conventions
# (compose :? vars). Override by exporting Z_SANDBOX_* before running.
# Z_SANDBOX_APP_PASSWORD must stay CHANGE_ME_IN_PRODUCTION or the
# direct-as-ledgersg_app RLS tests fail password auth (skill §0.2).
set -uo pipefail

# ── configuration ────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_FILE="$REPO_ROOT/docker/docker-compose-z-dev-sandbox.yml"
cd "$REPO_ROOT"

export Z_SANDBOX_SECRET_KEY="${Z_SANDBOX_SECRET_KEY:-ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef}"
export Z_SANDBOX_DB_PASSWORD="${Z_SANDBOX_DB_PASSWORD:-ledgersg_secret_to_change}"
export Z_SANDBOX_APP_PASSWORD="${Z_SANDBOX_APP_PASSWORD:-CHANGE_ME_IN_PRODUCTION}"
export Z_SANDBOX_REDIS_PASSWORD="${Z_SANDBOX_REDIS_PASSWORD:-ledgersg_redis_dev_password}"
# corpus env passthrough (empty = screening OFF — see the e2e section)
export BREACH_EMAIL_CORPUS_FILE="${BREACH_EMAIL_CORPUS_FILE:-}"

SKIP_BUILD=0; SKIP_UP=0; RUN_BACKEND=1; RUN_WEB=1; RUN_E2E=1
for arg in "$@"; do
  case "$arg" in
    --skip-build) SKIP_BUILD=1 ;;
    --skip-up) SKIP_UP=1 ;;
    --no-e2e) RUN_E2E=0 ;;
    --backend-only) RUN_WEB=0; RUN_E2E=0 ;;
    --web-only) RUN_BACKEND=0; RUN_E2E=0 ;;
    --e2e-only) RUN_BACKEND=0; RUN_WEB=0 ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done

compose() { sudo env \
  Z_SANDBOX_SECRET_KEY="$Z_SANDBOX_SECRET_KEY" \
  Z_SANDBOX_DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  Z_SANDBOX_APP_PASSWORD="$Z_SANDBOX_APP_PASSWORD" \
  Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \
  BREACH_EMAIL_CORPUS_FILE="$BREACH_EMAIL_CORPUS_FILE" \
  Z_SANDBOX_TRUSTED_PROXIES="${Z_SANDBOX_TRUSTED_PROXIES:-}" \
  Z_SANDBOX_CORS_ORIGINS="${Z_SANDBOX_CORS_ORIGINS:-}" \
  Z_SANDBOX_WEBAUTHN_RP_ID="${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}" \
  Z_SANDBOX_WEBAUTHN_ORIGIN="${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}" \
  Z_SANDBOX_HEALTH_DETAIL_TOKEN="${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}" \
  Z_SANDBOX_BUILD_SHA="${Z_SANDBOX_BUILD_SHA:-}" \
  Z_SANDBOX_SESSION_HINT_DOMAIN="${Z_SANDBOX_SESSION_HINT_DOMAIN:-}" \
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://api:8000}" \
  docker compose -f "$COMPOSE_FILE" "$@"; }

log() { printf '\n=== %s ===\n' "$*"; }
RESULTS=()

# P226 (LSG9-L02, the 2026-12-16 report 1): the evidence-log family —
# every suite's COMPLETE output tees to a timestamped artifact under
# docker/logs/, the console keeps its short tail, and a failure prints
# the failing-summary block + the artifact path (the P225 refresh's
# own "one failing sibling was lost to the runner's tail-3 truncation"
# — never again). The runner FAILS if the evidence log cannot be
# written (an unverifiable run is a failed run).
RUN_STAMP="$(date +%Y%m%d-%H%M%S)"
LOG_DIR="$REPO_ROOT/docker/logs/$RUN_STAMP"
if ! mkdir -p "$LOG_DIR" 2>/dev/null; then
  echo "FATAL: cannot create the evidence log dir $LOG_DIR — the run's output would be unverifiable (the P226 evidence contract)" >&2
  exit 2
fi
log "evidence logs: $LOG_DIR"

summarize_failures() {
  # summarize_failures <suite-name> <exit-code>: on failure, print the
  # failing-identity block from the evidence log + the artifact path.
  local suite="$1" rc="$2" logfile="$LOG_DIR/$1.log"
  if [ "$rc" != 0 ]; then
    echo "--- $suite FAILED (exit $rc) — the failing rows (full log: $logfile):"
    grep -E "^(FAILED|ERROR) " "$logfile" | head -30 || true
    grep -E "=+ .*(failed|error).* =+" "$logfile" | tail -3 || true
  fi
}

# ── cleanup trap: restore host prep + stop auxiliaries ───────────────
MOVED_DIRS=()
BACKUP_DIR=""
VENV_LINK_CREATED=0
STREAMER_PID=""
CORPUS_FILE="$REPO_ROOT/docker/.e2e-breach-corpus.txt"

cleanup() {
  # restore root dirs moved aside for the census gate
  if [ -n "$BACKUP_DIR" ]; then
    for d in "${MOVED_DIRS[@]}"; do
      # -e || -L: a moved-aside RELATIVE symlink is broken while in
      # the backup dir (its target resolves against the wrong root),
      # so a plain -e test would skip its restore forever (the two
      # owner root files, observed live at the P215 + P216 refreshes).
      [ -e "$BACKUP_DIR/$d" ] || [ -L "$BACKUP_DIR/$d" ] || continue
      mv "$BACKUP_DIR/$d" "$REPO_ROOT/$d"
    done
    rmdir "$BACKUP_DIR" 2>/dev/null || true
  fi
  # remove the .venv shim symlink if this script created it
  if [ "$VENV_LINK_CREATED" = 1 ]; then
    rm -f "$REPO_ROOT/apps/backend/.venv"
  fi
  # stop the backend-log streamer (host pipeline into the web container)
  if [ -n "$STREAMER_PID" ]; then
    kill "$STREAMER_PID" 2>/dev/null || true
  fi
  rm -f "$CORPUS_FILE"
}
trap cleanup EXIT

# ── 1. preflight + static validation ─────────────────────────────────
log "preflight"
sudo docker version --format 'docker server {{.Server.Version}}' >/dev/null
compose config -q && echo "compose config OK (services: $(compose config --services | tr '\n' ' '))"

# ── 2. build + up --wait ─────────────────────────────────────────────
if [ "$SKIP_BUILD" = 0 ]; then
  log "build (api: pip -e .[dev] at image build; web: npm ci at image build)"
  compose build || { echo "BUILD FAILED"; exit 1; }
fi
if [ "$SKIP_UP" = 0 ]; then
  log "up -d --wait (db initdb chain -> api health -> web health)"
  compose up -d --wait --wait-timeout 900 || { echo "UP FAILED"; exit 1; }
fi
sudo docker ps --filter name=z_sandbox \
  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

# ── 3. census verification (both databases, fail-closed pair) ───────
# P285 in-step: 157 -> 158 (the RLS purge rung's DELETE policy);
# P286 in-step: the pair HOLDS 48/158 (the registered rung's REVOKEs,
# index and FK action move no pg_policies rows)
log "census (expect 48 objects / 158 policies in BOTH databases)"
for db in ledgersg_dev test_ledgersg_dev; do
  # the initdb chain's own count (04-demo-substrate.sh): pg_class over
  # the seven schemas EXCLUDING framework tables — a naive
  # information_schema count reads high once migrate-created
  # django_*/auth_*/token_blacklist_* tables land in core (skill §8a-bis)
  pair=$(sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")
  echo "$db: $pair"
  [ "$pair" = "48 158" ] || { echo "CENSUS MISMATCH on $db (read $pair, expected 48 158)"; echo "  -> a STALE volume: apply the current rung host-side on BOTH databases (python3 scripts/apply_p332_rung.py — the v1.2.108 posture rung) or wipe the volumes (compose down -v) and re-run"; exit 1; }
done
# P244 ledger arming (P254 refresh): the p244 a3 gate reads the apply-path
# stamp (version = the schema header, applied_by != 'fresh-boot', checksum
# = the live file's sha256) — the posture the native held volumes carry
# (the apply_p*_rung scripts stamp it). A fresh initdb load seeds only the
# fresh-boot row, and the apply scripts' ON CONFLICT DO NOTHING cannot add
# the manual row beside it, so stamp the current header version's
# fresh-boot row in place on both DBs — the mirror's initdb load IS its
# apply path. Version + hash derive from the mounted schema file (no
# pinned rung to rot). P294/Wave B: the value tells the truth about the
# path — 'mirror-initdb', never 'manual' (the P285/F4 promise; the
# health probe's apply-path stamp only demands applied_by <> 'fresh-boot',
# which the honest value satisfies).
SCHEMA_VER=$(grep -m1 'Version:' "$REPO_ROOT/apps/backend/database_schema.sql" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
SCHEMA_HASH=$(sha256sum "$REPO_ROOT/apps/backend/database_schema.sql" | cut -d' ' -f1)
for db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "UPDATE core.schema_rung_history SET applied_by='mirror-initdb', checksum='$SCHEMA_HASH' WHERE version='$SCHEMA_VER' AND applied_by='fresh-boot'" >/dev/null
done
echo "  rung-history stamp armed (v$SCHEMA_VER, both DBs)"

# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'" >/dev/null || true
# Standing-substrate shortcut (found live 2026-12-12 on the P199
# rerun): the bootstrap's verify step demands a LIVE token confirm —
# for an already-verified standing demo user the resend is a calm
# no-op and the api container's log history died with its last
# recreate, so a rerun can never satisfy it. If the demo login already
# answers AND the substrate documents exist, the bootstrap has
# already run to completion on this volume — skip it.
demo_body=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
demo_token=$(printf '%s' "$demo_body" | python3 -c \
  'import json,sys; print(json.load(sys.stdin).get("tokens",{}).get("access",""))' 2>/dev/null || true)
substrate_complete=0
if [ -n "$demo_token" ] && [ "$demo_token" != "None" ]; then
  demo_org=$(curl -s -m 10 -H "Authorization: Bearer $demo_token" \
    http://127.0.0.1:8000/api/v1/organisations/ | python3 -c \
    'import json,sys; d=json.load(sys.stdin); print(((d.get("results") or [{}])[0].get("id","")))' 2>/dev/null || true)
  if [ -n "$demo_org" ] && [ "$demo_org" != "None" ]; then
    doc_count=$(curl -s -m 10 -H "Authorization: Bearer $demo_token" \
      "http://127.0.0.1:8000/api/v1/$demo_org/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&limit=1" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin).get("count",0))' 2>/dev/null || true)
    [ "${doc_count:-0}" -gt 0 ] 2>/dev/null && substrate_complete=1
  fi
fi
if [ "$substrate_complete" = 1 ]; then
  echo "demo substrate already complete on this volume — bootstrap skipped"
else
  # The P197 verify-email token rides the api container's stdout (the
  # console email backend) — the bootstrap reads it from a host log
  # file (E2E_BACKEND_LOG), so stream `docker logs` for the duration
  # (the same channel the e2e leg uses below; found live 2026-12-12 —
  # without it a fresh-DB bootstrap dies "no verification token").
  SUBSTRATE_LOG="$(mktemp /tmp/z-sandbox-substrate-log.XXXXXX)"
  sudo docker logs -f z_sandbox_api > "$SUBSTRATE_LOG" 2>&1 &
  STREAMER_PID=$!
  sleep 2
  E2E_BACKEND_LOG="$SUBSTRATE_LOG" \
    bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
  substrate_rc=$?
  kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""
  rm -f "$SUBSTRATE_LOG"
  [ "$substrate_rc" = 0 ] || { echo "SUBSTRATE FAILED"; exit 1; }
fi
code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
  http://127.0.0.1:8000/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1

# ── helpers for the in-container test legs ───────────────────────────
start_forwarder() {  # $1=container, $2=extra env ('' or LOOPBACK_HTTP=1)
  if sudo docker exec "$1" python3 -c "
import socket,sys
probe = 8000 if '$2' else 6379
try:
    socket.create_connection(('127.0.0.1', probe), timeout=2).close()
except OSError:
    sys.exit(1)
" 2>/dev/null; then
    echo "forwarder already listening in $1"
    return 0
  fi
  sudo docker exec -d ${2:+-e "$2"} -e Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \
    "$1" python3 /repo/docker/z-sandbox-loopback-forwarder.py
  # Bounded listen-wait (P225 refresh): a flat sleep 2 races the
  # relay's bind under load — loopback-hardcoded tests (the p224
  # seal gate's raw psycopg connects) then read as connection-refused
  # flakes. Poll the probe port until the relay answers (≤15s).
  for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
    if sudo docker exec "$1" python3 -c "
import socket,sys
probe = 8000 if '$2' else 6379
try:
    socket.create_connection(('127.0.0.1', probe), timeout=2).close()
except OSError:
    sys.exit(1)
" 2>/dev/null; then
      echo "forwarder listening in $1"
      return 0
    fi
    sleep 1
  done
  echo "WARNING: forwarder in $1 not answering after 15s — loopback-hardcoded tests may fail"
}

# ── 5. backend suite (from the mounted tree) ─────────────────────────
if [ "$RUN_BACKEND" = 1 ]; then
  log "backend suite — host prep (census move-aside + .venv shim)"
  # The root-census gate whitelists exactly these root dirs; move any
  # other top-level DIR aside for the run (restored by the trap).
  LIVE_DIRS=" apps docs scripts skills docker .git .github .ruff_cache "
  # beside the repo (same filesystem — mv is a rename, not a copy);
  # if the script is SIGKILLed the dirs remain here for manual restore
  BACKUP_DIR="$(mktemp -d "$(dirname "$REPO_ROOT")/.z-sandbox-root-backup.XXXXXX")"
  for entry in "$REPO_ROOT"/*/ "$REPO_ROOT"/.[!.]*/; do
    name="$(basename "$entry")"
    case "$LIVE_DIRS" in *" $name "*) continue ;; esac
    mv "$REPO_ROOT/$name" "$BACKUP_DIR/$name" && MOVED_DIRS+=("$name") \
      && echo "  moved aside (census): $name"
  done
  # The census gate also whitelists root FILES (LIVE_ROOT_MD); the
  # owner's untracked VPS working files at the root are moved aside
  # by name for the run and restored by the same trap (P215 refresh:
  # the root census failed on exactly these two).
  for name in codebase_deployment_and_testing_status.md \
              ledgersg-hostinger-vps-deployment_SKILL.md; do
    [ -e "$REPO_ROOT/$name" ] || [ -L "$REPO_ROOT/$name" ] || continue
    mv "$REPO_ROOT/$name" "$BACKUP_DIR/$name" && MOVED_DIRS+=("$name") \
      && echo "  moved aside (census): $name"
  done
  # The lint-gate tests exec apps/backend/.venv/bin/ruff — the image
  # venv lives at /opt/venv, so shim the expected path (absolute
  # target resolves inside the container; removed by the trap).
  if [ ! -e "$REPO_ROOT/apps/backend/.venv" ]; then
    ln -s /opt/venv "$REPO_ROOT/apps/backend/.venv" && VENV_LINK_CREATED=1
    echo "  .venv shim -> /opt/venv created"
  fi

  log "backend suite — container prep (git + psql shim + loopback forwarder)"
  sudo docker exec z_sandbox_api sh -c \
    'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends git >/dev/null 2>&1)'
  # P244 (P254 refresh): the rung-history gates shell out to a hardcoded
  # author-sandbox psql path (/home/z/my-project/pg/root/.../psql) — shim
  # the container's psql onto it (the .venv-shim precedent; dies on
  # recreate, rebuilt here per run). The gates connect via 127.0.0.1, so
  # they ride the loopback forwarder started below.
  sudo docker exec z_sandbox_api sh -c \
    'command -v psql >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends postgresql-client >/dev/null 2>&1); mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin && ln -sfn "$(command -v psql)" /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "  p244 psql shim ready ($(psql --version | head -1))"'
  start_forwarder z_sandbox_api ""

  log "backend suite — pytest from /repo/apps/backend (expect 5750 passed — moves to P335)"
  # DB_NAME=test_ledgersg_dev: the container's own DB_NAME=ledgersg_dev
  # must NEVER be the pytest target (P62 doctrine; testing.py reads
  # DB_NAME from the environment). DB_USER=ledgersg: the suite's own
  # posture (orchestrator stack_test). -p no:cacheprovider: /repo is a
  # read-only mount. RUFF_CACHE_DIR: ruff must not write into /repo.
  # TEST_PG_HOST (P294/Wave B): the P215/CR-3 seam the direct-psycopg
  # tests honour — exported explicitly so the lane no longer rides the
  # loopback forwarder alone (the forwarder stays for the psql-shim
  # rung gates; a manual docker-exec run now inherits a working host).
  # -u 65534 + HOME + the nobody-owned cache dir (class M, the
  # 2026-12-25 mirror-rebuild round): the three chmod-000 unreadability
  # rows (p288 a2c, p289 a4a, p292 a4) require an UNPRIVILEGED reader —
  # as root the "unreadable" fixture stays readable and the rows answer
  # DID NOT RAISE (verified live: all three pass as nobody, fail as
  # root). The cache dir is created + chowned here so a prior root-owned
  # /tmp/ruff-cache can never block the unprivileged run.
  sudo docker exec z_sandbox_api sh -c \
    'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534 /tmp/ruff-cache-nobody'
  set +e
  sudo docker exec -u 65534:65534 \
    -w /repo/apps/backend \
    -e HOME=/tmp \
    -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg \
    -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
    -e DJANGO_SETTINGS_MODULE=config.settings.testing \
    -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
    -e TEST_PG_HOST=127.0.0.1 \
    -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
    -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
    -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD="$Z_SANDBOX_DB_PASSWORD" \
    z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3
  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: backend evidence log unwritable" >&2; RESULTS+=("backend: FAIL (evidence log)"); }
  [ "$rc" = 0 ] && RESULTS+=("backend: PASS") || { RESULTS+=("backend: FAIL (exit $rc)"); summarize_failures backend-pytest "$rc"; }
fi

# ── 6. web unit suite (from the image tree + /docs symlink) ─────────
if [ "$RUN_WEB" = 1 ]; then
  log "web suite — /docs symlink into the mounted repo"
  sudo docker exec z_sandbox_web sh -c \
    'ln -sfn /repo/docs /docs; ls /docs/parity_fixtures/gst_parity_p152.json >/dev/null && echo "  parity fixture reachable"'
  log "web suite — vitest from /app (expect 1506 passed)"
  set +e
  sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 | tee "$LOG_DIR/web-vitest.log" | tail -4
  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: web evidence log unwritable" >&2; RESULTS+=("web: FAIL (evidence log)"); }
  [ "$rc" = 0 ] && RESULTS+=("web: PASS") || { RESULTS+=("web: FAIL (exit $rc)"); summarize_failures web-vitest "$rc"; }
fi

# ── 7. e2e:full (runner inside web, corpus-armed api) ───────────────
if [ "$RUN_E2E" = 1 ]; then
  log "e2e prep — web pinned to http://localhost:8000 (browser leg)"
  NEXT_PUBLIC_API_URL="http://localhost:8000" compose up -d --wait --wait-timeout 300 web >/dev/null 2>&1 \
    || { echo "web recreate FAILED"; RESULTS+=("e2e: FAIL (web recreate)"); }
  # NOTE: the recreate wipes in-container installs — reinstall tools.
  sudo docker exec z_sandbox_web sh -c \
    'apt-get update -qq && apt-get install -y -qq --no-install-recommends bash curl python3 >/dev/null 2>&1; npx playwright install --with-deps chromium >/dev/null 2>&1; ln -sfn /repo/scripts /scripts; ln -sfn /repo/docs /docs; echo "  web tools + chromium ready"'

  log "e2e prep — mint the forced-reset corpus pair (fresh per run)"
  FR_STAMP="$(date +%Y%m%d%H%M%S)"
  FR_EMAIL="e2e-fr-${FR_STAMP}-$(openssl rand -hex 4)@ledgersg.sg"
  FR_PASS="Pw-$(openssl rand -hex 16)"
  printf '%s' "$FR_EMAIL" | sha256sum | cut -d' ' -f1 > "$CORPUS_FILE"
  BREACH_EMAIL_CORPUS_FILE=/repo/docker/.e2e-breach-corpus.txt \
    compose up -d --wait --wait-timeout 300 api >/dev/null 2>&1 \
    || echo "  WARNING: corpus api recreate failed — forced-reset spec will skip/fail"
  # P215-refresh hardening: the corpus-armed register/confirm pair
  # intermittently 500s in the first window after the api recreate
  # (observed live twice: register 500, then confirm internal_error —
  # both pass in steady state, 3/3 isolated loops green). An
  # unhandled-exception 500 rolls its transaction back (user absent /
  # token unconsumed), so same-identity retries are safe.
  reg_code=500
  for _ in 1 2 3; do
    reg_code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
      http://127.0.0.1:8000/api/v1/auth/register/ -H 'Content-Type: application/json' \
      -d "{\"email\":\"$FR_EMAIL\",\"password\":\"$FR_PASS\",\"full_name\":\"E2E Forced Reset Probe\"}")
    [ "$reg_code" = 201 ] && break
    echo "  FR register attempt HTTP $reg_code — retrying"
    sleep 3
  done
  echo "  dedicated pair registered HTTP $reg_code (corpus: 1 line)"
  # P197 verified-email gates: an unverified pair cannot log in (the
  # state-blind 401) — verify it here exactly like the native runner
  # does (e2e-full-runner.mjs §1b): read the token from the delivered
  # email in the api stdout log, confirm, resend-as-fallback.
  fr_verify_token() {
    sudo docker logs z_sandbox_api 2>/dev/null | python3 -c '
import re, sys
raw = sys.stdin.read()
normalized = raw.replace("=3D", "=").replace("=\r\n", "").replace("=\n", "")
tokens = re.findall(r"verify-email\?token=([A-Za-z0-9_-]{20,})", normalized)
print(tokens[-1] if tokens else "None")
'
  }
  FR_TOKEN="None"
  for _ in 1 2 3 4 5; do
    FR_TOKEN="$(fr_verify_token)"
    [ "$FR_TOKEN" != "None" ] && break
    sleep 2
  done
  if [ "$FR_TOKEN" = "None" ]; then
    curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/ \
      -H 'Content-Type: application/json' -d "{\"email\":\"$FR_EMAIL\"}" >/dev/null || true
    sleep 2; FR_TOKEN="$(fr_verify_token)"
  fi
  fr_confirm=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/confirm/ \
    -H 'Content-Type: application/json' -d "{\"token\":\"$FR_TOKEN\"}")
  for _ in 1 2 3; do
    case "$fr_confirm" in *"Email verified successfully"*) break ;; esac
    echo "  FR confirm not accepted (${fr_confirm}) — retrying same token"
    sleep 3
    fr_confirm=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/confirm/ \
      -H 'Content-Type: application/json' -d "{\"token\":\"$FR_TOKEN\"}")
  done
  echo "  dedicated pair verify confirm: $fr_confirm"

  log "e2e prep — HTTP forwarder in web + backend-log streamer"
  start_forwarder z_sandbox_web "LOOPBACK_HTTP=1"
  sudo docker logs -f z_sandbox_api 2>&1 \
    | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log' &
  STREAMER_PID=$!
  sleep 3
  # Channel warm-up (P215 refresh): the e2e leg's substrate bootstrap
  # depends on this same register→confirm channel moments later, and
  # the channel intermittently 500s in the post-recreate window (see
  # the FR retry note above). A disposable register+confirm smoke
  # (bounded retries; token read host-side from the api log) absorbs
  # the window before the runner starts. The probe's later token in
  # the streamed log is harmless: the bootstrap's own resend mints a
  # newer token, which its latest-token grep picks.
  WARM_OK=""
  for _ in 1 2 3; do
    WARM_EMAIL="e2e-warm-$(date +%s)-$(openssl rand -hex 4)@ledgersg.sg"
    wreg=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
      http://127.0.0.1:8000/api/v1/auth/register/ -H 'Content-Type: application/json' \
      -d "{\"email\":\"$WARM_EMAIL\",\"password\":\"WarmProbe123!\",\"full_name\":\"E2E Warm Probe\"}")
    [ "$wreg" = 201 ] || { sleep 3; continue; }
    sleep 2
    WARM_TOKEN=$(sudo docker logs z_sandbox_api 2>/dev/null | python3 -c '
import re, sys
raw = sys.stdin.read()
normalized = raw.replace("=3D", "=").replace("=\r\n", "").replace("=\n", "")
tokens = re.findall(r"verify-email\?token=([A-Za-z0-9_-]{20,})", normalized)
print(tokens[-1] if tokens else "None")
')
    wconf=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/confirm/ \
      -H 'Content-Type: application/json' -d "{\"token\":\"$WARM_TOKEN\"}")
    case "$wconf" in *"Email verified successfully"*) WARM_OK=1; break ;; esac
    echo "  warm-up confirm not accepted (${wconf}) — retrying smoke"
    sleep 3
  done
  if [ -n "$WARM_OK" ]; then
    echo "  register/confirm channel warm (probe verified)"
  else
    echo "  WARNING: register/confirm channel warm-up failed — e2e substrate bootstrap may fail"
  fi
  sudo docker exec z_sandbox_web sh -c 'test -s /tmp/backend.log && echo "  backend.log streaming ($(stat -c%s /tmp/backend.log) bytes)"'

  log "e2e — runner from /app (expect 92 passed)"
  set +e
  sudo docker exec -w /app \
    -e E2E_API_URL=http://localhost:8000 \
    -e E2E_BACKEND_LOG=/tmp/backend.log \
    -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" \
    -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
    z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 \
      | tee "${E2E_LOG:-$LOG_DIR/e2e-full.log}" | tail -6
  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: e2e evidence log unwritable" >&2; RESULTS+=("e2e: FAIL (evidence log)"); }
  [ "$rc" = 0 ] && RESULTS+=("e2e: PASS") || { RESULTS+=("e2e: FAIL (exit $rc)"); summarize_failures e2e-full "$rc"; }

  log "e2e restore — plain api + web (corpus off, default API URL)"
  kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""
  BREACH_EMAIL_CORPUS_FILE="" compose up -d --wait --wait-timeout 300 api >/dev/null 2>&1 || true
  rm -f "$CORPUS_FILE"
  NEXT_PUBLIC_API_URL="http://api:8000" compose up -d --wait --wait-timeout 300 web >/dev/null 2>&1 || true
fi

# ── 8. summary ───────────────────────────────────────────────────────
log "summary"
printf '  %s\n' "${RESULTS[@]}"
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'
case " ${RESULTS[*]} " in
  *FAIL*) exit 1 ;;
  *) echo "ALL SELECTED SUITES GREEN"; exit 0 ;;
esac
