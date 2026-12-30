#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg
export PGHOST="$HOME/pgrun" PGUSER=ledgersg
export PGPASSWORD=ledgersg_secret_to_change
# the zero-skip recipe (PR-4 + the P335 container log): PG_BIN must be the
# BINARY path — a directory shape makes the live-psql families PermissionError
export PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"

echo "=== rg present? ==="
~/bin/rg --version | head -1 || echo "NO_RG"

echo "=== ruff set 1 ==="
cd ~/ledgersg/apps/backend
taskset -c 0,1 .venv/bin/ruff check . 2>&1 | tail -2; echo "ruff1 rc=${PIPESTATUS[0]}"
echo "=== ruff set 2: extended select ==="
taskset -c 0,1 .venv/bin/ruff check --select \
  W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 \
  apps common config tests 2>&1 | tail -2; echo "ruff2 rc=${PIPESTATUS[0]}"
echo "=== ruff set 3: scripts ==="
cd ~/ledgersg
taskset -c 0,1 apps/backend/.venv/bin/ruff check scripts/ 2>&1 | tail -2; echo "ruff3 rc=${PIPESTATUS[0]}"
echo "=== tsc ==="
cd ~/ledgersg/apps/web
taskset -c 0,1 npx tsc --noEmit 2>&1 | tail -3; echo "tsc rc=${PIPESTATUS[0]}"
echo "=== eslint ==="
taskset -c 0,1 npx eslint . 2>&1 | tail -3; echo "eslint rc=${PIPESTATUS[0]}"

echo "=== launch pytest (background, single process) ==="
cd ~/ledgersg/apps/backend
rm -f /tmp/pytest-p335.log
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-p335.log 2>&1 &
echo "pytest pid=$!"
sleep 6
head -3 /tmp/pytest-p335.log || true
echo "BATTERY_LAUNCHED"
