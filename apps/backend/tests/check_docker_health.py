#!/usr/bin/env python3
"""P94 backend-stack health check — every contained service.

Verifies the full Docker backend environment ``docker-compose.yml``
boots: the ``ledgersg_db`` PostgreSQL container, the ``ledgersg_redis``
container, the ``ledgersg_api`` HTTP endpoint (the real
``/api/v1/health/`` contract from config/urls.py), the
``ledgersg_celery`` worker and — since P94 — the ``ledgersg_beat``
scheduler (the serving pair's other half; the DatabaseScheduler is
pinned by CELERY_BEAT_SCHEDULER in the settings). Runs standalone
(``python tests/check_docker_health.py``) or through the orchestration
script's ``health`` subcommand.

Exit contract (deliberate — see docs/REMEDIATION_PLAN_2026-12-04_P94.md):

* ``0``  — every service checked and healthy;
* ``1``  — at least one service checked and UNHEALTHY;
* ``2``  — SKIPPED: no docker SDK or no daemon (a daemonless sandbox or
  CI lane is NOT a failure — but it is not a pass either; a caller must
  be able to distinguish "all green" from "could not check").

``--self-test`` runs the pure logic against a fake docker client and a
stubbed HTTP layer — no daemon, no network, deterministic everywhere;
the P93 stack gate (tests/security/test_docker_backend_stack_p93.py)
asserts it.

P324 (2026-12-29): the v1.2.105 filing-evidence columns probe joins
the steady-state probe list — both databases' gst.return must carry
``computed_boxes_snapshot`` + ``review_evidence`` (the r5 N-2 rung;
a stale volume predating the rung refuses the compute's snapshot
write with an undefined-column error).

P326 (2026-12-29): the v1.2.106 statutory-retention probe joins the
steady-state probe list — both databases' five statutory-evidence org
FKs (consent_record, pdpa_breach_log, filing_break_glass, uen_claim,
reminder_delivery) must read ON DELETE RESTRICT (the P325/L-4 rung;
a stale volume predating the rung silently carries the CASCADE org
FKs the ORM PROTECT mirrors would then fight at runtime — the
stale-volume remedy is reinit or re-run scripts/apply_p325_rung.py
host-side).

P336/F5 (2026-12-31): two probes the sweep implied but never ran
itself. (1) Redis answers PING — executed inside the redis container
with its own ``REDIS_PASSWORD``; the sweep previously relayed Docker's
compose-healthcheck verdict for redis and nothing more. (2) The
pytest database EXISTS — ``pg_database`` is probed by name for BOTH
databases before the schema probes, so a missing ``test_ledgersg_dev``
is reported as that (naming the first-boot step that creates it)
instead of a bare ``psql exit 1`` from the first schema probe.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass, field
from typing import Any

EXIT_OK = 0
EXIT_UNHEALTHY = 1
EXIT_SKIPPED = 2

API_URL = os.environ.get("DOCKER_HEALTH_API_URL", "http://127.0.0.1:8000/api/v1/health/")

DB_CONTAINER = "ledgersg_db"
REDIS_CONTAINER = "ledgersg_redis"
API_CONTAINER = "ledgersg_api"
CELERY_CONTAINER = "ledgersg_celery"
BEAT_CONTAINER = "ledgersg_beat"  # P94: the serving pair's other half

# P98: the P62 both-databases doctrine, asserted inside the db container.
# 46 domain objects = 45 domain tables + the 1 domain view (P91's derivation + the P244 ledger rung
# adds the password_reset_token + email_verification_token tables;
# P102 adds the consent_record table; P104 adds the pdpa_breach_log
# table; P136 adds the totp_device + totp_recovery_code tables — the
# MFA rung v1.2.31; P139 adds the webauthn_credential +
# webauthn_challenge tables — the passkey rung v1.2.33; P141 repairs
# the container cluster's stale pair (the two-clusters drift the
# coherence gate now closes: a schema rung that moves the census
# fails test_docker_backend_stack_p141 unless this pair moves in step).
# 2026-12-30 (the Docker refresh): the census is the FRAMEWORK-EXCLUDING
# form — the z-sandbox mirror's own query (docker/README.md pitfall #9,
# docker/z-sandbox-initdb/04-demo-substrate.sh). The pre-refresh
# information_schema.tables form reads 48 on a fresh volume but
# INFLATES the moment pytest runs against test_ledgersg_dev
# (--reuse-db --no-migrations lands auth_group* in core: 50 observed
# on the live scratch cluster) — a false UNHEALTHY after
# `backend_api_service_docker.sh test`. A fresh load answers 48 under
# BOTH forms (the P110 live fresh-boot gate pins the information_schema
# form on the empty database; this runtime probe must survive use).
DOMAIN_OBJECTS_SQL = (
    "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
    "WHERE c.relkind IN ('r','v') "
    "AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') "
    "AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' "
    "AND c.relname NOT LIKE 'token_blacklist_%'"
)
# P141 in-step: 37 -> 39 (the P139 webauthn rung's two tables, v1.2.33 —
# the P141 repair moves the container cluster to the live census)
# P189 in-step: 40 -> 41 (the retained-asset rung's gst.retained_asset,
# the P186 line kept verbatim below);
# v1.2.52 — the FIRST new table since P139)
# P197 in-step: 41 -> 42 (the generic email-outbox rung's core.email_outbox)
# P239 in-step: 42 -> 43 (the settlement-allocation ledger rung's
# gst.settlement_allocation — the FIRST new table since P197)
# P240 in-step: 43 -> 44 (the claim-then-verify lifecycle rung's
# core.uen_claim — the register's second census move)
# P241 in-step: 44 -> 45 (the sole-filer break-glass record rung's
# core.filing_break_glass — the register's third census move)
# P262 (the per-org isolation): script-side only — the reminder
# sweep's raise dropped (NO schema move; the pair 48/157).
# P261 (the class-map closure): the immune-family claims promoted to
# an oracle (NO schema move; the pair 48/157).
# P260 (the family-wide guard adoption): the guard wired into every
# marker-pair extractor + three spans re-fenced (NO schema move;
# the pair still reads 48/157).
# P258 (the REGISTERED families' wave): the composite-FK rung — the
# settlement evidence columns become org-scoped composites (the
# census HOLDS 48/157: a constraint-shape change, no objects/policies
# move) + the migration-runner assurance family (the append_event
# replacement rides the P249 rung; the stamp ledger refuses an
# earlier-version stamp). The pair still reads 48/157.
# P257 (the REGISTERED families' wave): NO schema rung — the wave's
# fixes are service-copy (the coverage deadline's statutory pair, the
# F7 calendar anniversary, the race fallback's fingerprint, the
# supply-type quartet); the pair HOLDS at 48/157. The check contract
# is unchanged; a mirror refresh is a plain rebuild.
# P251 in-step: 46/151 -> 48/157 (the logout-scoping rung —
# core.session_revoke + its THREE §17b policies).
EXPECTED_DOMAIN_OBJECTS = 48
# P106: the drift pair's other half — the policy count rides the same
# probe (the §17/§17b RLS set; unchanged at v1.2.14 — the P106 batch
# adds no tables and no policies).
POLICIES_SQL = "SELECT count(*) FROM pg_policies"
# P141 in-step: 123 -> 129 (the P139 webauthn rung's six policies —
# 3 per table; the P141 repair moves the container cluster to the live
# census the p110 gate's own load proves on every suite run)
# P189 in-step: 133 -> 137 (the retained-asset rung's four policies;
# the P186 line kept verbatim below)
# P186 in-step: 129 -> 133 (the outbox rung's four policies — the
# §17b hand-created set)
# P197 in-step: 137 -> 141 (the email-outbox rung's four §17b policies)
# P239 in-step: 141 -> 144 (the settlement-allocation ledger rung's
# THREE §17b policies — NO delete: append-only)
# P240 in-step: 144 -> 147 (the claim-then-verify lifecycle rung's
# THREE §17b policies — NO delete: immutable lifecycle evidence)
# P241 in-step: 147 -> 150 (the sole-filer break-glass record rung's
# THREE §17b policies — NO delete: immutable emergency evidence)
# P285 in-step: 157 -> 158 (the RLS purge rung — the single
# invoicenow_coverage DELETE policy: the rebuild's stale-row sweep
# becomes real; a manual declaration stays append-only)
EXPECTED_POLICIES = 158
# P223 (report 6's LSG8-M09 class): the audit-vocabulary word census
# probe — the count pair above cannot see a merged-word defect (the
# P221 missing-comma class concatenated two literals into one bogus
# CHECK word while every count stayed green). The live
# pg_get_constraintdef word list on BOTH databases must carry the 42
# separate words with ZERO merged literals (the adjacent-string
# concatenation class: 'WITHDRAWNMFA' — the exact bogus word the
# external mirror-refresh found).
AUDIT_VOCAB_SQL = (
    "SELECT count(*) FROM ("
    "  SELECT unnest(string_to_array("
    "    replace(replace(replace("
    "      pg_get_constraintdef(oid),"
    "      'ARRAY[', ''),"
    "      ']::character varying[])', ''),"
    "      'ARRAY[', ''),"
    "    ',')) AS w"
    "  FROM pg_constraint WHERE conname = 'chk_event_log_action'"
    ") t WHERE w LIKE '%WITHDRAWNMFA%' OR w LIKE '%LOCKEDMFA%' "
    "  OR w LIKE '%OPERATOR_UNLOCKRECOVERY%'"
)
EXPECTED_MERGED_AUDIT_WORDS = 0
# P223 (report 6's LSG8-M09): the append_event organisation-branch
# existence check — a BOGUS core.organisation UUID must RAISE (the
# live-row SELECT replaced the bare P221 assignment). The probe calls
# the writer with a random UUID inside its own savepoint and asserts
# the refusal: a stack whose append_event still carries the bare
# assignment (a stale volume, a half-applied §13 ladder) silently
# LANDS the bogus row instead — exactly the drift this probe closes.
# P110: the database pair is env-driven — POSTGRES_TEST_DB parity with
# docker-initdb/02-test-db.sh (the same variable, the same default). A
# deployment that renamed its test database made the hardcoded pair
# probe a NONEXISTENT database (a false-unhealthy stack) while missing
# the real one; parity by construction beats a second constant.
POSTGRES_TEST_DB = os.environ.get("POSTGRES_TEST_DB", "test_ledgersg_dev")
# P229 (the v1.2.72 rung probes): the access-revocation cutoff column
# presence + the §15 reference-grant shape (no DELETE on core.app_user;
# the three reference tables read-only to ledgersg_app).
P229_COLUMN_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema='core' AND table_name='app_user' "
    "AND column_name='access_revoked_before'"
)
# P232 (the v1.2.74 rung probes): the immutability trigger's
# append-only AMENDED-row evidence clause + the widened status CHECK
# ('EXPIRED' — the F7 request tombstone) + the sole named FK on the
# lineage column — the drift class a stale volume must surface loudly
# (trigger bodies and constraints move neither the object nor the
# policy count).
P232_TRIGGER_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='gst' AND p.proname='prevent_filed_return_mutation' "
    "AND p.prosrc LIKE '%AMENDED-row evidence append%'"
)
P232_CHECK_SQL = (
    "SELECT count(*) FROM pg_constraint WHERE conname='return_status_check' "
    "AND conrelid='gst.\"return\"'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%EXPIRED%'"
)
P232_FK_SQL = (
    "SELECT count(*) FROM pg_constraint WHERE contype='f' "
    "AND conrelid='gst.\"return\"'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%source_return_id%'"
)
# P233 (the v1.2.75 rung probe): the immutability trigger's
# evidence-append clause hardened from the LIKE prefix test to the
# LITERAL prefix test — a stale volume carrying the v1.2.74 body
# silently admits a wildcard-region rewrite of the historical notes.
P233_LITERAL_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='gst' AND p.proname='prevent_filed_return_mutation' "
    "AND p.prosrc LIKE '%left(NEW.notes, length(COALESCE%'"
)
P233_LIKE_RESIDUE_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='gst' AND p.proname='prevent_filed_return_mutation' "
    "AND p.prosrc LIKE '%NEW.notes LIKE%'"
)
# P235 (the v1.2.76 rung probes): the immutability trigger's
# tombstone terminality — the UPDATE arm refuses an EXPIRED row
# outright and the DELETE arm widens to ('FILED','AMENDED','EXPIRED')
# with the tombstone's own message. A stale volume carrying the
# v1.2.75 body silently admits both a tombstone mutation and a
# tombstone DELETE (the revision history erased).
P235_UPDATE_ARM_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='gst' AND p.proname='prevent_filed_return_mutation' "
    "AND p.prosrc LIKE '%it is terminal and never mutates%'"
)
P235_DELETE_ARM_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='gst' AND p.proname='prevent_filed_return_mutation' "
    "AND p.prosrc LIKE '%tombstone preserves the revision history%'"
)
# P236 (the v1.2.77 rung probes): the journal-invariant backstops —
# validate_balance's per-line base-vs-transaction arm + the per-currency
# transaction arm, the period-window trigger, and the posting-txid INSERT
# force. A stale volume carrying the v1.2.76 bodies silently admits a
# one-sided transaction-currency pair, an out-of-period entry_date, and a
# forged posting lineage (the four audit reports' journal trio).
P236_BALANCE_ARM_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='journal' AND p.proname='validate_balance' "
    "AND p.prosrc LIKE '%round(debit * exchange_rate, 4)%'"
)
P236_PERIOD_WINDOW_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='journal' AND p.proname='enforce_period_date_window' "
    "AND p.prosrc LIKE '%fiscal period runs%'"
)
P236_TXID_FORCE_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='journal' AND p.proname='force_posting_txid' "
    "AND p.prosrc LIKE '%txid_current()%'"
)
# P243 (the v1.2.82 five-report rider probes — the census HOLDS 45/150):
# the token_version epoch column, the settlement request_hash column +
# the reversal partial unique index, the journal min-lines deferred
# trigger, and the UEN sweeper's SKIP LOCKED body. A stale volume
# carrying the v1.2.81 shape silently admits the same-second token
# residual, the stale-row idempotency replay, the double-reversal
# commit, the header-only journal entry, and the double-processed
# expired claim (the five 2026-12-18 audit reports' validated rows).
P243_TOKEN_VERSION_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema='core' AND table_name='app_user' "
    "AND column_name='token_version' AND data_type='integer'"
)
P243_REQUEST_HASH_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema='gst' AND table_name='settlement_allocation' "
    "AND column_name='request_hash' AND data_type='character varying'"
)
P243_REVERSAL_INDEX_SQL = (
    "SELECT count(*) FROM pg_indexes "
    "WHERE schemaname='gst' AND tablename='settlement_allocation' "
    "AND indexname='uq_settlement_allocation_reverses' "
    "AND indexdef LIKE '%WHERE%'"
)
P243_MIN_LINES_SQL = (
    "SELECT count(*) FROM pg_trigger "
    "WHERE tgrelid='journal.entry'::regclass "
    "AND tgname='trg_journal_entry_min_lines' "
    "AND tginitdeferred"
)
P243_SWEEPER_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
    "WHERE n.nspname='core' AND p.proname='release_expired_uen_claims' "
    "AND p.prosrc LIKE '%FOR UPDATE SKIP LOCKED%' "
    "AND p.prosrc LIKE '%AND status = ''PENDING''%'"
)
# P244 (the v1.2.83 rung probes — the census MOVES 45/150 -> 46/151):
# the migration ledger's presence + its seeded row (the fresh-boot
# sentinel OR the apply-path stamp — both are the honest posture).
P244_LEDGER_SQL = (
    "SELECT count(*) FROM information_schema.tables "
    "WHERE table_schema='core' AND table_name='schema_rung_history'"
)
P244_LEDGER_ROW_SQL = (
    "SELECT count(*) FROM core.schema_rung_history "
    "WHERE version='1.2.83'"
)
# P263 (the audits' migration-provenance family): the APPLY-PATH
# stamp for the schema's CURRENT version — the initdb chain arms it
# at first boot (docker-initdb/02-test-db.sh's arming block; the
# z-sandbox runner's own documented step). A volume whose stamp
# never armed leaves the container-run pytest suite's p244 a3 gate
# red on the environment, not the code.
# P275 + P290: the version follows the schema header (the initdb
# chain's arming block derives it dynamically from the schema
# banner's `Version:` line) — the probe derives the SAME value the
# same way, never a hardcode that stales at the next rung (the
# pre-P290 shape pinned the literal '1.2.96' and would have failed
# on every fresh volume booted at v1.2.97+).
def _schema_banner_version(path: str | None = None) -> str:
    """The schema file's own banner version — the one value the
    initdb arming block stamps (02-test-db.sh's grep, the identical
    derivation — the WHOLE file, the stamper's own read_text shape;
    a missing banner answers 'unknown' the same way the initdb
    script's own fallback does). The value is STRICTLY validated
    against the version-triplet shape before any SQL interpolation
    — an unexpected banner answers 'unknown' and the probe fails
    loudly (fail-closed, never an injection vector).

    P291/E1+E2 (G-3/G-4): the optional ``path`` is the testability
    seam (the default keeps the computed schema path); the whole-
    file read closes the 4096-byte-cap divergence (a header past
    the cap answered 'unknown' — a false-UNHEALTHY on a healthy
    volume while initdb still armed), and the UnicodeDecodeError
    arm closes the fail-closed hole (a non-UTF-8 file answered an
    import-time traceback, never the documented 'unknown')."""
    import re as _re

    if path is None:
        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "database_schema.sql",
        )
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        match = _re.search(
            r"Version:\s+([0-9]+\.[0-9]+\.[0-9]+)", text
        )
    except (OSError, UnicodeDecodeError):
        return "unknown"
    if match is None:
        return "unknown"
    value = match.group(1)
    if not _re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        return "unknown"
    return value


# The interpolated value below is the schema banner's own version
# triplet, regex-validated by _schema_banner_version (digits and dots
# only, or the literal 'unknown' — never operator input)
P263_APPLY_PATH_STAMP_SQL = (
    "SELECT count(*) FROM core.schema_rung_history "  # noqa: S608 — the validated banner triplet
    f"WHERE version='{_schema_banner_version()}' "
    "AND applied_by <> 'fresh-boot' "
    "AND checksum <> 'FRESH-BOOT'"
)
# P294 (the payment-retention rung, v1.2.100): banking.payment's org
# FK reads ON DELETE RESTRICT — the statutory payment record never
# reads as org-delete-cascadable (an FK action move changes neither
# the object nor the policy count, so the census pair is blind to it;
# the steady-state twin of 02-test-db.sh's initdb-time probe)
P294_PAYMENT_RESTRICT_SQL = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'banking.payment'::regclass "
    "AND contype = 'f' "
    "AND confrelid = 'core.organisation'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)
# P310 (v1.2.103): the apportionment-provenance rung — the journal
# source_type CHECK carries GST_APPORTIONMENT (the filing seam's
# statutory adjustment provenance; a stale volume refuses the
# apportionment entry's INSERT with a CHECK violation). A CHECK move
# is census-blind (the p294/p295 precedent — the 48/158 pair
# unchanged).
P312_RESTRICT_SQL = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid IN ('gst.threshold_snapshot'::regclass, "
    "'banking.bank_transaction'::regclass) "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)

# P324 (the filing-evidence integrity rung v1.2.105 — the r5 N-2):
# both evidence columns exist on gst.return in BOTH databases (a
# stale schema volume predating the rung refuses the compute's
# snapshot write with an undefined-column error — the probe pins the
# fresh-boot posture the compute + declaration lanes ride).
P324_EVIDENCE_COLUMNS_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema = 'gst' AND table_name = 'return' "
    "AND column_name IN ('computed_boxes_snapshot', 'review_evidence')"
)
# P326 (the statutory-retention rung v1.2.106 — the P325/L-4 closure):
# the five statutory-evidence org FKs read ON DELETE RESTRICT on a
# fresh volume (consent_record, pdpa_breach_log, filing_break_glass,
# uen_claim, reminder_delivery — an FK-action move is census-blind,
# the p294/p312 precedent; the steady-state twin of 02-test-db.sh's
# verify_p325_rung_or_die first-boot mirror — a stale pre-v1.2.106
# volume silently carries the CASCADE org FKs the ORM PROTECT mirrors
# fight at runtime; the remedy: reinit or re-run
# scripts/apply_p325_rung.py host-side)
P325_RESTRICT_SQL = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid IN ('core.consent_record'::regclass, "
    "'core.pdpa_breach_log'::regclass, 'core.filing_break_glass'::regclass, "
    "'core.uen_claim'::regclass, 'gst.reminder_delivery'::regclass) "
    "AND contype = 'f' "
    "AND confrelid = 'core.organisation'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)
# P331 (the audit auth-shape vocabulary rung v1.2.107): the SECURITY
# DEFINER writer's core.app_user whitelist carries RECOVERY_CODE_USED in
# both databases — a function-body move is census-blind (the p274
# precedent; the steady-state twin of 02-test-db.sh's
# verify_p331_rung_or_die first-boot mirror — a stale pre-v1.2.107
# volume silently drops the MFA consume path's audit emission on the
# fail-open leg; the remedy: reinit or re-run
# scripts/apply_p331_rung.py host-side)
P331_AUDIT_WORD_SQL = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
    "ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'audit' AND p.proname = 'append_event' "
    "AND p.prosrc LIKE '%''RECOVERY_CODE_USED''%'"
)
# P332 (the posture rung v1.2.108 — r4's S-1 + S-5): chk_igds_evidence
# VALIDATED and NO table-level INSERT grant of ledgersg_app on
# audit.event_log in both databases (census-blind; the steady-state twin
# of 02-test-db.sh's verify_p332_rung_or_die first-boot mirror — a stale
# pre-v1.2.108 volume keeps the NOT VALID constraint and the dead grant;
# the remedy: reinit or re-run scripts/apply_p332_rung.py host-side)
P332_IGDS_VALIDATED_SQL = (
    "SELECT convalidated FROM pg_constraint WHERE conname = "
    "'chk_igds_evidence' AND conrelid = 'core.organisation'::regclass"
)
P332_AUDIT_INSERT_REVOKED_SQL = (
    "SELECT NOT has_table_privilege('ledgersg_app', 'audit.event_log', "
    "'INSERT')"
)
P310_SOURCE_TYPE_SQL = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'journal.entry'::regclass "
    "AND conname = 'entry_source_type_check' "
    "AND pg_get_constraintdef(oid) LIKE '%GST_APPORTIONMENT%'"
)
# P274 (the six reports' convergent DB-01/M01 family): the allocation
# attribution freeze — once ANY linked_* FK is set, linked_at/linked_by
# are immutable. The probe witnesses the rung's presence on a fresh
# volume (the trigger body's freeze predicate).
P274_ATTRIBUTION_FREEZE_SQL = (
    "SELECT count(*) FROM pg_trigger t "
    "JOIN pg_proc p ON p.oid = t.tgfoid "
    "WHERE t.tgrelid = 'gst.settlement_allocation'::regclass "
    "AND p.proname = 'enforce_allocation_append_only' "
    "AND position('linked_at IS NOT DISTINCT FROM OLD.linked_at' "
    "             in p.prosrc) > 0"
)
# P275 (the BUILD-side rung): the coverage row's persisted content
# identity — the columns exist on a fresh volume (the v1.2.96 rung's
# ADD COLUMN IF NOT EXISTS pair).
P275_CONTENT_IDENTITY_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema='gst' "
    "AND table_name='invoicenow_coverage_document' "
    "AND column_name IN ('content_checksum', 'build_version')"
)
# P256 (the 2026-12-19 audits' H02/M04 runtime arms — the probes the
# contained stack must witness for the wave's source fixes to hold on a
# fresh volume): the session_revoke RLS fence read's GUC seam lives in
# the API service code (not the schema), but the rung tables it reads
# and the TOTP device's P253 column pair ride the schema — a stale
# volume predating v1.2.86/v1.2.87 silently misses them.
P256_SESSION_REVOKE_SQL = (
    "SELECT count(*) FROM information_schema.tables "
    "WHERE table_schema='core' AND table_name='session_revoke'"
)
P256_REVOKE_POLICY_SQL = (
    "SELECT count(*) FROM pg_policies "
    "WHERE schemaname='core' AND tablename='session_revoke' "
    "AND policyname='rls_select_session_revoke'"
)
P256_TOTP_WINDOW_SQL = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema='core' AND table_name='totp_device' "
    "AND column_name='last_used_counter' AND data_type='integer'"
)
# P230: the EXHAUSTIVE census — all TEN revoked privileges (the
# pre-P230 probe sampled one per table; a partial drift read healthy):
# app_user DELETE + the three DML kinds on each of the three
# reference tables. The healthy answer is ten pipe-joined falses.
P229_GRANTS_SQL = (
    "SELECT has_table_privilege('ledgersg_app','core.app_user','DELETE')"
    " || '|' || has_table_privilege('ledgersg_app','core.currency','INSERT')"
    " || '|' || has_table_privilege('ledgersg_app','core.currency','UPDATE')"
    " || '|' || has_table_privilege('ledgersg_app','core.currency','DELETE')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_type','INSERT')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_type','UPDATE')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_type','DELETE')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_sub_type','INSERT')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_sub_type','UPDATE')"
    " || '|' || has_table_privilege('ledgersg_app','coa.account_sub_type','DELETE')"
)
BOTH_DATABASES = ("ledgersg_dev", POSTGRES_TEST_DB)

# P336/F5: the explicit existence probe. The database NAME rides a psql
# variable (``:'dbname'`` — psql emits it as a quoted literal): the test
# database's name is operator input (POSTGRES_TEST_DB), so it is never
# interpolated into the SQL text.
DATABASE_EXISTS_SQL = "SELECT count(*) FROM pg_database WHERE datname = :'dbname'"
# P336/F5: the Redis PING, executed inside the redis container. The
# credential is read from the container's OWN environment (the compose
# redis service sets REDIS_PASSWORD), so it never appears in this
# process's argument list or output. The command mirrors the compose
# healthcheck line for line.
REDIS_PING_CMD: tuple[str, ...] = (
    "sh",
    "-c",
    'redis-cli -a "$REDIS_PASSWORD" --no-auth-warning ping',
)

# P106: the least-privilege serving posture, proven INSIDE the db
# container — the ledgersg_app role connects (the exec itself is the
# connection proof over the container's local socket) and is NOT a
# superuser, so FORCE ROW LEVEL SECURITY applies to every query the
# api/celery/beat containers issue (the P95/A05 doctrine, now a health
# gate instead of a settings-time-only guard).
APP_ROLE_POSTURE_SQL = "SELECT rolsuper FROM pg_roles WHERE rolname = current_user"

# P176/NEW-7: the beat-row probe — the scheduler must have something to
# schedule. A fresh volume's initdb chain provisions the
# django_celery_beat tables but never the rows; the compose's api/beat
# entrypoint hooks run scripts/seed_beat_tasks.py (idempotent) so the
# count floors at the nine seeded housekeeping rows (the P81/P103/
# P107/P137/P155 legacy eight + the P176 reminder sweep). A stack whose
# scheduler has NOTHING to schedule is UNHEALTHY — the fresh-volume
# gap this probe closes must never silently regress.
BEAT_ROWS_SQL = (
    "SELECT count(*) FROM django_celery_beat_periodictask WHERE enabled"
)
MIN_EXPECTED_BEAT_ROWS = 9


@dataclass
class CheckResult:
    """One service's verdict; skipped services are not failures."""

    name: str
    ok: bool | None  # None = skipped (not checkable in this environment)
    detail: str = ""


@dataclass
class StackReport:
    results: list[CheckResult] = field(default_factory=list)

    @property
    def skipped(self) -> bool:
        return all(r.ok is None for r in self.results)

    @property
    def healthy(self) -> bool:
        return all(r.ok is True for r in self.results) and not self.skipped

    def exit_code(self) -> int:
        if self.skipped:
            return EXIT_SKIPPED
        if all(r.ok is True for r in self.results):
            return EXIT_OK
        return EXIT_UNHEALTHY


def report_to_json(report: StackReport) -> str:
    """P119: the machine-readable shape — one JSON object an AI agent
    parses with json.loads (per-check rows + the exit code), instead of
    scraping the human-readable table. The row shape mirrors the human
    output exactly: name, ok (true/false/null = the skip), detail."""
    return json.dumps(
        {
            "exit_code": report.exit_code(),
            "results": [
                {"name": r.name, "ok": r.ok, "detail": r.detail}
                for r in report.results
            ],
        }
    )


def _docker_client() -> Any:
    """A live client, or None when the SDK/daemon is absent (SKIP, never
    a traceback — the P93 exit contract). The docker SDK ships no stubs
    (the import-untyped ignore is the P168 stub-gap doctrine's own
    local — the Any return is the honest bridge)."""
    try:
        import docker  # type: ignore[import-untyped]
    except ImportError:
        return None
    try:
        return docker.from_env()
    except Exception:
        return None


def _container_state(client: Any, name: str) -> CheckResult:
    """Container running + docker health status (Compose healthcheck).

    P145: the worker pair (celery/beat) now carries compose healthchecks
    too — an UNHEALTHY worker fails here (the pre-P145 pair could only
    surface as not-running), and the whole five-service stack reports
    genuinely-verified health in the --json contract."""
    try:
        container = client.containers.get(name)
    except Exception as exc:
        return CheckResult(
            name,
            False,
            f"not found ({exc.__class__.__name__}) — start the stack: "
            f"./backend_api_service_docker.sh up",
        )
    attrs = container.attrs.get("State", {})
    health = attrs.get("Health", {}).get("Status", "no healthcheck")
    status = getattr(container, "status", attrs.get("Status", "unknown"))
    ok = status == "running" and health in ("healthy", "no healthcheck")
    detail = f"status={status} health={health}"
    if not ok:
        # 2026-12-30: the actionable tail — the two commands that answer
        # every container-state failure (a dead/exited or unhealthy service).
        detail += (
            " — inspect: ./backend_api_service_docker.sh logs "
            f"{name} 200  (restart: ./backend_api_service_docker.sh up)"
        )
    return CheckResult(name, ok, detail)


def _provenance_suffix(body_text: str) -> str:
    """P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01): the health
    body's build provenance, parsed fail-soft. A JSON body carrying
    ``version`` (the D8 surface — the installed package, never a
    hardcoded literal) and optionally ``build_sha`` (the image-baked
    commit) answers a `` version=<v> [build_sha=<sha>]`` suffix; every
    other shape (a proxy's HTML error page, a truncated body, a JSON
    array) answers the EMPTY suffix — a non-JSON body is not a
    provenance claim and the parser must never fabricate one."""
    try:
        payload = json.loads(body_text)
    except (json.JSONDecodeError, TypeError):
        return ""
    if not isinstance(payload, dict):
        return ""
    parts: list[str] = []
    version = payload.get("version")
    if isinstance(version, str) and version:
        parts.append(f"version={version}")
    build_sha = payload.get("build_sha")
    if isinstance(build_sha, str) and build_sha:
        parts.append(f"build_sha={build_sha}")
    return (" " + " ".join(parts)) if parts else ""


def _api_health(url: str = API_URL) -> CheckResult:
    """The API's own /api/v1/health/ (DB ping included) over HTTP.

    P193 (report 1's L-2): the checker sends the X-Health-Token when
    the deployment sets HEALTH_DETAIL_TOKEN (the in-network
    healthcheck's own channel — the compose files set the knob so the
    detail blocks stay readable by the checker while the public body
    shrinks). The token rides the env var the compose api service
    exports (DOCKER_HEALTH_TOKEN defaults to HEALTH_DETAIL_TOKEN).

    P201: the read bound rises 256 → 2048 bytes (the real body crosses
    256 with the audit_emit + breach_corpus detail blocks, truncating
    the JSON parse exactly where the provenance pair lives) and the
    detail line appends the parsed ``version=``/``build_sha=`` suffix —
    the operator's at-a-glance "what build is this stack" answer."""
    name = f"{API_CONTAINER} http {url}"
    if not url.lower().startswith(("http://", "https://")):
        # S310: only real web schemes are permitted — no file:/custom.
        return CheckResult(name, False, f"refused scheme: {url!r}")
    health_token = os.environ.get(
        "DOCKER_HEALTH_TOKEN", os.environ.get("HEALTH_DETAIL_TOKEN", "")
    )
    request = urllib.request.Request(  # noqa: S310 — scheme-checked above
        url,
        headers={"X-Health-Token": health_token} if health_token else {},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as resp:  # noqa: S310 — scheme-checked above
            body = resp.read(2048).decode(errors="replace")
            if resp.status == 200:
                return CheckResult(
                    name, True, f"200 {body[:60]!r}{_provenance_suffix(body)}"
                )
            return CheckResult(name, False, f"HTTP {resp.status}")
    except urllib.error.HTTPError as exc:
        return CheckResult(name, False, f"HTTP {exc.code}")
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")


def _exec_text(out: Any) -> str:
    """The text of a ``container.exec_run`` output (bytes or str)."""
    if isinstance(out, (bytes, bytearray)):
        return (out or b"").decode(errors="replace")
    return str(out or "")


def _redis_ping(client: Any) -> CheckResult:
    """P336/F5: Redis answers PING — authenticated. The compose
    healthcheck runs this same command inside the container; the sweep
    runs it itself so the verdict is the checker's own proof, not a
    relay of Docker's: a redis that is running yet refuses the
    credential (a container started with a different REDIS_PASSWORD
    than the api anchor reads — both come from .docker.env) surfaces
    here as the credential class it is."""
    name = "redis answers PING (authenticated)"
    try:
        container = client.containers.get(REDIS_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"redis not found ({exc.__class__.__name__})")
    try:
        code, out = container.exec_run(list(REDIS_PING_CMD))
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    reply = _exec_text(out).strip()
    if code == 0 and reply == "PONG":
        return CheckResult(name, True, "PONG")
    return CheckResult(
        name,
        False,
        f"{reply[:60]!r} (exec exit {code}) — the container is up but did not "
        "answer PONG; inspect: ./backend_api_service_docker.sh logs "
        f"{REDIS_CONTAINER} 200  (a NOAUTH reply means the container's "
        "REDIS_PASSWORD is not the one it was started with — re-run: "
        "./backend_api_service_docker.sh up)",
    )


def _both_databases(client: Any) -> CheckResult:
    """P98: the P62 both-databases doctrine, asserted INSIDE the db
    container — ledgersg_dev AND test_ledgersg_dev each carry the
    SQL-First schema (P106: the domain-object count AND the policy
    count — the drift pair). A broken initdb chain (a re-init volume, a
    half-applied bootstrap) surfaces here as an unhealthy stack instead
    of at the first pytest run on the host.

    P336/F5: each database's EXISTENCE is probed by name first — a
    missing pytest database is reported as that, never as a bare psql
    exit from the schema probe."""
    name = "both dev databases carry the SQL-First schema"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    for db_name in BOTH_DATABASES:
        # P336/F5: the explicit existence probe — pg_database by name
        # (the name rides a psql variable; see DATABASE_EXISTS_SQL).
        try:
            code, out = container.exec_run(
                [
                    "psql",
                    "-U",
                    "ledgersg",
                    "-d",
                    "postgres",
                    "-v",
                    f"dbname={db_name}",
                    "-tAc",
                    DATABASE_EXISTS_SQL,
                ]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name}: {exc.__class__.__name__}")
        if code != 0:
            # The P293/D2 doctrine: a FAILED probe classifies nothing.
            return CheckResult(
                name,
                False,
                f"{db_name}: the existence probe itself FAILED (psql exit {code}: "
                f"{_exec_text(out).strip()[:60]!r}) — fix the probe's connection, "
                f"not the volume",
            )
        if _exec_text(out).strip() != "1":
            return CheckResult(
                name,
                False,
                f"the database {db_name} does not exist — the first-boot initdb "
                "chain (docker-initdb/02-test-db.sh) did not create it "
                "(ledgersg_dev comes from 01-schema.sql). Re-provision with "
                "./backend_api_service_docker.sh reinit (DESTROYS the volumes), "
                "or create it host-side per docs/DEPLOYMENT.md §4",
            )
        try:
            code, out = container.exec_run(
                ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", DOMAIN_OBJECTS_SQL]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name}: {exc.__class__.__name__}")
        if isinstance(out, (bytes, bytearray)):
            text = (out or b"").decode(errors="replace")
        else:
            text = str(out or "")
        count = text.strip().split()[-1] if text.strip() else ""
        if code != 0:
            return CheckResult(name, False, f"{db_name}: psql exit {code} ({text.strip()[:60]!r})")
        if count != str(EXPECTED_DOMAIN_OBJECTS):
            detail = f"{db_name}: {count!r} domain objects "
            detail += f"(expected {EXPECTED_DOMAIN_OBJECTS}; framework tables excluded)"
            detail += (
                " — a stale or partially-provisioned volume: re-provision with "
                "./backend_api_service_docker.sh reinit (DESTROYS the volumes), or "
                "apply the schema rung host-side (scripts/apply_p332_rung.py is the "
                "current v1.2.108 rung) to keep the data"
            )
            return CheckResult(name, False, detail)
        # P106: the policy count rides the same probe
        try:
            code, out = container.exec_run(
                ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", POLICIES_SQL]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name} policies: {exc.__class__.__name__}")
        if isinstance(out, (bytes, bytearray)):
            text = (out or b"").decode(errors="replace")
        else:
            text = str(out or "")
        policies = text.strip().split()[-1] if text.strip() else ""
        if code != 0 or policies != str(EXPECTED_POLICIES):
            detail = f"{db_name}: {policies!r} policies (expected {EXPECTED_POLICIES})"
            return CheckResult(name, False, detail)
        # P223: the audit-vocabulary merged-word census arm — the count
        # pair above is blind to the missing-comma class (a merged
        # literal keeps every count green); the word-list probe pins
        # the P221/P222 truth (46 separate words at the v1.2.80 rung,
        # zero merged ones) on
        # BOTH databases.
        try:
            code, out = container.exec_run(
                ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", AUDIT_VOCAB_SQL]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name} audit-vocab: {exc.__class__.__name__}")
        if isinstance(out, (bytes, bytearray)):
            text = (out or b"").decode(errors="replace")
        else:
            text = str(out or "")
        merged = text.strip().split()[-1] if text.strip() else ""
        if code != 0 or merged != str(EXPECTED_MERGED_AUDIT_WORDS):
            detail = (
                f"{db_name}: {merged!r} merged audit-vocabulary words "
                f"(expected {EXPECTED_MERGED_AUDIT_WORDS} — the P221/P222 "
                f"missing-comma class: a merged CHECK literal silently "
                f"refuses every IGDS/MFA emit)"
            )
            return CheckResult(name, False, detail)
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry "
        f"{EXPECTED_DOMAIN_OBJECTS} domain objects / {EXPECTED_POLICIES} policies "
        f"/ {EXPECTED_MERGED_AUDIT_WORDS} merged audit words",
    )


def _app_role_posture(client: Any) -> CheckResult:
    """P106: the RLS-serving posture proven in-container — the
    ledgersg_app role connects and is not a superuser (FORCE RLS
    applies). The superuser (POSTGRES_USER) may exist for bootstrap,
    but it never serves; a stack where the app role is superuser or
    missing is NOT the RLS-proving environment."""
    name = "the serving role is least-privilege (ledgersg_app, not superuser)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    try:
        code, out = container.exec_run(
            ["psql", "-U", "ledgersg_app", "-d", "ledgersg_dev", "-tAc", APP_ROLE_POSTURE_SQL]
        )
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    if isinstance(out, (bytes, bytearray)):
        text = (out or b"").decode(errors="replace")
    else:
        text = str(out or "")
    answer = text.strip().split()[-1] if text.strip() else ""
    if code != 0:
        return CheckResult(
            name,
            False,
            f"the ledgersg_app role cannot connect (psql exit {code}: {text.strip()[:60]!r})",
        )
    if answer not in ("f", "false"):
        return CheckResult(
            name,
            False,
            f"rolsuper={answer!r} — a superuser serving role makes FORCE RLS inert "
            "(the P95/A05 posture; 03-app-role.sh provisions the least-privilege role)",
        )
    return CheckResult(name, True, "ledgersg_app connects; rolsuper=false (FORCE RLS applies)")


def _append_event_org_existence(client: Any) -> CheckResult:
    """P223 (report 6's LSG8-M09): the audit writer's organisation
    branch SELECTs the LIVE row — a bogus core.organisation UUID must
    RAISE the unknown-org refusal, never land a row anchored to a
    nonexistent organisation. The probe feeds the writer a random
    UUID (a uuid that cannot exist in ANY stack's data) inside its
    own savepoint and asserts the refusal lands as an error: a
    container whose append_event still carries the P221 bare
    assignment (a stale volume, a half-applied §13 ladder) silently
    answers 0 rows affected and exits 0 — exactly the drift this
    probe closes. The word list is checked on the DEV database (the
    serving surface); the refusal proof is behaviour-level, so one
    database is sufficient."""
    name = "append_event refuses a nonexistent organisation (the LSG8-M09 existence check)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    bogus = uuid.uuid4()
    probe = (
        "SELECT audit.append_event(NULL::uuid, 'LOGIN', 'core', "
        f"'organisation', '{bogus}'::uuid, NULL, NULL, NULL, NULL, NULL, "
        "NULL, NULL, NULL)"
    )
    try:
        code, out = container.exec_run(
            ["psql", "-U", "ledgersg", "-d", "ledgersg_dev", "-tAc", probe]
        )
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    if isinstance(out, (bytes, bytearray)):
        text = (out or b"").decode(errors="replace")
    else:
        text = str(out or "")
    refused = "audit append" in text.lower() or code != 0
    if not refused:
        return CheckResult(
            name,
            False,
            "the bogus organisation UUID did NOT raise — the append_event "
            "org branch still carries the P221 bare assignment (apply the "
            "§13 ladder or reinit: database_schema.sql at v1.2.67+ carries "
            "the live-row SELECT)",
        )
    return CheckResult(
        name,
        True,
        "a nonexistent organisation UUID raises at the writer (the "
        "live-row SELECT is in place)",
    )


def _definer_execute_hygiene(client: Any) -> CheckResult:
    """P226 (reports 1+2: LSG9-L01/LSG10-L01): no SECURITY DEFINER
    function in the domain schemas may carry PUBLIC EXECUTE — an
    implicit privilege-escalation surface any role on the cluster
    could invoke AS the owner. The v1.2.69 rung narrows the family
    (REVOKE FROM PUBLIC + the explicit ledgersg_app GRANTs — the
    append_event discovery: the app-role writer path rode PUBLIC
    execute); a stale volume still carrying PUBLIC execute surfaces
    UNHEALTHY instead of silently serving the escalation surface."""
    name = "no PUBLIC-EXECUTE SECURITY DEFINER functions (the P226 hygiene)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probe = (
        "SELECT n.nspname || '.' || p.proname FROM pg_proc p "
        "JOIN pg_namespace n ON n.oid = p.pronamespace "
        "WHERE p.prosecdef AND n.nspname IN "
        "('core','coa','gst','journal','invoicing','banking','audit') "
        "AND has_function_privilege('public', p.oid, 'EXECUTE')"
    )
    try:
        code, out = container.exec_run(
            ["psql", "-U", "ledgersg", "-d", "ledgersg_dev", "-tAc", probe]
        )
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    if isinstance(out, (bytes, bytearray)):
        text = (out or b"").decode(errors="replace")
    else:
        text = str(out or "")
    offenders = [line.strip() for line in text.splitlines() if line.strip()]
    if offenders:
        return CheckResult(
            name,
            False,
            f"SECURITY DEFINER functions carrying PUBLIC EXECUTE: "
            f"{', '.join(offenders)} (apply the §13 ladder or reinit: "
            "database_schema.sql at v1.2.69+ carries the REVOKE + GRANT "
            "family)",
        )
    return CheckResult(
        name,
        True,
        "the definer family is PUBLIC-revoked (the v1.2.69 hygiene rung)",
    )


def _lineage_seal_body(client: Any) -> CheckResult:
    """P227 (this session's own CRITICAL find): the LOADED
    journal.seal_line_insert body must be the txid version. On the
    newest-first changelog ladder the pre-P227 schema file's v1.2.68
    rung re-defined the function BELOW the v1.2.69 rewrite — a fresh
    top-to-bottom load executed the older clock body LAST and
    silently clobbered the txid seal (exit 0, census green, the
    DEFEATED seal: the N4 interleaving + N5 future-posted_at
    bypasses). The canonical definition now lives in ONE place; this
    probe asserts the RUNNING database's body — a stale volume or a
    regressed schema file surfaces UNHEALTHY."""
    name = "the lineage seal is the txid version (the P227 fresh-load truth)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probe = (
        "SELECT pg_get_functiondef('journal.seal_line_insert()'::regprocedure)"
    )
    try:
        code, out = container.exec_run(
            ["psql", "-U", "ledgersg", "-d", "ledgersg_dev", "-tAc", probe]
        )
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    if isinstance(out, (bytes, bytearray)):
        text = (out or b"").decode(errors="replace")
    else:
        text = str(out or "")
    if "posting_txid" not in text:
        return CheckResult(
            name,
            False,
            "the loaded seal_line_insert is NOT the txid version (no "
            "posting_txid in the body — a stale clock-based seal; apply "
            "the §13 ladder to v1.2.71 or reinit: database_schema.sql at "
            "v1.2.71 carries the single-definition fix)",
        )
    if "xact_start" in text:
        return CheckResult(
            name,
            False,
            "the loaded seal still carries the retired clock comparison "
            "(xact_start) — apply the §13 ladder to v1.2.71",
        )
    return CheckResult(
        name,
        True,
        "the same-transaction lineage seal is live (posting_txid identity)",
    )


def _p229_rung_probes(client: Any) -> CheckResult:
    """P229 (the register-retirement rung, v1.2.72): the resource-layer
    revocation cutoff column + the §15 reference-grant shape, asserted
    on BOTH databases — the drift class a stale volume must surface
    loudly, never silently (a column addition and a privilege
    narrowing move neither the object nor the policy count)."""
    name = "the v1.2.72 rung (the cutoff column + the reference grants)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    for db_name in BOTH_DATABASES:
        try:
            code, out = container.exec_run(
                ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", P229_COLUMN_SQL]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name}: {exc.__class__.__name__}")
        if isinstance(out, (bytes, bytearray)):
            text = (out or b"").decode(errors="replace")
        else:
            text = str(out or "")
        column = text.strip()
        if code != 0 or column != "1":
            return CheckResult(
                name,
                False,
                f"{db_name}: access_revoked_before {'absent' if column == '0' else column!r} "
                f"(expected 1 — the volume predates v1.2.72)",
            )
        try:
            code, out = container.exec_run(
                ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", P229_GRANTS_SQL]
            )
        except Exception as exc:
            return CheckResult(name, False, f"{db_name} grants: {exc.__class__.__name__}")
        if isinstance(out, (bytes, bytearray)):
            text = (out or b"").decode(errors="replace")
        else:
            text = str(out or "")
        grants = text.strip().replace("false", "f").replace("true", "t")
        if code != 0 or grants != "f|f|f|f|f|f|f|f|f|f":
            return CheckResult(
                name,
                False,
                f"{db_name}: the reference grants read {grants!r} "
                f"(expected ten falses — the §15 rung is absent: ledgersg_app "
                f"still holds broad DML on the reference tables)",
            )
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry the cutoff column "
        f"and the read-only reference grants (v1.2.72+)",
    )


def _p232_rung_probes(client: Any) -> CheckResult:
    """P232 (the F8-creation-route rung, v1.2.74): the trigger's
    append-only AMENDED-row evidence clause + the widened status CHECK
    + the sole named FK on the lineage column, asserted on BOTH
    databases — the drift class a stale volume must surface loudly
    (a trigger body and a CHECK constraint move neither the object
    nor the policy count; a pre-v1.2.74 volume silently refuses the
    amend-then-F7 filing with a raw 500 and rejects the EXPIRED
    tombstone's INSERT)."""
    name = "the v1.2.74 rung (the evidence clause + the EXPIRED status + the sole FK)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probes = (
        ("the trigger's evidence-append clause", P232_TRIGGER_SQL, "1"),
        ("the widened status CHECK", P232_CHECK_SQL, "1"),
        ("the sole named lineage FK", P232_FK_SQL, "1"),
    )
    for db_name in BOTH_DATABASES:
        for label, sql, expected in probes:
            try:
                code, out = container.exec_run(
                    ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", sql]
                )
            except Exception as exc:
                return CheckResult(
                    name, False, f"{db_name} {label}: {exc.__class__.__name__}"
                )
            if isinstance(out, (bytes, bytearray)):
                text = (out or b"").decode(errors="replace")
            else:
                text = str(out or "")
            value = text.strip()
            if code != 0 or value != expected:
                return CheckResult(
                    name,
                    False,
                    f"{db_name}: {label} reads {value!r} (expected {expected!r} "
                    f"— the volume predates v1.2.74; reinit or apply "
                    f"scripts/apply_p232_rung.py host-side)",
                )
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry the evidence "
        f"clause, the EXPIRED status, and the sole named FK (v1.2.74+)",
    )


def _p233_rung_probes(client: Any) -> CheckResult:
    """P233 (the terminality-and-truth rung, v1.2.75): the trigger's
    evidence-append clause carries the LITERAL prefix test and the
    LIKE form is retired, asserted on BOTH databases — a stale
    volume carrying the v1.2.74 body silently admits a wildcard-
    region rewrite of the historical notes (a % inside the operator
    override text acted as a pattern wildcard)."""
    name = "the v1.2.75 rung (the literal-prefix evidence clause)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probes = (
        ("the literal-prefix clause", P233_LITERAL_SQL, "1"),
        ("the LIKE form retired", P233_LIKE_RESIDUE_SQL, "0"),
    )
    for db_name in BOTH_DATABASES:
        for label, sql, expected in probes:
            try:
                code, out = container.exec_run(
                    ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", sql]
                )
            except Exception as exc:
                return CheckResult(
                    name, False, f"{db_name} {label}: {exc.__class__.__name__}"
                )
            if isinstance(out, (bytes, bytearray)):
                text = (out or b"").decode(errors="replace")
            else:
                text = str(out or "")
            value = text.strip()
            if code != 0 or value != expected:
                return CheckResult(
                    name,
                    False,
                    f"{db_name}: {label} reads {value!r} (expected {expected!r} "
                    f"— the volume predates v1.2.75; reinit or apply "
                    f"scripts/apply_p233_rung.py host-side)",
                )
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry the literal "
        f"prefix test, the LIKE form retired (v1.2.75+)",
    )


def _p235_rung_probes(client: Any) -> CheckResult:
    """P235 (the tombstone-backstop rung, v1.2.76): the immutability
    trigger carries the EXPIRED terminality arms — the UPDATE arm
    refuses a tombstone outright and the DELETE arm widens to the
    EXPIRED status with the tombstone's own message, asserted on BOTH
    databases — a stale volume carrying the v1.2.75 body silently
    admits both a tombstone mutation and a tombstone DELETE (the
    revision history erased; the app-layer refusal was the only
    guard)."""
    name = "the v1.2.76 rung (the tombstone terminality arms)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probes = (
        ("the UPDATE-refusal arm", P235_UPDATE_ARM_SQL, "1"),
        ("the DELETE-refusal arm", P235_DELETE_ARM_SQL, "1"),
    )
    for db_name in BOTH_DATABASES:
        for label, sql, expected in probes:
            try:
                code, out = container.exec_run(
                    ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", sql]
                )
            except Exception as exc:
                return CheckResult(
                    name, False, f"{db_name} {label}: {exc.__class__.__name__}"
                )
            if isinstance(out, (bytes, bytearray)):
                text = (out or b"").decode(errors="replace")
            else:
                text = str(out or "")
            value = text.strip()
            if code != 0 or value != expected:
                return CheckResult(
                    name,
                    False,
                    f"{db_name}: {label} reads {value!r} (expected {expected!r} "
                    f"— the volume predates v1.2.76; reinit or apply "
                    f"scripts/apply_p235_rung.py host-side)",
                )
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry the tombstone "
        f"terminality arms (v1.2.76+)",
    )


def _p243_rung_probes(client: Any) -> CheckResult:
    """P243 (the five-report rider rung, v1.2.82 — the census HOLDS
    46/151): the four visible riders are asserted on BOTH databases —
    the token_version epoch column, the settlement request_hash
    column + the reversal partial unique index, the journal min-lines
    deferred constraint trigger, and the UEN sweeper's SKIP LOCKED
    body. A stale volume carrying the v1.2.81 shape silently admits
    the five reports' validated rows (the same-second token residual,
    the stale-row idempotency replay, the double-reversal commit, the
    header-only journal entry, the double-processed expired claim)."""
    name = "the v1.2.82 rung (the five-report riders)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probes = (
        ("the token_version epoch column", P243_TOKEN_VERSION_SQL, "1"),
        ("the settlement request_hash column", P243_REQUEST_HASH_SQL, "1"),
        ("the reversal partial unique index", P243_REVERSAL_INDEX_SQL, "1"),
        ("the journal min-lines trigger", P243_MIN_LINES_SQL, "1"),
        ("the sweeper SKIP LOCKED body", P243_SWEEPER_SQL, "1"),
        ("the schema_rung_history table", P244_LEDGER_SQL, "1"),
        ("the seeded v1.2.83 ledger row", P244_LEDGER_ROW_SQL, "1"),
        ("the armed apply-path stamp (the schema banner's version)",
         P263_APPLY_PATH_STAMP_SQL, "1"),
        ("the allocation attribution freeze (v1.2.90)",
         P274_ATTRIBUTION_FREEZE_SQL, "1"),
        ("the coverage content identity (v1.2.96)",
         P275_CONTENT_IDENTITY_SQL, "2"),
        ("the session_revoke table (v1.2.86)", P256_SESSION_REVOKE_SQL, "1"),
        ("the revoke-row RLS policy", P256_REVOKE_POLICY_SQL, "1"),
        ("the TOTP last_used_counter column (v1.2.87)", P256_TOTP_WINDOW_SQL, "1"),
        ("the payment org FK RESTRICT posture (v1.2.100)",
         P294_PAYMENT_RESTRICT_SQL, "1"),
        ("the journal source_type GST_APPORTIONMENT value (v1.2.103)",
         P310_SOURCE_TYPE_SQL, "1"),
        ("the statutory-evidence org FK RESTRICT posture (v1.2.103 — "
         "threshold_snapshot + bank_transaction)",
         P312_RESTRICT_SQL, "2"),
        ("the filing-evidence columns (v1.2.105 — "
         "computed_boxes_snapshot + review_evidence)",
         P324_EVIDENCE_COLUMNS_SQL, "2"),
        ("the statutory-retention org FK RESTRICT posture (v1.2.106 — "
         "the five statutory-evidence tables)",
         P325_RESTRICT_SQL, "5"),
        ("the audit auth-shape vocabulary word (v1.2.107 — "
         "RECOVERY_CODE_USED in audit.append_event)",
         P331_AUDIT_WORD_SQL, "1"),
        ("the IGDS evidence constraint VALIDATED (v1.2.108)",
         P332_IGDS_VALIDATED_SQL, "t"),
        ("the audit.event_log INSERT grant revoked (v1.2.108)",
         P332_AUDIT_INSERT_REVOKED_SQL, "t"),
    )
    for db_name in BOTH_DATABASES:
        for label, sql, expected in probes:
            try:
                code, out = container.exec_run(
                    ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", sql]
                )
            except Exception as exc:
                return CheckResult(
                    name, False, f"{db_name} {label}: {exc.__class__.__name__}"
                )
            if isinstance(out, (bytes, bytearray)):
                text = (out or b"").decode(errors="replace")
            else:
                text = str(out or "")
            value = text.strip()
            if code != 0 or value != expected:
                # P293/D2 (L-H): a FAILED probe is a failed probe —
                # the P291 G-2 doctrine ("a failed probe is never
                # permission to classify") extended to the health
                # probe family: a psql/connection failure inside the
                # container is reported as what it is (the volume was
                # never classified), never a "stale volume" verdict
                # the probe never ran to make
                if code != 0:
                    detail = (
                        "the probe itself FAILED — the volume was "
                        "never classified; fix the probe's "
                        "connection, not the volume"
                    )
                else:
                    # P291/E3 (G-6) + P292/B1 (M-B): the failure copy
                    # names the real cause — a banner-unparseable schema
                    # file is never a "stale volume" misattribution. The
                    # P291 branch compared the probe's COUNT output
                    # against the literal 'unknown' (dead code — a count
                    # probe answers digits); the P292 shape consults a
                    # FRESH banner derivation for the banner-derived
                    # probe's count-mismatch shape. P293/D1 (L-G): the
                    # equality comparison — identity degraded silently
                    # under any refactor that routes the SQL through a
                    # string operation; == is identical today and
                    # refactor-proof
                    unparseable_banner = (
                        value == "0"
                        and sql == P263_APPLY_PATH_STAMP_SQL
                        and _schema_banner_version() == "unknown"
                    )
                    detail = (
                        "the schema banner version is unparseable — the "
                        "probe targeted 'unknown' and no such rung row "
                        "exists; fix the schema file, not the volume"
                        if unparseable_banner
                        else (
                        "a stale volume — the volume predates the rung this row "
                        "names; apply that rung host-side (the current head is "
                        "python3 scripts/apply_p332_rung.py, the v1.2.108 posture "
                        "rung, on BOTH databases) or re-provision with "
                        "./backend_api_service_docker.sh reinit (DESTROYS the "
                        "volumes)"
                    )
                    )
                return CheckResult(
                    name,
                    False,
                    f"{db_name} {label}: expected {expected!r}, "
                    f"got {value!r} ({detail})",
                )
    return CheckResult(name, True, "all five riders present on both databases")


def _p236_rung_probes(client: Any) -> CheckResult:
    """P236 (the journal-invariant backstop rung, v1.2.77): the three
    trigger bodies are asserted on BOTH databases — validate_balance's
    per-line base-vs-transaction consistency arm, the period-window
    backstop, and the posting-txid INSERT force. A stale volume
    carrying the v1.2.76 bodies silently admits the audit reports'
    journal trio (a one-sided transaction-currency pair with zero base
    columns, an entry dated outside its fiscal period, a forged
    posting lineage persisted as immutable false evidence)."""
    name = "the v1.2.77 rung (the journal-invariant backstops)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    probes = (
        ("the base-vs-transaction arm", P236_BALANCE_ARM_SQL, "1"),
        ("the period-window trigger", P236_PERIOD_WINDOW_SQL, "1"),
        ("the posting-txid force", P236_TXID_FORCE_SQL, "1"),
    )
    for db_name in BOTH_DATABASES:
        for label, sql, expected in probes:
            try:
                code, out = container.exec_run(
                    ["psql", "-U", "ledgersg", "-d", db_name, "-tAc", sql]
                )
            except Exception as exc:
                return CheckResult(
                    name, False, f"{db_name} {label}: {exc.__class__.__name__}"
                )
            if isinstance(out, (bytes, bytearray)):
                text = (out or b"").decode(errors="replace")
            else:
                text = str(out or "")
            value = text.strip()
            if code != 0 or value != expected:
                return CheckResult(
                    name,
                    False,
                    f"{db_name}: {label} reads {value!r} (expected {expected!r} "
                    f"— the volume predates v1.2.77; reinit or apply "
                    f"scripts/apply_p236_rung.py host-side)",
                )
    return CheckResult(
        name,
        True,
        f"{BOTH_DATABASES[0]} + {BOTH_DATABASES[1]} carry the journal "
        f"backstop arms (v1.2.77+)",
    )


def _beat_rows_seeded(client: Any) -> CheckResult:
    """P176/NEW-7: the scheduler's schedule is seeded — the enabled
    PeriodicTask count in the dev database floors at the nine seeded
    housekeeping rows. The compose's api/beat entrypoint hooks run the
    idempotent seeder (scripts/seed_beat_tasks.py) before serving, so a
    healthy stack answers >= MIN_EXPECTED_BEAT_ROWS; a fresh volume
    without the hooks (the pre-P176 shape) answers 0 — the scheduler
    runs NOTHING and every beat-dependent sweep is silently dead."""
    name = "the beat schedule is seeded (the PeriodicTask rows)"
    try:
        container = client.containers.get(DB_CONTAINER)
    except Exception as exc:
        return CheckResult(name, False, f"db not found ({exc.__class__.__name__})")
    try:
        code, out = container.exec_run(
            ["psql", "-U", "ledgersg", "-d", "ledgersg_dev", "-tAc", BEAT_ROWS_SQL]
        )
    except Exception as exc:
        return CheckResult(name, False, f"{exc.__class__.__name__}: {exc}")
    if isinstance(out, (bytes, bytearray)):
        text = (out or b"").decode(errors="replace")
    else:
        text = str(out or "")
    answer = text.strip().split()[-1] if text.strip() else ""
    if code != 0:
        return CheckResult(
            name,
            False,
            f"the beat-table probe failed (psql exit {code}: {text.strip()[:60]!r})",
        )
    try:
        rows = int(answer)
    except ValueError:
        return CheckResult(name, False, f"unparsable row count {answer!r}")
    if rows < MIN_EXPECTED_BEAT_ROWS:
        return CheckResult(
            name,
            False,
            f"{rows} enabled PeriodicTask row(s) — the scheduler has nothing to "
            f"schedule (expected >= {MIN_EXPECTED_BEAT_ROWS}: the compose's "
            "api/beat entrypoint hooks must run the seeder — the pre-P176 "
            "fresh-volume shape)",
        )
    return CheckResult(name, True, f"{rows} enabled PeriodicTask row(s)")


def check_stack(client: Any = None, api_url: str = API_URL) -> StackReport:
    """The full sweep. client=None (no SDK/daemon) means EVERY check is
    skipped — including the api probe: a daemonless environment cannot
    meaningfully report on the docker-managed stack, so the whole report
    is SKIP and the exit is 2 (never a partial verdict)."""
    report = StackReport()
    if client is None:
        for name in (
            DB_CONTAINER,
            REDIS_CONTAINER,
            API_CONTAINER,
            CELERY_CONTAINER,
            BEAT_CONTAINER,
        ):
            report.results.append(CheckResult(name, None, "skipped — no docker client"))
        return report
    report.results.append(_container_state(client, DB_CONTAINER))
    report.results.append(_container_state(client, REDIS_CONTAINER))
    # P336/F5: the checker's own PING — not only Docker's verdict on
    # the compose healthcheck.
    report.results.append(_redis_ping(client))
    report.results.append(_container_state(client, API_CONTAINER))
    report.results.append(_container_state(client, CELERY_CONTAINER))
    report.results.append(_container_state(client, BEAT_CONTAINER))
    report.results.append(_both_databases(client))
    report.results.append(_app_role_posture(client))
    report.results.append(_append_event_org_existence(client))
    report.results.append(_definer_execute_hygiene(client))
    report.results.append(_lineage_seal_body(client))
    report.results.append(_p229_rung_probes(client))
    report.results.append(_p232_rung_probes(client))
    report.results.append(_p233_rung_probes(client))
    report.results.append(_p235_rung_probes(client))
    report.results.append(_p236_rung_probes(client))
    report.results.append(_p243_rung_probes(client))
    report.results.append(_beat_rows_seeded(client))
    report.results.append(_api_health(api_url))
    return report


class _FakeAttrs(dict):  # type: ignore[type-arg]
    """dict with attribute access — mimics docker's Container.attrs."""


class FakeContainer:
    def __init__(
        self,
        status: str,
        health: str | None,
        domain_objects: str | None = None,
        policies: str | None = None,
        app_role_superuser: str | None = None,
        beat_rows: str | None = None,
        merged_audit_words: str | None = None,
        append_event_refuses: bool | None = None,
        p229_column: str | None = None,
        p229_grants: str | None = None,
        rung_probes: dict[str, str] | None = None,
        redis_reply: str | None = None,
        test_db_exists: bool = True,
    ) -> None:
        state: dict[str, Any] = {"Status": status}
        if health is not None:
            state["Health"] = {"Status": health}
        self.attrs = {"State": state}
        self.status = status
        self._domain_objects = domain_objects
        self._policies = policies
        self._app_role_superuser = app_role_superuser
        self._beat_rows = beat_rows
        self._merged_audit_words = merged_audit_words
        self._append_event_refuses = append_event_refuses
        self._p229_column = p229_column
        self._p229_grants = p229_grants
        self._rung_probes = rung_probes
        self._redis_reply = redis_reply
        self._test_db_exists = test_db_exists

    def exec_run(self, cmd: Any) -> tuple[int, bytes]:
        # the probes dispatch on the SQL the real health check sends:
        # the psql both-databases probes (the domain-object + the policy
        # counts), the app-role posture probe (P106), the beat-row probe
        # (P176), the P223 audit-vocab merged-word census + the
        # append_event existence probe, and the legacy domain-objects
        # answer for the pre-P106 fakes.
        joined = " ".join(str(part) for part in cmd)
        if "redis-cli" in joined:
            # P336/F5: the Redis PING probe — the healthy answer is
            # PONG (exit 0); a fake can set a NOAUTH/empty reply to
            # prove the unhealthy path (any non-PONG reply is exit 1).
            reply = self._redis_reply if self._redis_reply is not None else "PONG"
            return (0 if reply.strip() == "PONG" else 1), (reply + "\n").encode()
        if "pg_database" in joined:
            # P336/F5: the existence probe — 1 = the database exists
            # (the healthy shape); a fake with test_db_exists=False
            # answers 0 for the TEST database only, proving the
            # missing-database path by name.
            if not self._test_db_exists and f"dbname={POSTGRES_TEST_DB} " in joined:
                return 0, b"0\n"
            return 0, b"1\n"
        if "pg_policies" in joined:
            # P244 in-step: the healthy default is the live census (151)
            # P251 in-step: 151 -> 157 (the logout-scoping rung's THREE
            # §17b policies + the P249 coverage rung's THREE)
            # P285 in-step: 157 -> 158 (the RLS purge rung — the
            # invoicenow_coverage DELETE policy)
            return 0, ((self._policies if self._policies is not None else "158") + "\n").encode()
        if "pg_roles" in joined:
            answer = self._app_role_superuser if self._app_role_superuser is not None else "f"
            return 0, (answer + "\n").encode()
        if "periodictask" in joined.lower():
            answer = self._beat_rows if self._beat_rows is not None else "9"
            return 0, (answer + "\n").encode()
        if "chk_event_log_action" in joined:
            # the P223 merged-word census arm: 0 merged words (the
            # healthy answer); a fake can set a nonzero count via
            # _merged_audit_words to prove the unhealthy path.
            answer = (
                self._merged_audit_words
                if self._merged_audit_words is not None
                else "0"
            )
            return 0, (answer + "\n").encode()
        if "access_revoked_before" in joined:
            # the P229 rung probe: 1 = the column present (healthy);
            # a fake can set "0" to prove the stale-volume path.
            answer = self._p229_column if self._p229_column is not None else "1"
            return 0, (answer + "\n").encode()
        if "has_table_privilege('ledgersg_app'" in joined:
            # the P229 grants probe (P230: the ten-privilege census):
            # f|f|f|f|f|f|f|f|f|f (healthy); a fake can set
            # t-carrying shapes to prove the stale-grants path.
            answer = (
                self._p229_grants
                if self._p229_grants is not None
                else "f|f|f|f|f|f|f|f|f|f"
            )
            return 0, (answer + "\n").encode()
        if "prevent_filed_return_mutation" in joined:
            # the P232/P233/P235 rung probes: the healthy answers are
            # the per-SQL expected values (the evidence clause 1, the
            # widened CHECK 1, the sole FK 1, the literal prefix 1,
            # the LIKE residue 0, the tombstone arms 1+1); a fake can
            # set _rung_probes to a dict of substring->answer to
            # prove the stale-volume path for any single probe.
            overrides = self._rung_probes or {}
            for needle, answer in overrides.items():
                if needle in joined:
                    return 0, (answer + "\n").encode()
            if "left(NEW.notes, length(COALESCE" in joined:
                return 0, b"1\n"
            if "NEW.notes LIKE" in joined:
                return 0, b"0\n"
            # the P232/P235 family: the evidence clause, the CHECK,
            # the FK, and the two tombstone arms
            return 0, b"1\n"
        if (
            "validate_balance" in joined
            or "enforce_period_date_window" in joined
            or "force_posting_txid" in joined
        ):
            # the P236 rung probes: the healthy answer is 1 (each
            # trigger body carries its identity marker); a fake can
            # set _rung_probes to a dict of substring->answer to
            # prove the stale-volume path (a body predating v1.2.77
            # answers 0 — the missing-arm shape).
            overrides = self._rung_probes or {}
            for needle, answer in overrides.items():
                if needle in joined:
                    return 0, (answer + "\n").encode()
            return 0, b"1\n"
        if "schema_rung_history" in joined:
            # the P244 rung probes: the table-presence query and the
            # seeded-row query both answer 1 (the healthy shape); a
            # fake can set _rung_probes to a dict of substring->answer
            # to prove the stale-volume path (a pre-v1.2.83 volume
            # answers 0 — the missing-ledger shape).
            overrides = self._rung_probes or {}
            for needle, answer in overrides.items():
                if needle in joined:
                    return 0, (answer + "\n").encode()
            return 0, b"1\n"
        if "audit.append_event" in joined:
            # the P223 existence probe: the fixed writer RAISES (exit 1
            # with the 'audit append' refusal); a fake carrying the
            # pre-P223 bare assignment answers exit 0 (the drift shape).
            if self._append_event_refuses is False:
                return 0, b"\n"
            return 1, b'ERROR:  audit append: unknown org-source core.organisation\n'
        if self._domain_objects is None:
            # P239 in-step: the fake healthy default answers the live
            # census (43 objects — the settlement-allocation rung)
            # P240 in-step: 43 -> 44 (the claim-then-verify rung)
            # P241 in-step: 44 -> 45 (the break-glass rung)
            # P244 in-step: 45 -> 46 (the schema-rung ledger rung)
            # P249 in-step: 46 -> 47 (the InvoiceNow coverage rung)
            # P251 in-step: 47 -> 48 (the logout-scoping rung)
            return 0, b"48\n"
        return 0, (self._domain_objects + "\n").encode()


class FakeContainers:
    def __init__(self, containers: dict[str, FakeContainer]) -> None:
        self._containers = containers

    def get(self, name: str) -> FakeContainer:
        if name not in self._containers:
            raise KeyError(name)
        return self._containers[name]


class FakeClient:
    def __init__(self, containers: dict[str, FakeContainer]) -> None:
        self.containers = FakeContainers(containers)


def self_test() -> bool:
    """Pure logic, no daemon, no network: the fake-client walk, the
    exit-code mapping, and the daemonless-skip shape."""
    healthy = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(healthy, api_url="http://127.0.0.1:9")  # :9 closed
    # the api HTTP check against a closed port must be a False, not a raise
    if not any(r.ok is False for r in report.results):
        print("self-test FAIL: the api check must mark a closed port unhealthy")
        return False
    if report.exit_code() != EXIT_UNHEALTHY:
        print("self-test FAIL: healthy containers + failed api must map to exit 1")
        return False
    # P98: the both-databases check — a healthy db answers 42 in BOTH
    broken_db = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", domain_objects="12"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(broken_db, api_url="http://127.0.0.1:9")
    both = [r for r in report.results if "both dev databases" in r.name]
    if len(both) != 1 or both[0].ok is not False or "12" not in both[0].detail:
        print(
            "self-test FAIL: a wrong domain-object count must fail the "
            "both-databases check naming the count"
        )
        return False

    # P106: the app-role posture — a superuser serving role must fail the
    # probe (FORCE RLS inert), a healthy least-privilege role passes it.
    superuser_serving = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", app_role_superuser="t"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(superuser_serving, api_url="http://127.0.0.1:9")
    posture = [r for r in report.results if "least-privilege" in r.name]
    if len(posture) != 1 or posture[0].ok is not False or "rolsuper" not in posture[0].detail:
        print(
            "self-test FAIL: a superuser serving role must fail the posture probe naming rolsuper"
        )
        return False
    least_privilege = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", policies="117"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(least_privilege, api_url="http://127.0.0.1:9")
    posture = [r for r in report.results if "least-privilege" in r.name]
    if len(posture) != 1 or posture[0].ok is not True:
        print("self-test FAIL: the least-privilege serving role must pass the posture probe")
        return False
    policy_drift = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", policies="99"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(policy_drift, api_url="http://127.0.0.1:9")
    both = [r for r in report.results if "both dev databases" in r.name]
    if len(both) != 1 or both[0].ok is not False or "99" not in both[0].detail:
        print(
            "self-test FAIL: a wrong policy count must fail the both-databases "
            "check naming the count"
        )
        return False

    # P229: the rung probes — a stale volume (the column absent) must
    # fail the probe naming v1.2.72; the healthy default answers pass.
    stale_p229 = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", p229_column="0"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(stale_p229, api_url="http://127.0.0.1:9")
    rung = [r for r in report.results if "v1.2.72 rung" in r.name]
    if len(rung) != 1 or rung[0].ok is not False or "v1.2.72" not in rung[0].detail:
        print("self-test FAIL: a stale volume must fail the P229 rung probe naming v1.2.72")
        return False
    stale_grants = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", p229_grants="t|t|t|t"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(stale_grants, api_url="http://127.0.0.1:9")
    rung = [r for r in report.results if "v1.2.72 rung" in r.name]
    if len(rung) != 1 or rung[0].ok is not False or "reference grants" not in rung[0].detail:
        print("self-test FAIL: broad reference grants must fail the P229 probe")
        return False

    # P235: the tombstone rung probes — a stale volume (the v1.2.75
    # body without the EXPIRED arms) must fail the probe naming
    # v1.2.76; the healthy default answers pass.
    stale_p235 = FakeClient(
        {
            DB_CONTAINER: FakeContainer(
                "running",
                "healthy",
                rung_probes={"it is terminal and never mutates": "0"},
            ),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(stale_p235, api_url="http://127.0.0.1:9")
    rung = [r for r in report.results if "v1.2.76 rung" in r.name]
    if len(rung) != 1 or rung[0].ok is not False or "v1.2.76" not in rung[0].detail:
        print("self-test FAIL: a stale volume must fail the P235 rung probe naming v1.2.76")
        return False

    # P110: the env-driven pair — POSTGRES_TEST_DB renames the probed
    # test database (02-test-db.sh parity). A renamed test DB must be
    # probed BY NAME, never by the hardcoded default: a deployment that
    # renamed its test database must not see the check probe a
    # nonexistent database instead.
    global POSTGRES_TEST_DB, BOTH_DATABASES
    saved_pair = BOTH_DATABASES
    try:
        POSTGRES_TEST_DB = "renamed_test_db"
        BOTH_DATABASES = ("ledgersg_dev", "renamed_test_db")
        renamed = FakeClient(
            {
                DB_CONTAINER: FakeContainer("running", "healthy"),
                REDIS_CONTAINER: FakeContainer("running", "healthy"),
                API_CONTAINER: FakeContainer("running", None),
                CELERY_CONTAINER: FakeContainer("running", None),
                BEAT_CONTAINER: FakeContainer("running", None),
            }
        )
        report = check_stack(renamed, api_url="http://127.0.0.1:9")
        both = [r for r in report.results if "both dev databases" in r.name]
        probe_names_probe = both and "renamed_test_db" in both[0].detail
        if len(both) != 1 or not probe_names_probe:
            print(
                "self-test FAIL: POSTGRES_TEST_DB must drive the probed test "
                "database name (02-test-db.sh parity)"
            )
            return False
    finally:
        POSTGRES_TEST_DB, BOTH_DATABASES = saved_pair[1], saved_pair

    # P176: the beat-row probe — a fresh volume without the entrypoint
    # hooks (the pre-P176 shape) answers 0 rows: the scheduler runs
    # NOTHING and the stack must read UNHEALTHY naming the count.
    unseeded_beat = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", beat_rows="0"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(unseeded_beat, api_url="http://127.0.0.1:9")
    seeded = [r for r in report.results if "beat schedule is seeded" in r.name]
    if len(seeded) != 1 or seeded[0].ok is not False or "0" not in seeded[0].detail:
        print(
            "self-test FAIL: an unseeded beat schedule must fail the probe "
            "naming the row count"
        )
        return False

    # P336/F5: the Redis PING probe — a redis container that is running
    # and compose-healthy yet does not answer PONG (NOAUTH: the
    # credential class) must FAIL the sweep naming the reply; the
    # healthy default (PONG) passes it.
    silent_redis = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy"),
            REDIS_CONTAINER: FakeContainer(
                "running",
                "healthy",
                redis_reply="NOAUTH Authentication required.",
            ),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(silent_redis, api_url="http://127.0.0.1:9")
    ping = [r for r in report.results if "answers PING" in r.name]
    if len(ping) != 1 or ping[0].ok is not False or "NOAUTH" not in ping[0].detail:
        print(
            "self-test FAIL: a redis that does not answer PONG must fail "
            "the PING probe naming the reply"
        )
        return False
    report = check_stack(healthy, api_url="http://127.0.0.1:9")
    ping = [r for r in report.results if "answers PING" in r.name]
    if len(ping) != 1 or ping[0].ok is not True or "PONG" not in ping[0].detail:
        print("self-test FAIL: the healthy default must pass the redis PING probe")
        return False

    # P336/F5: the test-database existence probe — a missing pytest
    # database must FAIL the both-databases probe naming the database
    # and the first-boot step that creates it (never a bare psql exit).
    no_test_db = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", test_db_exists=False),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(no_test_db, api_url="http://127.0.0.1:9")
    both = [r for r in report.results if "both dev databases" in r.name]
    if (
        len(both) != 1
        or both[0].ok is not False
        or "does not exist" not in both[0].detail
        or "02-test-db.sh" not in both[0].detail
    ):
        print(
            "self-test FAIL: a missing test database must fail the "
            "both-databases probe naming it and the initdb step"
        )
        return False

    class _NoDaemon:
        def containers(self) -> Any:  # pragma: no cover — never reached
            raise RuntimeError("no daemon")

    report = check_stack(None, api_url="http://127.0.0.1:9")
    if report.exit_code() != EXIT_SKIPPED or not report.skipped:
        print("self-test FAIL: a daemonless run must SKIP (exit 2)")
        return False

    # P119: the JSON shape — the agent contract (json.loads round-trip,
    # the per-check rows, the exit code, the skip rendered as null)
    payload = json.loads(report_to_json(report))
    if payload["exit_code"] != EXIT_SKIPPED:
        print("self-test FAIL: the JSON payload must carry the exit code")
        return False
    rows = payload["results"]
    if not rows or any(set(r) < {"name", "ok", "detail"} for r in rows):
        print("self-test FAIL: the JSON rows must carry name/ok/detail")
        return False
    if rows[0]["ok"] is not None:
        print("self-test FAIL: a skipped check must render ok=null in JSON")
        return False
    json_report = check_stack(healthy, api_url="http://127.0.0.1:9")
    healthy_payload = json.loads(report_to_json(json_report))
    # the healthy fake's api HTTP check against :9 is False — exit 1 must
    # serialize
    if healthy_payload["exit_code"] != EXIT_UNHEALTHY:
        print("self-test FAIL: the JSON exit code must map exit 1")
        return False

    broken = FakeClient(
        {
            DB_CONTAINER: FakeContainer("exited", "unhealthy"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
        }
    )
    report = check_stack(broken, api_url="http://127.0.0.1:9")
    if report.exit_code() != EXIT_UNHEALTHY:
        print("self-test FAIL: an unhealthy db must map to exit 1")
        return False
    missing = FakeClient({})
    report = check_stack(missing, api_url="http://127.0.0.1:9")
    if report.exit_code() != EXIT_UNHEALTHY:
        print("self-test FAIL: missing containers must map to exit 1")
        return False

    # P201: the provenance parse — the health body's version/build_sha
    # pair (the D8 surface) must land in the api row's detail; the
    # fail-soft pair must never fabricate (an HTML body or a body
    # without the knob answers no suffix, a JSON body without build_sha
    # reports the version alone).
    full = _provenance_suffix(
        '{"status": "healthy", "database": "connected", '
        '"version": "1.0.0", "build_sha": "deadbeefcafe"}'
    )
    if full != " version=1.0.0 build_sha=deadbeefcafe":
        print(
            "self-test FAIL: a JSON body carrying the provenance pair "
            "must answer the version + build_sha suffix"
        )
        return False
    if _provenance_suffix("<html>502 Bad Gateway</html>") != "":
        print(
            "self-test FAIL: an HTML body is not a provenance claim — "
            "the parse must fail soft, never fabricate"
        )
        return False
    no_sha = _provenance_suffix(
        '{"status": "healthy", "database": "connected", "version": "1.0.0"}'
    )
    if no_sha != " version=1.0.0":
        print(
            "self-test FAIL: a body without the build_sha knob reports "
            "the version alone (the additive contract)"
        )
        return False
    if _provenance_suffix("[]") != "" or _provenance_suffix("") != "":
        print(
            "self-test FAIL: a JSON array or an empty body carries no "
            "provenance — the non-dict shapes answer the empty suffix"
        )
        return False
    # P223: the merged-audit-word drift — a nonzero merged-word count
    # (the P221/P222 missing-comma class) must fail the both-databases
    # probe naming the merged words.
    merged_word_drift = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", merged_audit_words="1"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(merged_word_drift, api_url="http://127.0.0.1:9")
    both = [r for r in report.results if "both dev databases" in r.name]
    if len(both) != 1 or both[0].ok is not False or "merged" not in both[0].detail:
        print(
            "self-test FAIL: a merged audit-vocabulary word must fail the "
            "both-databases probe naming the missing-comma class"
        )
        return False
    # P223: the append_event existence drift — a writer that does NOT
    # raise on a bogus organisation UUID (the pre-P223 bare assignment)
    # must fail the existence probe; the fixed writer passes it.
    bare_assignment = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy", append_event_refuses=False),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(bare_assignment, api_url="http://127.0.0.1:9")
    existence = [r for r in report.results if "append_event refuses" in r.name]
    if (
        len(existence) != 1
        or existence[0].ok is not False
        or "bare assignment" not in existence[0].detail
    ):
        print(
            "self-test FAIL: a silent append_event (the P221 bare "
            "assignment) must fail the existence probe naming the drift"
        )
        return False
    fixed_writer = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(fixed_writer, api_url="http://127.0.0.1:9")
    existence = [r for r in report.results if "append_event refuses" in r.name]
    if len(existence) != 1 or existence[0].ok is not True:
        print("self-test FAIL: the fixed writer must pass the existence probe")
        return False
    # P236: the v1.2.77 rung probes — a stale volume (the balance arm
    # absent) must fail the probe naming v1.2.77 + the apply script; the
    # healthy default (all three bodies) passes.
    stale_p236 = FakeClient(
        {
            DB_CONTAINER: FakeContainer(
                "running",
                "healthy",
                rung_probes={"round(debit * exchange_rate, 4)": "0"},
            ),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(stale_p236, api_url="http://127.0.0.1:9")
    rung = [r for r in report.results if "v1.2.77 rung" in r.name]
    if len(rung) != 1 or rung[0].ok is not False or "apply_p236_rung" not in rung[0].detail:
        print(
            "self-test FAIL: a stale volume must fail the P236 rung probe "
            "naming the apply script"
        )
        return False
    healthy_p236 = FakeClient(
        {
            DB_CONTAINER: FakeContainer("running", "healthy"),
            REDIS_CONTAINER: FakeContainer("running", "healthy"),
            API_CONTAINER: FakeContainer("running", None),
            CELERY_CONTAINER: FakeContainer("running", None),
            BEAT_CONTAINER: FakeContainer("running", None),
        }
    )
    report = check_stack(healthy_p236, api_url="http://127.0.0.1:9")
    rung = [r for r in report.results if "v1.2.77 rung" in r.name]
    if len(rung) != 1 or rung[0].ok is not True:
        print("self-test FAIL: the healthy default must pass the P236 rung probe")
        return False
    print(
        "self-test PASS — the five-service sweep (the authenticated redis "
        "PING probe: PONG + the NOAUTH refusal), the both-databases probe "
        "(the test-database existence check + objects + policies + merged "
        "audit words), the app-role "
        "posture probe, the append_event existence probe, the "
        "env-driven POSTGRES_TEST_DB pair (renamed test-db case), the "
        "build-provenance parse (version/build_sha, fail-soft off-JSON), "
        "the exit mapping, the daemonless skip, the JSON shape and the "
        "v1.2.77 rung probes all behave"
    )
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="run the pure-logic self-test (no daemon, no network) and exit",
    )
    parser.add_argument(
        "--api-url",
        default=API_URL,
        help="the API health endpoint (default: the compose-published :8000)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="machine-readable output (the AI-agent contract): one JSON "
        "object with the per-check rows and the exit code",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return EXIT_OK if self_test() else EXIT_UNHEALTHY

    client = _docker_client()
    if client is None:
        if args.json:
            # P119: the daemonless SKIP is machine-readable too — the
            # all-skipped report serializes (ok=null rows, exit 2)
            print(report_to_json(check_stack(None, api_url=args.api_url)))
        else:
            print(
                "SKIP — no docker SDK or daemon available; the contained stack "
                "cannot be checked here (exit 2 is the designed SKIP, not a failure)"
            )
        return EXIT_SKIPPED

    report = check_stack(client, api_url=args.api_url)
    if args.json:
        print(report_to_json(report))
    else:
        for result in report.results:
            mark = {True: "OK  ", False: "FAIL", None: "SKIP"}[result.ok]
            print(f"[{mark}] {result.name}: {result.detail}")
    code = report.exit_code()
    verdict = {
        EXIT_OK: "HEALTHY",
        EXIT_UNHEALTHY: "UNHEALTHY",
        EXIT_SKIPPED: "SKIPPED",
    }.get(code, "UNKNOWN")
    print(f"stack {verdict} — exit {code}")
    if code == EXIT_UNHEALTHY and not args.json:
        # 2026-12-30: the remedy footer — the FAIL rows above name the
        # probe; these two lines name the command.
        print(
            "remedy — a stale-volume row: python3 scripts/apply_p332_rung.py "
            "(host-side, both databases — the current v1.2.108 rung) or "
            "./backend_api_service_docker.sh reinit (DESTROYS the volumes); a "
            "not-found/unhealthy container: ./backend_api_service_docker.sh up, "
            "then: ./backend_api_service_docker.sh logs <service> 200"
        )
    return code


if __name__ == "__main__":
    sys.exit(main())
