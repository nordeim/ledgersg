#!/usr/bin/env python3
"""The schema-rung ledger's shared stamp writer (the apply-family's
single writer — every future apply_pNNN script imports/executes this).

Stamps ``core.schema_rung_history`` with the CURRENT schema file's
header version + its live SHA-256 + the ``--applied-by`` provenance
label. The stamp is UPSERT-shaped (``ON CONFLICT (version) DO
UPDATE``): the apply path overwrites the fresh-boot sentinel with
the live hash.

The environment (the P243 convention): PGHOST/PGUSER/PGPASSWORD/
PGDATABASE/PGTESTDATABASE (both DBs are stamped).

Usage:
    python3 scripts/_stamp_schema_rung.py --applied-by apply_p244_rung
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"


def _header_version() -> str:
    m = re.search(r"Version:\s+(\d+\.\d+\.\d+)", SCHEMA.read_text(encoding="utf-8"))
    assert m is not None, "the schema file's VERSION header is unparseable"
    return m.group(1)


def _psql_args() -> list[str]:
    which = os.environ.get("PG_BIN") or os.path.dirname(
        subprocess.run(["which", "psql"], capture_output=True, text=True).stdout.strip() or "psql"
    )
    return [
        str(Path(which) / "psql"), "-v", "ON_ERROR_STOP=1",
        "-h", os.environ.get("PGHOST", "127.0.0.1"),
        "-U", os.environ.get("PGUSER", "ledgersg"),
    ]


def _version_tuple(v: str) -> tuple[int, ...]:
    """The numeric comparison form (report 7's C1 acceptance: "check
    the ordered version set numerically ... not lexical
    max(version)") — '1.2.10' > '1.2.9' as (1,2,10) > (1,2,9)."""
    return tuple(int(part) for part in v.split("."))


def _ordered_history_gate(db: str, version: str, args: list[str], env: dict) -> bool:
    """P258 (report 7's C1): the fail-closed ordered-history gate —
    the stamp's version must be GREATER than every version already in
    the ledger for that DB (an earlier-version stamp is the
    interrupted-run shape the audit's controlled experiment produced:
    a failed or half-applied run must never be stamped current); the
    CURRENT version re-stamp is the documented idempotent re-run
    (returns True with a warning). Returns True when the stamp may
    proceed."""
    gate_sql = (
        "SELECT version FROM core.schema_rung_history "
        "ORDER BY applied_at"
    )
    proc = subprocess.run(
        args + ["-d", db, "-tA", "-c", gate_sql],
        capture_output=True, text=True, env=env, check=False,
    )
    if proc.returncode != 0:
        # a DB with no ledger yet (the fresh-boot path) — the stamp
        # proceeds (the seed's own shape)
        return True
    existing = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if not existing:
        return True
    latest = max(existing, key=_version_tuple)
    if _version_tuple(version) < _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] REFUSED on {db}: version {version} is "
            f"EARLIER than the ledger's latest {latest} — the ordered-"
            "history gate (an interrupted run must never be stamped "
            "current; the audit's C1 acceptance)"
        )
        return False
    if _version_tuple(version) == _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] {db}: re-stamp of the current version "
            f"{version} (the documented idempotent re-run)"
        )
    return True


def main() -> None:
    applied_by = "manual"
    if "--applied-by" in sys.argv:
        applied_by = sys.argv[sys.argv.index("--applied-by") + 1]
    # P263 (the audits' DB-02/C02 family — stamp the RUNG, never the
    # tip): an apply script stamps the version it JUST APPLIED. The
    # pre-P263 shape stamped the schema FILE's current header, so
    # applying P249/v1.2.85 could write v1.2.87 into the history
    # without the P251/P253 objects (an incomplete database labelled
    # current). --rung-version is the apply family's own label;
    # unset (the standalone re-stamp posture) keeps the header read.
    version = _header_version()
    if "--rung-version" in sys.argv:
        version = sys.argv[sys.argv.index("--rung-version") + 1]
    checksum = hashlib.sha256(SCHEMA.read_bytes()).hexdigest()

    args = _psql_args()
    env = dict(os.environ)
    env["PGPASSWORD"] = os.environ.get("PGPASSWORD", "")
    if not env["PGPASSWORD"]:
        print("[_stamp_schema_rung] PGPASSWORD required")
        raise SystemExit(2)

    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    sql = (
        "INSERT INTO core.schema_rung_history "
        "(version, checksum, applied_by) "
        f"VALUES ('{version}', '{checksum}', '{applied_by}') "
        "ON CONFLICT (version) DO UPDATE "
        "SET checksum = EXCLUDED.checksum, applied_by = EXCLUDED.applied_by, "
        "applied_at = now();"
    )
    failures = 0
    for db in dbs:
        if not _ordered_history_gate(db, version, args, env):
            failures += 1
            continue
        proc = subprocess.run(
            args + ["-d", db], input=sql, text=True,
            capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[_stamp_schema_rung] FAILED on {db}: {proc.stderr[:500]}")
            raise SystemExit(1)
        print(f"[_stamp_schema_rung] {db}: stamped v{version} by {applied_by}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
