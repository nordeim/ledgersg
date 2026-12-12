"""P95 — the journal-entry header immutability completion (audit A08).

The 2026-12-05 independent audit (finding A08, Medium, **Verified live
at the DB layer**) showed the ``journal.prevent_mutation`` trigger pins
only ``entry_number/entry_date/narration/source_type/source_id/
posted_by`` — the auditor's P8 probe as ``ledgersg_app`` updated
``reference``, ``posted_at`` and ``fiscal_period_id`` (including a
CROSS-ORG period) and flipped ``is_reversed``/``reversed_by_id``
without any reversal entry.

The fix (T7): the trigger pins every column except the legitimate
reversal transition — ``is_reversed`` may only move false→true and
``reversed_by_id`` only from NULL to the reversal entry that itself
carries ``reversal_of_id = OLD.id``.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import connection, transaction
from django.db.utils import InternalError, ProgrammingError

from apps.journal.services import JournalService

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation


def _entry(org_id, accounts, user_id, **kwargs):
    return JournalService.create_entry(
        org_id=org_id,
        entry_date=kwargs.pop("entry_date", date(2024, 1, 15)),
        source_type="MANUAL",
        narration="P95 immutability entry",
        user_id=user_id,
        lines=[
            {
                "account_id": accounts["1200"].id,
                "debit": Decimal("100.00"),
                "credit": 0,
            },
            {
                "account_id": accounts["4000"].id,
                "debit": 0,
                "credit": Decimal("100.00"),
            },
        ],
        **kwargs,
    )


def _raw_update(entry, set_clause, params=None):
    # a savepoint: a rejected UPDATE aborts the surrounding transaction
    # otherwise, and every subsequent query in the test fails with
    # InFailedSqlTransaction instead of the assertion we want.
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(
            f"UPDATE journal.entry SET {set_clause} WHERE id = %s",  # noqa: S608 — the entry's own id, no user input
            [*(params or []), str(entry.id)],
        )


class TestJournalHeaderImmutabilityP95:
    @pytest.mark.django_db
    def test_reference_is_immutable(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        entry = _entry(test_organisation.id, test_accounts, test_user.id)
        with pytest.raises((ProgrammingError, InternalError)):
            _raw_update(entry, "reference = 'TAMPERED'")

    @pytest.mark.django_db
    def test_posted_at_is_immutable(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        entry = _entry(test_organisation.id, test_accounts, test_user.id)
        with pytest.raises((ProgrammingError, InternalError)):
            _raw_update(entry, "posted_at = posted_at - interval '1 day'")

    @pytest.mark.django_db
    def test_fiscal_period_is_immutable(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            fiscal_period_id=test_fiscal_period.id,
        )
        with pytest.raises((ProgrammingError, InternalError)):
            _raw_update(entry, "fiscal_period_id = NULL")

    @pytest.mark.django_db
    def test_is_reversed_requires_a_matching_reversal_entry(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """Flipping is_reversed without the matching reversal entry is
        rejected; the legitimate reversal flow (the reversal entry
        carrying reversal_of_id = the original) still flips the pair."""
        entry = _entry(test_organisation.id, test_accounts, test_user.id)
        # a bare self-pointing flip is rejected
        with pytest.raises((ProgrammingError, InternalError)):
            _raw_update(
                entry,
                "is_reversed = TRUE, reversed_by_id = id",
            )
        # the legitimate flow: create the reversal, then flip the pair
        reversal = JournalService.create_reversal(
            org_id=test_organisation.id,
            original_entry_id=entry.id,
            reversal_date=date(2024, 1, 16),
            reason="P95 immutability reversal",
            user_id=test_user.id,
        )
        entry.refresh_from_db()
        assert entry.is_reversed is True
        assert entry.reversed_by_id == reversal.id

    @pytest.mark.django_db
    def test_is_reversed_cannot_move_back(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        entry = _entry(test_organisation.id, test_accounts, test_user.id)
        JournalService.create_reversal(
            org_id=test_organisation.id,
            original_entry_id=entry.id,
            reversal_date=date(2024, 1, 16),
            reason="P95 immutability reversal",
            user_id=test_user.id,
        )
        with pytest.raises((ProgrammingError, InternalError)):
            _raw_update(
                entry,
                "is_reversed = FALSE, reversed_by_id = NULL",
            )
