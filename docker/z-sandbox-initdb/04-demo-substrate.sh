#!/bin/bash
# P166 — the z-dev-sandbox initdb step 4: the both-databases VERIFICATION
# (the demo substrate itself needs the API answering — initdb cannot
# wait for that; the bootstrap runs as the documented post-up step in
# docker/README.md, exactly as the sandbox's own §9 sequence).
#
# 03-app-role.sh (the preceding step) stamps the completion marker the
# db healthcheck gates on. This step runs AFTER it as the chain's own
# final assertion: the dev and test databases must carry the SAME
# domain-object count (the P62 both-databases doctrine — the suite runs
# against test_ledgersg_dev while the dev server serves ledgersg_dev;
# a drift here is a fresh-boot failure the suite would take hours to
# find). It FAILS the init chain on drift — the official entrypoint's
# ON_ERROR_STOP contract aborts the boot loudly instead.
set -euo pipefail

DB_DEV="${POSTGRES_DB:-ledgersg_dev}"
DB_TEST="${POSTGRES_TEST_DB:-test_ledgersg_dev}"

OBJECTS_SQL="SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
   WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit')
   AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"

DEV_OBJECTS=$(psql -U "${POSTGRES_USER:-ledgersg}" -d "$DB_DEV" -tAc "$OBJECTS_SQL")
TEST_OBJECTS=$(psql -U "${POSTGRES_USER:-ledgersg}" -d "$DB_TEST" -tAc "$OBJECTS_SQL")

if [ "$DEV_OBJECTS" != "$TEST_OBJECTS" ]; then
    echo "[04-verify] FATAL: schema drift — $DB_DEV has $DEV_OBJECTS domain objects," >&2
    echo "[04-verify]         $DB_TEST has $TEST_OBJECTS. The init chain aborts." >&2
    exit 3
fi

echo "[04-verify] z-sandbox init chain verified: $DEV_OBJECTS domain objects in BOTH databases"
