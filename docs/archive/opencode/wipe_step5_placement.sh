#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== DEV placement ==="
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -f /tmp/placement_dev.sql
echo "dev placement rc=$?"
echo "=== TEST placement ==="
psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -f /tmp/placement_test.sql
echo "test placement rc=$?"
echo "=== verify census + FK + framework homes ==="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "-- $db --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'policies='||count(*) FROM pg_policies;"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'rel_rv='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v','p');"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT schemaname, count(*) FROM pg_tables WHERE tablename LIKE 'django%' OR tablename LIKE 'auth%' OR tablename LIKE 'token_blacklist%' GROUP BY schemaname ORDER BY 1;"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT conrelid::regclass AS tbl, conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE contype='f' AND conrelid::regclass::text LIKE '%auth_group_permissions';"
done
echo "=== ledger stamp both DBs ==="
cd ~/ledgersg
env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin" PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev apps/backend/.venv/bin/python scripts/_stamp_schema_rung.py --applied-by wipe-fresh-load
echo "stamp rc=$?"
echo "STEP5_DONE"
