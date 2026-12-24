#!/usr/bin/env python3
"""P240 — the v1.2.79 rung's live application (the apply_p239
precedent): the claim-then-verify UEN lifecycle block + the §19
append_event re-derive (the whitelist gain), applied to BOTH live
databases, then the census probe (expecting 44/147).

The rung statements are EXTRACTED from apps/backend/database_schema.sql
itself — the single source of truth (never a copied body): everything
between the §P240 header and the §P239 header, plus the whole
``CREATE OR REPLACE FUNCTION audit.append_event`` definition.

Usage (the repo-root convention):
    python3 scripts/apply_p240_rung.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"

_SANDBOX_PSQL = (
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)


def _resolve_psql() -> str:
    """PG_BIN, then the sandbox rootless path, then the PATH's own
    psql — any host's binary (the family's portability contract;
    P298/Wave C: the pre-fix hard absolute answered only the author
    sandbox — report 2026-12-23_2's M-02 class)."""
    env_bin = os.environ.get("PG_BIN")
    if env_bin:
        return env_bin
    if Path(_SANDBOX_PSQL).exists():
        return _SANDBOX_PSQL
    which = shutil.which("psql")
    if which:
        return which
    print("[apply_p240_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")


def _extract(sql: str) -> str:
    """The §P240 block's executable statements + the §19 writer."""
    start = sql.index("-- P240. The claim-then-verify UEN lifecycle rung")
    end = sql.index("-- P239. The settlement-allocation ledger rung")
    rung = sql[start:end]
    # drop the trailing separator comment lines (keep pure SQL)
    rung = rung[: rung.rindex("-- ─────────────")]
    fn_start = sql.index(
        "CREATE OR REPLACE FUNCTION audit.append_event("
    )
    fn_end = sql.index("$$;", fn_start) + len("$$;")
    writer = sql[fn_start:fn_end]
    return rung + "\n\n-- the §19 writer re-derive (the whitelist gain)\n" + writer


def apply(db: str) -> None:
    sql = SCHEMA_FILE.read_text(encoding="utf-8")
    # P260: the extraction guard — refuse BEFORE any database is touched
    # if a later rung's block has drifted inside this script's span
    from _extraction_guard import guard_foreign_rungs

    refusal = guard_foreign_rungs(_extract(sql), "P240")
    if refusal:
        print(f"[apply_p240_rung] {refusal}")
        sys.exit(1)
    env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    result = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1", "-U", "ledgersg",
         "-d", db, "-c", _extract(sql)],
        capture_output=True, text=True, env=env, check=False,
    )
    if result.returncode != 0:
        print(f"[apply_p240_rung] FAIL on {db}: {result.stderr[:800]}")
        sys.exit(1)
    # the census probe: the rung MOVES the count (one table, three
    # policies — 43/144 -> 44/147, the register's second object move;
    # the in-suite filter shape — the Django run-syncdb intrusions
    # auth_*/token_blacklist_* in core are framework artifacts)
    probe = subprocess.run(
        [PSQL, "-tA", "-h", "127.0.0.1", "-U", "ledgersg", "-d", db, "-c",
         "SELECT (SELECT count(*) FROM information_schema.tables "
         "WHERE table_schema IN ('core','coa','gst','journal','invoicing',"
         "'banking','audit') AND table_name NOT LIKE 'auth_%' "
         "AND table_name NOT LIKE 'django_%' "
         "AND table_name NOT LIKE 'token_blacklist_%') "
         "|| '/' || (SELECT count(*) FROM pg_policies)"],
        capture_output=True, text=True, env=env, check=True,
    )
    census = probe.stdout.strip()
    if census != "44/147":
        print(f"[apply_p240_rung] CENSUS DRIFT on {db}: {census} (expected 44/147)")
        sys.exit(1)
    print(f"[apply_p240_rung] {db}: v1.2.79 rung applied, census MOVES to {census}")


if __name__ == "__main__":
    for name in DBS:
        apply(name)
    print("[apply_p240_rung] done — both live databases carry the v1.2.79 rung")
