#!/usr/bin/env python3
"""P241 — the v1.2.80 rung's live application (the apply_p240
precedent): the sole-filer break-glass record block + the §19
append_event re-derive (the whitelist gain), applied to BOTH live
databases, then the census probe (expecting 45/150).

The rung statements are EXTRACTED from apps/backend/database_schema.sql
itself — the single source of truth (never a copied body): everything
between the §P241 header and the §P240 header, plus the whole
``CREATE OR REPLACE FUNCTION audit.append_event`` definition.

Usage (the repo-root convention):
    python3 scripts/apply_p241_rung.py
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
    print("[apply_p241_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")


def _extract(sql: str) -> str:
    """The §P241 block's executable statements + the §19 writer.

    P260 (the P259 insertion-class follow-on): the END fence is the
    block's OWN trailing separator — the first `-- ─────────────`
    after the start marker — never the distant P240 header. The P242
    re-baseline rider's block was inserted between this rung and the
    P240 header after the script was written; the old fence shipped
    its DDL on every re-run. The extraction guard re-verifies before
    any database is touched.
    """
    start = sql.index("-- P241. The sole-filer break-glass record rung")
    end = sql.index("-- ─────────────", start)
    rung = sql[start:end]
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

    refusal = guard_foreign_rungs(_extract(sql), "P241")
    if refusal:
        print(f"[apply_p241_rung] {refusal}")
        sys.exit(1)
    env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    result = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1", "-U", "ledgersg",
         "-d", db, "-c", _extract(sql)],
        capture_output=True, text=True, env=env, check=False,
    )
    if result.returncode != 0:
        print(f"[apply_p241_rung] FAIL on {db}: {result.stderr[:800]}")
        sys.exit(1)
    # the census probe: the rung MOVES the count (one table, three
    # policies — 44/147 -> 45/150, the register's third object move;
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
    # P260: the live family pair (the P241 era's 45/150 is the
    # historical FROM-pair, not the live assertion)
    if census != "48/157":
        print(f"[apply_p241_rung] CENSUS DRIFT on {db}: {census} (expected 48/157)")
        sys.exit(1)
    print(f"[apply_p241_rung] {db}: v1.2.80 rung applied, census MOVES to {census}")


if __name__ == "__main__":
    for name in DBS:
        apply(name)
    print("[apply_p241_rung] done — both live databases carry the v1.2.80 rung")
