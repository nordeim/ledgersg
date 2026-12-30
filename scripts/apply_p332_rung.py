#!/usr/bin/env python3
"""P332/Wave B — apply the v1.2.108 posture rung to the LIVE databases
(the 2026-12-29 audit report 4's S-1 + S-5, validated live: ZERO
violating rows for chk_igds_evidence; both audit writers SECURITY
DEFINER).

The rung: chk_igds_evidence VALIDATED + the dead table-level INSERT
grant of ledgersg_app on audit.event_log REVOKED (+ the 1.2.108
ledger-row stamp; a constraint-validation move and an ACL move are
census-blind — the census HOLDS 48/158). The thirteen cascade-intended config/workspace
tables keep the cascade by the documented L-4 classification (the
schema's own v1.2.108 changelog row carries the full split).

Idempotent: a validated constraint and an absent grant answer the no-op
NOTICE. The pre-flight gate rides the shared module; the stamp rides
the shared ``_stamp_schema_rung.py`` with the ``--rung-version`` ARGV
(the Wave-A discipline: never the env-only form).

Usage:
    python3 scripts/apply_p332_rung.py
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
RUNG_VERSION = "1.2.108"

# the rung DDL — identical to the schema file's own §13 v1.2.108 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'chk_igds_evidence'
          AND conrelid = 'core.organisation'::regclass
          AND NOT convalidated
    ) THEN
        ALTER TABLE core.organisation VALIDATE CONSTRAINT chk_igds_evidence;
        RAISE NOTICE 'P332: chk_igds_evidence VALIDATED';
    ELSE
        RAISE NOTICE 'P332: chk_igds_evidence already validated — the idempotent no-op';
    END IF;
    REVOKE INSERT ON audit.event_log FROM ledgersg_app;
    RAISE NOTICE 'P332: audit.event_log INSERT revoked from ledgersg_app';
END $$;
"""

# the postconditions: the constraint VALIDATED, the INSERT grant gone
_VERIFY_VALIDATED = (
    "SELECT convalidated FROM pg_constraint WHERE conname = "
    "'chk_igds_evidence' AND conrelid = 'core.organisation'::regclass"
)
_VERIFY_REVOKED = (
    "SELECT NOT has_table_privilege('ledgersg_app', 'audit.event_log', "
    "'INSERT')"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the rung
    DDL this script carries must be the schema file's own §13 block —
    a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    # the block's OWN notice line is the anchor: the P332 arm comment
    # sits ABOVE the P325 block in the §13 region, so "the first DO after
    # the arm" would read P325's block — the P332 block lives BELOW it
    # (the P325 guard's "first DO after its banner" keeps its meaning).
    try:
        anchor = schema.index(
            "RAISE NOTICE 'P332: chk_igds_evidence VALIDATED'"
        )
        block_start = schema.rindex("DO $$", 0, anchor)
        block_end = schema.index("END $$;", anchor) + len("END $$;")
    except ValueError:
        raise SystemExit(
            "[apply_p332_rung] the schema file's §13 v1.2.108 block "
            "could not be located — the P332 notice line or the DO block "
            "drifted; re-extract the block (the M02 drift class)"
        ) from None
    schema_block = schema[block_start:block_end]
    script_block = _RUNG_DDL.strip()
    if [ln.strip() for ln in schema_block.splitlines()] != [
        ln.strip() for ln in script_block.splitlines()
    ]:
        raise SystemExit(
            "[apply_p332_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.108 block — re-extract the block "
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
    print("[apply_p332_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p332_rung")
    if verdict == "already-ahead":
        print(f"[apply_p332_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[apply_p332_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p332_rung] {db}: applying the v1.2.108 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p332_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    for label, probe, expected in (
        ("chk_igds_evidence VALIDATED", _VERIFY_VALIDATED, "t"),
        ("audit.event_log INSERT revoked", _VERIFY_REVOKED, "t"),
    ):
        check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
            args + ["-tAc", probe], env=env, capture_output=True, text=True,
        )
        if check.returncode != 0 or (check.stdout or "").strip() != expected:
            raise SystemExit(
                f"[apply_p332_rung] {db}: postcondition FAILED — {label}"
            )
    print(f"[apply_p332_rung] {db}: postconditions verified (VALIDATED + revoked)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p332_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p332_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p332_rung] REFUSED — a damaged volume was refused by the "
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
        [sys.executable, str(STAMP), "--applied-by", "apply_p332_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p332_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p332_rung] v1.2.108 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
