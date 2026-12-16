#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/backend
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun"
export DB_USER=ledgersg
rm -f /tmp/pytest-refresh.log
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-refresh.log 2>&1 &
echo "pytest pid $!"
sleep 45
tail -3 /tmp/pytest-refresh.log
