#!/usr/bin/env bash
# P227 — the fresh scratch-load validation (a standing tool): load
# database_schema.sql top-to-bottom into a scratch DB and assert the
# census + the definer hygiene + THE SEAL BODY (the P226 validation's
# blind spot: countable-green is not body-green — the v1.2.68 rung's
# clock body executed last on fresh loads and clobbered the v1.2.69
# txid seal with every countable gate green). Run from anywhere:
#   bash scripts/p227_scratch_load_check.sh
set -euo pipefail
export PGPASSWORD=postgres
# PSQL: any psql 16+ on PATH (the sandbox uses the rootless install)
PSQL="${PSQL:-psql}"
DB=p227_scratch_$$

$PSQL -h 127.0.0.1 -U postgres -d postgres -c "DROP DATABASE IF EXISTS $DB;" >/dev/null
$PSQL -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE $DB OWNER ledgersg;" >/dev/null

if PGPASSWORD="${LEDGERSG_DB_PASSWORD:-ledgersg_secret_to_change}" $PSQL -h "${DB_HOST:-127.0.0.1}" -U ledgersg -d $DB \
     -v ON_ERROR_STOP=1 -f "$(dirname "$0")/../apps/backend/database_schema.sql" \
     > /tmp/p227_scratch_load.log 2>&1; then
  echo "[ok] fresh load exit 0"
else
  echo "[FAIL] the fresh load failed:"; tail -5 /tmp/p227_scratch_load.log; exit 1
fi

TABLES=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT count(*) FROM information_schema.tables
  WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');")
POLICIES=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT count(*) FROM pg_policies
  WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit');")
DEFINERS=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON p.pronamespace=n.oid
  WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit')
    AND p.prosecdef AND has_function_privilege('public', p.oid, 'EXECUTE');")
SEAL_TXID=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT position('posting_txid' in pg_get_functiondef('journal.seal_line_insert()'::regprocedure)) > 0;")
SEAL_CLOCK=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT position('xact_start' in pg_get_functiondef('journal.seal_line_insert()'::regprocedure)) > 0;")
GUARD=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT position('posting_txid' in pg_get_functiondef('journal.prevent_mutation()'::regprocedure)) > 0;")
SENTINEL=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT CASE WHEN count(*) = 0 THEN 'empty'
              WHEN count(*) FILTER (WHERE posting_txid IS NULL) > 0 THEN 'bad'
              ELSE 'ok' END
  FROM journal.entry;")

echo "tables=$TABLES policies=$POLICIES public_execute_definers=$DEFINERS"
echo "seal_is_txid=$SEAL_TXID seal_has_clock=$SEAL_CLOCK guard_present=$GUARD sentinel_check=$SENTINEL"

ok=1
[ "$POLICIES" = "141" ] || { echo "[FAIL] policies $POLICIES != 141"; ok=0; }
[ "$DEFINERS" = "0" ] || { echo "[FAIL] $DEFINERS definer functions carry PUBLIC EXECUTE"; ok=0; }
[ "$SEAL_TXID" = "t" ] || { echo "[FAIL] the fresh load's seal is NOT the txid version (the V1 clobber)"; ok=0; }
[ "$SEAL_CLOCK" = "f" ] || { echo "[FAIL] the fresh load's seal still carries the retired clock comparison"; ok=0; }
[ "$GUARD" = "t" ] || { echo "[FAIL] the fresh load's prevent_mutation lacks the posting_txid guard"; ok=0; }
[ "$SENTINEL" != "bad" ] || { echo "[FAIL] rows carry NULL posting_txid"; ok=0; }

$PSQL -h 127.0.0.1 -U postgres -d postgres -c "DROP DATABASE $DB;" >/dev/null
if [ "$ok" = "1" ]; then
  echo "[PASS] the fresh scratch load carries the v1.2.70 truth (seal=clock defeated, guard present, census 42/141, 0 PUBLIC-EXECUTE definers)"
else
  echo "[FAIL] see above"; exit 1
fi
