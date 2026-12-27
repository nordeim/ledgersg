#!/usr/bin/env python3
"""P312/Wave C (v1.2.103): apply the statutory-evidence org-FK RESTRICT
rung to the LIVE databases (the apply_p310 precedent — an EXISTING
database picks the rung up without a rebuild; a fresh load carries it
from the schema file itself).

The rung: TWO FK-action moves — ``gst.threshold_snapshot`` and
``banking.bank_transaction`` org FKs CASCADE -> RESTRICT (the
statutory-evidence class; the census HOLDS 48 objects / 158 policies —
an FK-action move is census-blind, the p286/p294 precedent).

Idempotent: a constraint already carrying RESTRICT answers the no-op
NOTICE. The pre-flight gate rides the shared module; the stamp rides
the shared ``_stamp_schema_rung.py`` with the ``--rung-version`` ARGV
(the Wave-A discipline: never the env-only form).

Usage:
    python3 scripts/apply_p311_rung.py
Environment:
    PG_BIN (the psql BINARY path, then shutil.which('psql'))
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

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"
RUNG_VERSION = "1.2.103"

# the rung DDL — identical to the schema file's own §13 v1.2.103 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'gst.threshold_snapshot'::regclass
          AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
          AND conname LIKE '%org_id%'
    ) THEN
        RAISE NOTICE
            'P312/C1: threshold_snapshot org FK already RESTRICT — the idempotent no-op';
    ELSE
        ALTER TABLE gst.threshold_snapshot DROP CONSTRAINT IF EXISTS threshold_snapshot_org_id_fkey;
        ALTER TABLE gst.threshold_snapshot ADD CONSTRAINT threshold_snapshot_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id) ON DELETE RESTRICT;
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'banking.bank_transaction'::regclass
          AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
          AND conname LIKE '%org_id%'
    ) THEN
        RAISE NOTICE
            'P312/C2: bank_transaction org FK already RESTRICT — the idempotent no-op';
    ELSE
        ALTER TABLE banking.bank_transaction DROP CONSTRAINT IF EXISTS bank_transaction_org_id_fkey;
        ALTER TABLE banking.bank_transaction ADD CONSTRAINT bank_transaction_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id) ON DELETE RESTRICT;
    END IF;
END $$;
"""

_VERIFY_TS = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'gst.threshold_snapshot'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)
_VERIFY_BT = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'banking.bank_transaction'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the rung
    DDL this script carries must be the schema file's own §13 block —
    a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    marker = "RUNG v1.2.103"
    try:
        start = schema.index(marker)
        block_start = schema.index("DO $$", start)
        block_end = schema.index("END $$;", block_start) + len("END $$;")
    except ValueError:
        raise SystemExit(
            "[apply_p311_rung] the schema file's §13 v1.2.103 block "
            "could not be located — the RUNG banner or the DO block "
            "drifted; re-extract the block (the M02 drift class)"
        ) from None
    schema_block = schema[block_start:block_end]
    # P313/B2: the p310 guard hardening ported — per-line strip on BOTH
    # sides (a cosmetic re-indent of the schema's block never answers
    # a false "drifted"); the no-op em-dash replace dropped.
    normalized_lines = [ln.strip() for ln in _RUNG_DDL.strip().splitlines()]
    schema_lines = [ln.strip() for ln in schema_block.strip().splitlines()]
    if normalized_lines != schema_lines:
        raise SystemExit(
            "[apply_p311_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.103 block — re-extract the block "
            "(the M02 drift class; a statutory script never carries "
            "a second source)"
        )


def _psql() -> str:
    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if not candidate:
            continue
        cand = Path(candidate)
        if cand.is_file():
            return str(cand)
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
    print("[apply_p311_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p311_rung")
    if verdict == "already-ahead":
        print(f"[apply_p311_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        # P313/B1: the damaged-volume verdict is a HARD STOP (the family
        # precedent: apply_p294_rung.py's gated_databases doctrine —
        # never apply DDL over a refused volume, never stamp it).
        print(
            f"[apply_p311_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p311_rung] {db}: applying the v1.2.103 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p311_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    for label, probe in (
        ("threshold_snapshot org FK is RESTRICT", _VERIFY_TS),
        ("bank_transaction org FK is RESTRICT", _VERIFY_BT),
    ):
        check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
            args + ["-tAc", probe], env=env, capture_output=True, text=True,
        )
        if check.returncode != 0 or (check.stdout or "0").strip() != "1":
            raise SystemExit(
                f"[apply_p311_rung] {db}: postcondition FAILED — {label}"
            )
    print(f"[apply_p311_rung] {db}: postconditions verified (both FKs RESTRICT)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p311_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p311_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    # P314/A1: the refused lane NEVER stamps — the B1 "hard stop" was
    # not a hard stop (a refused outcome fell through to the stamp,
    # which stamped v1.2.103 on BOTH databases and answered exit 0:
    # a damaged volume ended with a rung-history row claiming the rung
    # applied; the p294 precedent raises SystemExit(1) on refused).
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p311_rung] REFUSED — a damaged volume was refused by the "
            "pre-flight gate and the DDL was NOT applied; the rung is NOT "
            "stamped (the refused lane never stamps) — exiting non-zero "
            "(the p294 gated_databases family precedent)",
            file=sys.stderr,
        )
        raise SystemExit(1)

    stamp_env = base_env.copy()
    stamp_env["RUNG_VERSION"] = RUNG_VERSION
    stamp_env.setdefault("PG_BIN", psql)
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        [sys.executable, str(STAMP), "--applied-by", "apply_p311_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p311_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p311_rung] v1.2.103 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
