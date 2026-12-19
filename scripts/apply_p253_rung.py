#!/usr/bin/env python3
"""P253 (v1.2.87): apply the TOTP future-window availability rung to
the LIVE databases (the apply_p249/apply_p251 precedent — an
EXISTING database picks the rung up without a rebuild; a fresh load
carries it from the schema file itself).

The rung: ADD COLUMN ONLY — ``core.totp_device.skipped_window_start``
(the ONE-SHOT availability exception's state; the census HOLDS
48/157 per the P214 app-tier doctrine). Idempotent: a second apply
is a no-op (IF NOT EXISTS + the seed's ON CONFLICT DO NOTHING).

The environment (the P243 convention): PGHOST/PGUSER/PGPASSWORD and
optionally PG_BIN, plus DB_NAME (defaults to both ledgersg_dev and
test_ledgersg_dev when unset).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
RUNG_SQL = """
ALTER TABLE core.totp_device
    ADD COLUMN IF NOT EXISTS skipped_window_start TIMESTAMPTZ;
COMMENT ON COLUMN core.totp_device.skipped_window_start IS
    'P253 (v1.2.87): the ONE-SHOT availability exception''s state — '
    'the start of the timestep window a +1 (future-skew) acceptance '
    'jumped over (NULL = no pending exception). Set at the future-jump '
    'acceptance; cleared the moment the skipped window''s code '
    'verifies; self-expiring across the window roll. The pre-P253 pin '
    'refused the never-consumed current window''s code for up to ~30 s '
    '(audit report _4 LSG18-L06a).';
"""

SEED_SQL = """
INSERT INTO core.schema_rung_history (version, checksum, applied_by)
VALUES ('1.2.87', '{checksum}', 'manual')
ON CONFLICT (version) DO NOTHING;
"""


def _psql_args() -> list[str]:
    # P263 (the audits' M06(r14) row): the resolution chain is
    # PG_BIN -> the sandbox rootless path -> shutil.which("psql")
    # (the pre-P263 shape joined "psql" onto a non-existent sandbox
    # path on any other host and crashed confusingly)
    import shutil

    candidate = os.environ.get("PG_BIN") or str(
        Path.home() / "pg/root/usr/lib/postgresql/17/bin"
    )
    psql = str(Path(candidate) / "psql")
    if not Path(psql).exists():
        found = shutil.which("psql")
        if not found:
            raise SystemExit(
                "[apply_p253_rung] no psql found: set PG_BIN or put "
                "psql on PATH"
            )
        psql = found
    return [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-v", "ON_ERROR_STOP=1"]


def _databases() -> list[str]:
    named = os.environ.get("DB_NAME")
    if named:
        return [named]
    return ["ledgersg_dev", "test_ledgersg_dev"]


def main() -> int:
    import hashlib

    checksum = hashlib.sha256(SCHEMA_FILE.read_bytes()).hexdigest()
    dbs = _databases()
    failures = 0
    for db in dbs:
        for label, sql in (("rung", RUNG_SQL), ("seed", SEED_SQL.format(checksum=checksum))):
            cmd = [*_psql_args(), "-d", db, "-c", sql]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0:
                print(f"[apply_p253_rung] {db}: {label} FAILED: {proc.stderr.strip()[:200]}")
                # P263 (the audits' DB-02(r15) row): STOP on the first
                # failure — the pre-P263 shape continued to the seed
                # after a failed DDL rung (a failed step attempted the
                # stamp anyway; the process only returned failure at
                # the end)
                failures += 1
                break
            print(f"[apply_p253_rung] {db}: {label} OK")
        if failures:
            break
    if failures:
        return 1
    print("[apply_p253_rung] all databases at v1.2.87")
    return 0


if __name__ == "__main__":
    sys.exit(main())
