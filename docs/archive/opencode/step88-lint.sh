#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/backend
echo "== ruff (bare) =="; taskset -c 0,1 .venv/bin/ruff check . 2>&1 | tail -3; echo "ruff_bare_exit=${PIPESTATUS[0]}"
echo "== ruff (mechanical select) =="
taskset -c 0,1 .venv/bin/ruff check --select W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 apps common config tests 2>&1 | tail -3; echo "ruff_mech_exit=${PIPESTATUS[0]}"
cd ~/ledgersg/apps/web
echo "== tsc =="; taskset -c 0,1 npx tsc --noEmit 2>&1 | tail -5; echo "tsc_exit=${PIPESTATUS[0]}"
echo "== eslint =="; taskset -c 0,1 npx eslint . 2>&1 | tail -5; echo "eslint_exit=${PIPESTATUS[0]}"
echo "== pip-audit =="; taskset -c 0,1 ~/ledgersg/apps/backend/.venv/bin/pip-audit 2>&1 | tail -4 || taskset -c 0,1 ~/ledgersg/apps/backend/.venv/bin/python -m pip_audit 2>&1 | tail -4 || echo "pip-audit not installed in venv (note only)"
