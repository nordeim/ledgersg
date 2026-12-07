#!/usr/bin/env bash
# Env setup leg: backend venv
set -uo pipefail
cd /home/z/my-project/ledgersg/apps/backend
python3 -m venv .venv || { echo "VENV_FAIL"; exit 1; }
.venv/bin/pip install --upgrade pip 2>&1 | tail -1
.venv/bin/pip install -e ".[dev]" 2>&1 | tail -3
.venv/bin/pip install pip-audit 2>&1 | tail -1
.venv/bin/python -c "import django; print('django', django.__version__)"
echo "VENV_LEG_OK"
