#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
echo "=== canonical reset (post-battery cleanup of rls_smoke residue) ==="
export DB_HOST="$HOME/pgrun" DB_PORT=5432 DB_NAME=ledgersg_dev DB_USER=ledgersg DB_PASSWORD=ledgersg_secret_to_change
apps/backend/.venv/bin/python scripts/reset_substrate.py 2>&1 | tail -6
echo "reset rc=${PIPESTATUS[0]}"
echo "=== restore backend test patches (web test fix STAYS - documented upstream defect) ==="
git checkout -- apps/backend/tests/
git status --short
echo "=== watchdog final ==="
python3 ~/ledgersg_watchdog.py --status
for n in watchdog watchdog-guard; do printf "%s pidfile=%s\n" "$n" "$(cat /tmp/daemon-$n.pid 2>/dev/null)"; done
pgrep -af "ledgersg_watchdog[.]py"
echo "=== backups ==="
ls -d ~/backups/pre-* 2>/dev/null; du -sh ~/backups/* 2>/dev/null
echo "STEP17_DONE"
