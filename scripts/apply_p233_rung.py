# ruff: noqa: E501
"""P233 — apply the v1.2.75 rung to BOTH live databases (the
apply_p232 pattern):

1. the immutability trigger's evidence-append clause HARDENS: the
   LIKE prefix test retires (a wildcard character inside the
   HISTORICAL notes acted as a pattern wildcard — a rewrite of the
   wildcard region passed); the LITERAL prefix test
   (left()/IS NOT DISTINCT FROM) takes its place, and the NULL→text
   introduction stays sanctioned by the explicit zero-length-prefix
   argument (the service stamp's own zero-notes shape). The full
   function is CREATE OR REPLACE; the §11e body and the P233 rung
   carry the same shape (the p228 identical-bodies invariant).

Both databases: ledgersg_dev (the dev substrate) and
test_ledgersg_dev (the pytest target — the gate censuses run there).
The census HOLDS at 42/141: a trigger body moves no count.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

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
    print("[apply_p233_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused). the v1.2.75 terminality-and-truth rung HOLDS the census at 42/141 (the schema file's own P233 block comment).
RUNG_VERSION = "1.2.75"
FROM_PAIRS = ((42, 141),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

STATEMENTS = """
-- the P233 v1.2.75 rung (idempotent)

-- (a) the immutability trigger's literal-prefix hardening
CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status IN ('FILED', 'AMENDED') AND pg_trigger_depth() <= 1 THEN
            RAISE EXCEPTION
                'A % gst.return row is the statutory record of what was filed with IRAS; it cannot be deleted (corrections go through the amendment flow).', OLD.status;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status IN ('FILED', 'AMENDED') THEN
        IF OLD.status = 'FILED'
           AND NEW.status = 'AMENDED'
           AND (to_jsonb(OLD) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'status' - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        IF OLD.paid_at IS NULL
           AND (to_jsonb(OLD) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'paid_at' - 'payment_amount' - 'payment_reference' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        -- P232 (v1.2.74): the AMENDED-row evidence append —
        -- APPEND-ONLY, enforced at the DB level (the P119 doctrine:
        -- a rewrite is refused): the notes string may only GROW (a
        -- LITERAL prefix append — P233/v1.2.75: the prefix test is
        -- left()/IS NOT DISTINCT FROM, never a LIKE pattern; a
        -- wildcard character inside the historical notes must not
        -- open a rewrite window, and the NULL→text introduction is
        -- sanctioned by the explicit zero-length-prefix argument,
        -- the service stamp's own zero-notes shape) and the
        -- declaration may only GAIN entries (JSONB containment —
        -- the old object must stay whole inside the new one); a
        -- NULL pair stays NULL (an introduction is refused). The
        -- service stamp (the supersession evidence) is the shape
        -- this sanctions.
        IF OLD.status = 'AMENDED'
           AND NEW.status = 'AMENDED'
           AND left(NEW.notes, length(COALESCE(OLD.notes, '')))
               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')
           AND (
               (OLD.filing_declaration IS NULL AND NEW.filing_declaration IS NULL)
               OR (
                   OLD.filing_declaration IS NOT NULL
                   AND OLD.filing_declaration <@ NEW.filing_declaration
               )
           )
           AND (to_jsonb(OLD) - 'notes' - 'filing_declaration' - 'updated_at')
               IS NOT DISTINCT FROM
              (to_jsonb(NEW) - 'notes' - 'filing_declaration' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION
            'A % gst.return row is the statutory record; only the amendment transition (FILED to AMENDED + the notes trail), the one-shot payment recording, or the append-only AMENDED-row evidence (P232) may touch it.', OLD.status;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_gst_return_statutory_immutable ON gst.return;
CREATE TRIGGER trg_gst_return_statutory_immutable
    BEFORE UPDATE OR DELETE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION gst.prevent_filed_return_mutation();
"""


def main() -> None:
    password = os.environ.get("PGPASSWORD", "ledgersg_secret_to_change")
    # P306/Wave B — the FROM-aware era gate: the wrong-baseline volume
    # aborts BEFORE the DDL; the ledger-bearing volume answers the
    # typed already-ahead skip (exit 3). The gate rides this script's
    # own auth contract (the ledgersg user + its own password posture).
    dbs = era_gated_databases(
        list(DBS), PSQL,
        {"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
        "127.0.0.1", "ledgersg",
        RUNG_VERSION, "apply_p233_rung", FROM_PAIRS,
    )
    for db in dbs:
        proc = subprocess.run(
            [
                PSQL,
                "-h",
                "127.0.0.1",
                "-U",
                "ledgersg",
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
        print(f"[p233-rung] applied to {db}")

    # the post-apply verification: the trigger's literal-prefix clause
    # present AND the LIKE form gone — on BOTH databases
    for db in dbs:
        verify = subprocess.run(
            [
                PSQL,
                "-h",
                "127.0.0.1",
                "-U",
                "ledgersg",
                "-d",
                db,
                "-tA",
                "-c",
                "SELECT count(*) FROM pg_proc p "
                "JOIN pg_namespace n ON n.oid = p.pronamespace "
                "WHERE n.nspname='gst' "
                "AND p.proname='prevent_filed_return_mutation' "
                "AND p.prosrc LIKE '%left(NEW.notes, length(COALESCE%'; "
                "SELECT count(*) FROM pg_proc p "
                "JOIN pg_namespace n ON n.oid = p.pronamespace "
                "WHERE n.nspname='gst' "
                "AND p.proname='prevent_filed_return_mutation' "
                "AND p.prosrc LIKE '%NEW.notes LIKE%';",
            ],
            env={"PGPASSWORD": password, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        rows = [r.strip() for r in verify.stdout.splitlines() if r.strip()]
        if verify.returncode != 0 or rows != ["1", "0"]:
            print(
                f"VERIFY FAIL on {db}: literal-clause/like-residue = "
                f"{rows} (expected ['1', '0'])\n{verify.stderr}",
                file=sys.stderr,
            )
            sys.exit(1)
        print(
            f"[p233-rung] verified on {db}: the literal-prefix clause "
            "present, the LIKE form retired"
        )


if __name__ == "__main__":
    main()
