#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/backend
echo "== pip install -e .[dev] (Django 6.0.11) =="
taskset -c 0,1 .venv/bin/pip install -e ".[dev]" 2>&1 | tail -8
taskset -c 0,1 .venv/bin/python -c "import django; print('django', django.__version__)"
taskset -c 0,1 .venv/bin/python manage.py check 2>&1 | tail -5
echo "== npm install (web) =="
cd ~/ledgersg/apps/web
taskset -c 0,1 npm install 2>&1 | tail -5
node --version; npm --version
