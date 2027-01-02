#!/usr/bin/env bash
# run_z_sandbox_tests.sh — the z-dev-sandbox mirror's gate runner
# (P170 procedure, refreshed at P336 — 2026-12-31 — so the mirror runs the
# same gate set the native development sandbox runs).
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
#   3. GATES — every one echoes [PASS]/[FAIL] with its summary line and
#      any failure makes the script exit non-zero:
#        backend  pytest from the MOUNTED tree (/repo/apps/backend) with
#                 the testing overrides — DB_NAME=test_ledgersg_dev (never
#                 the dev DB), superuser DB_USER, testing settings — plus
#                 a loopback forwarder inside the api container
#                 (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with AUTH
#                 injection) for the tests that hardcode the host
#                 topology. The leg runs UNPRIVILEGED (-u 65534: the
#                 chmod-000 unreadability rows p288-a2c/p289-a4a/p292-a4
#                 answer DID NOT RAISE as root — class M of the
#                 2026-12-25 mirror-rebuild round).
#        web      vitest from the image tree (/app — its node_modules are
#                 complete; a stale host node_modules lacks declared deps
#                 such as tw-animate-css), /docs symlinked to the mounted
#                 repo so the parity fixture resolves.
#        web      tsc --noEmit (the `npm run typecheck` gate).
#        web      eslint (`npm run lint`).
#        web      playwright — the `mobile-nav` project, LIVE: the browser
#                 leg is armed exactly as the e2e leg needs it (web
#                 recreated with NEXT_PUBLIC_API_URL=http://localhost:8000,
#                 the HTTP loopback relay, chromium) so the rows that
#                 require E2E_API_URL run instead of skipping. The gate
#                 demands zero skips and zero failures.
#        e2e      e2e:full via the repo's own runner inside the web
#                 container (the same browser leg, plus the forced-reset
#                 arming: a freshly minted corpus pair, the api container
#                 recreated BREACH_EMAIL_CORPUS_FILE-equipped, the api
#                 log streamed into the web container at /tmp/backend.log
#                 — the email-token channel). Skipped with --no-e2e.
#      Afterwards the api + web containers are restored to plain
#      configuration (web to the NEXT_PUBLIC_API_URL it carried BEFORE
#      the run — on the tunnel host that is the public API origin).
#
# EXPECTED (the manifest-tracking doctrine — the p178 pin's own
#   contract: the expect lines track scripts/status_manifest.json; the
#   parity gate tests/security/test_z_sandbox_count_parity_p178.py pins
#   the three "expect N passed" lines below and the README's totals row
#   to the manifest — move them together with a manifest re-pin):
#   backend pytest 6131 passed · vitest 1565 passed · e2e 96 passed
#   (manifest wave P353 at this revision — P339/C5 corrected the three
#   figures this header still carried from P336; a count that differs from
#   the manifest is reported as a NOTE, never a failure: the gate is the
#   code.)
#
# USAGE
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
#                                      [--no-e2e] [--no-mobile-nav]
#                                      [--backend-only] [--web-only]
#                                      [--e2e-only]
#   Flags can be combined; the selected gates always all run and the
#   exit code is non-zero if any gate failed. The stack is left RUNNING
#   (plain configuration) when the script ends.
#     --backend-only    the backend gate only
#     --web-only        vitest + tsc + lint + mobile-nav (no e2e:full)
#     --e2e-only        the e2e:full leg only (stack already up)
#     --no-e2e          everything except the e2e:full leg
#     --no-mobile-nav   everything except the playwright mobile-nav gate
#                       (with --no-e2e too: no container is recreated —
#                       the cheap offline path)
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
MANIFEST="$REPO_ROOT/scripts/status_manifest.json"
cd "$REPO_ROOT"

export Z_SANDBOX_SECRET_KEY="${Z_SANDBOX_SECRET_KEY:-ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef}"
export Z_SANDBOX_DB_PASSWORD="${Z_SANDBOX_DB_PASSWORD:-ledgersg_secret_to_change}"
export Z_SANDBOX_APP_PASSWORD="${Z_SANDBOX_APP_PASSWORD:-CHANGE_ME_IN_PRODUCTION}"
export Z_SANDBOX_REDIS_PASSWORD="${Z_SANDBOX_REDIS_PASSWORD:-ledgersg_redis_dev_password}"
# corpus env passthrough (empty = screening OFF — see the e2e section)
export BREACH_EMAIL_CORPUS_FILE="${BREACH_EMAIL_CORPUS_FILE:-}"

# the demo substrate's standing pair (scripts/bootstrap_demo_substrate_
# session40.sh's own defaults) — the mobile-nav live rows sign in with it
DEMO_EMAIL="demo@ledgersg.sg"
DEMO_PASSWORD="demo1234pass"
# the mobile-nav project's row count (the P333/P334 mobile-navigation
# contract — scripts/status_manifest.json's note: "e2e … all in the
# mobile-nav project: 17"). Fewer passes, or ANY skip, fails the gate.
MOBILE_NAV_MIN=17
# the browser leg's API origin (the localhost rule — README "E2E")
BROWSER_API_URL="http://localhost:8000"

SKIP_BUILD=0; SKIP_UP=0; RUN_BACKEND=1; RUN_WEB=1; RUN_E2E=1; RUN_MOBILE_NAV=1
for arg in "$@"; do
  case "$arg" in
    --skip-build) SKIP_BUILD=1 ;;
    --skip-up) SKIP_UP=1 ;;
    --no-e2e) RUN_E2E=0 ;;
    --no-mobile-nav) RUN_MOBILE_NAV=0 ;;
    --backend-only) RUN_WEB=0; RUN_E2E=0 ;;
    --web-only) RUN_BACKEND=0; RUN_E2E=0 ;;
    --e2e-only) RUN_BACKEND=0; RUN_WEB=0 ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done
[ "$RUN_WEB" = 1 ] || RUN_MOBILE_NAV=0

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

# ── reporting ────────────────────────────────────────────────────────
log()  { printf '\n=== %s ===\n' "$*"; }
note() { printf '  %s\n' "$*"; }
RESULTS=()          # "PASS|<gate>|<summary>" / "FAIL|<gate>|<summary>"
pass() { RESULTS+=("PASS|$1|$2"); printf '  [PASS] %s — %s\n' "$1" "${2:-exit 0}"; }
fail() { RESULTS+=("FAIL|$1|$2"); printf '  [FAIL] %s — %s\n' "$1" "$2" >&2; }

# P226 (LSG9-L02): the evidence-log family — every gate's COMPLETE output
# tees to a timestamped artifact under docker/logs/, the console keeps a
# short tail, and a failure prints the failing-identity block + the
# artifact path. The runner FAILS a gate whose evidence log cannot be
# written (an unverifiable run is a failed run).
RUN_STAMP="$(date +%Y%m%d-%H%M%S)"
LOG_DIR="$REPO_ROOT/docker/logs/$RUN_STAMP"
if ! mkdir -p "$LOG_DIR" 2>/dev/null; then
  echo "FATAL: cannot create the evidence log dir $LOG_DIR — the run's output would be unverifiable (the P226 evidence contract)" >&2
  exit 2
fi
log "evidence logs: $LOG_DIR"

strip_ansi() { sed -E 's/\x1b\[[0-9;]*[A-Za-z]//g'; }

# Every gate pipeline is `docker exec … 2>&1 | tee <log> | tail -n N`
# followed AT ONCE by `rcs=("${PIPESTATUS[@]}")` in the parent shell: a
# pipeline's segments run in subshells, so a helper function could never
# publish the exit codes back (the P235 PIPESTATUS lesson). RC = the
# command's status, TEE_RC = tee's (an unwritable evidence log fails the
# gate).

# settle <gate> <logfile> <summary-regex>: turn RC/TEE_RC into a result
# line; on failure the failing-identity block follows.
settle() {
  local gate="$1" logfile="$2" summary
  summary=$(grep -E "$3" "$logfile" 2>/dev/null | tail -1 | strip_ansi | sed -E 's/^[[:space:]]+//')
  if [ "$TEE_RC" != 0 ]; then
    fail "$gate" "evidence log unwritable ($logfile)"; return 1
  fi
  if [ "$RC" = 0 ]; then
    pass "$gate" "${summary:-exit 0}"; return 0
  fi
  fail "$gate" "exit $RC${summary:+ — $summary}"
  echo "--- $gate FAILED (exit $RC) — the failing rows (full log: $logfile):"
  grep -E "^(FAILED|ERROR) |✘|error TS|^\s+[0-9]+:[0-9]+\s+error" "$logfile" | head -30 || true
  grep -E "=+ .*(failed|error).* =+" "$logfile" | tail -3 || true
  return 1
}

# manifest_note <manifest-key> <logfile>: a NON-fatal drift note — the
# gate is the exit code; the manifest pins are re-pinned deliberately.
manifest_note() {
  local want have
  want=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$MANIFEST" "$1" 2>/dev/null) || return 0
  have=$(grep -E -o '[0-9]+ passed' "$2" 2>/dev/null | tail -1 | grep -oE '[0-9]+')
  [ -n "$want" ] && [ -n "$have" ] || return 0
  [ "$want" = "$have" ] && return 0
  note "note: $1 passed $have vs scripts/status_manifest.json $want ($((have - want))) — the expect lines track the manifest; re-pin both together"
}

# ── cleanup trap: restore host prep + stop auxiliaries + plain containers
MOVED_DIRS=()
BACKUP_DIR=""
VENV_LINK_CREATED=0
STREAMER_PID=""
CORPUS_FILE="$REPO_ROOT/docker/.e2e-breach-corpus.txt"
BROWSER_LEG_ARMED=0     # web was recreated for the browser leg
E2E_ARMED=0             # api was recreated corpus-equipped
RESTORE_DONE=0
WEB_API_URL_BEFORE=""   # captured after `up`; web is restored to it

restore_plain() {
  # best-effort: recreate api plain (corpus off) and web with the API URL
  # it carried before the run. Compose calls are bounded so a broken
  # daemon cannot hang the exit path.
  RESTORE_DONE=1
  [ "$E2E_ARMED" = 1 ] || [ "$BROWSER_LEG_ARMED" = 1 ] || return 0
  log "restore — plain api + web (the pre-run configuration)"
  if [ "$E2E_ARMED" = 1 ]; then
    BREACH_EMAIL_CORPUS_FILE="" compose up -d --wait --wait-timeout 300 api >/dev/null 2>&1 \
      || note "WARNING: api plain restore failed — recreate it: BREACH_EMAIL_CORPUS_FILE= compose … up -d api"
    E2E_ARMED=0
  fi
  if [ "$BROWSER_LEG_ARMED" = 1 ]; then
    NEXT_PUBLIC_API_URL="$WEB_API_URL_BEFORE" compose up -d --wait --wait-timeout 300 web >/dev/null 2>&1 \
      || note "WARNING: web restore failed — recreate it with NEXT_PUBLIC_API_URL=$WEB_API_URL_BEFORE"
    BROWSER_LEG_ARMED=0
  fi
}

cleanup() {
  # restore root dirs moved aside for the census gate
  if [ -n "$BACKUP_DIR" ]; then
    for d in ${MOVED_DIRS[@]+"${MOVED_DIRS[@]}"}; do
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
  # an interrupted run must not leave the public web pointing at the
  # browser-leg origin (README pitfall #19's class) — best-effort restore
  if [ "$RESTORE_DONE" = 0 ]; then
    restore_plain 2>/dev/null || true
  fi
}
# INT/TERM route through `exit` so the EXIT trap (cleanup + the plain
# restore) runs on an interrupted run — a plain TERM would otherwise end
# the shell without it.
trap 'exit 130' INT
trap 'exit 143' TERM
trap cleanup EXIT

# ── helpers for the in-container legs ────────────────────────────────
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

# The web image is node:24-slim: the loopback relay needs python3 and
# Playwright needs chromium. Both are runtime installs (a web recreate
# wipes them), idempotent — present tools are never reinstalled.
ENSURE_WEB_TOOLS='
set -e
missing=""
for t in bash curl python3; do command -v "$t" >/dev/null 2>&1 || missing="$missing $t"; done
if [ -n "$missing" ]; then
  apt-get update -qq && apt-get install -y -qq --no-install-recommends $missing >/dev/null
  echo "  installed:$missing"
fi
bw="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
if ! ls -d "$bw"/chromium* >/dev/null 2>&1; then
  npx playwright install --with-deps chromium >/dev/null 2>&1
  echo "  chromium installed"
fi
echo "  web test tools ready: playwright $(npx playwright --version); $(ls -d "$bw"/chromium* 2>/dev/null | xargs -n1 basename | tr "\n" " ")"
'

arm_browser_leg() {  # idempotent: web pinned to the browser-leg origin + tools + HTTP relay
  local cur
  cur=$(sudo docker exec z_sandbox_web printenv NEXT_PUBLIC_API_URL 2>/dev/null || true)
  if [ "$cur" != "$BROWSER_API_URL" ]; then
    [ -n "$WEB_API_URL_BEFORE" ] || WEB_API_URL_BEFORE="${cur:-http://api:8000}"
    log "browser leg — recreate web pinned to $BROWSER_API_URL (the localhost rule)"
    NEXT_PUBLIC_API_URL="$BROWSER_API_URL" compose up -d --wait --wait-timeout 300 web || return 1
  fi
  BROWSER_LEG_ARMED=1
  log "browser leg — web test tools (python3 for the relay, chromium for Playwright)"
  sudo docker exec z_sandbox_web sh -c "$ENSURE_WEB_TOOLS" || return 1
  start_forwarder z_sandbox_web "LOOPBACK_HTTP=1"
}

# ── 1. preflight + static validation ─────────────────────────────────
log "preflight"
sudo docker version --format 'docker server {{.Server.Version}}' >/dev/null || { echo "FATAL: docker daemon unreachable (the runner needs sudo docker)"; exit 2; }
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
# the web container's API origin BEFORE any browser-leg recreate (restored
# at the end — on the tunnel host this is the public API origin)
WEB_API_URL_BEFORE=$(sudo docker exec z_sandbox_web printenv NEXT_PUBLIC_API_URL 2>/dev/null || echo "http://api:8000")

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
  -d "{\"email\":\"$DEMO_EMAIL\",\"password\":\"$DEMO_PASSWORD\"}")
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
  -d "{\"email\":\"$DEMO_EMAIL\",\"password\":\"$DEMO_PASSWORD\"}")
echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1

# ── 5. backend gate (pytest from the mounted tree) ───────────────────
if [ "$RUN_BACKEND" = 1 ]; then
  log "backend gate — host prep (census move-aside + .venv shim)"
  # The root-census gate whitelists exactly these root dirs; move any
  # other top-level DIR aside for the run (restored by the trap).
  LIVE_DIRS=" apps docs scripts skills docker .git .github .ruff_cache "
  # beside the repo (same filesystem — mv is a rename, not a copy);
  # if the script is SIGKILLed the dirs remain here for manual restore
  BACKUP_DIR="$(mktemp -d "$(dirname "$REPO_ROOT")/.z-sandbox-root-backup.XXXXXX")"
  for entry in "$REPO_ROOT"/*/ "$REPO_ROOT"/.[!.]*/; do
    [ -e "$entry" ] || [ -L "$entry" ] || continue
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

  log "backend gate — container prep (loopback forwarder)"
  # git, ripgrep and the psql path shim are BAKED into the current api
  # image (docker/z-sandbox-backend.Dockerfile); these two lines are the
  # idempotent belt-and-braces for an older image and no-op otherwise.
  sudo docker exec z_sandbox_api sh -c \
    'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends git >/dev/null 2>&1)'
  sudo docker exec z_sandbox_api sh -c \
    'command -v psql >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends postgresql-client >/dev/null 2>&1); mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin && ln -sfn "$(command -v psql)" /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql'
  start_forwarder z_sandbox_api ""

  log "backend suite — pytest from /repo/apps/backend (expect 6131 passed — manifest-pinned)"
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
  rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
  settle "backend pytest" "$LOG_DIR/backend-pytest.log" '[0-9]+ passed' || true
  manifest_note backend "$LOG_DIR/backend-pytest.log"
fi

# ── 6. web gates: vitest + tsc + lint (from the image tree /app) ─────
if [ "$RUN_WEB" = 1 ]; then
  log "web gate 1/4 — /docs symlink into the mounted repo (the parity fixture)"
  sudo docker exec z_sandbox_web sh -c \
    'ln -sfn /repo/docs /docs; ls /docs/parity_fixtures/gst_parity_p152.json >/dev/null && echo "  parity fixture reachable"'

  log "web suite — vitest from /app (expect 1565 passed — manifest-pinned)"
  sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 \
    | tee "$LOG_DIR/web-vitest.log" | tail -8
  rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
  settle "web vitest" "$LOG_DIR/web-vitest.log" 'Tests[[:space:]]+[0-9]+ passed' || true
  manifest_note web_unit "$LOG_DIR/web-vitest.log"

  log "web gate 2/4 — tsc --noEmit from /app (zero errors = green)"
  sudo docker exec -w /app z_sandbox_web npx tsc --noEmit 2>&1 \
    | tee "$LOG_DIR/web-tsc.log" | tail -5
  rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
  settle "web tsc" "$LOG_DIR/web-tsc.log" 'error TS[0-9]+' || true

  log "web gate 3/4 — eslint from /app (npm run lint; zero errors = green)"
  sudo docker exec -w /app z_sandbox_web npm run lint 2>&1 \
    | tee "$LOG_DIR/web-lint.log" | tail -5
  rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
  settle "web lint" "$LOG_DIR/web-lint.log" '[0-9]+ problems? ' || true
fi

# ── 7. playwright mobile-nav gate (live: 17 rows, zero skips) ────────
if [ "$RUN_MOBILE_NAV" = 1 ]; then
  log "web gate 4/4 — playwright mobile-nav project (live; $MOBILE_NAV_MIN rows, zero skips)"
  if ! arm_browser_leg; then
    fail "web playwright mobile-nav" "browser leg could not be armed (web recreate / tools / relay)"
  else
    # E2E_API_URL: the rows in mobile-nav.spec.ts skip without it (the
    # documented green-by-default contract) — the live gate sets it so a
    # skip would be a REAL regression. E2E_DEMO_*: the specs' creds seam
    # (e2e/creds.ts) throws without a pair — the demo substrate's own.
    # CI stays unset: Playwright then REUSES the compose web service's
    # dev server on :3000 (its webServer contract) instead of racing a
    # second `next dev` on the read-only mount.
    sudo docker exec -w /app \
      -e E2E_API_URL="$BROWSER_API_URL" \
      -e E2E_DEMO_EMAIL="$DEMO_EMAIL" -e E2E_DEMO_PASSWORD="$DEMO_PASSWORD" \
      z_sandbox_web npx playwright test --project=mobile-nav 2>&1 \
      | tee "$LOG_DIR/web-playwright-mobile-nav.log" | tail -12
    rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
    logfile="$LOG_DIR/web-playwright-mobile-nav.log"
    mn_summary=$(grep -E '^\s*([0-9]+ (passed|failed|skipped|flaky|did not run))' "$logfile" | tail -1 | strip_ansi | sed -E 's/^[[:space:]]+//')
    mn_passed=$(printf '%s' "$mn_summary" | grep -oE '[0-9]+ passed' | grep -oE '[0-9]+')
    if [ "$TEE_RC" != 0 ]; then
      fail "web playwright mobile-nav" "evidence log unwritable ($logfile)"
    elif [ "$RC" = 0 ] && [ -n "$mn_passed" ] && [ "$mn_passed" -ge "$MOBILE_NAV_MIN" ] \
         && ! printf '%s' "$mn_summary" | grep -qE 'skipped|failed|flaky|did not run'; then
      pass "web playwright mobile-nav" "$mn_summary"
      [ "$mn_passed" -eq "$MOBILE_NAV_MIN" ] || note "note: the mobile-nav project grew to $mn_passed rows — move MOBILE_NAV_MIN with it"
    else
      fail "web playwright mobile-nav" "exit $RC${mn_summary:+ — $mn_summary}"
      grep -E '^\s+(✘|×|-)\s|[0-9]+\) ' "$logfile" | head -20 || true
    fi
  fi
fi

# ── 8. e2e:full (runner inside web, corpus-armed api) ────────────────
if [ "$RUN_E2E" = 1 ]; then
  if ! arm_browser_leg; then
    fail "e2e full" "browser leg could not be armed (web recreate / tools / relay)"
  else
  # the runner derives repo-relative paths from its own location: from
  # the image tree it needs /scripts (its substrate step)
  sudo docker exec z_sandbox_web sh -c 'ln -sfn /repo/scripts /scripts; echo "  /scripts linked"'

  log "e2e prep — mint the forced-reset corpus pair (fresh per run)"
  FR_STAMP="$(date +%Y%m%d%H%M%S)"
  FR_EMAIL="e2e-fr-${FR_STAMP}-$(openssl rand -hex 4)@ledgersg.sg"
  FR_PASS="Pw-$(openssl rand -hex 16)"
  printf '%s' "$FR_EMAIL" | sha256sum | cut -d' ' -f1 > "$CORPUS_FILE"
  BREACH_EMAIL_CORPUS_FILE=/repo/docker/.e2e-breach-corpus.txt \
    compose up -d --wait --wait-timeout 300 api >/dev/null 2>&1 \
    && E2E_ARMED=1 \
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

  log "e2e prep — backend-log streamer into the web container"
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

  log "e2e — runner from /app (expect 96 passed — manifest-pinned)"
  sudo docker exec -w /app \
    -e E2E_API_URL="$BROWSER_API_URL" \
    -e E2E_BACKEND_LOG=/tmp/backend.log \
    -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" \
    -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
    z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 \
      | tee "${E2E_LOG:-$LOG_DIR/e2e-full.log}" | tail -8
  rcs=("${PIPESTATUS[@]}"); RC=${rcs[0]}; TEE_RC=${rcs[1]:-0}
  settle "e2e full" "${E2E_LOG:-$LOG_DIR/e2e-full.log}" '[0-9]+ passed' || true
  manifest_note e2e "${E2E_LOG:-$LOG_DIR/e2e-full.log}"
  # the streamer has done its job — stop it before the restore recreates
  kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""
  fi
fi

# ── 9. restore + summary ─────────────────────────────────────────────
restore_plain
log "summary — P336 z-dev-sandbox gate matrix (evidence: $LOG_DIR)"
for row in ${RESULTS[@]+"${RESULTS[@]}"}; do
  IFS='|' read -r status gate detail <<<"$row"
  printf '  [%s] %s — %s\n' "$status" "$gate" "$detail"
done
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'
case " ${RESULTS[*]+${RESULTS[*]}} " in
  *FAIL*) echo "ONE OR MORE GATES FAILED"; exit 1 ;;
  *) echo "ALL SELECTED GATES GREEN"; exit 0 ;;
esac
