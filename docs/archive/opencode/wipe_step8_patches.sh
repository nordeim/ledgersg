#!/usr/bin/env bash
set -u
cd ~/ledgersg
echo "=== BEFORE (grep discovery) ==="
grep -rn "host=localhost" apps/backend/tests/ --include="*.py" | cut -d: -f1,2
grep -rn "host=127.0.0.1" apps/backend/tests/ --include="*.py" | cut -d: -f1,2
grep -rn "/home/z/my-project" apps/backend/tests/ --include="*.py" | cut -d: -f1,2
grep -rn '"-h", "127.0.0.1"' apps/backend/tests/ --include="*.py" | cut -d: -f1,2
echo "=== APPLY WHOLE SET (one pass, explicit files; p215 EXCLUDED, p110 env-driven untouched) ==="
SOCK=/home/u413004886/pgrun
sed -i "s/host=localhost/host=$SOCK/g" \
  apps/backend/tests/invariants/test_journal_insert_seal_p224.py \
  apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py \
  apps/backend/tests/security/test_posting_txid_immutability_p227.py \
  apps/backend/tests/security/test_journal_db_invariants_p236.py
sed -i "s|/home/z/my-project/pg/root/usr/lib/postgresql/17/bin|$HOME/pgsql/usr/pgsql-17/bin|g" \
  apps/backend/tests/security/test_schema_rung_history_p244.py \
  apps/backend/tests/security/test_migration_runner_p263.py
sed -i 's/"-h", "127\.0\.0\.1"/"-h", "\/home\/u413004886\/pgrun"/g' \
  apps/backend/tests/security/test_schema_rung_history_p244.py \
  apps/backend/tests/security/test_migration_runner_p263.py
sed -i "s/host=127.0.0.1/host=$SOCK/g" \
  apps/backend/tests/security/test_schema_rung_history_p244.py \
  apps/backend/tests/gst/test_settlement_cash_linkage_p245.py
echo "=== AFTER (expect only p215 assertion data + p110 fallback candidate) ==="
grep -rn "host=localhost" apps/backend/tests/ --include="*.py" || echo "no host=localhost left"
grep -rn "host=127.0.0.1" apps/backend/tests/ --include="*.py" || echo "no host=127 left"
grep -rn "/home/z/my-project" apps/backend/tests/ --include="*.py" || echo "no sandbox path left"
grep -rn '"-h", "127.0.0.1"' apps/backend/tests/ --include="*.py" || echo "no -h 127 left"
echo "=== git diff stat ==="
git diff --stat
echo "PATCH_APPLIED"
