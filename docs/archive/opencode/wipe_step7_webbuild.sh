#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/web
rm -rf .next/standalone
echo "build start $(date -u +%H:%M:%S)" > /tmp/webbuild-status.log
nohup env CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack > /tmp/webbuild.log 2>&1 &
echo "build pid=$!"
sleep 5
pgrep -af "next build" | head -3 || true
echo "WEBBUILD_LAUNCHED"
