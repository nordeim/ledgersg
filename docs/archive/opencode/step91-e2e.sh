#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/web
echo "== npm audit (full) =="; taskset -c 0,1 npm audit 2>&1 | tail -3
echo "== npm audit prod =="; taskset -c 0,1 npm audit --omit=dev 2>&1 | tail -3
echo "== e2e mobile-nav-ci (timeboxed 540s) =="
timeout 540 env E2E_API_URL=http://194.164.64.163:8000 PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 CI= \
  taskset -c 0,1 npx playwright test e2e/mobile-nav-ci.spec.ts --workers=1 2>&1 | tail -25
echo "e2e_exit=$?"
