#!/bin/bash
# P93: the contained backend stack must serve the pytest suite too.
# database_schema.sql is loaded by 01-schema.sql into $POSTGRES_DB
# (ledgersg_dev); this bootstrap creates test_ledgersg_dev when absent
# and loads the SAME schema file into it — the P62 both-databases
# doctrine (config/settings/testing.py reads DB_NAME from the
# environment, default test_ledgersg_dev). Runs only on a FIRST boot
# (an empty data volume), like every docker-entrypoint-initdb.d script.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    SELECT 'CREATE DATABASE test_ledgersg_dev'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'test_ledgersg_dev')\gexec
EOSQL

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname test_ledgersg_dev \
    -f /docker-entrypoint-initdb.d/01-schema.sql
