# ruff: noqa: E501
"""P231 — apply the v1.2.73 rung to BOTH live databases (the
apply_p229 pattern):

1. the idempotent ALTERs (gst."return" gains source_return_id,
   requested_at, revision_no);
2. the unique-constraint SPLIT: drop the table-level
   return_org_id_return_type_period_start_period_end_key, create the
   two partial uniques (uq_gst_return_f5_f8_period — the old F5/F8
   semantics exactly; uq_gst_return_f7_active — one ACTIVE F7 per
   period, unlimited historical);
3. the guarded FK (fk_gst_return_source_return, ON DELETE SET NULL).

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
    print("[apply_p231_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused). the v1.2.73 F7-supersession rung HOLDS the census at 42/141 (the schema file's own P231 block comment).
RUNG_VERSION = "1.2.73"
FROM_PAIRS = ((42, 141),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

STATEMENTS = """
-- the P231 v1.2.73 rung (idempotent)
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS source_return_id UUID;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS requested_at TIMESTAMPTZ;
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS revision_no INTEGER;

ALTER TABLE gst."return"
    DROP CONSTRAINT IF EXISTS return_org_id_return_type_period_start_period_end_key;

CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f5_f8_period
    ON gst."return" (org_id, return_type, period_start, period_end)
    WHERE return_type IN ('F5', 'F8');
CREATE UNIQUE INDEX IF NOT EXISTS uq_gst_return_f7_active
    ON gst."return" (org_id, period_start, period_end)
    WHERE return_type = 'F7' AND status IN ('DRAFT', 'COMPUTED', 'REVIEWED');

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'fk_gst_return_source_return'
          AND conrelid = 'gst."return"'::regclass
    ) THEN
        ALTER TABLE gst."return"
            ADD CONSTRAINT fk_gst_return_source_return
            FOREIGN KEY (source_return_id)
            REFERENCES gst."return"(id)
            ON DELETE SET NULL;
    END IF;
END $$;
"""


def main() -> None:
    password = os.environ.get("PGPASSWORD", "postgres")
    # P306/Wave B — the FROM-aware era gate: the wrong-baseline volume
    # aborts BEFORE the DDL; the ledger-bearing volume answers the
    # typed already-ahead skip (exit 3).
    dbs = era_gated_databases(
        list(DBS), PSQL,
        {"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
        "127.0.0.1", "postgres",
        RUNG_VERSION, "apply_p231_rung", FROM_PAIRS,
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
        print(f"[p231-rung] applied to {db}")

    # the post-apply verification: the columns + the two partial
    # uniques + the constraint's absence, on BOTH databases
    for db in dbs:
        verify = subprocess.run(
            [
                PSQL,
                "-h",
                "127.0.0.1",
                "-U",
                "postgres",
                "-d",
                db,
                "-tA",
                "-c",
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='gst' AND table_name='return' "
                "AND column_name IN ('source_return_id','requested_at','revision_no'); "
                "SELECT count(*) FROM pg_indexes "
                "WHERE schemaname='gst' AND tablename='return' "
                "AND indexname IN ('uq_gst_return_f5_f8_period','uq_gst_return_f7_active'); "
                "SELECT count(*) FROM pg_constraint "
                "WHERE conname='return_org_id_return_type_period_start_period_end_key' "
                "AND conrelid='gst.\"return\"'::regclass;",
            ],
            env={"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        rows = [r.strip() for r in verify.stdout.splitlines() if r.strip()]
        if verify.returncode != 0 or rows != ["3", "2", "0"]:
            print(
                f"VERIFY FAIL on {db}: columns/uniques/old-constraint = "
                f"{rows} (expected ['3', '2', '0'])\n{verify.stderr}",
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"[p231-rung] verified on {db}: 3 columns, 2 partial uniques, 0 old constraint")


if __name__ == "__main__":
    main()
