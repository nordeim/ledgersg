# ruff: noqa: E501
"""P336 — apply the v1.2.109 rung to BOTH live databases (the
apply_p235 pattern): the block between the file's ``-- v1.2.109`` marker
and the END banner is piped to psql for ledgersg_dev and
test_ledgersg_dev. Census-neutral (48/158): constraint widening, ACL,
function bodies and a trigger.

Usage: PG_BIN=<psql dir> PGPASSWORD=<superuser pw> python3 scripts/apply_p336_rung.py
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "apps" / "backend" / "database_schema.sql"
MARKER = "-- v1.2.109 (2026-12-31)"
BANNER = "-- ║  END OF SCHEMA SCRIPT"
DATABASES = ("ledgersg_dev", "test_ledgersg_dev")


def _resolve_psql() -> str:
    env_bin = os.environ.get("PG_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin
    fallback = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
    if Path(fallback).exists():
        return fallback
    which = shutil.which("psql")
    if which:
        return which
    print("[apply_p336_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(2)


def _rung_sql() -> str:
    text = SCHEMA.read_text()
    start = text.index(MARKER)
    end = text.index(BANNER, start)
    return text[start:end]


def main() -> int:
    psql = _resolve_psql()
    sql = _rung_sql()
    password = os.environ.get("PGPASSWORD")
    if not password:
        print("[apply_p336_rung] FAIL: PGPASSWORD is required")
        return 2
    env = dict(os.environ, PGPASSWORD=password)
    rc = 0
    for db in DATABASES:
        proc = subprocess.run(
            [psql, "-v", "ON_ERROR_STOP=1", "-h", os.environ.get("PGHOST", "127.0.0.1"),
             "-p", os.environ.get("PGPORT", "5432"), "-U", os.environ.get("PGUSER", "ledgersg"),
             "-d", db, "-f", "-"],
            input=sql, text=True, capture_output=True, env=env,
        )
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-1:] or [""]
        print(f"[apply_p336_rung] {db}: rc={proc.returncode} {tail[0][:100]}")
        rc = rc or proc.returncode
    return rc


if __name__ == "__main__":
    sys.exit(main())
