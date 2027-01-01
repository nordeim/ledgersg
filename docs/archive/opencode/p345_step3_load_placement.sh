#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== drop + recreate both DBs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS $db;"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE $db OWNER ledgersg;"
done

echo "=== fresh schema load (v1.2.109) on both DBs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -v ON_ERROR_STOP=1 \
    --set=app_password=CHANGE_ME_IN_PRODUCTION \
    -f ~/ledgersg/apps/backend/database_schema.sql > "/tmp/schema_$db.log" 2>&1
  echo "$db rc=$? errors=$(grep -c '^ERROR' "/tmp/schema_$db.log" || true)"
done

echo "=== census after load ==="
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

echo "=== framework migrate both ==="
cd ~/ledgersg/apps/backend
.venv/bin/python manage.py migrate --noinput 2>&1 | tail -2
DB_NAME=test_ledgersg_dev .venv/bin/python manage.py migrate --noinput --settings=config.settings.testing 2>&1 | tail -2

echo "=== idempotent placement fix (single pass; drop order built in) ==="
# DEV: move the auth pair to public, re-point the permission FK
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE IF EXISTS core.auth_group SET SCHEMA public;" >/dev/null && echo "  ok: dev auth_group moved"
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE IF EXISTS core.auth_group_permissions SET SCHEMA public;" >/dev/null && echo "  ok: dev auth_group_permissions moved"
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissio_permission_id_84c5c92e_fk_auth_perm;" >/dev/null && echo "  ok: dev FK dropped"
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "DROP TABLE IF EXISTS core.auth_permission;" >/dev/null && echo "  ok: dev core.auth_permission dropped"
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE public.auth_group_permissions ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;" >/dev/null && echo "  ok: dev FK re-added"
for t in django_celery_beat_periodictask django_admin_log django_celery_beat_clockedschedule \
         django_celery_beat_crontabschedule django_celery_beat_intervalschedule \
         django_celery_beat_periodictasks django_celery_beat_solarschedule django_session \
         token_blacklist_blacklistedtoken token_blacklist_outstandingtoken django_content_type; do
  psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -v ON_ERROR_STOP=1 -c "DROP TABLE IF EXISTS core.$t;" >/dev/null || { echo "  FAIL on core.$t"; exit 1; }
done
echo "  ok: dev core framework copies dropped"

# TEST: keep the pair in core, drop the permission intruder, re-point the FK
psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE core.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissio_permission_id_84c5c92e_fk_auth_perm;" >/dev/null && echo "  ok: test FK dropped"
psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -c "DROP TABLE IF EXISTS core.auth_permission;" >/dev/null && echo "  ok: test core.auth_permission dropped"
psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -c "ALTER TABLE core.auth_group_permissions ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;" >/dev/null && echo "  ok: test FK re-added"
for t in django_celery_beat_periodictask django_admin_log django_celery_beat_clockedschedule \
         django_celery_beat_crontabschedule django_celery_beat_intervalschedule \
         django_celery_beat_periodictasks django_celery_beat_solarschedule django_session \
         token_blacklist_blacklistedtoken token_blacklist_outstandingtoken django_content_type; do
  psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -c "DROP TABLE IF EXISTS core.$t;" >/dev/null || { echo "  FAIL on core.$t"; exit 1; }
done
echo "  ok: test core framework copies dropped"

echo "=== census after placement (expect dev 48/158, test 50/158) ==="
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
echo "=== residuals + FKs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "--- $db ---"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -t -A -c "
    SELECT n.nspname || '.' || c.relname FROM pg_catalog.pg_class c
      JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
      WHERE c.relkind='r' AND n.nspname='core'
        AND (c.relname LIKE 'django_%' OR c.relname LIKE 'auth_%' OR c.relname LIKE 'token_blacklist_%')
      ORDER BY 1;"
done
psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -t -A -c "SELECT 'dev FK: ' || pg_get_constraintdef(oid) FROM pg_constraint WHERE conname='auth_group_permissio_permission_id_84c5c92e_fk_auth_perm';"
psql -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -t -A -c "SELECT 'test FK: ' || pg_get_constraintdef(oid) FROM pg_constraint WHERE conname='auth_group_permissio_permission_id_84c5c92e_fk_auth_perm';"

echo "=== ledger stamp v1.2.109 ==="
cd ~/ledgersg
env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change \
    PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql" \
    PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev \
    apps/backend/.venv/bin/python scripts/_stamp_schema_rung.py \
    --applied-by wipe-fresh-load
echo "STEP34_DONE"
