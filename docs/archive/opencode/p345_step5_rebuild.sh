#!/usr/bin/env bash
set -eu
export PATH="$HOME/bin:$HOME/node24/bin:$PATH"

echo "=== npm install (lockfile changed) ==="
cd ~/ledgersg/apps/web
npm install --no-audit --no-fund 2>&1 | tail -3

echo "=== web rebuild (18 src files changed) ==="
rm -rf .next/standalone
CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack 2>&1 | tail -10
cp -r .next/static .next/standalone/.next/
test -f .next/standalone/server.js && echo "standalone ready"
echo "STEP5_DONE"
