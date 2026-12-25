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
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused).
# The v1.2.79 claim-then-verify UEN lifecycle rung MOVES the census
# 43/144 → 44/147 (ONE table + THREE policies): the FROM-pair AND
# the post-pair both ride FROM_PAIRS.
RUNG_VERSION = "1.2.79"
FROM_PAIRS = ((43, 144), (44, 147))

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402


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
    # P306/Wave B — the FROM-aware era gate (the CON-M2 FROM-version
    # residual's closure; the adoption trap honored — the pre-P244
    # family NEVER refuses a genuine pre-v1.2.83 baseline). The
    # wrong-baseline volume aborts BEFORE the DDL; the ledger-bearing
    # volume answers the typed already-ahead skip (exit 3). The gate
    # rides the script's own auth contract (the ledgersg user + its
    # own PGPASSWORD literal).
    _env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    _dbs = era_gated_databases(
        list(DBS), PSQL, _env, "127.0.0.1", "ledgersg",
        RUNG_VERSION, "apply_p240_rung", FROM_PAIRS,
    )
    for name in _dbs:
        apply(name)
    print(
        f"[apply_p240_rung] done — {len(_dbs)} gated live database(s) "
        "carry the v1.2.79 rung"
    )
