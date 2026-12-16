#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
echo "== rls_smoke vs :8001 =="
taskset -c 0,1 apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log 2>&1 | tail -25
echo "rls_exit=${PIPESTATUS[0]}"
echo "== vitest launch (background) =="
cd ~/ledgersg/apps/web
rm -f /tmp/vitest-refresh.log
nohup taskset -c 0,1 npm test > /tmp/vitest-refresh.log 2>&1 &
echo "vitest pid $!"
sleep 30
tail -3 /tmp/vitest-refresh.log
