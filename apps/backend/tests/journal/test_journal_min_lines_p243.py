"""P243 — the ADR-10 family (the journal min-lines DB backstop):
report ``_18_4``'s L01 row (execution-proven on a fresh PG17 load —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_4.md`` §3.3
T9/T10).

The pre-fix posture (validated by the audit's execution, re-validated
at source): the service and serializer both enforce ``>= 2 lines``
(``journal/serializers.py:218``, ``journal_service.py:225``) but the
DDL carried NO backstop — a direct-SQL header-only INSERT committed
clean (T9), and an entry whose only lines are all-zero amounts
committed clean too (T10). A header-only row consumes an
``entry_number`` from the gap-free sequence and can never be removed
(journal rows are immutable, delete-refused) — permanent debris in the
statutory ledger.

The fix (ADR-P243 §ADR-10): the deferred constraint trigger on
``journal.entry`` (AFTER INSERT, ``DEFERRABLE INITIALLY DEFERRED`` —
the lines land in the same transaction, the check fires at commit):
``COUNT(lines) >= 2 AND SUM(base_debit) > 0``. The service/serializer
gates keep their typed 400s; the DB backstop closes the direct-SQL
class. The GC's surgical two-phase JE delete is a DELETE — the
trigger is INSERT-only, untouched.

The behaviour rows run under ``transaction=True`` (real commits — the
P144 TransactionTestCase doctrine: a deferred trigger fires at the
outermost COMMIT, which the ordinary TestCase wrapper never reaches)
with SELF-CONTAINED fixtures (the SQL-First unmanaged tables cannot be
flushed by the harness — the conftest's fixed-identifier fixtures
would collide across the class; each row builds its own org/user/
year/period/accounts with run-unique identifiers and removes them in
teardown).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from django.db import connection
from django.db import transaction as db_transaction
from django.db.utils import DatabaseError
from django.utils import timezone as dj_tz

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    FiscalYear,
    Organisation,
)

REPO = Path(__file__).resolve().parents[4]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"


class _Substrate:
    """A self-contained committed substrate (org + user + FY + period
    + the 1200/4000 account pair) — one per behaviour row."""

    def __init__(self) -> None:
        stamp = uuid4().hex[:8]
        self.org = Organisation.objects.create(
            name=f"P243 Journal Org {stamp}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
        )
        self.user = AppUser.objects.create(
            id=uuid4(),
            email=f"p243-journal-{stamp}@ledgersg.example.sg",
            full_name="P243 Journal", is_active=True,
            email_verified_at=dj_tz.now(),
        )
        self.fy = FiscalYear.objects.create(
            org=self.org, label=f"FY-{stamp}",
            start_date=date(2024, 1, 1), end_date=date(2024, 12, 31),
            is_closed=False,
        )
        self.period = FiscalPeriod.objects.create(
            org=self.org, fiscal_year=self.fy, label="January 2024",
            period_number=1, start_date=date(2024, 1, 1),
            end_date=date(2024, 1, 31), is_open=True,
        )
        self.ar = Account.objects.create(
            org=self.org, code="1200", name="Accounts Receivable",
            account_type="ASSET", is_active=True,
        )
        self.revenue = Account.objects.create(
            org=self.org, code="4000", name="Sales Revenue",
            account_type="REVENUE", is_active=True,
        )

    def teardown(self) -> None:
        # The journal rows are immutable (delete-refused by design) —
        # the teardown uses the repo's own surgical pattern (the
        # P239 compactor / the p224 b3d sentinel probe precedent):
        # superuser + session_replication_role = replica bypasses the
        # row triggers for the cascade, re-armed before the session
        # ends. The user row rides out with its own delete (bounded,
        # run-unique — never collides with the next row).
        # P318/B in-step: JournalEntry.org moved to the ORM PROTECT
        # mirror — Django's collector now refuses the org delete at
        # the ORM layer (BEFORE any DB-level bypass could matter —
        # the retention family's own doctrine). The surgical teardown
        # clears the journal rows first (raw SQL under the replica
        # posture, the immutable-trigger bypass the comment below
        # documents), THEN the org rides its own cascade-free delete.
        with connection.cursor() as cur:
            cur.execute("SET session_replication_role = replica")
            try:
                cur.execute(
                    "DELETE FROM journal.line WHERE entry_id IN "
                    "(SELECT id FROM journal.entry WHERE org_id = %s)",
                    [str(self.org.pk)],
                )
                cur.execute(
                    "DELETE FROM journal.entry WHERE org_id = %s",
                    [str(self.org.pk)],
                )
                Organisation.objects.filter(pk=self.org.pk).delete()
                AppUser.objects.filter(pk=self.user.pk).delete()
            finally:
                cur.execute("SET session_replication_role = origin")


def _insert_entry(cur: Any, sub: _Substrate, number: int) -> str:
    cur.execute(
        "INSERT INTO journal.entry "
        "(id, org_id, entry_number, entry_date, source_type, narration, "
        "fiscal_year_id, fiscal_period_id, posted_by) VALUES "
        "(gen_random_uuid(), %s, %s, '2024-01-15', 'MANUAL', "
        "'p243 probe', %s, %s, %s) RETURNING id",
        [
            sub.org.id, number, sub.period.fiscal_year_id,
            sub.period.id, sub.user.id,
        ],
    )
    return str(cur.fetchone()[0])


def _insert_line(
    cur: Any, sub: _Substrate, entry_id: str, number: int,
    account: Account, debit: str, credit: str,
) -> None:
    cur.execute(
        "INSERT INTO journal.line "
        "(id, org_id, entry_id, line_number, account_id, description, "
        "debit, credit, base_debit, base_credit) VALUES "
        "(gen_random_uuid(), %s, %s, %s, %s, 'p243 probe line', "
        "%s, %s, %s, %s)",
        [
            sub.org.id, entry_id, number, account.id,
            debit, credit, debit, credit,
        ],
    )


class TestTheJournalBackstopSchemaP243:
    """The schema rows (plain django_db — read-only consults)."""

    @pytest.mark.django_db
    def test_i1_the_schema_carries_the_deferred_trigger(self) -> None:
        """The §P243 rung: the min-lines constraint trigger exists on
        the schema file AND the live DB (DEFERRABLE INITIALLY
        DEFERRED — the commit-time check)."""
        schema = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "enforce_min_two_lines" in schema, (
            "the min-lines backstop function must ride the rung"
        )
        assert schema.count("v1.2.82") >= 2, "the banner pair"
        with connection.cursor() as cur:
            cur.execute(
                "SELECT tgname, tgdeferrable, tginitdeferred "
                "FROM pg_trigger "
                "WHERE tgrelid = 'journal.entry'::regclass "
                "AND NOT tgisinternal"
            )
            rows = cur.fetchall()
        matched = [r for r in rows if "min_lines" in str(r[0])]
        assert matched, f"the trigger must be attached: {rows!r}"
        assert matched[0][1] is True and matched[0][2] is True, (
            "the trigger must be DEFERRABLE INITIALLY DEFERRED (the "
            "lines land in the same transaction; the check fires at "
            "commit)"
        )


class TestTheJournalBackstopBehaviourP243:
    """The behaviour rows — real commits (the deferred trigger fires at
    the outermost COMMIT)."""

    @pytest.mark.django_db(transaction=True)
    def test_i2_the_header_only_entry_refuses(self) -> None:
        """The headline row (the audit's T9): a header-only INSERT
        with ZERO lines refuses at commit."""
        sub = _Substrate()
        try:
            with (
                pytest.raises(DatabaseError), db_transaction.atomic(),
                connection.cursor() as cur,
            ):
                _insert_entry(cur, sub, 9_001)
        finally:
            sub.teardown()

    @pytest.mark.django_db(transaction=True)
    def test_i3_the_all_zero_lines_entry_refuses(self) -> None:
        """The audit's T10: an entry whose only lines are all-zero
        amounts refuses (a vacuous entry is not a journal entry)."""
        sub = _Substrate()
        try:
            with (
                pytest.raises(DatabaseError), db_transaction.atomic(),
                connection.cursor() as cur,
            ):
                entry_id = _insert_entry(cur, sub, 9_002)
                _insert_line(
                    cur, sub, entry_id, 1, sub.ar, "0", "0"
                )
                _insert_line(
                    cur, sub, entry_id, 2, sub.revenue, "0", "0"
                )
        finally:
            sub.teardown()

    @pytest.mark.django_db(transaction=True)
    def test_i4_the_balanced_entry_control(self) -> None:
        """The control: the ordinary balanced two-line entry commits
        clean (the service path's own shape)."""
        sub = _Substrate()
        try:
            entry_id = ""
            with db_transaction.atomic(), connection.cursor() as cur:
                entry_id = _insert_entry(cur, sub, 9_003)
                _insert_line(
                    cur, sub, entry_id, 1, sub.ar, "100.00", "0"
                )
                _insert_line(
                    cur, sub, entry_id, 2, sub.revenue, "0", "100.00"
                )
            with connection.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM journal.line WHERE entry_id = %s",
                    [entry_id],
                )
                assert cur.fetchone()[0] == 2
        finally:
            sub.teardown()

    @pytest.mark.django_db(transaction=True)
    def test_i5_the_delete_path_control(self) -> None:
        """The control: the ordinary DELETE still refuses (the
        immutability doctrine) — the INSERT-only backstop never
        touches the GC's two-phase delete path."""
        sub = _Substrate()
        try:
            entry_id = ""
            with db_transaction.atomic(), connection.cursor() as cur:
                entry_id = _insert_entry(cur, sub, 9_004)
                _insert_line(
                    cur, sub, entry_id, 1, sub.ar, "100.00", "0"
                )
                _insert_line(
                    cur, sub, entry_id, 2, sub.revenue, "0", "100.00"
                )
            with (
                pytest.raises(DatabaseError), db_transaction.atomic(),
                connection.cursor() as cur,
            ):
                cur.execute(
                    "DELETE FROM journal.entry WHERE id = %s",
                    [entry_id],
                )
        finally:
            sub.teardown()
