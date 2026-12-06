#!/bin/bash
# P93/P94: the contained backend stack must serve the pytest suite too.
# database_schema.sql is loaded by 01-schema.sql into $POSTGRES_DB
# (ledgersg_dev); this bootstrap creates the test database when absent
# and loads the SAME schema file into it — the P62 both-databases
# doctrine (config/settings/testing.py reads DB_NAME from the
# environment, default test_ledgersg_dev). Runs only on a FIRST boot
# (an empty data volume), like every docker-entrypoint-initdb.d script.
# P94: the schema mount is guarded (a missing mount fails fast with a
# clear message instead of a cryptic psql error) and the both-database
# landing is echoed (visible in `docker compose logs db`).
# P98: the test database NAME is env-driven (POSTGRES_TEST_DB, default
# test_ledgersg_dev — the parity name the pytest suite and the 13 RLS
# tests expect; a cloud deployment may carry its own naming scheme
# without editing this file).
set -euo pipefail

SCHEMA_FILE=/docker-entrypoint-initdb.d/01-schema.sql
TEST_DB="${POSTGRES_TEST_DB:-test_ledgersg_dev}"

if [ ! -f "$SCHEMA_FILE" ]; then
    echo "[02-test-db] ERROR: $SCHEMA_FILE is not mounted — the compose must" >&2
    echo "[02-test-db] mount ./database_schema.sql into /docker-entrypoint-initdb.d/" >&2
    exit 1
fi

echo "[02-test-db] creating ${TEST_DB} when absent (the P62 both-databases doctrine)..."

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    SELECT 'CREATE DATABASE ${TEST_DB}'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${TEST_DB}')\gexec
EOSQL

echo "[02-test-db] loading database_schema.sql into ${TEST_DB}..."

# P102: the schema VERSION the volume is booting on, echoed into
# `docker compose logs db` — the stale-volume class (a volume that
# first booted on an older schema file never re-runs initdb, and the
# file version drift was invisible; the log line names what the
# volume actually loaded at first boot).
SCHEMA_VERSION=$(grep -m1 -oE 'Version:[[:space:]]+[0-9]+\.[0-9]+\.[0-9]+' "$SCHEMA_FILE" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' || echo "unknown")
echo "[02-test-db] schema file version: v${SCHEMA_VERSION}"

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname "$TEST_DB" \
    -f "$SCHEMA_FILE"

# P106: the POLICY count joins the version echo — the stale-volume drift
# pair (a volume that first booted on an older schema file never re-runs
# initdb; the log line names what the volume actually loaded).
POLICY_COUNT=$(psql -tA --username "$POSTGRES_USER" --dbname "$TEST_DB" \
    -c "SELECT count(*) FROM pg_policies" 2>/dev/null || echo "unknown")

echo "[02-test-db] done — both dev databases carry the SQL-First schema v${SCHEMA_VERSION} (${POSTGRES_DB} + ${TEST_DB}) — ${POLICY_COUNT} RLS policies"
