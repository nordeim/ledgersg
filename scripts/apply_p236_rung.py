# ruff: noqa: E501
"""P236 — apply the v1.2.77 rung to BOTH live databases (the
apply_p235 pattern):

1. journal.validate_balance gains TWO arms: the per-line
   base-vs-transaction consistency (base = round(transaction x rate,
   4)) and the per-currency transaction balance for non-base
   currency groups (the base group is exempt — the P96 FX rounding
   line is one-sided there BY DESIGN).
2. the NEW journal.enforce_period_date_window BEFORE INSERT OR
   UPDATE trigger ties entry_date to the referenced fiscal period's
   [start_date, end_date] window.
3. the NEW journal.force_posting_txid BEFORE INSERT trigger coerces
   the posting lineage to txid_current() (the backfill sentinel 0
   becomes backfill-only — an INSERT-carried 0 is coerced; the
   v1.2.69 backfill UPDATE path on upgraded hosts is untouched).

Both databases: ledgersg_dev (the dev substrate) and
test_ledgersg_dev (the pytest target — the gate censuses run there).
The census HOLDS at 42/141: trigger bodies move no count.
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
    print("[apply_p236_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")

STATEMENTS = """
-- the P236 v1.2.77 rung (idempotent)

-- (a) validate_balance: the two new arms (the canonical body lives
-- in §10d; this re-application upgrades a live host without a
-- reload — the p228 identical-bodies invariant).
CREATE OR REPLACE FUNCTION journal.validate_balance(
    p_entry_id UUID
)
RETURNS BOOLEAN
LANGUAGE plpgsql
AS $$
DECLARE
    v_total_debit   NUMERIC(19,4);
    v_total_credit  NUMERIC(19,4);
    v_diff          NUMERIC(19,4);
    v_bad_line      RECORD;
    v_bad_group     RECORD;
    v_base_currency CHAR(3);
BEGIN
    SELECT COALESCE(SUM(base_debit), 0),
           COALESCE(SUM(base_credit), 0)
    INTO v_total_debit, v_total_credit
    FROM journal.line
    WHERE entry_id = p_entry_id;

    v_diff := ABS(v_total_debit - v_total_credit);

    IF v_diff <> 0 THEN
        RAISE EXCEPTION 'Journal entry % is UNBALANCED. Debit=%, Credit=%, Diff=%',
            p_entry_id, v_total_debit, v_total_credit, v_diff;
    END IF;

    FOR v_bad_line IN
        SELECT line_number, currency, debit, credit, exchange_rate,
               base_debit, base_credit
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND (base_debit <> round(debit * exchange_rate, 4)
               OR base_credit <> round(credit * exchange_rate, 4))
    LOOP
        RAISE EXCEPTION
            'Journal entry % line % (%): the base columns disagree with the transaction columns — base must equal round(transaction x rate, 4) (base_debit=% vs %, base_credit=% vs %).',
            p_entry_id, v_bad_line.line_number, v_bad_line.currency,
            v_bad_line.base_debit, round(v_bad_line.debit * v_bad_line.exchange_rate, 4),
            v_bad_line.base_credit, round(v_bad_line.credit * v_bad_line.exchange_rate, 4);
    END LOOP;

    SELECT o.base_currency INTO v_base_currency
    FROM core.organisation o
    JOIN journal.entry e ON e.org_id = o.id
    WHERE e.id = p_entry_id;

    FOR v_bad_group IN
        SELECT currency, SUM(debit) AS d, SUM(credit) AS c
        FROM journal.line
        WHERE entry_id = p_entry_id
          AND currency <> v_base_currency
        GROUP BY currency
        HAVING SUM(debit) <> SUM(credit)
    LOOP
        RAISE EXCEPTION
            'Journal entry % is UNBALANCED in % — the transaction columns must balance within the entry per currency (debit=%, credit=%).',
            p_entry_id, v_bad_group.currency, v_bad_group.d, v_bad_group.c;
    END LOOP;

    RETURN TRUE;
END;
$$;

-- (b) the period-window backstop
CREATE OR REPLACE FUNCTION journal.enforce_period_date_window()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_start DATE;
    v_end   DATE;
BEGIN
    SELECT start_date, end_date INTO v_start, v_end
    FROM core.fiscal_period
    WHERE id = NEW.fiscal_period_id;

    IF v_start IS NULL THEN
        RAISE EXCEPTION
            'Journal entry % references a fiscal period that does not exist (%).',
            NEW.id, NEW.fiscal_period_id;
    END IF;

    IF NEW.entry_date < v_start OR NEW.entry_date > v_end THEN
        RAISE EXCEPTION
            'Journal entry % is dated % but its fiscal period runs % to % — the entry date must lie inside the referenced fiscal period''s window.',
            NEW.id, NEW.entry_date, v_start, v_end;
    END IF;

    RETURN NEW;
END;
$$;

-- (c) the posting-txid INSERT force
CREATE OR REPLACE FUNCTION journal.force_posting_txid()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.posting_txid := txid_current();
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_journal_entry_period_window ON journal.entry;
CREATE TRIGGER trg_journal_entry_period_window
    BEFORE INSERT OR UPDATE ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.enforce_period_date_window();

DROP TRIGGER IF EXISTS trg_journal_entry_txid_force ON journal.entry;
CREATE TRIGGER trg_journal_entry_txid_force
    BEFORE INSERT ON journal.entry
    FOR EACH ROW EXECUTE FUNCTION journal.force_posting_txid();
"""


def apply(db: str) -> None:
    env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    result = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1", "-U", "ledgersg",
         "-d", db, "-c", STATEMENTS],
        capture_output=True, text=True, env=env, check=False,
    )
    if result.returncode != 0:
        print(f"[apply_p236_rung] FAIL on {db}: {result.stderr[:800]}")
        sys.exit(1)
    # the census probe: the rung moves no count (the in-suite filter
    # shape — the Django run-syncdb intrusions auth_*/token_blacklist_*
    # in core are framework artifacts, not domain objects)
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
    if census != "42/141":
        print(f"[apply_p236_rung] CENSUS DRIFT on {db}: {census} (expected 42/141)")
        sys.exit(1)
    print(f"[apply_p236_rung] {db}: v1.2.77 rung applied, census HOLDS at {census}")


if __name__ == "__main__":
    for name in DBS:
        apply(name)
    print("[apply_p236_rung] done — both live databases carry the v1.2.77 rung")
