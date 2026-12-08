#!/bin/bash
# Leg 3: web node_modules + matching chromium (AFTER npm install resolves the version)
set -x
cd /home/z/my-project/ledgersg/apps/web
npm install --no-audit --no-fund 2>&1 | tail -3
npx playwright install chromium 2>&1 | tail -2
npx playwright --version
ls /home/z/.cache/ms-playwright/ > /tmp/env-web-chromium-list.txt
rc=$?
echo "$rc" > /tmp/env-web.done
exit $rc
