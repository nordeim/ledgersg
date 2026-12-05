#!/bin/bash
# P95: the least-privilege serving switch's provisioning step.
#
# database_schema.sql (§15) creates the application role ledgersg_app
# with the documented placeholder password CHANGE_ME_IN_PRODUCTION; the
# api/celery/beat services connect AS that role (A05: never the
# POSTGRES_USER superuser, for whom FORCE ROW LEVEL SECURITY is inert).
# This step sets the serving password from POSTGRES_APP_PASSWORD
# (cluster-wide — roles are cluster-level, so both databases inherit
# it) with the schema's parity default, so the 13 RLS tests that connect
# directly as ledgersg_app keep working unchanged. Runs only on a FIRST
# boot (an empty data volume), like every docker-entrypoint-initdb.d
# script — a later password change is an ALTER ROLE the operator runs
# through `./backend_api_service_docker.sh db`.
set -euo pipefail

if [ -z "${POSTGRES_APP_PASSWORD:-}" ]; then
    echo "[03-app-role] ERROR: POSTGRES_APP_PASSWORD is not set — the" >&2
    echo "[03-app-role] compose must provide it (the schema's parity" >&2
    echo "[03-app-role] default is CHANGE_ME_IN_PRODUCTION)." >&2
    exit 1
fi

echo "[03-app-role] setting the ledgersg_app serving password (cluster-wide, both databases)..."

psql -v ON_ERROR_STOP=1 \
    -v app_password="$POSTGRES_APP_PASSWORD" \
    --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    ALTER ROLE ledgersg_app WITH LOGIN PASSWORD :'app_password';
EOSQL

echo "[03-app-role] the api/celery/beat services connect as ledgersg_app (the least-privilege role — FORCE RLS applies; the superuser never serves)."
echo "[03-app-role] done — the contained stack is the RLS-proving environment."
