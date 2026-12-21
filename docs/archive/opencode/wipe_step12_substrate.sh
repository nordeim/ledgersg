#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
echo "=== bootstrap substrate ==="
bash scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 2>&1 | tail -25
echo "bootstrap rc=${PIPESTATUS[0]}"
echo "=== canonical reset ==="
apps/backend/.venv/bin/python scripts/reset_substrate.py 2>&1 | tail -15
echo "reset rc=${PIPESTATUS[0]}"
echo "STEP12_DONE"
