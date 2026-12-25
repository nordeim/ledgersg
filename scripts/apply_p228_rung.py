# ruff: noqa: E501
"""P228 — apply the v1.2.71 rung to BOTH live databases (the §13
extract-and-apply twin precedent):

1. the idempotent ALTER (gst."return" gains box13_out_of_scope);
2. the changed gst.compute_f5_return body (the INSERT column +
   the RC dead-term removal), extracted from the schema file and
   re-applied verbatim.

Both databases: ledgersg_dev (the dev substrate) and
test_ledgersg_dev (the pytest target — the twin's behavioral gates
call the function there).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused). The
# v1.2.71 stored-OOS rung HOLDS the census at 42/141 (the v1.2.54-era
# stable count — the schema file's own P228 block comment).
RUNG_VERSION = "1.2.71"
FROM_PAIRS = ((42, 141),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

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
    print("[apply_p228_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")

ALTER = """
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS box13_out_of_scope NUMERIC(19,4) NOT NULL DEFAULT 0;
"""


def extract_twin() -> str:
    """The full CREATE OR REPLACE ... statement, sliced from the
    signature to the first closing ``$$;`` (the P227 precedent)."""
    sql = SCHEMA.read_text(encoding="utf-8")
    start_marker = "CREATE OR REPLACE FUNCTION gst.compute_f5_return("
    idx = sql.index(start_marker)
    end = sql.index("$$;", idx) + len("$$;")
    return sql[idx:end]


def main() -> None:
    # P306/Wave B — the FROM-aware era gate: a wrong-baseline volume
    # aborts BEFORE the DDL (the register's own demand); the
    # ledger-bearing volume answers the typed already-ahead skip
    # (exit 3). The gate rides this script's own auth contract — the
    # DDL leg's own hardcoded postgres/postgres pair (matching the
    # design audit's wiring note: the gate probes the SAME auth the
    # DDL leg would use, never a divergent env read).
    dbs = era_gated_databases(
        list(DBS),
        PSQL,
        {"PGPASSWORD": "postgres", "PATH": "/usr/bin:/bin"},
        "127.0.0.1",
        "postgres",
        RUNG_VERSION,
        "apply_p228_rung",
        FROM_PAIRS,
    )
    body = extract_twin()
    for db in dbs:
        for label, stmt in (("ALTER", ALTER), ("twin body", body)):
            proc = subprocess.run(
                [
                    PSQL,
                    "-h",
                    "127.0.0.1",
                    "-U",
                    "postgres",
                    "-d",
                    db,
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-c",
                    stmt,
                ],
                capture_output=True,
                text=True,
                env={"PGPASSWORD": "postgres", "PATH": "/usr/bin:/bin"},
            )
            if proc.returncode != 0:
                sys.exit(f"FATAL: {label} failed on {db}: {proc.stderr[:800]}")
            print(f"[{db}] {label}: OK")
        # verify: the column exists + the body carries the new markers
        probe = (
            "SELECT column_exists, body_has_oos, dead_terms_gone FROM ("
            "SELECT EXISTS (SELECT 1 FROM information_schema.columns "
            "WHERE table_schema='gst' AND table_name='return' "
            "AND column_name='box13_out_of_scope') AS column_exists, "
            "position('box13_out_of_scope' in pg_get_functiondef("
            "'gst.compute_f5_return(uuid,date,date,numeric)'::regprocedure)) > 0 "
            "AS body_has_oos, "
            "position('v_box1 - v_rc_value' in pg_get_functiondef("
            "'gst.compute_f5_return(uuid,date,date,numeric)'::regprocedure)) = 0 "
            "AS dead_terms_gone) t;"
        )
        proc = subprocess.run(
            [PSQL, "-h", "127.0.0.1", "-U", "postgres", "-d", db, "-tAc", probe],
            capture_output=True,
            text=True,
            env={"PGPASSWORD": "postgres", "PATH": "/usr/bin:/bin"},
        )
        out = proc.stdout.strip()
        print(f"[{db}] probe (column|oos-in-body|dead-terms-gone): {out}")
        if out != "t|t|t":
            sys.exit(f"FATAL: {db} verification failed: {out}")


if __name__ == "__main__":
    main()
