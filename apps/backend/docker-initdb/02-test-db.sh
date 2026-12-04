#!/bin/bash
# P93/P94: the contained backend stack must serve the pytest suite too.
# database_schema.sql is loaded by 01-schema.sql into $POSTGRES_DB
# (ledgersg_dev); this bootstrap creates test_ledgersg_dev when absent
# and loads the SAME schema file into it — the P62 both-databases
# doctrine (config/settings/testing.py reads DB_NAME from the
# environment, default test_ledgersg_dev). Runs only on a FIRST boot
# (an empty data volume), like every docker-entrypoint-initdb.d script.
# P94: the schema mount is guarded (a missing mount fails fast with a
# clear message instead of a cryptic psql error) and the both-database
# landing is echoed (visible in `docker compose logs db`).
set -euo pipefail

SCHEMA_FILE=/docker-entrypoint-initdb.d/01-schema.sql

if [ ! -f "$SCHEMA_FILE" ]; then
    echo "[02-test-db] ERROR: $SCHEMA_FILE is not mounted — the compose must" >&2
    echo "[02-test-db] mount ./database_schema.sql into /docker-entrypoint-initdb.d/" >&2
    exit 1
fi

echo "[02-test-db] creating test_ledgersg_dev when absent (the P62 both-databases doctrine)..."

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    SELECT 'CREATE DATABASE test_ledgersg_dev'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'test_ledgersg_dev')\gexec
EOSQL

echo "[02-test-db] loading database_schema.sql into test_ledgersg_dev..."

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname test_ledgersg_dev \
    -f "$SCHEMA_FILE"

echo "[02-test-db] done — both dev databases carry the SQL-First schema (ledgersg_dev + test_ledgersg_dev)"
