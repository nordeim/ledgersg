#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own §P264a block byte-for-byte (the trigger messages are the rung's data, never prose to wrap)
"""P264 — the v1.2.88 rung's apply script (the PR1/PR-2/PR3 validated
merge's held-volume transition).

The P264 wave added the rung's two blocks to
`apps/backend/database_schema.sql` itself (fresh initdb loads carry
them directly); this script applies the same rung to HELD volumes
(the apply family's own portability contract — an upgraded database
must never reach the 1.2.88 label without the objects):

  §P264a — the coverage provenance + the promised invariants:
    1. the is_manual column (BOOLEAN NOT NULL DEFAULT FALSE);
    2. the backfill (source_document_id IS NULL AND created_by_id IS
       NOT NULL — the pre-rung manual declarations);
    3. the ck_coverage_exclusion_has_reason + the
       ck_coverage_gst_only_standard CHECK constraints;
    4. the coverage_guard_manual_evidence trigger (the
       enforce_allocation_append_only idiom — a manual declaration's
       UPDATE/DELETE refuses at the source).

  §P264b — the bank import identity:
    5. the two partial unique indexes (uq_bank_txn_external_identity
       + uq_bank_txn_reference_identity — two namespaces, org_id
       included, never COALESCE'd).

Pre-flights (both refuse the rung, naming the rows — never a blind
constraint error): the duplicate bank identities (evidence of past
double-imports — adjudicate, never DELETE ... USING blindly on a
statutory ledger) and the coverage CHECK violations (rows the
backfill's invariants would refuse).

Usage:
    python3 scripts/apply_p264_rung.py

Environment (the apply family's own portability contract):
    PG_BIN (the sandbox rootless path, then shutil.which('psql'))
    PGHOST (127.0.0.1)   PGUSER (ledgersg)
    PGDATABASE (ledgersg_dev)   PGTESTDATABASE (test_ledgersg_dev)
    PGPASSWORD — REQUIRED
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"

_RUNG_DDL = """
ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS is_manual BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE gst.invoicenow_coverage_document
   SET is_manual = TRUE
 WHERE source_document_id IS NULL AND created_by_id IS NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint
                   WHERE conname = 'ck_coverage_exclusion_has_reason'
                     AND conrelid = 'gst.invoicenow_coverage_document'::regclass) THEN
        ALTER TABLE gst.invoicenow_coverage_document
            ADD CONSTRAINT ck_coverage_exclusion_has_reason
            CHECK (supply_type <> 'OUT_OF_SCOPE'
                   OR (exclusion_reason IS NOT NULL AND btrim(exclusion_reason) <> ''));
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint
                   WHERE conname = 'ck_coverage_gst_only_standard'
                     AND conrelid = 'gst.invoicenow_coverage_document'::regclass) THEN
        ALTER TABLE gst.invoicenow_coverage_document
            ADD CONSTRAINT ck_coverage_gst_only_standard
            CHECK (supply_type = 'STANDARD_RATED' OR gst_amount = 0);
    END IF;
END $$;

CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()
RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION
            'gst.invoicenow_coverage_document % is manual evidence — append-only (P264): DELETE never applies (org=%, ref=%).',
            OLD.id, OLD.org_id, OLD.document_ref;
    END IF;
    IF OLD.is_manual THEN
        RAISE EXCEPTION
            'gst.invoicenow_coverage_document % UPDATE refused — a manual declaration is immutable (P264); the source build never touches a manual row (org=%, ref=%).',
            OLD.id, OLD.org_id, OLD.document_ref;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_coverage_guard_manual ON gst.invoicenow_coverage_document;
CREATE TRIGGER trg_coverage_guard_manual
    BEFORE UPDATE OR DELETE ON gst.invoicenow_coverage_document
    FOR EACH ROW EXECUTE FUNCTION gst.coverage_guard_manual_evidence();

CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_external_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(external_id))
    WHERE external_id IS NOT NULL AND btrim(external_id) <> '';

CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_txn_reference_identity
    ON banking.bank_transaction
       (org_id, bank_account_id, transaction_date, amount, btrim(reference))
    WHERE (external_id IS NULL OR btrim(external_id) = '')
      AND reference IS NOT NULL AND btrim(reference) <> '';
"""

# the bank-identity pre-flight: existing duplicates are evidence of
# past double-imports — adjudicate them (and any reconciliations
# attached), never DELETE ... USING blindly on a statutory ledger
_BANK_DUPLICATE_CHECK = """
SELECT
    (SELECT count(*) FROM (
        SELECT org_id, bank_account_id, transaction_date, amount,
               btrim(external_id) AS ident
          FROM banking.bank_transaction
         WHERE external_id IS NOT NULL AND btrim(external_id) <> ''
         GROUP BY 1,2,3,4,5 HAVING count(*) > 1) d)
  + (SELECT count(*) FROM (
        SELECT org_id, bank_account_id, transaction_date, amount,
               btrim(reference) AS ident
          FROM banking.bank_transaction
         WHERE (external_id IS NULL OR btrim(external_id) = '')
           AND reference IS NOT NULL AND btrim(reference) <> ''
         GROUP BY 1,2,3,4,5 HAVING count(*) > 1) d);
"""

# the coverage-invariant pre-flight: rows the new CHECKs would refuse
# (the manual backfill itself is always safe — DEFAULT FALSE + the
# explicit TRUE re-stamp of the no-source rows)
_COVERAGE_VIOLATION_CHECK = """
SELECT count(*) FROM gst.invoicenow_coverage_document
 WHERE (supply_type = 'OUT_OF_SCOPE'
        AND (exclusion_reason IS NULL OR btrim(exclusion_reason) = ''))
    OR (supply_type <> 'STANDARD_RATED' AND gst_amount <> 0);
"""

# the postcondition: the column, the two CHECKs, the trigger, the two
# indexes — 6 objects, reported as one pair
_POSTCONDITION = """
SELECT (SELECT count(*) FROM information_schema.columns
         WHERE table_schema='gst' AND table_name='invoicenow_coverage_document'
           AND column_name='is_manual')
    || '/' || (SELECT count(*) FROM pg_constraint
                WHERE conname IN ('ck_coverage_exclusion_has_reason',
                                  'ck_coverage_gst_only_standard'))
    || '/' || (SELECT count(*) FROM pg_trigger t
                JOIN pg_class c ON c.oid = t.tgrelid
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname='gst'
                  AND c.relname='invoicenow_coverage_document'
                  AND t.tgname='trg_coverage_guard_manual')
    || '/' || (SELECT count(*) FROM pg_class i
                JOIN pg_namespace n ON n.oid = i.relnamespace
                WHERE n.nspname='banking'
                  AND i.relname IN ('uq_bank_txn_external_identity',
                                    'uq_bank_txn_reference_identity'));
"""


def _psql() -> str:
    candidate = os.environ.get("PG_BIN") or str(
        Path.home() / "pg/root/usr/lib/postgresql/17/bin"
    )
    # P295/L-1b (the family's PG_BIN convention split): PG_BIN may be
    # the BINARY path (the p286+ runbook convention, the shared
    # stamper's own dual-tolerant resolution) or the DIRECTORY (this
    # family's own shape) — both are honoured
    if Path(candidate).is_file():
        exe = str(candidate)
    else:
        exe = str(Path(candidate) / "psql")
    if not Path(exe).is_file():
        found = shutil.which("psql")
        if not found:
            raise SystemExit("[apply_p264_rung] no psql found: set PG_BIN or PATH")
        exe = found
    return exe


def _run(
    psql: str,
    db: str,
    sql: str,
    env: dict,
    *,
    tuples_only: bool = False,
) -> subprocess.CompletedProcess:
    args = [psql, "-v", "ON_ERROR_STOP=1",
            "-h", os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    if tuples_only:
        args.extend(["-tA"])
    args.extend(["-c", sql])
    return subprocess.run(
        args, capture_output=True, text=True, env=env, check=False,
    )


def apply(db: str, psql: str, env: dict) -> None:
    print(f"[apply_p264] {db}: the v1.2.88 provenance + bank-identity rung ...")

    # (a) the postcondition may already hold — the idempotent re-run
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0:
        print(f"[apply_p264] {db}: postcondition probe failed: {probe.stderr[:400]}")
        raise SystemExit(1)
    if probe.stdout.strip() == "1/2/1/2":
        print(f"[apply_p264] {db}: the rung objects already hold — nothing to do")
        return

    # (b) the bank-identity pre-flight (duplicates refuse the rung)
    dupes = _run(psql, db, _BANK_DUPLICATE_CHECK, env, tuples_only=True)
    if dupes.returncode != 0:
        print(f"[apply_p264] {db}: duplicate pre-flight failed: {dupes.stderr[:400]}")
        raise SystemExit(1)
    if dupes.stdout.strip() not in {"0", ""}:
        print(
            f"[apply_p264] {db}: DUPLICATE BANK IDENTITIES ({dupes.stdout.strip()}) — "
            "existing duplicate rows are evidence of past double-imports; "
            "adjudicate them (and any reconciliations attached) before the "
            "unique indexes can land. Never DELETE ... USING blindly on a "
            "statutory ledger; refusing to apply."
        )
        raise SystemExit(1)

    # (c) the coverage-invariant pre-flight (violations refuse the CHECKs)
    violations = _run(psql, db, _COVERAGE_VIOLATION_CHECK, env, tuples_only=True)
    if violations.returncode != 0:
        print(
            f"[apply_p264] {db}: coverage pre-flight failed: "
            f"{violations.stderr[:400]}"
        )
        raise SystemExit(1)
    if violations.stdout.strip() not in {"0", ""}:
        print(
            f"[apply_p264] {db}: COVERAGE CHECK VIOLATIONS "
            f"({violations.stdout.strip()}) — rows that fail the "
            "exclusion-reason or the GST-only-standard invariants. Correct "
            "them (the API's P264 typed refusals prevent new ones); "
            "refusing to apply the CHECKs."
        )
        raise SystemExit(1)

    # (d) the rung DDL — one transaction
    proc = _run(psql, db, _RUNG_DDL, env)
    if proc.returncode != 0:
        print(f"[apply_p264] {db}: FAILED:\n{proc.stderr[:2000]}")
        raise SystemExit(1)

    # (e) the postcondition — the column + the two CHECKs + the
    # trigger + the two indexes
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0:
        # P295/F3 (the P291/D convention — the probe-failure
        # honesty split): a FAILED probe (rc != 0) answers its own
        # copy over an UNOBSERVED state — never the postcondition-
        # failure claim (which asserts a measurement)
        print(
            f"[apply_p264] {db}: the postcondition probe itself "
            f"failed (fatal): {probe.stderr[:300]}"
        )
        raise SystemExit(1)
    if probe.stdout.strip() != "1/2/1/2":
        print(
            f"[apply_p264] {db}: POSTCONDITION FAILED "
            f"(column/checks/trigger/indexes = {probe.stdout.strip()}): "
            "the rung did not land — investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p264] {db}: is_manual + 2 CHECKs + the guard trigger + "
        "the 2 bank-identity indexes in place"
    )


RUNG_VERSION = "1.2.88"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p264_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    for db in gated_databases(
        dbs, psql, env, RUNG_VERSION, "apply_p264",
    ):
        apply(db, psql, env)
    # the rung stamp — THIS rung's label (the P263 stamper contract;
    # a failed stamp is fatal, never a warning). The P264 posture:
    # the ordered-history gate's refusal (an earlier-version stamp on
    # a ledger already carrying a NEWER rung) reads as the
    # already-ahead no-op — the objects were verified in step (e)
    # BEFORE the stamp ran.
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p264_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p264_rung] the ledger already carries a newer "
                "rung — the 1.2.88 stamp is the documented already-ahead "
                "posture (the objects were verified in step (e); warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p264_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p264_rung] done — both databases carry the v1.2.88 "
        "provenance + bank-identity rung"
    )


if __name__ == "__main__":
    main()
