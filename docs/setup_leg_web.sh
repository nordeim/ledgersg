#!/usr/bin/env bash
# Env setup leg: web node_modules + matching chromium
set -uo pipefail
cd /home/z/my-project/ledgersg/apps/web
npm install 2>&1 | tail -3 || { echo "NPM_FAIL"; exit 1; }
npx playwright install chromium 2>&1 | tail -2
npx playwright --version
ls /home/z/.cache/ms-playwright/ 2>/dev/null
echo "WEB_LEG_OK"
