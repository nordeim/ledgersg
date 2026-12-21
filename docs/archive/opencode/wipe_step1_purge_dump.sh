#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== BEFORE ==="
ls -d ~/backups/pre-* 2>/dev/null || echo "(none)"
du -sh ~/backups/* 2>/dev/null || true
df -h ~ | tail -1
# Purge older backups FIRST (operator order)
for d in ~/backups/pre-*; do
  [ -e "$d" ] || continue
  echo "purging $d"
  rm -rf "$d"
done
echo "=== AFTER PURGE ==="
ls -d ~/backups/pre-* 2>/dev/null || echo "(none left)"
# ONE fresh rollback pair
B=~/backups/pre-wipe-$(date -u +%Y%m%dT%H%M%S)
mkdir -p "$B"
echo "fresh dump dir: $B"
pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -f "$B/ledgersg_dev.dump" && echo "dev dump rc=0"
pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -f "$B/test_ledgersg_dev.dump" && echo "test dump rc=0"
for f in "$B"/*.dump; do printf "%s TOC lines: " "$f"; pg_restore -l "$f" | wc -l; ls -lh "$f"; done
echo "DUMP_OK $B"
df -h ~ | tail -1
