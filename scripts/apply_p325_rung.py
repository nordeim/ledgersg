#!/usr/bin/env python3
"""P325/Wave C — apply the v1.2.106 statutory-retention rung to the
LIVE databases (r5's L-4 row, validated live: 18 org FKs still
CASCADE — the five STATUTORY-EVIDENCE tables move to RESTRICT).

The rung: FIVE FK-action moves — core.consent_record, core
.pdpa_breach_log, core.filing_break_glass, core.uen_claim, gst
.reminder_delivery org FKs CASCADE -> RESTRICT (the statutory-evidence
class; the census HOLDS 48 objects / 158 policies — an FK-action move
is census-blind, the p286/p294/p311 precedent) + the 1.2.106
ledger-row stamp. The thirteen cascade-intended config/workspace
tables keep the cascade by the documented L-4 classification (the
schema's own v1.2.106 changelog row carries the full split).

Idempotent: a constraint already carrying RESTRICT answers the no-op
NOTICE. The pre-flight gate rides the shared module; the stamp rides
the shared ``_stamp_schema_rung.py`` with the ``--rung-version`` ARGV
(the Wave-A discipline: never the env-only form).

Usage:
    python3 scripts/apply_p325_rung.py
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
RUNG_VERSION = "1.2.106"

# the rung DDL — identical to the schema file's own §13 v1.2.106 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
DO $$
DECLARE
    t record;
BEGIN
    FOR t IN
        SELECT tbl, fkey FROM (VALUES
            ('core.consent_record', 'consent_record_org_id_fkey'),
            ('core.pdpa_breach_log', 'pdpa_breach_log_org_id_fkey'),
            ('core.filing_break_glass', 'filing_break_glass_org_id_fkey'),
            ('core.uen_claim', 'uen_claim_org_id_fkey'),
            ('gst.reminder_delivery', 'reminder_delivery_org_id_fkey')
        ) AS v(tbl, fkey)
    LOOP
        IF EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conrelid = t.tbl::regclass
              AND conname = t.fkey
              AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'
        ) THEN
            RAISE NOTICE 'P325: % org FK already RESTRICT — the idempotent no-op', t.tbl;
        ELSE
            EXECUTE format(
                'ALTER TABLE %s DROP CONSTRAINT IF EXISTS %I',
                t.tbl, t.fkey
            );
            EXECUTE format(
                'ALTER TABLE %s ADD CONSTRAINT %I '
                'FOREIGN KEY (org_id) REFERENCES core.organisation(id) '
                'ON DELETE RESTRICT',
                t.tbl, t.fkey
            );
        END IF;
    END LOOP;
END $$;
"""

# the five statutory tables the postconditions verify
_STATUTORY_TABLES = (
    "core.consent_record",
    "core.pdpa_breach_log",
    "core.filing_break_glass",
    "core.uen_claim",
    "gst.reminder_delivery",
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the rung
    DDL this script carries must be the schema file's own §13 block —
    a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    marker = "RUNG v1.2.106"
    try:
        start = schema.index(marker)
        block_start = schema.index("DO $$", start)
        block_end = schema.index("END $$;", block_start) + len("END $$;")
    except ValueError:
        raise SystemExit(
            "[apply_p325_rung] the schema file's §13 v1.2.106 block "
            "could not be located — the RUNG banner or the DO block "
            "drifted; re-extract the block (the M02 drift class)"
        ) from None
    schema_block = schema[block_start:block_end]
    script_block = _RUNG_DDL.strip()
    if [ln.strip() for ln in schema_block.splitlines()] != [
        ln.strip() for ln in script_block.splitlines()
    ]:
        raise SystemExit(
            "[apply_p325_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.106 block — re-extract the block "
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
    print("[apply_p325_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p325_rung")
    if verdict == "already-ahead":
        print(f"[apply_p325_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[apply_p325_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p325_rung] {db}: applying the v1.2.106 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p325_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    for tbl in _STATUTORY_TABLES:
        probe = (
            "SELECT count(*) FROM pg_constraint "
            f"WHERE conrelid = '{tbl}'::regclass "
            "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
        )
        check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
            args + ["-tAc", probe], env=env, capture_output=True, text=True,
        )
        if check.returncode != 0 or (check.stdout or "0").strip() != "1":
            raise SystemExit(
                f"[apply_p325_rung] {db}: postcondition FAILED — "
                f"{tbl} org FK is RESTRICT"
            )
    print(f"[apply_p325_rung] {db}: postconditions verified (all five FKs RESTRICT)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p325_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p325_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p325_rung] REFUSED — a damaged volume was refused by the "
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
        [sys.executable, str(STAMP), "--applied-by", "apply_p325_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p325_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p325_rung] v1.2.106 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
