#!/usr/bin/env python3
"""P263 — the MISSING apply_p258_rung (the 2026-12-19 audit cohort's
DB-01(r15)/M06(r14) rows).

The P258 wave added the three org-scoped COMPOSITE settlement
evidence foreign keys to `apps/backend/database_schema.sql` itself
(fresh initdb loads carry them directly), but no apply script ever
shipped for HELD volumes — the audits' own replay proved an upgraded
database reaches the 1.2.87 label with the three single-column FKs
still in place ("the same application version can enforce different
accounting relationships").

This script applies the composite swap to held volumes:

  1. the three parent UNIQUE (org_id, id) constraints (no-ops on
     parents whose composite already exists);
  2. the orphan-reference pre-check — any allocation row whose
     linked_* id does not exist in the SAME org's parent refuses
     the swap (quarantine the row before re-running; the composite
     FK would reject it at the DDL boundary);
  3. the single-column FK drop + composite FK add per evidence arm;
  4. the postcondition probe — exactly three composite FKs, zero
     single-column FKs;
  5. the rung stamp (v1.2.87 — the label the composites belong to;
     idempotent re-run safe through the stamper's own gate).

Usage:
    python3 scripts/apply_p258_rung.py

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

_SINGLE_FKS = (
    "settlement_allocation_linked_payment_id_fkey",
    "settlement_allocation_linked_bank_transaction_id_fkey",
    "settlement_allocation_linked_journal_entry_id_fkey",
)
_COMPOSITE_FKS = (
    "settlement_allocation_linked_payment_composite_fkey",
    "settlement_allocation_linked_bank_txn_composite_fkey",
    "settlement_allocation_linked_journal_composite_fkey",
)

_PARENT_UNIQUES = """
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_payment_org_id'
                   AND conrelid = 'banking.payment'::regclass) THEN
        ALTER TABLE banking.payment ADD CONSTRAINT uq_payment_org_id
            UNIQUE (org_id, id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_bank_txn_org_id'
                   AND conrelid = 'banking.bank_transaction'::regclass) THEN
        ALTER TABLE banking.bank_transaction ADD CONSTRAINT uq_bank_txn_org_id
            UNIQUE (org_id, id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_journal_entry_org_id'
                   AND conrelid = 'journal.entry'::regclass) THEN
        ALTER TABLE journal.entry ADD CONSTRAINT uq_journal_entry_org_id
            UNIQUE (org_id, id);
    END IF;
END $$;
"""

_SWAP_SQL = """
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_payment_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_payment_composite_fkey
    FOREIGN KEY (org_id, linked_payment_id)
    REFERENCES banking.payment(org_id, id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_bank_transaction_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_bank_txn_composite_fkey
    FOREIGN KEY (org_id, linked_bank_transaction_id)
    REFERENCES banking.bank_transaction(org_id, id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT IF EXISTS settlement_allocation_linked_journal_entry_id_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_journal_composite_fkey
    FOREIGN KEY (org_id, linked_journal_entry_id)
    REFERENCES journal.entry(org_id, id);
"""

# the orphan pre-check: every linked evidence id must exist in the
# SAME org's parent (the composite FK's own rule, checked BEFORE the
# DDL so the refusal names the rows instead of the constraint error)
_ORPHAN_CHECK = """
SELECT
    (SELECT count(*) FROM gst.settlement_allocation a
     WHERE a.linked_payment_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM banking.payment p
                       WHERE p.id = a.linked_payment_id
                         AND p.org_id = a.org_id))
  + (SELECT count(*) FROM gst.settlement_allocation a
     WHERE a.linked_bank_transaction_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM banking.bank_transaction t
                       WHERE t.id = a.linked_bank_transaction_id
                         AND t.org_id = a.org_id))
  + (SELECT count(*) FROM gst.settlement_allocation a
     WHERE a.linked_journal_entry_id IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM journal.entry e
                       WHERE e.id = a.linked_journal_entry_id
                         AND e.org_id = a.org_id));
"""

_POSTCONDITION = (
    "SELECT (SELECT count(*) FROM pg_constraint WHERE conname IN ("
    + ", ".join(f"'{name}'" for name in _COMPOSITE_FKS)
    + ")) || '/' || (SELECT count(*) FROM pg_constraint WHERE conname IN ("
    + ", ".join(f"'{name}'" for name in _SINGLE_FKS)
    + "));"
)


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
            raise SystemExit("[apply_p258_rung] no psql found: set PG_BIN or PATH")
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
    print(f"[apply_p258] {db}: the composite-evidence swap ...")

    # (a) the postcondition may already hold — the idempotent re-run
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0:
        print(f"[apply_p258] {db}: postcondition probe failed: {probe.stderr[:400]}")
        raise SystemExit(1)
    if probe.stdout.strip() == "3/0":
        print(f"[apply_p258] {db}: the composites already hold — nothing to do")
        return

    # (b) the orphan pre-check (quarantine rows before the DDL)
    orphans = _run(psql, db, _ORPHAN_CHECK, env, tuples_only=True)
    if orphans.returncode != 0:
        print(f"[apply_p258] {db}: orphan pre-check failed: {orphans.stderr[:400]}")
        raise SystemExit(1)
    if orphans.stdout.strip() not in {"0", ""}:
        print(
            f"[apply_p258] {db}: ORPHAN REFERENCES ({orphans.stdout.strip()}) — "
            "allocation rows name linked evidence OUTSIDE their own org. "
            "Quarantine or correct those rows first (the composite FK "
            "enforces exactly what this check reports); refusing to swap."
        )
        raise SystemExit(1)

    # (c) the parent uniques, then the swap — one transaction
    proc = _run(psql, db, _PARENT_UNIQUES + _SWAP_SQL, env)
    if proc.returncode != 0:
        print(f"[apply_p258] {db}: FAILED:\n{proc.stderr[:2000]}")
        raise SystemExit(1)

    # (d) the postcondition — exactly three composites, zero singles
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0 or probe.stdout.strip() != "3/0":
        print(
            f"[apply_p258] {db}: POSTCONDITION FAILED (composites/singles = "
            f"{probe.stdout.strip()}): the swap did not land — investigate "
            "before any stamp"
        )
        raise SystemExit(1)
    print(f"[apply_p258] {db}: three composite FKs in place, zero single-column FKs")


RUNG_VERSION = "1.2.87"  # P295/F2: the one source of truth


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p258_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    for db in gated_databases(
        dbs, psql, env, RUNG_VERSION, "apply_p258",
    ):
        apply(db, psql, env)
    # (e) the rung stamp — THIS rung's label (the P263 stamper
    # contract; a failed stamp is fatal, never a warning). ONE
    # documented exception (the P264 posture): the ordered-history
    # gate REFUSES an earlier-version stamp — a volume whose ledger
    # already carries a NEWER rung (the fresh schema file) is already
    # ahead, so the 1.2.87 stamp reads as the already-ahead no-op
    # (the objects this script guarantees were verified in step (d)
    # BEFORE the stamp ran).
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p258_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p258_rung] the ledger already carries a newer "
                "rung — the 1.2.87 stamp is the documented already-ahead "
                "posture (the objects were verified in step (d); warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p258_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print("[apply_p258_rung] done — both databases carry the org-composite evidence FKs")


if __name__ == "__main__":
    main()
