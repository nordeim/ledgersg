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
# pins (46 domain objects across the seven domain schemas / 151 RLS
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
# P239 in-step: the settlement-allocation ledger rung (v1.2.78 —
# gst.settlement_allocation + its THREE §17b policies, NO delete)
# moves the pair 42/141 -> 43/144 (the first object move since P197)
# P240 in-step: the claim-then-verify lifecycle rung (v1.2.79 —
# core.uen_claim + its THREE §17b policies, NO delete) moves the
# pair 43/144 -> 44/147 (the register's second object move)
# P241 in-step: the sole-filer break-glass record rung (v1.2.80 —
# core.filing_break_glass + its THREE §17b policies, NO delete)
# moves the pair 44/147 -> 45/150 (the register's third object move)
EXPECTED_DOMAIN_OBJECTS=48
# P285 in-step: 157 -> 158 (the RLS purge rung — the invoicenow_coverage
# DELETE policy; the rebuild sweep becomes real under FORCE RLS)
EXPECTED_POLICIES=158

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

# P332 interplay (2026-12-30 note): database_schema.sql now opens with a
# populated-database GUARD — a load over a database that already carries
# the LedgerSG schemas REFUSES (ON_ERROR_STOP aborts, nothing touched)
# unless psql is given -v ledgersg_force_reload=1. This chain only ever
# loads FRESH databases (an empty volume; the CREATE DATABASE above), so
# the guard passes by construction. NEVER add ledgersg_force_reload here:
# a populated test database means the volume is not fresh — reinit
# (down -v) or apply the rung host-side (scripts/apply_p332_rung.py).

# P110: the fail-closed verification — BOTH databases (the dev
# database's load happened in the 01-schema.sql step before this
# script ran), the same pair the runtime health check pins.
verify_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P223 (the audit-writer truth pair, initdb-time): the same two probes
# check_docker_health.py now runs at steady state — proving the FIRST
# boot landed the writer truths, not just the counts.
# (a) the merged-audit-vocabulary census: the count pair above is
#     blind to the P221/P222 missing-comma class (a merged CHECK
#     literal keeps every count green while refusing every
#     IGDS/MFA emit); the word-list probe answers 0 merged words.
# (b) the append_event organisation existence check (LSG8-M09): a
#     BOGUS core.organisation UUID must RAISE — the live-row SELECT
#     replaced the P221 bare assignment at v1.2.67+.
verify_writer_or_die() {
    local db="$1" label="$2"
    local merged_words append_refused
    merged_words=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM (SELECT unnest(string_to_array(replace(replace(pg_get_constraintdef(oid), 'ARRAY[', ''), ']::character varying[])', ''), ',')) AS w FROM pg_constraint WHERE conname = 'chk_event_log_action') t WHERE w LIKE '%WITHDRAWNMFA%' OR w LIKE '%LOCKEDMFA%' OR w LIKE '%OPERATOR_UNLOCKRECOVERY%'" | tr -d '[:space:]')
    if [ "$merged_words" != "0" ]; then
        echo "[02-test-db] ERROR: ${label} carries ${merged_words} merged audit-vocabulary" >&2
        echo "[02-test-db] words (the P221/P222 missing-comma class — a merged CHECK" >&2
        echo "[02-test-db] literal silently refuses every IGDS/MFA emit). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: 0 merged audit-vocabulary words (the 39 separate words verified)"
    append_refused=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT audit.append_event(NULL::uuid, 'LOGIN', 'core', 'organisation', '00000000-0000-0000-0000-0000000000ff'::uuid, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)" 2>&1 || true)
    if ! echo "$append_refused" | grep -q "audit append"; then
        echo "[02-test-db] ERROR: ${label}'s append_event did NOT refuse a bogus organisation" >&2
        echo "[02-test-db] UUID (the LSG8-M09 existence check is absent — the schema file" >&2
        echo "[02-test-db] predates the P223 fix). Aborting the first-boot initdb here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: append_event refuses a nonexistent organisation (the LSG8-M09 existence check)"
    # P226 (the definer EXECUTE hygiene, initdb-time — LSG9-L01/LSG10-L01):
    # no SECURITY DEFINER function in the domain schemas may carry
    # PUBLIC EXECUTE (an implicit privilege-escalation surface any role
    # on the cluster could invoke). The v1.2.69 rung narrows the family;
    # a stale volume still carrying PUBLIC execute surfaces UNHEALTHY.
    local public_definers
    public_definers=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace WHERE p.prosecdef AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND has_function_privilege('public', p.oid, 'EXECUTE')" | tr -d '[:space:]')
    if [ "$public_definers" != "0" ]; then
        echo "[02-test-db] ERROR: ${label} carries ${public_definers} SECURITY DEFINER" >&2
        echo "[02-test-db] functions with PUBLIC EXECUTE (the P226 hygiene rung is absent —" >&2
        echo "[02-test-db] the schema file predates v1.2.69). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: 0 PUBLIC-EXECUTE SECURITY DEFINER functions (the P226 hygiene)"
    # P227 (the fresh-load seal truth, initdb-time — this session's own
    # CRITICAL find): the LOADED seal_line_insert body must be the
    # v1.2.69+ txid version. On the newest-first changelog ladder the
    # pre-P227 file's v1.2.68 rung re-defined the function BELOW the
    # v1.2.69 rewrite — a fresh top-to-bottom load executed the older
    # clock body LAST and silently clobbered the txid seal (exit 0,
    # census green, the DEFEATED seal). The canonical definition now
    # lives in ONE place; this probe asserts the loaded body.
    local seal_body
    seal_body=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT pg_get_functiondef('journal.seal_line_insert()'::regprocedure)" 2>/dev/null || true)
    if ! printf '%s' "$seal_body" | grep -q 'posting_txid'; then
        echo "[02-test-db] ERROR: ${label}'s seal_line_insert is not the txid version" >&2
        echo "[02-test-db] (no posting_txid in the loaded body — the fresh load landed a" >&2
        echo "[02-test-db] stale clock-based seal; the schema file predates the P227" >&2
        echo "[02-test-db] fresh-load fix). Aborting." >&2
        exit 1
    fi
    if printf '%s' "$seal_body" | grep -q 'xact_start'; then
        echo "[02-test-db] ERROR: ${label}'s seal still carries the retired clock comparison" >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the lineage seal is the txid version (the P227 fresh-load truth)"
}

verify_writer_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_writer_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P229 (the register-retirement rung, initdb-time): the same two probes
# check_docker_health.py runs at steady state — the FIRST boot must
# land the v1.2.72 truths, not just the counts (a column addition and a
# privilege narrowing move neither the object nor the policy count).
# (a) the access-revocation cutoff column (core.app_user.
#     access_revoked_before) — the resource-layer revocation seam;
# (b) the §15 reference-grant shape — no DELETE on core.app_user, the
#     three reference tables read-only to ledgersg_app.
verify_p229_rung_or_die() {
    local db="$1" label="$2"
    local p229_column p229_grants
    p229_column=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM information_schema.columns \
         WHERE table_schema='core' AND table_name='app_user' AND column_name='access_revoked_before'" | tr -d '[:space:]')
    if [ "$p229_column" != "1" ]; then
        echo "[02-test-db] ERROR: ${label} lacks core.app_user.access_revoked_before" >&2
        echo "[02-test-db] (the volume predates v1.2.72 — the P229 register-retirement rung)." >&2
        echo "[02-test-db] Aborting the first-boot initdb here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: access_revoked_before present (the v1.2.72 cutoff column)"
    # P230: the EXHAUSTIVE census — all TEN revoked privileges (the
    # pre-P230 probe sampled one per table; a partial drift read healthy):
    # app_user DELETE + the three DML kinds on each of the three reference
    # tables. The healthy answer is ten pipe-joined falses.
    p229_grants=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT has_table_privilege('ledgersg_app','core.app_user','DELETE') || '|' ||
                has_table_privilege('ledgersg_app','core.currency','INSERT') || '|' ||
                has_table_privilege('ledgersg_app','core.currency','UPDATE') || '|' ||
                has_table_privilege('ledgersg_app','core.currency','DELETE') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_type','INSERT') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_type','UPDATE') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_type','DELETE') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_sub_type','INSERT') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_sub_type','UPDATE') || '|' ||
                has_table_privilege('ledgersg_app','coa.account_sub_type','DELETE')" | tr -d '[:space:]' | sed 's/false/f/g; s/true/t/g')
    if [ "$p229_grants" != "f|f|f|f|f|f|f|f|f|f" ]; then
        echo "[02-test-db] ERROR: ${label}'s reference grants read ${p229_grants}" >&2
        echo "[02-test-db] (expected ten falses — the §15 reference-grant rung is absent;" >&2
        echo "[02-test-db] the schema file predates v1.2.72). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the reference grants are read-only (the §15 v1.2.72 shape)"
}
verify_p229_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p229_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"


# P236 (the journal-invariant backstop rung, v1.2.77): the same three
# probes check_docker_health.py runs at steady state — the FIRST boot
# must land the v1.2.77 trigger bodies, not just the counts (a volume
# initialised from a pre-v1.2.77 schema file silently admits the
# audit reports' journal trio: a one-sided transaction-currency pair,
# an out-of-period entry_date, a forged posting lineage).
verify_p236_rung_or_die() {
    local db="$1" label="$2"
    local balance_arm period_window txid_force
    balance_arm=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='journal' AND p.proname='validate_balance' AND p.prosrc LIKE '%round(debit * exchange_rate, 4)%'" | tr -d '[:space:]')
    if [ "$balance_arm" != "1" ]; then
        echo "[02-test-db] ERROR: ${label}'s validate_balance lacks the base-vs-transaction" >&2
        echo "[02-test-db] arm (the schema file predates v1.2.77). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: validate_balance carries the base-vs-transaction arm (v1.2.77)"
    period_window=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='journal' AND p.proname='enforce_period_date_window' AND p.prosrc LIKE '%fiscal period runs%'" | tr -d '[:space:]')
    if [ "$period_window" != "1" ]; then
        echo "[02-test-db] ERROR: ${label} lacks the period-window backstop trigger" >&2
        echo "[02-test-db] (the schema file predates v1.2.77). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the period-window backstop trigger is live (v1.2.77)"
    txid_force=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='journal' AND p.proname='force_posting_txid' AND p.prosrc LIKE '%txid_current()%'" | tr -d '[:space:]')
    if [ "$txid_force" != "1" ]; then
        echo "[02-test-db] ERROR: ${label} lacks the posting-txid INSERT force trigger" >&2
        echo "[02-test-db] (the schema file predates v1.2.77). Aborting." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the posting-txid INSERT force trigger is live (v1.2.77)"
}
verify_p236_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p236_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P263 (the audits' migration-provenance family + this session's own
# live lesson): ARM the rung-history stamp on BOTH databases. The
# p244 a3 gate in the pytest suite reads the APPLY-PATH row for the
# schema's current version (applied_by != 'fresh-boot', checksum =
# the live schema file's sha256) — a plain initdb load seeds only the
# fresh-boot row, so the container-run suite hits the gate's
# environmental failure. The initdb load IS this stack's apply path
# (the z-sandbox runner's own documented P244 arming step, landed at
# FIRST BOOT so the contained stack's pytest is green out of the
# box). P294/Wave B: the value tells the truth about the path —
# 'initdb-apply', never 'manual' (the provenance-honesty doctrine;
# the health probe's apply-path stamp only demands
# applied_by <> 'fresh-boot', which the honest value satisfies).
SCHEMA_HASH=$(sha256sum "$SCHEMA_FILE" | cut -d' ' -f1)
for db in "$DEV_DB" "$TEST_DB"; do
    psql --username "$POSTGRES_USER" --dbname "$db" -tAc \
        "UPDATE core.schema_rung_history SET applied_by='initdb-apply', checksum='${SCHEMA_HASH}' WHERE version='${SCHEMA_VERSION}' AND applied_by='fresh-boot'" >/dev/null
    echo "[02-test-db] ${db}: rung-history stamp armed (v${SCHEMA_VERSION}, the initdb-apply path)"
done

# P294 (the payment-retention rung, v1.2.100, initdb-time): the same
# posture check_docker_health.py runs at steady state — the FIRST
# boot must land banking.payment's org FK as ON DELETE RESTRICT (an
# FK action move changes neither the object nor the policy count, so
# the P110 pair above is blind to it; a volume initialised from a
# pre-v1.2.100 schema file silently carries the CASCADE posture the
# statutory payment record must never have).
verify_p294_rung_or_die() {
    local db="$1" label="$2"
    local fk_actions
    fk_actions=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_constraint \
         WHERE conrelid = 'banking.payment'::regclass \
         AND contype = 'f' \
         AND confrelid = 'core.organisation'::regclass \
         AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'" | tr -d '[:space:]')
    if [ "$fk_actions" != "1" ]; then
        echo "[02-test-db] ERROR: ${label}'s banking.payment org FK is not the" >&2
        echo "[02-test-db] RESTRICT posture (the schema file predates v1.2.100 — the" >&2
        echo "[02-test-db] statutory payment record must never read as" >&2
        echo "[02-test-db] org-delete-cascadable). Aborting the first-boot initdb here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: banking.payment's org FK reads ON DELETE RESTRICT (the v1.2.100 payment-retention rung)"
}
verify_p294_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p294_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P310 (the apportionment-provenance rung, v1.2.103, initdb-time): the
# same posture check_docker_health.py runs at steady state — the FIRST
# boot must land journal.entry's source_type CHECK carrying
# GST_APPORTIONMENT (a CHECK move changes neither the object nor the
# policy count, so the P110 pair above is blind to it; a volume
# initialised from a pre-v1.2.103 schema file silently refuses the
# filing seam's statutory apportionment adjustment INSERT).
verify_p310_rung_or_die() {
    local db="$1" label="$2"
    local source_type_value
    source_type_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
        "SELECT count(*) FROM pg_constraint \
         WHERE conrelid = 'journal.entry'::regclass \
         AND conname = 'entry_source_type_check' \
         AND pg_get_constraintdef(oid) LIKE '%GST_APPORTIONMENT%'" | tr -d '[:space:]')
    if [ "$source_type_value" != "1" ]; then
        echo "[02-test-db] ERROR: ${label}'s journal.entry source_type CHECK lacks" >&2
        echo "[02-test-db] GST_APPORTIONMENT (the schema file predates v1.2.103 — the" >&2
        echo "[02-test-db] filing seam's statutory apportionment adjustment cannot" >&2
        echo "[02-test-db] post its honest provenance). Aborting the first-boot initdb here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: journal.entry's source_type CHECK carries GST_APPORTIONMENT (the v1.2.103 apportionment-provenance rung)"
}
verify_p310_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p310_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P312 (the statutory-evidence org-FK RESTRICT rung, v1.2.103, initdb-time):
# the same posture check_docker_health.py runs at steady state — the FIRST
# boot must land both RESTRICT FKs (gst.threshold_snapshot + banking.
# bank_transaction — an FK-action move is census-blind, so the count pair
# above is blind to it; a volume initialised from a pre-v1.2.103 schema
# file silently CASCADE-deletes the statutory evidence).
verify_p312_rung_or_die() {
    local db="$1" label="$2"
    for table in gst.threshold_snapshot banking.bank_transaction; do
        local restrict_value
        restrict_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c \
            "SELECT count(*) FROM pg_constraint \
             WHERE conrelid = '${table}'::regclass \
             AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'" | tr -d '[:space:]')
        if [ "$restrict_value" -lt "1" ]; then
            echo "[02-test-db] ERROR: ${label}'s ${table} org FK lacks ON" >&2
            echo "[02-test-db] DELETE RESTRICT (the schema file predates v1.2.103 — the" >&2
            echo "[02-test-db] statutory-evidence rows can be CASCADE-deleted). Aborting here." >&2
            exit 1
        fi
        echo "[02-test-db] ${label}: ${table}'s org FK reads ON DELETE RESTRICT (the v1.2.103 statutory-evidence rung)"
    done
}
verify_p312_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p312_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P324 (the filing-evidence integrity rung v1.2.105, initdb-time): the
# same posture check_docker_health.py runs at steady state — the FIRST
# boot must land BOTH evidence columns on gst.return (a stale schema
# volume predating the rung refuses the compute's snapshot write with
# an undefined-column error; the declaration's computed_baseline lane
# rides them).
verify_p324_rung_or_die() {
    local db="$1" label="$2"
    local columns_value
    columns_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c         "SELECT count(*) FROM information_schema.columns          WHERE table_schema = 'gst' AND table_name = 'return'          AND column_name IN ('computed_boxes_snapshot', 'review_evidence')" | tr -d '[:space:]')
    if [ "$columns_value" != "2" ]; then
        echo "[02-test-db] ERROR: ${label}'s gst.return lacks the v1.2.105" >&2
        echo "[02-test-db] evidence columns (computed_boxes_snapshot /" >&2
        echo "[02-test-db] review_evidence — the schema file predates the" >&2
        echo "[02-test-db] P324 filing-evidence integrity rung; the compute's" >&2
        echo "[02-test-db] immutable snapshot write would fail). Aborting here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: gst.return carries both v1.2.105 evidence columns (the P324 filing-evidence rung)"
}
verify_p324_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p324_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P326 (the statutory-retention rung v1.2.106, initdb-time — the
# P325/L-4 closure): the same posture check_docker_health.py runs at
# steady state — the FIRST boot must land the five statutory-evidence
# org FKs as ON DELETE RESTRICT (a stale schema volume predating the
# rung silently carries the CASCADE org FKs the ORM PROTECT mirrors
# would then fight at runtime — the collector's refusal shape).
verify_p325_rung_or_die() {
    local db="$1" label="$2"
    local restrict_value
    restrict_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c         "SELECT count(*) FROM pg_constraint         WHERE conrelid IN ('core.consent_record'::regclass, 'core.pdpa_breach_log'::regclass, 'core.filing_break_glass'::regclass, 'core.uen_claim'::regclass, 'gst.reminder_delivery'::regclass)         AND contype = 'f' AND confrelid = 'core.organisation'::regclass         AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'" | tr -d '[:space:]')
    if [ "$restrict_value" != "5" ]; then
        echo "[02-test-db] ERROR: ${label}'s five statutory-evidence org" >&2
        echo "[02-test-db] FKs (consent_record / pdpa_breach_log /" >&2
        echo "[02-test-db] filing_break_glass / uen_claim /" >&2
        echo "[02-test-db] reminder_delivery) do not all read ON DELETE" >&2
        echo "[02-test-db] RESTRICT — the schema file predates the P325" >&2
        echo "[02-test-db] statutory-retention rung v1.2.106 (the CASCADE" >&2
        echo "[02-test-db] org FKs would fight the ORM PROTECT mirrors at" >&2
        echo "[02-test-db] runtime). Aborting here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the five statutory-evidence org FKs read ON DELETE RESTRICT (the P325 statutory-retention rung v1.2.106)"
}
verify_p325_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p325_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P331 (the audit auth-shape vocabulary rung v1.2.107, initdb-time):
# the same posture check_docker_health.py runs at steady state — the
# FIRST boot must carry RECOVERY_CODE_USED in audit.append_event's
# core.app_user whitelist (a stale schema volume predating the rung
# carries the lagging whitelist: the MFA consume path's audit emission
# is refused 42501 and dropped on the fail-open leg — a burned recovery
# code leaves no evidence, silently).
verify_p331_rung_or_die() {
    local db="$1" label="$2"
    local word_value
    word_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c         "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace         WHERE n.nspname = 'audit' AND p.proname = 'append_event'         AND p.prosrc LIKE '%''RECOVERY_CODE_USED''%'" | tr -d '[:space:]')
    if [ "$word_value" != "1" ]; then
        echo "[02-test-db] ERROR: ${label}'s audit.append_event does not" >&2
        echo "[02-test-db] carry RECOVERY_CODE_USED in its core.app_user" >&2
        echo "[02-test-db] auth-shape whitelist — the schema file predates" >&2
        echo "[02-test-db] the P331 audit auth-shape vocabulary rung" >&2
        echo "[02-test-db] v1.2.107 (the consume path's audit emission would" >&2
        echo "[02-test-db] be refused and dropped fail-open at runtime)." >&2
        echo "[02-test-db] Aborting here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: audit.append_event carries RECOVERY_CODE_USED (the P331 audit auth-shape vocabulary rung v1.2.107)"
}
verify_p331_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p331_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

# P332 (the posture rung v1.2.108, initdb-time — r4's S-1 + S-5): the
# FIRST boot must carry chk_igds_evidence VALIDATED and NO table-level
# INSERT grant of ledgersg_app on audit.event_log (a stale pre-v1.2.108
# volume keeps the grandfathered NOT VALID constraint and the dead
# INSERT grant — the append-only guarantee then leans on RLS policy
# state alone).
verify_p332_rung_or_die() {
    local db="$1" label="$2"
    local posture_value
    posture_value=$(psql -tA --username "$POSTGRES_USER" --dbname "$db" -c         "SELECT (SELECT convalidated FROM pg_constraint WHERE conname = 'chk_igds_evidence' AND conrelid = 'core.organisation'::regclass) AND NOT has_table_privilege('ledgersg_app', 'audit.event_log', 'INSERT')" | tr -d '[:space:]')
    if [ "$posture_value" != "t" ]; then
        echo "[02-test-db] ERROR: ${label} does not carry the P332 posture" >&2
        echo "[02-test-db] (chk_igds_evidence VALIDATED + the audit.event_log" >&2
        echo "[02-test-db] INSERT grant revoked from ledgersg_app) — the schema" >&2
        echo "[02-test-db] file predates the posture rung v1.2.108. Aborting" >&2
        echo "[02-test-db] here." >&2
        exit 1
    fi
    echo "[02-test-db] ${label}: the P332 posture holds (the v1.2.108 rung)"
}
verify_p332_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"
verify_p332_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"

echo "[02-test-db] done — both dev databases carry the SQL-First schema v${SCHEMA_VERSION} (${DEV_DB} + ${TEST_DB}), each verified at ${EXPECTED_DOMAIN_OBJECTS} domain objects / ${EXPECTED_POLICIES} RLS policies / 0 merged audit words / the append_event existence check / 0 PUBLIC-EXECUTE definers / the txid lineage seal / the v1.2.72 cutoff column + the read-only reference grants / the v1.2.77 journal-invariant backstops (the base-vs-transaction arm + the period-window trigger + the posting-txid force) / the v1.2.100 payment-retention RESTRICT posture / the v1.2.103 apportionment-provenance CHECK value / the v1.2.105 filing-evidence columns / the v1.2.106 statutory-retention RESTRICT five / the v1.2.107 audit auth-shape vocabulary word / the v1.2.108 posture (VALIDATE + REVOKE) / the P263-armed rung-history stamp (the initdb-apply provenance)"
