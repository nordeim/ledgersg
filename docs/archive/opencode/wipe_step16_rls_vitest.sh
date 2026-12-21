#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== rls_smoke ==="
cd ~/ledgersg
apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log 2>&1 | tail -25
echo "rls rc=${PIPESTATUS[0]}"
echo "=== launch vitest ==="
cd ~/ledgersg/apps/web
rm -f /tmp/vitest.log
nohup taskset -c 0,1 npm test > /tmp/vitest.log 2>&1 &
echo "vitest pid=$!"
sleep 5
tail -3 /tmp/vitest.log || true
echo "STEP16_DONE"
