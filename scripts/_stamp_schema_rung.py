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


def _ordered_history_gate(db: str, version: str, args: list[str], env: dict) -> str:
    """P258 (report 7's C1): the fail-closed ordered-history gate —
    the stamp's version must be GREATER than every version already in
    the ledger for that DB (an earlier-version stamp is the
    interrupted-run shape the audit's controlled experiment produced:
    a failed or half-applied run must never be stamped current); the
    CURRENT version re-stamp is the documented idempotent re-run.

    P285/F3 (reports 6's H02 / 4's M06): the TYPED per-database
    outcome — a history-read failure is a REFUSAL, never
    permission-to-continue (the pre-P285 shape returned True on ANY
    non-zero returncode, so a real per-DB failure — a permission
    error, a dropped ledger — was masked into "proceed" and the
    callers' combined-stdout phrase-matching read "done"). The
    SQLSTATE 42P01 (undefined table) case stays the ONLY
    pass-through: a DB with no ledger yet is the fresh-boot path.

    Returns one of: "proceed", "refused", "refused-earlier",
    "fresh-boot" (P285/F3: "refused-earlier" is the documented
    already-ahead no-op the callers treat as a warning via the
    stamper's exit code 3 — never a combined-stdout phrase).
    """
    gate_sql = (
        "SELECT version FROM core.schema_rung_history "
        "ORDER BY applied_at"
    )
    proc = subprocess.run(
        args + ["-d", db, "-tA", "-c", gate_sql],
        capture_output=True, text=True, env=env, check=False,
    )
    if proc.returncode != 0:
        # P285/F3: the typed refusal — the ONLY pass-through is the
        # SQLSTATE 42P01 fresh-boot case (a DB with no ledger yet);
        # every other read failure (permissions, a dropped ledger,
        # connectivity) REFUSES the stamp (fail-closed, never
        # permission-to-continue)
        if "42P01" in (proc.stderr or ""):
            print(
                f"[_stamp_schema_rung] {db}: no ledger yet (42P01) — "
                "the fresh-boot path, the stamp proceeds"
            )
            return "fresh-boot"
        print(
            f"[_stamp_schema_rung] REFUSED on {db}: the history read "
            f"failed ({(proc.stderr or proc.stdout)[:300]}) — the "
            "stamp is refused (fail-closed; a failed read is never "
            "permission-to-continue)"
        )
        return "refused"
    existing = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if not existing:
        return "fresh-boot"
    latest = max(existing, key=_version_tuple)
    if _version_tuple(version) < _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] REFUSED on {db}: version {version} is "
            f"EARLIER than the ledger's latest {latest} — the ordered-"
            "history gate (an interrupted run must never be stamped "
            "current; the audit's C1 acceptance)"
        )
        return "refused-earlier"
    if _version_tuple(version) == _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] {db}: re-stamp of the current version "
            f"{version} (the documented idempotent re-run)"
        )
    return "proceed"


def main() -> None:
    # P285/F4 (report 6's M09): the standalone re-stamp (no --applied-by)
    # PRESERVES the existing row's provenance — the pre-P285 default
    # rewrote the fresh-boot row to "manual" (the runner's rewrite).
    # The apply scripts always pass --applied-by explicitly.
    applied_by_explicit = "--applied-by" in sys.argv
    applied_by = "manual"
    if applied_by_explicit:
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
    if applied_by_explicit:
        sql = (
            "INSERT INTO core.schema_rung_history "
            "(version, checksum, applied_by) "
            f"VALUES ('{version}', '{checksum}', '{applied_by}') "
            "ON CONFLICT (version) DO UPDATE "
            "SET checksum = EXCLUDED.checksum, applied_by = EXCLUDED.applied_by, "
            "applied_at = now();"
        )
    else:
        # P285/F4: the standalone re-stamp refreshes the checksum and
        # applied_at only — the row's own applied_by provenance
        # (fresh-boot OR the apply path's own label) stays what it
        # honestly was; a brand-new row lands STANDALONE-UPGRADE
        # (never FRESH-BOOT: a row planted by a standalone re-stamp
        # is not a fresh boot)
        sql = (
            "INSERT INTO core.schema_rung_history "
            "(version, checksum, applied_by) "
            f"VALUES ('{version}', '{checksum}', 'STANDALONE-UPGRADE') "
            "ON CONFLICT (version) DO UPDATE "
            "SET checksum = EXCLUDED.checksum, applied_at = now();"
        )
    # P285/F3: the typed per-database outcomes — the callers check the
    # EXIT CODE (never the combined-stdout phrase matching the
    # pre-P285 callers used): 0 = stamped; 3 = every refusal was the
    # documented already-ahead no-op (an earlier rung re-apply on a
    # ledger already carrying something newer — the objects were
    # verified before the stamp); 1 = a hard failure.
    failures = 0
    already_ahead = 0
    for db in dbs:
        outcome = _ordered_history_gate(db, version, args, env)
        if outcome == "refused":
            failures += 1
            continue
        if outcome == "refused-earlier":
            failures += 1
            already_ahead += 1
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
        if already_ahead == failures:
            raise SystemExit(3)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
