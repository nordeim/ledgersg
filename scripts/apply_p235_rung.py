# ruff: noqa: E501
"""P235 — apply the v1.2.76 rung to BOTH live databases (the
apply_p233 pattern):

1. the immutability trigger's terminality widens to the EXPIRED
   tombstone: the DELETE arm's guard tuple widens to
   ('FILED','AMENDED','EXPIRED') with the tombstone's own message,
   and a new UPDATE arm refuses OLD.status = 'EXPIRED' outright (the
   retired row never mutates). The retirement write itself is
   untouched (it lands while OLD.status is still DRAFT/COMPUTED/
   REVIEWED — the guard reads OLD, never NEW); the successor F7 mint
   is an INSERT. The §11e body and the P235 rung carry the same
   shape (the p228 identical-bodies invariant).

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
    print("[apply_p235_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused). The
# v1.2.76 tombstone-backstop rung HOLDS the census at 42/141 (the
# schema file's own P235 block comment).
RUNG_VERSION = "1.2.76"
FROM_PAIRS = ((42, 141),)

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

STATEMENTS = """
-- the P235 v1.2.76 rung (idempotent)

-- (a) the immutability trigger's EXPIRED terminality (the full
-- function is CREATE OR REPLACE — §11e above carries the same body;
-- this re-application upgrades a live host without a reload).
CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.status = 'EXPIRED' AND pg_trigger_depth() <= 1 THEN
            RAISE EXCEPTION
                'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it cannot be deleted — the tombstone preserves the revision history (the successor F7 is the live request for the period).';
        END IF;
        IF OLD.status IN ('FILED', 'AMENDED') AND pg_trigger_depth() <= 1 THEN
            -- P282 (v1.2.96): the AUTHORISED PURGE — the sole
            -- deletion path past the statutory record's permanence
            -- (past the five-year retention floor, not on legal
            -- hold, the purge command's session setting; the audit
            -- row rides the command).
            -- P285/E3 (v1.2.97): the GUC's own gate + the SGT civil
            -- date (code-identical to the schema's bodies — the p235
            -- paired-body doctrine)
            IF current_setting('app.retention_purge', true) = 'authorised'
               AND pg_has_role(session_user, 'ledgersg_retention', 'member')
               AND OLD.legal_hold = FALSE
               AND OLD.retention_until IS NOT NULL
               AND OLD.retention_until <= (now() AT TIME ZONE 'Asia/Singapore')::date
            THEN
                RETURN OLD;
            END IF;
            RAISE EXCEPTION
                'A % gst.return row is the statutory record of what was filed with IRAS; it cannot be deleted (corrections go through the amendment flow; the sole exception is the authorised post-floor purge — P282).', OLD.status;
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.status = 'EXPIRED' THEN
        RAISE EXCEPTION
            'An EXPIRED gst.return row is a retired tombstone (the IRAS request was deleted at expiry); it is terminal and never mutates — the successor F7 is the live request for the period.';
    END IF;

    IF OLD.status IN ('FILED', 'AMENDED') THEN
        -- P282 (v1.2.96): the retention METADATA arm — the derived
        -- stamp + the legal hold are NEVER statutory evidence (the
        -- stamp is computed; the hold is the owner's administrative
        -- flag). An UPDATE that changes only these (+ updated_at)
        -- passes before the evidence comparisons below: the hold's
        -- own toggle path + the rung's own back-fill.
        IF (to_jsonb(OLD) - 'retention_until' - 'legal_hold' - 'updated_at')
            IS NOT DISTINCT FROM
           (to_jsonb(NEW) - 'retention_until' - 'legal_hold' - 'updated_at')
        THEN
            RETURN NEW;
        END IF;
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
        -- the zero-notes shape of the service stamp) and the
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


def main() -> int:
    """Apply the rung to both live databases, fail-closed."""
    env = dict(os.environ)
    env["PGPASSWORD"] = env.get("LEDGERSG_DB_PASSWORD", "") or _dev_password()
    # P306/Wave B — the FROM-aware era gate: the wrong-baseline volume
    # aborts BEFORE the DDL; the ledger-bearing volume answers the
    # typed already-ahead skip (exit 3). The v1.2.76 tombstone-backstop
    # rung HOLDS the census at 42/141 (the schema file's own P235
    # block comment). The gate rides this script's own auth contract.
    dbs = era_gated_databases(
        list(DBS), PSQL, env, "127.0.0.1", "ledgersg",
        RUNG_VERSION, "apply_p235_rung", FROM_PAIRS,
    )
    failures = []
    for db in dbs:
        print(f"[P235] applying the v1.2.76 rung to {db} ...")
        proc = subprocess.run(
            [PSQL, "-h", "127.0.0.1", "-U", "ledgersg", "-d", db,
             "-v", "ON_ERROR_STOP=1"],
            input=STATEMENTS, capture_output=True, text=True, env=env,
        )
        if proc.returncode != 0:
            failures.append((db, proc.stderr.strip()[:400]))
            print(f"[P235] FAILED on {db}: {proc.stderr.strip()[:400]}")
        else:
            print(f"[P235] OK on {db} (v1.2.76 — the tombstone backstop)")
    if failures:
        for db, err in failures:
            print(f"[P235] FAILURE {db}: {err}", file=sys.stderr)
        return 1
    return 0


def _dev_password() -> str:
    """The dev .env's DB password (the operator's own local env)."""
    from pathlib import Path

    env_path = (
        Path(__file__).resolve().parent.parent
        / "apps" / "backend" / ".env"
    )
    if not env_path.exists():
        return ""
    for line in env_path.read_text().splitlines():
        if line.startswith("DB_PASSWORD="):
            return line.split("=", 1)[1].strip()
    return ""


if __name__ == "__main__":
    raise SystemExit(main())
