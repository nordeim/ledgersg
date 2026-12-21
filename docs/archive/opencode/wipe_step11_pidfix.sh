#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== before: actual ==="
pgrep -af "ledgersg_watchdog[.]py" || true
echo "watchdog pidfile=$(cat /tmp/daemon-watchdog.pid 2>/dev/null) guard pidfile=$(cat /tmp/daemon-watchdog-guard.pid 2>/dev/null)"
echo "=== anchored kill actual watchdog+guard ==="
for pid in $(pgrep -f "ledgersg_watchdog[.]py"); do echo "TERM $pid"; kill "$pid" 2>/dev/null || true; done
sleep 4
pgrep -af "ledgersg_watchdog[.]py" || echo "both stopped"
rm -f /tmp/daemon-watchdog.pid /tmp/daemon-watchdog-guard.pid
echo "=== start watchdog ==="
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
sleep 12
echo "watchdog pidfile=$(cat /tmp/daemon-watchdog.pid 2>/dev/null)"
pgrep -af "ledgersg_watchdog[.]py" || true
python3 ~/ledgersg_watchdog.py --status 2>&1 | tail -9
echo "=== start guard ==="
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'
sleep 12
echo "guard pidfile=$(cat /tmp/daemon-watchdog-guard.pid 2>/dev/null)"
pgrep -af "ledgersg_watchdog[.]py" || true
echo "=== heartbeat ==="
cat ~/watchdog.heartbeat
echo "STEP11_DONE"
