#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
echo "=== anchored stop: watchdog+guard first (bracket form) ==="
pkill -TERM -f "ledgersg_watchdog[.]py" || true
sleep 3
pgrep -af "ledgersg_watchdog[.]py" && echo "WARN watchdog still present" || echo "watchdog+guard stopped"
echo "=== stop services via pidfiles ==="
for p in /tmp/daemon-backend.pid /tmp/daemon-backend8001.pid /tmp/daemon-web.pid /tmp/daemon-bridge-web.pid /tmp/daemon-bridge-api.pid; do
  if [ -f "$p" ]; then pid=$(cat "$p"); echo "kill $p pid=$pid"; kill "$pid" 2>/dev/null || true; fi
done
sleep 4
echo "=== leftover service procs (expect none except maybe next-server child) ==="
pgrep -af "runserver|next-server|standalone/server[.]js|unixbridge[.]py" || echo "backends/web/bridges stopped"
echo "=== stop redis (PG stays UP for drop/load) ==="
if [ -f ~/redis/redis.pid ]; then kill "$(cat ~/redis/redis.pid)" 2>/dev/null || true; echo "redis kill sent"; fi
sleep 2
pgrep -af "redis-server.*16379" || echo "redis stopped"
echo "=== PG still up? connections? ==="
pg_ctl -D ~/pgdata status || echo "PG DOWN - restarting"
pg_ctl -D ~/pgdata status >/dev/null 2>&1 || pg_ctl -D ~/pgdata -l ~/pgdata/server.log start
sleep 2
psql -h "$HOME/pgrun" -U ledgersg -d postgres -tAc "SELECT datname, count(*) FROM pg_stat_activity WHERE pid IS NOT NULL GROUP BY datname ORDER BY 1;"
echo "=== drop + recreate both DBs ==="
psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS ledgersg_dev WITH (FORCE);"
psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS test_ledgersg_dev WITH (FORCE);"
psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE ledgersg_dev OWNER ledgersg;"
psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;"
echo "=== fresh load v1.2.96 both ==="
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -v ON_ERROR_STOP=1 --set=app_password=CHANGE_ME_IN_PRODUCTION -f ~/ledgersg/apps/backend/database_schema.sql > "/tmp/schema_$db.log" 2>&1
  echo "$db rc=$?"
  echo -n "$db ERROR lines: "; grep -c "^ERROR" "/tmp/schema_$db.log" || true
  tail -3 "/tmp/schema_$db.log"
done
echo "=== census probes (post-load, expect dev==test) ==="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "-- $db --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'policies='||count(*) FROM pg_policies;"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'rel_rv='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v','p');"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -tAc "SELECT 'tables='||count(*) FROM pg_tables WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit');"
done
echo "STEP2_DONE"
