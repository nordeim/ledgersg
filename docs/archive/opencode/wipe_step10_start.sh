#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
echo "=== start watchdog ==="
cd ~/ledgersg/apps/backend
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
echo "watchdog daemonize rc=$?"
for i in 1 2 3 4 5 6; do
  sleep 30
  echo "-- status poll $i $(date -u +%H:%M:%S) --"
  python3 ~/ledgersg_watchdog.py --status 2>&1 | tail -10
  python3 ~/ledgersg_watchdog.py --status >/dev/null 2>&1 && break || true
done
echo "=== start guard ==="
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'
echo "guard daemonize rc=$?"
sleep 25
echo "=== pidfile vs actual ==="
for n in watchdog watchdog-guard backend backend8001 web bridge-web bridge-api; do
  printf "%s pidfile=%s\n" "$n" "$(cat /tmp/daemon-$n.pid 2>/dev/null || echo MISSING)"
done
pgrep -af "ledgersg_watchdog[.]py" || true
pgrep -af "runserver|standalone/server[.]js|unixbridge[.]py" | head -10 || true
echo "=== redis flush via venv (dbs 0+1) ==="
cd ~/ledgersg/apps/backend
.venv/bin/python - <<'PY'
import redis, pathlib
pw = pathlib.Path.home().joinpath(".redis_pass").read_text().strip()
for db in (0, 1):
    r = redis.Redis(host="194.164.64.163", port=16379, password=pw, db=db)
    print(f"db{db} flushed={r.flushdb()}")
PY
echo "=== in-box health ==="
curl -s http://194.164.64.163:8000/api/v1/health/ | head -c 300; echo
curl -s -o /dev/null -w "8001 health %{http_code}\n" http://194.164.64.163:8001/api/v1/health/
curl -s -o /dev/null -w "web3000 %{http_code}\n" http://194.164.64.163:3000/
echo "STEP10_DONE"
