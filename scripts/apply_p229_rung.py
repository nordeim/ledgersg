# ruff: noqa: E501
"""P229 — apply the v1.2.72 rung to BOTH live databases (the §13
extract-and-apply twin precedent, the apply_p228 pattern):

1. the idempotent ALTER (core.app_user gains access_revoked_before);
2. the four §15 reference-grant REVOKEs (no DELETE on core.app_user;
   the three reference tables read-only to ledgersg_app).

Both databases: ledgersg_dev (the dev substrate) and
test_ledgersg_dev (the pytest target — the gate censuses run there).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
_SANDBOX_PSQL = (
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused). The
# v1.2.72 access-revocation rung HOLDS the census at 42/141 (the
# schema file's own P229 block comment).
RUNG_VERSION = "1.2.72"
FROM_PAIRS = ((42, 141),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402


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
    print("[apply_p229_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")

STATEMENTS = """
-- the P229 v1.2.72 rung (idempotent)
ALTER TABLE core.app_user
    ADD COLUMN IF NOT EXISTS access_revoked_before TIMESTAMPTZ
    NOT NULL DEFAULT '1970-01-01 00:00:00+00';
REVOKE DELETE ON core.app_user FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON core.currency FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_type FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_sub_type FROM ledgersg_app;
"""


def main() -> None:
    import os

    password = os.environ.get("PGPASSWORD", "postgres")
    # P306/Wave B — the FROM-aware era gate (the CON-M2 residual's
    # closure): the wrong-baseline volume aborts BEFORE the DDL; the
    # ledger-bearing volume answers the typed already-ahead skip
    # (exit 3). The constants block above carries this rung's census
    # chain.
    dbs = era_gated_databases(
        list(DBS), PSQL,
        {"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
        "127.0.0.1", "postgres",
        RUNG_VERSION, "apply_p229_rung", FROM_PAIRS,
    )
    for db in dbs:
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
                STATEMENTS,
            ],
            env={"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            print(f"FAIL on {db}: {proc.stderr}", file=sys.stderr)
            sys.exit(1)
        print(f"[p229-rung] applied to {db}")
    # the truth probes: the column + the grant shape, both DBs
    for db in dbs:
        proc = subprocess.run(
            [
                PSQL,
                "-h",
                "127.0.0.1",
                "-U",
                "postgres",
                "-d",
                db,
                "-tAc",
                """
SELECT count(*) FROM information_schema.columns
 WHERE table_schema='core' AND table_name='app_user'
   AND column_name='access_revoked_before';
""",
            ],
            env={"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        assert proc.stdout.strip() == "1", f"column missing on {db}: {proc.stdout!r}"
        proc = subprocess.run(
            [
                PSQL,
                "-h",
                "127.0.0.1",
                "-U",
                "postgres",
                "-d",
                db,
                "-tAc",
                """
SELECT has_table_privilege('ledgersg_app','core.app_user','DELETE')
    || '|' || has_table_privilege('ledgersg_app','core.currency','INSERT')
    || '|' || has_table_privilege('ledgersg_app','coa.account_type','UPDATE')
    || '|' || has_table_privilege('ledgersg_app','coa.account_sub_type','DELETE');
""",
            ],
            env={"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        assert proc.stdout.strip() in ("f|f|f|f", "false|false|false|false"), (
            f"grant shape wrong on {db}: {proc.stdout!r}"
        )
        print(f"[p229-rung] verified on {db}: column + grants")
    print("P229 RUNG OK — both live databases")


if __name__ == "__main__":
    main()
