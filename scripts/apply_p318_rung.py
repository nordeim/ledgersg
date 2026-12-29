#!/usr/bin/env python3
"""P325/Wave A — apply the v1.2.104 fresh-boot ledger-seed rung to the
LIVE databases (the P318 rung that landed without an applier: the
rung's own arm inserts the 1.2.102 FRESH-BOOT ledger row an upgraded
volume was missing — the pre-fix fresh-boot seed block INSERTed
1.2.103 under the 1.2.102 comment, so the upgraded ledger's own
per-rung history was wrong).

The rung: ONE ledger-row insert — the 1.2.102 FRESH-BOOT row with
the ON CONFLICT (version) DO NOTHING tolerance (the idempotent
no-op when the row already exists) + the 1.2.104 ledger-row stamp.
A seed-row insert moves neither the object nor the policy count —
the census HOLDS 48/158.

Usage:
    python3 scripts/apply_p318_rung.py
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
RUNG_VERSION = "1.2.104"

# the rung DDL — identical to the schema file's own v1.2.104 arm (the
# 1.2.102 fresh-boot seed row's own convention block; the family's
# twin-source doctrine: the extraction guard below pins the copy to
# the schema's block, never a drifting second source).
_RUNG_DDL = """
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.102', 'FRESH-BOOT', 'fresh-boot')
ON CONFLICT (version) DO NOTHING;
"""

_VERIFY_102 = (
    "SELECT count(*) FROM core.schema_rung_history "
    "WHERE version = '1.2.102'"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the rung
    DDL this script carries must be the schema file's own block — a
    drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    try:
        start = schema.index("VALUES ('1.2.102', 'FRESH-BOOT', 'fresh-boot')")
        block_start = schema.rindex(
            "INSERT INTO core.schema_rung_history (version, checksum, applied_by)",
            0, start,
        )
    except ValueError:
        raise SystemExit(
            "[apply_p318_rung] the schema file's 1.2.102 seed block "
            "could not be located — the v1.2.104 rung arm drifted; "
            "re-extract the block (the M02 drift class)"
        ) from None
    schema_block = schema[block_start:start + len(
        "VALUES ('1.2.102', 'FRESH-BOOT', 'fresh-boot')"
    ) + len("\nON CONFLICT (version) DO NOTHING;")]
    script_block = (
        "INSERT INTO core.schema_rung_history (version, checksum, applied_by)\n"
        "VALUES ('1.2.102', 'FRESH-BOOT', 'fresh-boot')\n"
        "ON CONFLICT (version) DO NOTHING;"
    )
    if [ln.strip() for ln in schema_block.splitlines()] != [
        ln.strip() for ln in script_block.splitlines()
    ]:
        raise SystemExit(
            "[apply_p318_rung] the rung DDL drifted from the schema "
            "file's own 1.2.102 seed block — re-extract the block "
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
    print("[apply_p318_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p318_rung")
    if verdict == "already-ahead":
        print(f"[apply_p318_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[apply_p318_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p318_rung] {db}: applying the v1.2.104 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p318_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-tAc", _VERIFY_102], env=env, capture_output=True, text=True,
    )
    if check.returncode != 0 or (check.stdout or "0").strip() != "1":
        raise SystemExit(
            f"[apply_p318_rung] {db}: postcondition FAILED — "
            "the 1.2.102 ledger row exists"
        )
    print(f"[apply_p318_rung] {db}: postcondition verified (the 1.2.102 row present)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p318_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p318_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p318_rung] REFUSED — a damaged volume was refused by the "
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
        [sys.executable, str(STAMP), "--applied-by", "apply_p318_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p318_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p318_rung] v1.2.104 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
