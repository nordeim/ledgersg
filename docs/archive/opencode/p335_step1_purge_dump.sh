#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== pre-work watchdog status ==="
python3 ~/ledgersg_watchdog.py --status || true

echo "=== purge the accepted P306-era rollback set ==="
rm -rf ~/backups/pre-wipe-20261226T003913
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
echo "STEP1_DONE"
