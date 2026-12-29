#!/usr/bin/env python3
"""P325/Wave A — apply the v1.2.105 filing-evidence rung to the LIVE
databases (the P324 rung that landed WITHOUT an applier: the dev
database got it via an inline rung apply, and the populated-upgrade
drill DRIFTED live this session — the two evidence columns fresh-only
while THE_CHAIN ended at the v1.2.103 applier; this script is the
missing live-volume lane the DEPLOYMENT §13 upgrade path needs).

The rung: TWO column adds — gst."return".computed_boxes_snapshot +
gst."return".review_evidence (both nullable JSONB, ADD COLUMN IF NOT
EXISTS — the idempotent v1.2.40/v1.2.52 column-rung shape) + the
1.2.105 ledger-row stamp. Column adds move neither the object nor
the policy count — the census HOLDS 48/158.

Idempotent: the columns existing answers the no-op ALTER NOTICE. The
pre-flight gate rides the shared module; the stamp rides the shared
``_stamp_schema_rung.py`` with the ``--rung-version`` ARGV (the
Wave-A discipline: never the env-only form).

Usage:
    python3 scripts/apply_p324_rung.py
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
RUNG_VERSION = "1.2.105"

# the rung DDL — identical to the schema file's own §13 v1.2.105 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS computed_boxes_snapshot JSONB;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS review_evidence JSONB;

-- the v1.2.105 ledger row (the applier's own stamp shape — the
-- fresh-boot seed uses the same ON CONFLICT tolerance).
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.105', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;
"""

_VERIFY_SNAP = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema = 'gst' AND table_name = 'return' "
    "AND column_name = 'computed_boxes_snapshot'"
)
_VERIFY_EVID = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema = 'gst' AND table_name = 'return' "
    "AND column_name = 'review_evidence'"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the rung
    DDL this script carries must be the schema file's own §13 block —
    a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    marker = "RUNG v1.2.105"
    try:
        start = schema.index(marker)
        alter_start = schema.index('ALTER TABLE gst."return"', start)
        alter_end = (
            schema.index("ADD COLUMN IF NOT EXISTS review_evidence JSONB;", alter_start)
            + len("ADD COLUMN IF NOT EXISTS review_evidence JSONB;")
        )
    except ValueError:
        raise SystemExit(
            "[apply_p324_rung] the schema file's §13 v1.2.105 block "
            "could not be located — the RUNG banner or the ALTER pair "
            "drifted; re-extract the block (the M02 drift class)"
        ) from None
    schema_block = schema[alter_start:alter_end]
    script_block = (
        'ALTER TABLE gst."return"\n'
        "    ADD COLUMN IF NOT EXISTS computed_boxes_snapshot JSONB;\n"
        'ALTER TABLE gst."return"\n'
        "    ADD COLUMN IF NOT EXISTS review_evidence JSONB;"
    )
    if [ln.strip() for ln in schema_block.splitlines()] != [
        ln.strip() for ln in script_block.splitlines()
    ]:
        raise SystemExit(
            "[apply_p324_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.105 block — re-extract the block "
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
    print("[apply_p324_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p324_rung")
    if verdict == "already-ahead":
        print(f"[apply_p324_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[apply_p324_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p324_rung] {db}: applying the v1.2.105 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p324_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    for label, probe in (
        ("gst.return.computed_boxes_snapshot exists", _VERIFY_SNAP),
        ("gst.return.review_evidence exists", _VERIFY_EVID),
    ):
        check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
            args + ["-tAc", probe], env=env, capture_output=True, text=True,
        )
        if check.returncode != 0 or (check.stdout or "0").strip() != "1":
            raise SystemExit(
                f"[apply_p324_rung] {db}: postcondition FAILED — {label}"
            )
    print(f"[apply_p324_rung] {db}: postconditions verified (both columns present)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p324_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p324_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p324_rung] REFUSED — a damaged volume was refused by the "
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
        [sys.executable, str(STAMP), "--applied-by", "apply_p324_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p324_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p324_rung] v1.2.105 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
