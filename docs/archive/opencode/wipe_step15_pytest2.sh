#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun"
cd ~/ledgersg/apps/backend
rm -f /tmp/pytest-full2.log
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-full2.log 2>&1 &
echo "pytest2 pid=$!"
sleep 5
head -2 /tmp/pytest-full2.log || true
echo "LAUNCHED2"
