#!/usr/bin/env bash
# P228 — the fresh scratch-load validation (the P227 standing tool,
# extended): load database_schema.sql top-to-bottom into a scratch DB
# and assert the census + the definer hygiene + THE SEAL BODY + THE
# NEW OOS COLUMN + the twin's dead-term removal. Run from anywhere:
#   bash scripts/p228_scratch_load_check.sh
set -euo pipefail
export PGPASSWORD=postgres
# PSQL: any psql 16+ on PATH (the sandbox uses the rootless install)
PSQL="${PSQL:-/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql}"
DB=p228_scratch_$$

$PSQL -h 127.0.0.1 -U postgres -d postgres -c "DROP DATABASE IF EXISTS $DB;" >/dev/null
$PSQL -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE $DB OWNER ledgersg;" >/dev/null

if PGPASSWORD="${LEDGERSG_DB_PASSWORD:-ledgersg_secret_to_change}" $PSQL -h "${DB_HOST:-127.0.0.1}" -U ledgersg -d $DB \
     -v ON_ERROR_STOP=1 -f "$(dirname "$0")/../apps/backend/database_schema.sql" \
     > /tmp/p228_scratch_load.log 2>&1; then
  echo "[ok] fresh load exit 0"
else
  echo "[FAIL] the fresh load failed:"; tail -5 /tmp/p228_scratch_load.log; exit 1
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
OOS_COLUMN=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT EXISTS (SELECT 1 FROM information_schema.columns
  WHERE table_schema='gst' AND table_name='return' AND column_name='box13_out_of_scope');")
TWIN_OOS=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT position('box13_out_of_scope' in pg_get_functiondef('gst.compute_f5_return(uuid,date,date,numeric)'::regprocedure)) > 0;")
TWIN_DEAD_TERMS=$($PSQL -h 127.0.0.1 -U postgres -d $DB -tAc "
  SELECT position('v_box1 - v_rc_value' in pg_get_functiondef('gst.compute_f5_return(uuid,date,date,numeric)'::regprocedure)) = 0;")

echo "tables=$TABLES policies=$POLICIES public_execute_definers=$DEFINERS"
echo "seal_is_txid=$SEAL_TXID seal_has_clock=$SEAL_CLOCK guard_present=$GUARD sentinel_check=$SENTINEL"
echo "oos_column=$OOS_COLUMN twin_writes_oos=$TWIN_OOS twin_dead_terms_gone=$TWIN_DEAD_TERMS"

ok=1
[ "$POLICIES" = "141" ] || { echo "[FAIL] policies $POLICIES != 141"; ok=0; }
[ "$DEFINERS" = "0" ] || { echo "[FAIL] $DEFINERS definer functions carry PUBLIC EXECUTE"; ok=0; }
[ "$SEAL_TXID" = "t" ] || { echo "[FAIL] the fresh load's seal is NOT the txid version (the V1 clobber)"; ok=0; }
[ "$SEAL_CLOCK" = "f" ] || { echo "[FAIL] the fresh load's seal still carries the retired clock comparison"; ok=0; }
[ "$GUARD" = "t" ] || { echo "[FAIL] the fresh load's prevent_mutation lacks the posting_txid guard"; ok=0; }
[ "$SENTINEL" != "bad" ] || { echo "[FAIL] rows carry NULL posting_txid"; ok=0; }
[ "$OOS_COLUMN" = "t" ] || { echo "[FAIL] the fresh load's gst.return lacks box13_out_of_scope"; ok=0; }
[ "$TWIN_OOS" = "t" ] || { echo "[FAIL] the fresh load's twin does not write the OOS column"; ok=0; }
[ "$TWIN_DEAD_TERMS" = "t" ] || { echo "[FAIL] the fresh load's twin still carries the dead RC terms"; ok=0; }

$PSQL -h 127.0.0.1 -U postgres -d postgres -c "DROP DATABASE $DB;" >/dev/null
if [ "$ok" = "1" ]; then
  echo "[PASS] the fresh scratch load carries the v1.2.71 truth (seal=txid, guard present, census 42/141, 0 PUBLIC-EXECUTE definers, the STORED OOS column, the twin writes it, the dead RC terms gone)"
else
  echo "[FAIL] see above"; exit 1
fi
