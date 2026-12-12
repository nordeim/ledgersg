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
# P110: the chain is FAIL-CLOSED — after the schema loads, BOTH
# databases' domain-object and policy counts are PROBED and compared
# to the expected pair (the health check's own constants contract); a
# mismatch ABORTS the boot (the container dies loudly at first-boot,
# never silently serving a partial schema — the fresh-volume class
# this sprint reproduced live: a forward reference in the schema file
# killed the initdb chain mid-load and the restart loop then SKIPPED
# initdb on the PG_VERSION-carrying volume, leaving a 30-object
# ledgersg_dev behind a "healthy" pg_isready).
set -euo pipefail

SCHEMA_FILE=/docker-entrypoint-initdb.d/01-schema.sql
TEST_DB="${POSTGRES_TEST_DB:-test_ledgersg_dev}"
DEV_DB="${POSTGRES_DB:-ledgersg_dev}"

# P110: the expected end-state — the same pair check_docker_health.py
# pins (42 domain objects across the seven domain schemas / 141 RLS
# policies — the live census at v1.2.51+: the P139 webauthn rung's two
# tables + six policies [37/123 -> 39/129, the P141 repair]; P186 adds
# gst.retained_asset + its four §17b policies [40/133 -> 41/137,
# the P189 rung; the P186 line kept verbatim below];
# gst.reminder_delivery + its four §17b policies [39/129 -> 40/133,
# the outbox rung — the FIRST new table since P139]). A fresh volume
# that lands anything else is a BROKEN boot.
# P197 in-step: the email-outbox rung (core.email_outbox + its four
# §17b policies) moves the pair 41/137 -> 42/141
# P201 in-step: the F5↔FILED-F8 cross-type overlap rung (v1.2.58) is
# TRIGGER-BODY-ONLY — gst.enforce_gst_period_overlap's sibling
# predicate extends across types (an F5 candidate refuses against F5
# siblings of any status AND against FILED/AMENDED F8 siblings); the
# pair HOLDS at 42/141 (a function body moves neither the object nor
# the policy count).
EXPECTED_DOMAIN_OBJECTS=42
EXPECTED_POLICIES=141

if [ ! -f "$SCHEMA_FILE" ]; then
    echo "[02-test-db] ERROR: $SCHEMA_FILE is not mounted — the compose must" >&2
    echo "[02-test-db] mount ./database_schema.sql into /docker-entrypoint-initdb.d/" >&2
    exit 1
fi

# P110: the fail-closed count probe — one SQL statement, the same pair
# the runtime health check asserts. Echoes "<objects> <policies>".
count_pair() {
    local db="$1"
    psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT (SELECT count(*) FROM information_schema.tables
                  WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit'))
             || ' ' || (SELECT count(*) FROM pg_policies)"
}

verify_or_die() {
    local db="$1" label="$2"
    local pair objects policies
    pair=$(count_pair "$db")
    objects="${pair%% *}"
    policies="${pair##* }"
    echo "[02-test-db] ${label}: ${objects} domain objects / ${policies} RLS policies (expected ${EXPECTED_DOMAIN_OBJECTS}/${EXPECTED_POLICIES})"
    if [ "$objects" != "$EXPECTED_DOMAIN_OBJECTS" ] || [ "$policies" != "$EXPECTED_POLICIES" ]; then
        echo "[02-test-db] ERROR: ${label} landed ${objects}/${policies} — expected" >&2
        echo "[02-test-db] ${EXPECTED_DOMAIN_OBJECTS}/${EXPECTED_POLICIES}. A partial schema must" >&2
        echo "[02-test-db] never boot. Aborting the first-boot initdb here (the container" >&2
        echo "[02-test-db] dies loudly instead of serving a broken stack)." >&2
        exit 1
    fi
}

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

# P110: the fail-closed verification — BOTH databases (the dev
# database's load happened in the 01-schema.sql step before this
# script ran), the same pair the runtime health check pins.
verify_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_or_die "$TEST_DB" "the test database ${TEST_DB}"

echo "[02-test-db] done — both dev databases carry the SQL-First schema v${SCHEMA_VERSION} (${DEV_DB} + ${TEST_DB}), each verified at ${EXPECTED_DOMAIN_OBJECTS} domain objects / ${EXPECTED_POLICIES} RLS policies"
