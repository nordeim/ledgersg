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


def main() -> None:
    applied_by = "manual"
    if "--applied-by" in sys.argv:
        applied_by = sys.argv[sys.argv.index("--applied-by") + 1]
    version = _header_version()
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
    for db in dbs:
        proc = subprocess.run(
            args + ["-d", db], input=sql, text=True,
            capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[_stamp_schema_rung] FAILED on {db}: {proc.stderr[:500]}")
            raise SystemExit(1)
        print(f"[_stamp_schema_rung] {db}: stamped v{version} by {applied_by}")


if __name__ == "__main__":
    main()
