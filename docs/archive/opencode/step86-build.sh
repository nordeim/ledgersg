#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "== stop watchdog+guard, backends, web (by pidfile) =="
for f in /tmp/daemon-watchdog.pid /tmp/daemon-watchdog-guard.pid /tmp/daemon-backend.pid /tmp/daemon-backend8001.pid /tmp/daemon-web.pid; do
  if [ -f "$f" ]; then p=$(cat "$f"); kill "$p" 2>/dev/null && echo "killed $f pid=$p"; fi
done
sleep 5
pgrep -f "ledgersg_watchdog.py|runserver 0.0.0.0:800|next-server|standalone/server.js" | head || echo "all stopped (no matching procs)"
curl -s -m 5 -o /dev/null -w "backend8000 after stop: %{http_code}\n" http://194.164.64.163:8000/api/v1/health/ || echo "backend8000 down (expected)"
echo "== launch next build (background) =="
cd ~/ledgersg/apps/web
rm -rf .next/standalone
nohup taskset -c 0,1 env CIRCLE_NODE_TOTAL=3 npx next build --webpack > /tmp/next-build-refresh.log 2>&1 &
echo "build pid $! ; log /tmp/next-build-refresh.log"
sleep 20; tail -5 /tmp/next-build-refresh.log
