#!/usr/bin/env bash
# Baseline pytest run 1 (expect 2092 passed)
cd /home/z/my-project/ledgersg/apps/backend
.venv/bin/python -m pytest -q 2>&1 | tail -5 > /tmp/pytest_run1.txt
echo "EXIT=$?" >> /tmp/pytest_run1.txt
