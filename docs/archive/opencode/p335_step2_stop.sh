#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== 1) stop supervisors by anchored match ==="
pkill -TERM -f "ledgersg_watchdog[.]py" || true
sleep 2

echo "=== 2) stop services via daemonize pidfiles ==="
for p in /tmp/daemon-backend.pid /tmp/daemon-backend8001.pid /tmp/daemon-web.pid \
         /tmp/daemon-bridge-web.pid /tmp/daemon-bridge-api.pid; do
  [ -f "$p" ] && kill "$(cat "$p")" 2>/dev/null || true
done

echo "=== 3) redis down; PG STAYS UP (the P306 lesson) ==="
[ -f ~/redis/redis.pid ] && kill "$(cat ~/redis/redis.pid)" 2>/dev/null || true
sleep 3

echo "=== residual process check ==="
pgrep -af "runserver|next-server|standalone/server[.]js|unixbridge[.]py|redis-server.*16379|ledgersg_watchdog[.]py" || echo "all stopped (PG intentionally up)"
echo "=== PG check ==="
pg_isready -h "$HOME/pgrun" -U ledgersg
echo "STEP2_DONE"
