#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/web
cp -r .next/static .next/standalone/.next/ && echo "static copied: $(ls .next/standalone/.next/static | head -3 | tr '\n' ' ')"
cd ~/ledgersg/apps/backend
python3 ~/ledgersg/scripts/daemonize.py backend /tmp/backend.log "$PWD" \
  /usr/bin/bash -lc 'exec .venv/bin/python manage.py runserver 0.0.0.0:8000 --noreload'
python3 ~/ledgersg/scripts/daemonize.py backend8001 /tmp/backend-8001.log "$PWD" \
  /usr/bin/bash -lc 'export DB_USER=ledgersg_app DB_PASSWORD=CHANGE_ME_IN_PRODUCTION DB_HOST=/home/u413004886/pgrun DB_PORT=5432; exec .venv/bin/python manage.py runserver 0.0.0.0:8001 --noreload'
sleep 12
curl -s -m 15 -o /dev/null -w "backend8000 health: %{http_code}\n" http://194.164.64.163:8000/api/v1/health/
curl -s -m 15 -o /dev/null -w "backend8001 health: %{http_code}\n" http://194.164.64.163:8001/api/v1/health/
cd ~/ledgersg/apps/web
python3 ~/ledgersg/scripts/daemonize.py web /tmp/web.log "$PWD" \
  /usr/bin/bash -lc 'exec env PORT=3000 HOSTNAME=0.0.0.0 NODE_ENV=production taskset -c 0,1 node .next/standalone/server.js'
sleep 15
curl -s -m 15 -o /dev/null -w "web3000 root: %{http_code} (307 expected)\n" http://194.164.64.163:3000/
curl -s -m 15 -o /dev/null -w "web3000 login: %{http_code}\n" http://194.164.64.163:3000/login
echo "== clean restart watchdog+guard (anchored pids) =="
for p in $(pgrep -f "^python3 /home/u413004886/ledgersg_watchdog.py"); do echo "killing watchdog pid $p"; kill "$p" 2>/dev/null; done
sleep 3
mkdir -p ~/logs
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'
sleep 18
echo "watchdog pidfile=$(cat /tmp/daemon-watchdog.pid) actual=$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py$' | head -1)"
echo "guard pidfile=$(cat /tmp/daemon-watchdog-guard.pid) actual=$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py --guard' | head -1)"
head -3 ~/watchdog.heartbeat
python3 ~/ledgersg_watchdog.py --status; echo "status_exit=$?"
tail -3 ~/logs/watchdog.log | cut -c1-140
