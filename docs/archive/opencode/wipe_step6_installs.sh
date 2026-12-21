#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== pip install -e .[dev] (django-stubs bump) ==="
cd ~/ledgersg/apps/backend
taskset -c 0,1 .venv/bin/pip install -e ".[dev]" > /tmp/pip-install.log 2>&1
echo "pip rc=$?"; tail -5 /tmp/pip-install.log
.venv/bin/python -c "import django; print('django', django.__version__)"
.venv/bin/python -c "import django_stubs; print('django-stubs ok')" 2>&1 | head -2
.venv/bin/python manage.py check 2>&1 | tail -5
echo "=== npm install ==="
cd ~/ledgersg/apps/web
taskset -c 0,1 npm install > /tmp/npm-install.log 2>&1
echo "npm rc=$?"; tail -8 /tmp/npm-install.log
echo "INSTALLS_DONE"
