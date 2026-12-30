#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"

echo "=== ledger stamp v1.2.108 ==="
cd ~/ledgersg
env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change \
    PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql" \
    PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev \
    apps/backend/.venv/bin/python scripts/_stamp_schema_rung.py \
    --applied-by wipe-fresh-load

echo "=== pip reinstall (pyproject changed) ==="
cd ~/ledgersg/apps/backend
taskset -c 0,1 .venv/bin/pip install -e ".[dev]" 2>&1 | tail -3

echo "=== web rebuild (57 src files changed) ==="
cd ~/ledgersg/apps/web
rm -rf .next/standalone
CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack 2>&1 | tail -12
cp -r .next/static .next/standalone/.next/
test -f .next/standalone/server.js && echo "standalone ready"
echo "STEP5_DONE"
