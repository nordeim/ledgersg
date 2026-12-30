#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$HOME/node24/bin:$PATH"

echo "=== start watchdog ==="
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
echo "watchdog launched; waiting 75s for convergence"
sleep 75
python3 ~/ledgersg_watchdog.py --status || true

echo "=== Redis flush AFTER redis is up ==="
cd ~/ledgersg/apps/backend
.venv/bin/python - <<'PY'
import redis, pathlib
pw = pathlib.Path.home().joinpath(".redis_pass").read_text().strip()
for db in (0, 1):
    r = redis.Redis(host="194.164.64.163", port=16379, password=pw, db=db)
    print(f"db{db} flushed={r.flushdb()}")
PY

echo "=== start guard ==="
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'
sleep 25

echo "=== pidfile vs actual ==="
for n in watchdog watchdog-guard; do
  pf=/tmp/daemon-$n.pid
  [ -f "$pf" ] && echo "$n pidfile=$(cat $pf)"
done
pgrep -af "ledgersg_watchdog[.]py"
echo "STEP6_DONE"
