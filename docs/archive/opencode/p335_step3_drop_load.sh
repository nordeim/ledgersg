#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== drop + recreate both DBs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $db;"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE $db OWNER ledgersg;"
done

echo "=== fresh schema load (v1.2.108) on both DBs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -v ON_ERROR_STOP=1 \
    --set=app_password=CHANGE_ME_IN_PRODUCTION \
    -f ~/ledgersg/apps/backend/database_schema.sql > "/tmp/schema_$db.log" 2>&1
  echo "$db rc=$? errors=$(grep -c '^ERROR' "/tmp/schema_$db.log" || true)"
done

echo "=== census probe ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -t -A -c "
    SELECT '$db objects=' || count(*) FROM pg_catalog.pg_class c
      JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit')
        AND c.relkind IN ('r','v');"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -t -A -c "
    SELECT '$db policies=' || count(*) FROM pg_catalog.pg_policy p
      JOIN pg_catalog.pg_class c ON c.oid=p.polrelid
      JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
      WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit');"
done
echo "STEP3_DONE"
