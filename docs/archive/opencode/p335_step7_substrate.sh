#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
# NOTE: deliberately NO DB_HOST/DB_USER/DB_PASSWORD exports — PR-4/FIX-5
# removed the setdefault poisoning; the tools must resolve DB config from
# apps/backend/.env exactly like the app does.

echo "=== bootstrap substrate ==="
bash scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 2>&1 | tail -15
echo "bootstrap rc=${PIPESTATUS[0]}"

echo "=== canonical reset ==="
apps/backend/.venv/bin/python scripts/reset_substrate.py 2>&1 | tail -10
echo "reset rc=${PIPESTATUS[0]}"
echo "STEP7_DONE"
