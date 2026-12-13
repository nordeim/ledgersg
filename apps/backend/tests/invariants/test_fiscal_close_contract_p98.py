"""P98/M-02 — the fiscal-close CONTRACT, published and pinned.

The independent audit's M-02 ("close postings untraced — publish the close
contract + full-FY golden test"): the close path in ``apps/core/views/fiscal.py``
is a FLAG FLIP, not an accounting event. This file publishes and pins that
contract at book level:

- Close posts NO journal (the entry/line counts are identical across a
  year close; if a future retained-earnings posting is ever added, this
  test must change DELIBERATELY, not silently).
- The books CARRY FORWARD: account balances are date-window queries, so
  closing changes no balance; the trial balance across the boundary is
  identical.
- The lock is real: journal creation dated inside the closed year's
  periods is refused at the service seam.
- The guards already pinned elsewhere (P8/S-1, P10/M-8) are re-proven in
  the same golden story so the contract reads as ONE narrative.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.coa.services import AccountService
from apps.core.models import FiscalPeriod, FiscalYear
from apps.journal.services.journal_service import JournalService

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, Organisation

pytestmark = pytest.mark.django_db


def _fy_with_two_periods(org) -> tuple[FiscalYear, FiscalPeriod]:
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    january = FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="January 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )
    return fy, january


def _posted_entry(org, accounts, user, entry_date) -> None:
    """A balanced manual entry (cash <-> revenue) posted at entry_date.

    The bank GL account is created here (the fixture chart carries the
    seed header set; a real org adds its own bank GL rows — code 1020,
    the natural Cash-at-Bank slot).
    """
    from apps.core.models import Account

    cash, _ = Account.objects.get_or_create(
        org=org,
        code="1020",
        defaults={
            "name": "Cash at Bank (P98 golden)",
            "account_type": "ASSET_CURRENT",
            "is_active": True,
        },
    )
    JournalService.create_entry(
        org_id=org.id,
        entry_date=entry_date,
        source_type="MANUAL",
        narration="P98 golden book entry",
        lines=[
            {
                "account_id": cash.id,
                "debit": Decimal("1000.0000"),
                "credit": Decimal("0.0000"),
                "description": "cash leg",
            },
            {
                "account_id": accounts["4000"].id,
                "debit": Decimal("0.0000"),
                "credit": Decimal("1000.0000"),
                "description": "revenue leg",
            },
        ],
        user_id=user.id,
    )


class TestFiscalCloseContractP98:
    """The published close contract: a HARD LOCK, never an accounting event."""

    def test_close_posts_no_journal(self, test_organisation, test_user, test_accounts, auth_client):
        """The golden contract: the close flips flags ONLY — the entry and
        line counts are identical before/after (any retained-earnings
        posting added later must update this test deliberately)."""
        fy, january = _fy_with_two_periods(test_organisation)
        _posted_entry(test_organisation, test_accounts, test_user, date(2024, 1, 15))

        from apps.core.models import JournalEntry, JournalLine

        entries_before = JournalEntry.objects.filter(org_id=test_organisation.id).count()
        lines_before = JournalLine.objects.filter(entry__org_id=test_organisation.id).count()
        assert entries_before == 1
        assert lines_before == 2

        january.is_open = False
        january.save()
        response = auth_client.post(f"/api/v1/{test_organisation.id}/fiscal-years/{fy.id}/close/")
        assert response.status_code == status.HTTP_200_OK, response.data

        assert JournalEntry.objects.filter(org_id=test_organisation.id).count() == entries_before
        assert (
            JournalLine.objects.filter(entry__org_id=test_organisation.id).count() == lines_before
        ), "the close must post no journal — the flag-flip contract"

    def test_books_carry_forward_across_the_boundary(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        auth_client: APIClient,
    ) -> None:
        """Closing changes NO balance: the account balances and the trial
        balance are identical before/after the close (the balances are
        date-window queries; the close is an access lock, not a reset)."""
        fy, january = _fy_with_two_periods(test_organisation)
        _posted_entry(test_organisation, test_accounts, test_user, date(2024, 1, 15))

        # The golden proof uses the UNCACHED book queries: get_trial_balance
        # computes straight from journal.line (no cache), so the comparison
        # is a real book-level assertion, not a cache echo.
        tb_before = AccountService.get_trial_balance(test_organisation.id)

        january.is_open = False
        january.save()
        response = auth_client.post(f"/api/v1/{test_organisation.id}/fiscal-years/{fy.id}/close/")
        assert response.status_code == status.HTTP_200_OK, response.data

        assert AccountService.get_trial_balance(test_organisation.id) == tb_before, (
            "the close is an access lock, not an accounting event — no balance may move across it"
        )

    def test_the_lock_refuses_entries_in_the_closed_year(
        self, test_organisation: Organisation, test_user: AppUser, test_accounts: dict[str, Account]
    ) -> None:
        """A closed year's periods refuse new journal creation at the
        service seam (the `_get_open_period` is_open filter — the audit's
        'prevents further entries' claim, proven)."""
        fy, january = _fy_with_two_periods(test_organisation)
        january.is_open = False
        january.save()
        fy.is_closed = True
        fy.save()

        with pytest.raises(Exception, match="[Nn]o open fiscal period"):
            _posted_entry(test_organisation, test_accounts, test_user, date(2024, 1, 20))

    def test_closed_year_period_cannot_be_reopened(self, test_organisation, auth_client) -> None:
        """P10/M-8 re-proven inside the golden story: a closed year's
        period cannot be reopened (the close precondition must not be
        circumventable)."""
        fy, january = _fy_with_two_periods(test_organisation)
        january.is_open = False
        january.save()
        fy.is_closed = True
        fy.save()

        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/fiscal-periods/{january.id}/open/"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data
        january.refresh_from_db()
        assert january.is_open is False

    def test_close_precondition_names_open_periods(self, test_organisation, auth_client) -> None:
        """P8/S-1 re-proven inside the golden story: closing with an open
        period is a 400 that names it."""
        fy, january = _fy_with_two_periods(test_organisation)

        response = auth_client.post(f"/api/v1/{test_organisation.id}/fiscal-years/{fy.id}/close/")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data
        assert "January 2024" in str(response.data), response.data
