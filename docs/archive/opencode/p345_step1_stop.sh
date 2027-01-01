#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== purge the accepted P335 rollback set ==="
rm -rf ~/backups/pre-wipe-20261230T131615
ls -d ~/backups/pre-* 2>/dev/null || echo "no pre-* sets remain"

echo "=== fresh rollback pair ==="
B=~/backups/pre-wipe-$(date -u +%Y%m%dT%H%M%S)
mkdir -p "$B"
pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -f "$B/ledgersg_dev.dump"
pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -f "$B/test_ledgersg_dev.dump"
for f in "$B"/*.dump; do
  echo "$f TOC=$(pg_restore -l "$f" | wc -l)"
done
echo "BACKUP_DIR=$B"

echo "=== anchored stop (watchdog first; PG stays up) ==="
pkill -TERM -f "ledgersg_watchdog[.]py" || true
sleep 2
for p in /tmp/daemon-backend.pid /tmp/daemon-backend8001.pid /tmp/daemon-web.pid \
         /tmp/daemon-bridge-web.pid /tmp/daemon-bridge-api.pid; do
  [ -f "$p" ] && kill "$(cat "$p")" 2>/dev/null || true
done
[ -f ~/redis/redis.pid ] && kill "$(cat ~/redis/redis.pid)" 2>/dev/null || true
sleep 3
pgrep -af "runserver|next-server|standalone/server[.]js|unixbridge[.]py|redis-server.*16379|ledgersg_watchdog[.]py" || echo "all stopped (PG intentionally up)"
pg_isready -h "$HOME/pgrun" -U ledgersg
echo "STEP12_DONE"
