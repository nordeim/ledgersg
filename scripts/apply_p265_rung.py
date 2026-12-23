#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own §P265a block byte-for-byte (the trigger messages are the rung's data, never prose to wrap)
"""P265 — the v1.2.89 rung's apply script (the standing-register
closure's held-volume transition).

The P265 wave added the rung's block to
`apps/backend/database_schema.sql` itself (fresh initdb loads carry
it directly); this script applies the same rung to HELD volumes
(the apply family's own portability contract — an upgraded database
must never reach the 1.2.89 label without the object):

  §P265a — the allocation linkage re-pointing guard: the
  enforce_allocation_append_only trigger's P245 carve-out narrows
  to ATTACH-ONCE — each linked_* column may fill from NULL exactly
  once (the fresh cash-evidence attachment) or hold still; a
  re-point (value → a DIFFERENT value) and an unlink (value → NULL)
  refuse at the DB (R14 M04's residual — the twin of the service
  seam's cash_evidence_already_linked typed refusal).

TRIGGER-BODY-ONLY: the census HOLDS 48/157 (a CREATE OR REPLACE
FUNCTION moves no table, no policy, no audit-covered object); no
pre-flight is needed (the CREATE OR REPLACE is unconditionally safe
— no data invariant rides the guard, the trigger itself IS the
invariant).

Usage:
    python3 scripts/apply_p265_rung.py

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
CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        IF OLD.status = NEW.status
           AND to_jsonb(OLD) - 'linked_payment_id'
                        - 'linked_bank_transaction_id'
                        - 'linked_journal_entry_id' - 'linked_at'
                        - 'linked_by' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'linked_payment_id'
                            - 'linked_bank_transaction_id'
                            - 'linked_journal_entry_id' - 'linked_at'
                            - 'linked_by' - 'updated_at'
           AND (NEW.linked_payment_id IS NOT DISTINCT FROM OLD.linked_payment_id
                OR (OLD.linked_payment_id IS NULL AND NEW.linked_payment_id IS NOT NULL))
           AND (NEW.linked_bank_transaction_id IS NOT DISTINCT FROM OLD.linked_bank_transaction_id
                OR (OLD.linked_bank_transaction_id IS NULL AND NEW.linked_bank_transaction_id IS NOT NULL))
           AND (NEW.linked_journal_entry_id IS NOT DISTINCT FROM OLD.linked_journal_entry_id
                OR (OLD.linked_journal_entry_id IS NULL AND NEW.linked_journal_entry_id IS NOT NULL))
        THEN
            RETURN NEW;
        END IF;
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            IF OLD.status = NEW.status
               AND (NEW.linked_payment_id IS DISTINCT FROM OLD.linked_payment_id
                    OR NEW.linked_bank_transaction_id IS DISTINCT FROM OLD.linked_bank_transaction_id
                    OR NEW.linked_journal_entry_id IS DISTINCT FROM OLD.linked_journal_entry_id)
            THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation % UPDATE refused — the cash-evidence linkage is ATTACH-ONCE (P265): a linked_* column may fill from NULL exactly once and never re-point or unlink; the correction row (REVERSED + replacement) is the sole remedy.',
                    OLD.id;
            END IF;
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutations are the POSTED to REVERSED correction flip (P239) and the fresh P245 cash-evidence linkage (the status-unchanged linked_* attachment); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole figure mutation; the P245 linkage rides its own carve-out); amounts, dates and references never rewrite.',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;
"""

# the postcondition: the LIVE function body carries the P265
# attach-once guard (the marker string is the rung's own exception
# text — the body IS the object; a pre-P265 body reads 0)
_POSTCONDITION = """
SELECT count(*) FROM pg_proc p
  JOIN pg_namespace n ON n.oid = p.pronamespace
 WHERE n.nspname = 'gst'
   AND p.proname = 'enforce_allocation_append_only'
   AND pg_get_functiondef(p.oid) LIKE '%ATTACH-ONCE (P265)%';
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
            raise SystemExit("[apply_p265_rung] no psql found: set PG_BIN or PATH")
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
    print(f"[apply_p265] {db}: the v1.2.89 linkage re-pointing guard ...")

    # (a) the postcondition may already hold — the idempotent re-run
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0:
        print(f"[apply_p265] {db}: postcondition probe failed: {probe.stderr[:400]}")
        raise SystemExit(1)
    if probe.stdout.strip() == "1":
        print(f"[apply_p265] {db}: the guard body already holds — nothing to do")
        return

    # (b) the rung DDL — one transaction (CREATE OR REPLACE, no data
    # invariant rides the guard; the trigger itself IS the invariant)
    proc = _run(psql, db, _RUNG_DDL, env)
    if proc.returncode != 0:
        print(f"[apply_p265] {db}: FAILED:\n{proc.stderr[:2000]}")
        raise SystemExit(1)

    # (c) the postcondition — the LIVE body carries the P265 marker
    probe = _run(psql, db, _POSTCONDITION, env, tuples_only=True)
    if probe.returncode != 0:
        # P295/F3 (the P291/D convention — the probe-failure
        # honesty split): a FAILED probe (rc != 0) answers its own
        # copy over an UNOBSERVED state — never the postcondition-
        # failure claim (which asserts a measurement)
        print(
            f"[apply_p265] {db}: the postcondition probe itself "
            f"failed (fatal): {probe.stderr[:300]}"
        )
        raise SystemExit(1)
    if probe.stdout.strip() != "1":
        print(
            f"[apply_p265] {db}: POSTCONDITION FAILED "
            f"(the live body count = {probe.stdout.strip()}): the rung "
            "did not land — investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p265] {db}: the attach-once linkage guard body in place"
    )


RUNG_VERSION = "1.2.89"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p265_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    for db in gated_databases(
        dbs, psql, env, RUNG_VERSION, "apply_p265",
    ):
        apply(db, psql, env)
    # the rung stamp — THIS rung's label (the P263 stamper contract;
    # a failed stamp is fatal, never a warning). The P264 posture:
    # the ordered-history gate's refusal (an earlier-version stamp on
    # a ledger already carrying a NEWER rung) reads as the
    # already-ahead no-op — the objects were verified in step (c)
    # BEFORE the stamp ran.
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p265_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p265_rung] the ledger already carries a newer "
                "rung — the 1.2.89 stamp is the documented already-ahead "
                "posture (the objects were verified in step (c); warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p265_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p265_rung] done — both databases carry the v1.2.89 "
        "linkage re-pointing guard rung"
    )


if __name__ == "__main__":
    main()
