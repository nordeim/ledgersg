#!/usr/bin/env bash
# Env setup leg: rootless PostgreSQL via the repo's own installer
set -uo pipefail
cd /home/z/my-project/ledgersg
export PG_BASE=/home/z/my-project/pg
bash docs/setup_pg_z.sh 2>&1
echo "PG_LEG_EXIT=$?"
