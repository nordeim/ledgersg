#!/bin/bash
# Leg 2: backend venv
set -x
cd /home/z/my-project/ledgersg/apps/backend
python3 -m venv .venv
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install -e ".[dev]" -q
.venv/bin/pip install pip-audit -q
rc=$?
echo "$rc" > /tmp/env-venv.done
exit $rc
