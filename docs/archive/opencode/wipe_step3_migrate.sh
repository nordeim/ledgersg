#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
cd ~/ledgersg/apps/backend
echo "=== migrate DEV (development settings, .env DB) ==="
.venv/bin/python manage.py migrate --noinput 2>&1 | tail -15
echo "dev migrate rc=${PIPESTATUS[0]}"
echo "=== migrate TEST (testing settings) ==="
DB_NAME=test_ledgersg_dev .venv/bin/python manage.py migrate --noinput --settings=config.settings.testing 2>&1 | tail -15
echo "test migrate rc=${PIPESTATUS[0]}"
echo "=== framework tables by schema (probe) ==="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "-- $db --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT schemaname, count(*) FROM pg_tables WHERE tablename LIKE 'django%' OR tablename LIKE 'auth%' OR tablename LIKE 'token_blacklist%' GROUP BY schemaname ORDER BY 1;"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'policies='||count(*) FROM pg_policies;"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'rel_rv='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v','p');"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT table_schema||'.'||table_name FROM information_schema.tables WHERE table_name LIKE 'django%' OR table_name LIKE 'auth%' OR table_name LIKE 'token_blacklist%' ORDER BY 1;"
done
echo "STEP3_MIGRATE_PROBE_DONE"
