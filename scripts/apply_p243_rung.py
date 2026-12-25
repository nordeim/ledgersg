#!/usr/bin/env python3
"""P243 — the v1.2.82 five-report rung's live application (the
apply_p242 precedent, PORTABILITY-HARDENED per ADR-13: the five
2026-12-18 external audit reports' M08 rows — the apply family's
hardcoded sandbox psql path, host, database pair, and password literal
move behind the process environment with the sandbox defaults
preserved; default-parity contract — env unset → byte-identical
behavior, the P215 doctrine).

The rung statements are EXTRACTED from apps/backend/database_schema.sql
itself — the single source of truth (never a copied body): everything
between the §P243 header and the §P240 header.

The five riders (the census HOLDS at 45/150 — no table, no policy):
  (a) core.app_user.token_version — the monotonic security epoch
  (b) gst.settlement_allocation.request_hash — the payload fingerprint
  (c) uq_settlement_allocation_reverses — the reversal backstop
  (d) core.release_expired_uen_claims() — SKIP LOCKED + status guard
  (e) journal.enforce_min_two_lines() — the deferred min-lines trigger

Usage:
    python3 scripts/apply_p243_rung.py            # the default pair
    python3 scripts/apply_p243_rung.py --resolve-only   # the portability probe

Environment (all optional — the sandbox defaults in parentheses):
    PG_BIN (the sandbox rootless path, then shutil.which('psql'))
    PGHOST (127.0.0.1)   PGUSER (ledgersg)
    PGDATABASE (ledgersg_dev)   PGTESTDATABASE (test_ledgersg_dev)
    PGPASSWORD — REQUIRED through the environment (never a literal here;
    the sandbox convention exports it before the call)
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"

# P306/Wave B — the FROM-aware era gate's single source of truth
# (the CON-M2 FROM-version residual's closure; the adoption trap
# honored — the pre-P244 family NEVER refuses a genuine pre-v1.2.83
# baseline). FROM_PAIRS: this rung's era census pairs (the schema
# file's own rung-comment chain): the v1.2.82 riders HOLD the census
# at 45/150 — the FROM-pair AND the post-pair are the same shape.
RUNG_VERSION = "1.2.82"
FROM_PAIRS = ((45, 150),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

_SANDBOX_PSQL = (
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)


def _resolve_psql() -> str:
    """PG_BIN, then the sandbox rootless path, then the PATH's own
    psql — any host's binary (the portability contract)."""
    env_bin = os.environ.get("PG_BIN")
    if env_bin:
        return env_bin
    if Path(_SANDBOX_PSQL).exists():
        return _SANDBOX_PSQL
    which = shutil.which("psql")
    if which:
        return which
    print("[apply_p243_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
HOST = os.environ.get("PGHOST", "127.0.0.1")
USER = os.environ.get("PGUSER", "ledgersg")
DBS = (
    os.environ.get("PGDATABASE", "ledgersg_dev"),
    os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
)


def _resolve_only() -> None:
    """The portability probe (the tests' env-honour shape): print the
    resolved configuration and exit — never a password."""
    print(f"PG_BIN={PSQL}")
    print(f"PGHOST={HOST}")
    print(f"PGUSER={USER}")
    print(f"PGDATABASE={DBS[0]}")
    print(f"PGTESTDATABASE={DBS[1]}")


def _extract(sql: str) -> str:
    """The §P243 block's executable statements.

    The block rides AFTER the §P239 settlement table and the §P240
    uen_claim machinery it touches (the DDL region is
    dependency-ordered — the p110 fresh-boot gate caught the first
    draft riding above its own table, the P242 lesson re-learned).

    P259 (report 7's C1 insertion class): the END fence is the
    block's OWN trailing separator — the first `-- ─────────────`
    after the start marker — never the distant P236 header. Four
    rungs (P244, P245, the P258 composite-FK block, plus the
    trailing evidence region) have been inserted between the P243
    start and the P236 header since this script was written; the
    old fence shipped ALL of them on a re-run and then failed the
    census AFTER the commit (the audit's interrupted-run shape).
    The extraction guard below re-verifies the fence before any
    database is touched.
    """
    start = sql.index("-- P243. The five-report validation rung")
    # P274 (R1-CRIT-01/R8-AUD-C01, validated at source): the FIRST
    # separator after the start marker is the comment HEADER's own
    # closing border — the extraction returned 60 lines of comments
    # and ZERO DDL (the real statements sit AFTER it). The fence is
    # the separator that follows the block's own TRAILING epilogue
    # (the END $$; notice), and the extracted span is VERIFIED to
    # carry the executable DDL it names.
    ddl_start = sql.index("ALTER TABLE core.app_user", start)
    end = sql.index("-- ─────────────", ddl_start)
    rung = sql[start:end]
    return rung


# The canonical census probe (the information_schema shape — the
# _18_3#L03 alignment: the apply family and the docker runner read
# the SAME query).
_CENSUS_SQL = (
    "SELECT (SELECT count(*) FROM information_schema.tables "
    "WHERE table_schema IN ('core','coa','gst','journal','invoicing',"
    "'banking','audit') AND table_name NOT LIKE 'auth_%' "
    "AND table_name NOT LIKE 'django_%' "
    "AND table_name NOT LIKE 'token_blacklist_%') "
    "|| '/' || (SELECT count(*) FROM pg_policies)"
)


def apply(db: str) -> None:
    sql = SCHEMA_FILE.read_text(encoding="utf-8")
    # P259: the extraction guard — refuse BEFORE any database is
    # touched if a later rung's block has drifted inside this
    # script's extraction span (report 7's C1 insertion class)
    from _extraction_guard import guard_foreign_rungs

    refusal = guard_foreign_rungs(_extract(sql), "P243")
    if refusal:
        print(f"[apply_p243_rung] {refusal}")
        sys.exit(1)
    env = dict(os.environ)
    if "PGPASSWORD" not in env:
        print(
            "[apply_p243_rung] FAIL: PGPASSWORD must ride the process "
            "environment (never a literal in a script — ADR-13)"
        )
        sys.exit(1)
    result = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", HOST, "-U", USER,
         "-d", db, "-c", _extract(sql)],
        capture_output=True, text=True, env=env, check=False,
    )
    if result.returncode != 0:
        print(f"[apply_p243_rung] FAIL on {db}: {result.stderr[:800]}")
        sys.exit(1)
    # the census probe: the five riders HOLD the count (no table, no
    # policy — the second census-HOLD rung)
    probe = subprocess.run(
        [PSQL, "-tA", "-h", HOST, "-U", USER, "-d", db, "-c",
         _CENSUS_SQL],
        capture_output=True, text=True, env=env, check=True,
    )
    census = probe.stdout.strip()
    # P259 + P263 (the audits' DB-01(r11)/C02(r12) family — the
    # era-aware pair): the FIVE riders add no table and no policy, so
    # a GENUINE v1.2.81 baseline still reads 45/150 right after them
    # (the era this rung belongs to), while an already-current tree
    # reads 48/157 (the P259 re-run posture). BOTH are the honest
    # post-apply census; anything else is drift. The pre-P263 shape
    # demanded 48/157 unconditionally — a genuine .81 upgrade aborted
    # on its own census gate (the audit's "block in-place upgrades").
    # P298/Wave C (report 2026-12-23_2's M-02): the pair gains the
    # CURRENT era's read — 48/158 (the P285 RLS-purge rung's +1
    # policy); a v1.2.101-tree re-run is the idempotent riders' no-op,
    # never a false CENSUS DRIFT.
    if census not in {"45/150", "48/157", "48/158"}:
        print(
            f"[apply_p243_rung] CENSUS DRIFT on {db}: {census} "
            "(the P243 era's 45/150 is the historical FROM-pair a "
            "genuine v1.2.81 baseline holds after the riders; 48/157 "
            "is the already-current tree — anything else is drift)"
        )
        sys.exit(1)
    # the backstop probes: the three visible objects + the trigger
    idx = subprocess.run(
        [PSQL, "-tA", "-h", HOST, "-U", USER, "-d", db, "-c",
         "SELECT (SELECT count(*) FROM information_schema.columns "
         "WHERE table_schema='core' AND table_name='app_user' "
         "AND column_name='token_version') + "
         "(SELECT count(*) FROM information_schema.columns "
         "WHERE table_schema='gst' AND table_name='settlement_allocation' "
         "AND column_name='request_hash') + "
         "(SELECT count(*) FROM pg_indexes WHERE indexname = "
         "'uq_settlement_allocation_reverses') + "
         "(SELECT count(*) FROM pg_trigger WHERE tgname = "
         "'trg_journal_entry_min_lines')"],
        capture_output=True, text=True, env=env, check=True,
    )
    if idx.stdout.strip() != "4":
        print(f"[apply_p243_rung] RIDER MISSING on {db}: {idx.stdout.strip()} of 4")
        sys.exit(1)
    print(f"[apply_p243_rung] {db}: v1.2.82 riders applied, census HOLDS "
          f"at {census}, all four probes green")


if __name__ == "__main__":
    if "--resolve-only" in sys.argv:
        _resolve_only()
        sys.exit(0)
    # P306/Wave B — the FROM-aware era gate: the wrong-baseline volume
    # aborts BEFORE the DDL (the register's own demand); the
    # ledger-bearing volume answers the typed already-ahead skip.
    _env = dict(os.environ)
    if "PGPASSWORD" not in _env:
        print(
            "[apply_p243_rung] FAIL: PGPASSWORD must ride the process "
            "environment (never a literal in a script — ADR-13)"
        )
        sys.exit(1)
    _dbs = era_gated_databases(
        list(DBS), PSQL, _env, HOST, USER,
        RUNG_VERSION, "apply_p243_rung", FROM_PAIRS,
    )
    for name in _dbs:
        apply(name)
    print(
        f"[apply_p243_rung] done — {len(_dbs)} gated live database(s) "
        "carry the v1.2.82 riders"
    )
