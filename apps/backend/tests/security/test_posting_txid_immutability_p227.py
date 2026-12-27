"""P227 / Leg A — the posting_txid immutability gate (V2, this
session's own find): the txid lineage seal's identity column must not
be re-stampable by the application role.

The finding (confirmed at source): the ``prevent_mutation`` guard
list (``database_schema.sql`` §11c) omitted ``posting_txid``, so an
app-role actor could ``UPDATE journal.entry SET posting_txid =
txid_current()`` and insert lines in the SAME transaction — the seal
passes, defeating both the cross-transaction posture AND the
legacy-sentinel-0 posture. The v1.2.68 clock seal guarded
``posted_at`` (a value the actor cannot move to the future); the
txid seal's own column was the re-stamp hole — a tamper-resistance
regression vs the seal it replaced.

The fix: §11c gains the guard arm — a NON-NULL ``posting_txid`` may
never change. The NULL-allowance keeps the v1.2.69 fresh-load
backfill (NULL -> sentinel 0) legal: the only ``UPDATE
journal.entry`` in the entire schema file is that backfill, and it
runs after the column exists.
"""

from __future__ import annotations

import re
import uuid

import psycopg
import pytest
from django.db import connection

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

_PG_TEST_PORT = _pg_seams.pg_test_port()

pytestmark = pytest.mark.django_db

# the committed-substrate DSN (the P224/P226 shape: the guard fires in
# the database, and a genuine COMMIT makes the re-stamp probe's state
# observable on a second connection) — the host segment rides the
# TEST_PG_HOST seam (unset answers the historical "localhost"
# default byte-identically).
_DSN = (
    "host=" + _pg_seams.pg_test_host("localhost") + " port="
    + _PG_TEST_PORT + " dbname=test_ledgersg_dev "
    "user=ledgersg password=ledgersg_secret_to_change"
)


def _committed_entry(marker: str) -> dict[str, str]:
    """A committed posted entry (org + FY + period + the entry),
    torn down by the caller. The entry carries a REAL posting
    transaction id (committed) — the re-stamp target."""
    org_id, user_id = uuid.uuid4(), uuid.uuid4()
    fy_id, period_id = uuid.uuid4(), uuid.uuid4()
    entry_id = uuid.uuid4()
    entry_number = int(uuid.uuid4().hex[:7], 16) % 9_000_000 + 1_000_000
    with psycopg.connect(_DSN) as conn:
        conn.execute(
            """INSERT INTO core.organisation
               (id, name, legal_name, uen, entity_type, gst_registered,
                fy_start_month, base_currency, is_active)
               VALUES (%s, %s, %s, %s, 'PRIVATE_LIMITED', false,
                       1, 'SGD', true)""",
            [org_id, marker, marker + " Pte Ltd",
             "T" + uuid.uuid4().hex[:8].upper()[:8]],
        )
        conn.execute(
            """INSERT INTO core.app_user (id, email, password, full_name, is_active)
               VALUES (%s, %s, 'pbkdf2-placeholder', %s, true)""",
            [user_id, f"p227-{marker}@ledgersg.sg", "P227 Probe"],
        )
        conn.execute(
            """INSERT INTO core.fiscal_year
               (id, org_id, label, start_date, end_date)
               VALUES (%s, %s, 'FY2026', '2026-01-01', '2026-12-31')""",
            [fy_id, org_id],
        )
        conn.execute(
            """INSERT INTO core.fiscal_period
               (id, org_id, fiscal_year_id, period_number, label,
                start_date, end_date, is_open)
               VALUES (%s, %s, %s, 1, 'Jan 2026', '2026-01-01',
                       '2026-01-31', true)""",
            [period_id, org_id, fy_id],
        )
        conn.execute(
            """INSERT INTO journal.entry
               (id, org_id, fiscal_year_id, fiscal_period_id,
                entry_number, entry_date, narration, source_type,
                posted_by, posted_at)
               VALUES (%s, %s, %s, %s, %s, '2026-01-15',
                       'P227 re-stamp probe', 'MANUAL', %s, now())""",
            [entry_id, org_id, fy_id, period_id, entry_number, user_id],
        )
        # P243 companion: the v1.2.82 min-lines deferred trigger
        # refuses a header-only commit — the seal probe's fixture
        # gains the balanced pair its own service contract always
        # mandated (the arm under test is the posting_txid column,
        # never the line count).
        acct_dr, acct_cr = uuid.uuid4(), uuid.uuid4()
        for acct, code in ((acct_dr, "1200"), (acct_cr, "4000")):
            conn.execute(
                """INSERT INTO coa.account
                   (id, org_id, code, name, account_type, is_active)
                   VALUES (%s, %s, %s, %s, 'ASSET', true)""",
                [acct, org_id, code, f"P227 {code}"],
            )
        conn.execute(
            """INSERT INTO journal.line
               (entry_id, org_id, line_number, account_id, description,
                debit, credit, currency, base_debit, base_credit)
               VALUES (%s, %s, 1, %s, 'p227 DR', 50, 0, 'SGD', 50, 0),
                      (%s, %s, 2, %s, 'p227 CR', 0, 50, 'SGD', 0, 50)""",
            [str(entry_id), str(org_id), str(acct_dr),
             str(entry_id), str(org_id), str(acct_cr)],
        )
    return {
        "org_id": str(org_id),
        "entry_id": str(entry_id),
    }


def _teardown(org_id: str) -> None:
    with psycopg.connect(_DSN) as conn:
        conn.execute("SET session_replication_role = replica")
        conn.execute("DELETE FROM core.organisation WHERE id = %s", [org_id])
        conn.execute(
            "DELETE FROM core.app_user WHERE email LIKE 'p227-%'",
        )
        conn.execute("RESET session_replication_role")


class TestPostingTxidImmutabilityP227:
    """V2: the seal's identity column is guarded — a non-NULL
    posting_txid can never change."""

    def test_the_re_stamp_is_refused(self) -> None:
        """THE probe: UPDATE posting_txid = txid_current() (the
        same-transaction re-stamp that would defeat the seal) raises
        the immutability exception."""
        sub = _committed_entry("restamp")
        try:
            with (
                psycopg.connect(_DSN) as conn,
                pytest.raises(psycopg.errors.RaiseException, match="immutable"),
            ):
                conn.execute(
                    """UPDATE journal.entry
                       SET posting_txid = txid_current()
                       WHERE id = %s""",
                    [sub["entry_id"]],
                )
        finally:
            _teardown(sub["org_id"])

    def test_a_noop_update_passes(self) -> None:
        """The control: an UPDATE that changes nothing the guard
        protects (a bare re-write of the same values) passes — the
        guard is not a blanket refusal."""
        sub = _committed_entry("noop")
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    """UPDATE journal.entry
                       SET posting_txid = journal.entry.posting_txid
                       WHERE id = %s""",
                    [sub["entry_id"]],
                )
        finally:
            _teardown(sub["org_id"])

    def test_the_guard_list_survives_on_the_orm_path(self) -> None:
        """The regression guard: the statutory header columns still
        refuse mutation through the suite's own connection (the P95/
        A08 contract unchanged by the new arm)."""
        sub = _committed_entry("header")
        try:
            with (
                pytest.raises(Exception, match="immutable"),
                connection.cursor() as cursor,
            ):
                cursor.execute(
                    """UPDATE journal.entry
                       SET narration = 'tampered'
                       WHERE id = %s""",
                    [sub["entry_id"]],
                )
        finally:
            _teardown(sub["org_id"])

    def test_the_guard_covers_the_column_in_the_schema_file(self) -> None:
        """The file-level pin: §11c's guard list names posting_txid
        (the NULL-allowance shape for the fresh-load backfill)."""
        from pathlib import Path

        schema = (
            Path(__file__).resolve().parents[2] / "database_schema.sql"
        ).read_text(encoding="utf-8")
        guard = re.search(
            r"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+journal\.prevent_mutation"
            r"\s*\(.*?\$\$;",
            schema,
            re.DOTALL,
        )
        assert guard, "prevent_mutation must exist in the schema file"
        body = guard.group(0)
        assert "posting_txid" in body, (
            "the immutability trigger must guard posting_txid — the "
            "seal's identity column (V2)"
        )
        assert "OLD.posting_txid IS NOT NULL" in body, (
            "the NULL-allowance arm (the fresh-load backfill's "
            "NULL -> sentinel transition) is the required shape"
        )
