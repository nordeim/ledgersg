#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# z-dev-sandbox-verify.sh — post-boot verification of the z_sandbox dev stack.
#
# Replaces the long `echo "=== ... ===" && sudo docker exec ... && ...` chain:
#
#   1. schema rung          core.schema_rung_history  -> must equal EXPECT_RUNG
#   2. first-boot chain     "done — both dev" line in `docker logs z_sandbox_db`
#   3. census               tables/policies per DB (informational)
#   4. §8a                  R2 (no /usr/bin/psql) + class K (psql present)
#   5. forwarder            start loopback redis forwarder, check 127.0.0.1:6379
#   6. /backup              copy RESTORE_RUNBOOK.md into the db container
#   7. sanity check         run docs/z_sandbox_sanity_check.py
#
# Unlike the `&&` chain this keeps going after a failure, prints PASS/FAIL per
# step, and exits non-zero if anything failed (no `| tail` swallowing status).
#
#   ./z-dev-sandbox-verify.sh            # all checks
#   ./z-dev-sandbox-verify.sh --no-start # don't start the forwarder, just probe
# ---------------------------------------------------------------------------
set -uo pipefail

SCRIPT_PATH="$(readlink -f -- "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(dirname -- "$SCRIPT_PATH")"
ENV_FILE="$SCRIPT_DIR/z-dev-sandbox-verify.env"

# ---- defaults (overridden by the env file below) --------------------------
C_DB=z_sandbox_db
C_API=z_sandbox_api
DB_USER=ledgersg
DBS="ledgersg_dev test_ledgersg_dev"
PRIMARY_DB=ledgersg_dev
SCHEMAS="core,coa,gst,journal,invoicing,banking,audit"
EXPECT_RUNG=1.2.109
EXPECT_OLDEST_RUNG=1.2.83     # rung-history ledger starts where the P263 stamp began (empty = skip)
BOOT_GREP="done — both dev"
R2_FORBIDDEN_PATH=/usr/bin/psql
CLASS_K_PSQL=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql
REDIS_PASSWORD=ledgersg_redis_dev_password
FORWARDER_SCRIPT=/repo/docker/z-sandbox-loopback-forwarder.py
FORWARDER_PORT=6379
FORWARDER_WAIT_SECONDS=10
RUNBOOK_SRC=/home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md
RUNBOOK_DST=/backup/RESTORE_RUNBOOK.md
# final sanity check (runs inside $C_API using the image's /opt/venv)
REPO_DIR=/home/project/Ledger-SG
SANITY_WORKDIR=/repo
SANITY_PYTHON=/opt/venv/bin/python
SANITY_API=http://127.0.0.1:8000
SANITY_DB_HOST=db
SANITY_DB_PORT=5432
SANITY_SCRIPT=docs/z_sandbox_sanity_check.py
SANITY_TAIL_LINES=5
SANITY_EXPECT="Total: 10 steps, 10 passed, 0 failed"
START_FORWARDER=1

[[ "${1:-}" == "--no-start" ]] && START_FORWARDER=0

# ---- root (docker needs it here) ------------------------------------------
if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
  exec sudo -- bash "$SCRIPT_PATH" "$@"
fi

cd "$SCRIPT_DIR"
if [[ -f "$ENV_FILE" ]]; then
  # shellcheck disable=SC1090
  source "$ENV_FILE"
fi

# ---- tiny test harness -----------------------------------------------------
PASSED=0
FAILED=0
FAILED_LIST=()
say()     { printf '%s\n' "$*"; }
section() { printf '\n\033[1;34m== %s ==\033[0m\n' "$*"; }
pass()    { PASSED=$((PASSED + 1)); printf '  \033[32mPASS\033[0m  %s\n' "$*"; }
fail()    { FAILED=$((FAILED + 1)); FAILED_LIST+=("$*"); printf '  \033[31mFAIL\033[0m  %s\n' "$*"; }
info()    { printf '  ----  %s\n' "$*"; }

psql_db() { docker exec "$C_DB" psql -U "$DB_USER" -d "$1" -tAc "$2"; }
schema_sql="'$(printf '%s' "$SCHEMAS" | sed "s/,/','/g")'"

# ---- 1. schema rung (every DB, not just the primary) -----------------------
section "1. schema rung (expect $EXPECT_RUNG)"
for db in $DBS; do
  # shellcheck disable=SC2086
  rung="$(psql_db "$db" \
    "SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1" 2>&1)"
  rc=$?
  rung_trim="$(printf '%s' "$rung" | tr -d '[:space:]')"
  if (( rc != 0 )); then
    fail "$db: schema rung query failed (psql exit $rc): $rung"
  elif [[ "$rung_trim" == "$EXPECT_RUNG" ]]; then
    pass "$db: core.schema_rung_history = $rung_trim"
  else
    fail "$db: schema rung is '$rung_trim', expected '$EXPECT_RUNG'"
  fi
done

# ---- 1b. rung ladder integrity ---------------------------------------------
section "1b. rung ladder integrity (core.schema_rung_history, $PRIMARY_DB)"
# NOTE: `max(version)` on a text column is LEXICOGRAPHIC ('1.2.99' > '1.2.109').
#       latest rung is taken by applied_at, and the numeric head via int[] sort.
ladder_sql="SELECT count(*) || '|' || count(DISTINCT version) || '|' ||
  (SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1) || '|' ||
  (SELECT version FROM core.schema_rung_history
     ORDER BY string_to_array(version,'.')::int[] DESC LIMIT 1) || '|' ||
  (SELECT version FROM core.schema_rung_history
     ORDER BY string_to_array(version,'.')::int[] ASC LIMIT 1)
FROM core.schema_rung_history"
ladder="$(psql_db "$PRIMARY_DB" "$ladder_sql" 2>&1)"
rc=$?
ladder_trim="$(printf '%s' "$ladder" | tr -d '[:space:]')"
if (( rc != 0 )); then
  fail "rung ladder query failed (psql exit $rc): $ladder"
elif [[ "$ladder_trim" == *"error"* || "$ladder_trim" == *"ERROR"* ]]; then
  fail "rung ladder query: $ladder"
else
  IFS='|' read -r n_rows n_uniq latest_by_time latest_num oldest_num <<<"$ladder_trim"
  info "rows=$n_rows distinct=$n_uniq newest(applied_at)=$latest_by_time newest(numeric)=$latest_num oldest(numeric)=$oldest_num"
  [[ "$n_rows" == "$n_uniq" ]] \
    && pass "no duplicate rungs ($n_rows rows, $n_uniq distinct versions)" \
    || fail "duplicate rungs: $n_rows rows but only $n_uniq distinct versions"
  [[ "$latest_by_time" == "$EXPECT_RUNG" ]] \
    && pass "latest rung by applied_at = $latest_by_time" \
    || fail "latest rung by applied_at is '$latest_by_time', expected '$EXPECT_RUNG'"
  if [[ -n "$EXPECT_OLDEST_RUNG" ]]; then
    [[ "$oldest_num" == "$EXPECT_OLDEST_RUNG" ]] \
      && pass "oldest rung (numeric) = $oldest_num" \
      || fail "oldest rung (numeric) is '$oldest_num', expected '$EXPECT_OLDEST_RUNG'"
  fi

  # head of the ladder (3 oldest rows) — informational
  head3="$(psql_db "$PRIMARY_DB" \
    "SELECT version || ' @ ' || applied_at FROM core.schema_rung_history ORDER BY applied_at LIMIT 3" 2>&1)"
  while IFS= read -r line; do [[ -n "$line" ]] && info "head: $line"; done <<<"$head3"
fi

# ---- 2. first-boot chain ---------------------------------------------------
section "2. first-boot chain (log line '$BOOT_GREP')"
boot_line="$(docker logs "$C_DB" 2>&1 | grep -F -- "$BOOT_GREP" | tail -1)"
if [[ -n "$boot_line" ]]; then
  pass "found: ${boot_line:0:120}"
else
  fail "no '$BOOT_GREP' line in the $C_DB logs"
fi

# ---- 3. census -------------------------------------------------------------
section "3. census (tables/policies per DB)"
census_sql="SELECT
  (SELECT count(*) FROM information_schema.tables
    WHERE table_schema IN ($schema_sql)
      AND table_name NOT LIKE 'auth\_%')
  || '/' ||
  (SELECT count(*) FROM pg_policies
    WHERE schemaname IN ($schema_sql))"
for db in $DBS; do
  # shellcheck disable=SC2086
  out="$(psql_db "$db" "$census_sql" 2>&1)"
  rc=$?
  if (( rc != 0 )); then
    fail "census $db: psql exit $rc — $out"
  else
    info "$db: $(printf '%s' "$out" | tr -d '[:space:]')  (tables/policies)"
    [[ -n "$(printf '%s' "$out" | tr -d '[:space:]')" ]] \
      && pass "census $db responded" \
      || fail "census $db returned nothing"
  fi
done

# ---- 4. §8a -----------------------------------------------------------------
section "4. §8a  R2 / class K"
if docker exec "$C_API" sh -c "test -e '$R2_FORBIDDEN_PATH'"; then
  fail "R2 broken: $R2_FORBIDDEN_PATH exists in $C_API"
else
  pass "R2 holds: no $R2_FORBIDDEN_PATH in $C_API"
fi
if docker exec "$C_API" sh -c "test -x '$CLASS_K_PSQL'"; then
  pass "class K holds: $CLASS_K_PSQL is executable"
else
  fail "class K broken: $CLASS_K_PSQL missing or not executable"
fi

# ---- 5. loopback forwarder ---------------------------------------------------
section "5. redis loopback forwarder (127.0.0.1:$FORWARDER_PORT)"
probe() {
  docker exec "$C_API" python3 -c \
    "import socket; socket.create_connection(('127.0.0.1',$FORWARDER_PORT),timeout=2).close()" \
    >/dev/null 2>&1
}
if probe; then
  pass "forwarder already listening"
elif (( START_FORWARDER == 0 )); then
  fail "forwarder not listening and --no-start given"
else
  docker exec -d -e "Z_SANDBOX_REDIS_PASSWORD=$REDIS_PASSWORD" \
    "$C_API" python3 "$FORWARDER_SCRIPT" || fail "could not start $FORWARDER_SCRIPT"
  ok=0
  for (( i = 0; i < FORWARDER_WAIT_SECONDS * 2; i++ )); do
    probe && { ok=1; break; }
    sleep 0.5
  done
  if (( ok )); then
    pass "forwarder started and listening on 127.0.0.1:$FORWARDER_PORT"
  else
    fail "forwarder not listening after ${FORWARDER_WAIT_SECONDS}s — see: docker logs $C_API"
  fi
fi

# ---- 6. /backup runbook -----------------------------------------------------
section "6. /backup/RESTORE_RUNBOOK.md"
if [[ ! -f "$RUNBOOK_SRC" ]]; then
  fail "source runbook missing on host: $RUNBOOK_SRC"
else
  if docker exec "$C_DB" mkdir -p /backup && \
     docker cp "$RUNBOOK_SRC" "$C_DB:$RUNBOOK_DST" && \
     docker exec "$C_DB" test -f "$RUNBOOK_DST"; then
    pass "copied $RUNBOOK_SRC -> $C_DB:$RUNBOOK_DST"
  else
    fail "could not copy runbook into $C_DB"
  fi
fi

# ---- 7. sanity check ---------------------------------------------------------
section "7. sanity check (expect $SANITY_EXPECT)"
if ! docker exec "$C_API" test -f "$SANITY_WORKDIR/$SANITY_SCRIPT"; then
  fail "sanity script not found in $C_API: $SANITY_WORKDIR/$SANITY_SCRIPT"
else
  sanity_cmd=(
    docker exec -w "$SANITY_WORKDIR" "$C_API" "$SANITY_PYTHON"
    "$SANITY_SCRIPT"
    --api "$SANITY_API"
    --db-host "$SANITY_DB_HOST"
    --db-port "$SANITY_DB_PORT"
    --db-name "$PRIMARY_DB"
    --db-user "$DB_USER"
  )
  # If DB_PASSWORD isn't explicitly set in the env file, read POSTGRES_PASSWORD
  # from $C_DB so non-default Z_SANDBOX_DB_PASSWORD deployments still work.
  sanity_db_pw="${DB_PASSWORD:-$(docker exec "$C_DB" sh -c 'printf %s "${POSTGRES_PASSWORD:-}"' 2>/dev/null || true)}"
  if [[ -n "$sanity_db_pw" ]]; then
    sanity_cmd+=(--db-password "$sanity_db_pw")
  fi

  sanity_out="$("${sanity_cmd[@]}" 2>&1)"
  sanity_rc=$?
  printf '%s\n' "$sanity_out" | tail -n "$SANITY_TAIL_LINES"
  if (( sanity_rc == 0 )) && grep -qF -- "$SANITY_EXPECT" <<<"$sanity_out"; then
    pass "sanity check exit 0 and reported '$SANITY_EXPECT'"
  elif (( sanity_rc == 0 )); then
    fail "sanity check exit 0 but no '$SANITY_EXPECT' in its output"
  else
    fail "sanity check exited $sanity_rc"
  fi
fi

# ---- summary -------------------------------------------------------------------
echo
if (( FAILED == 0 )); then
  printf '\033[1;32mALL CHECKS PASSED\033[0m (%d)\n' "$PASSED"
  exit 0
fi
printf '\033[1;31m%d PASSED, %d FAILED\033[0m\n' "$PASSED" "$FAILED"
for f in "${FAILED_LIST[@]}"; do printf '  - %s\n' "$f"; done
exit 1
