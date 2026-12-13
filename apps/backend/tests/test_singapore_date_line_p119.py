"""P119 — the Singapore date-line fixes (audit 1, L-01).

``timezone.now().date()`` is the UTC date — with ``TIME_ZONE =
"Asia/Singapore"`` it is yesterday's Singapore date between 00:00 and
08:00 SGT every day (the P84 date-line doctrine, applied to the two
remaining offenders the audit found):

- ``apps/peppol/tasks.py`` (the overdue sweep): a document due
  yesterday-Singapore is NOT overdue under the UTC date in that window;
- ``apps/core/services/pdpa_service.py`` (the IRAS retention floor):
  a document whose retention floor ends today-Singapore is past-floor
  under the UTC date in that window and gets hard-deleted eight hours
  early.

The frozen clock pins the window: 2027-01-01 00:30 SGT is
2026-12-31 16:30 UTC — ``localdate()`` says 2027-01-01,
``now().date()`` says 2026-12-31.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest

from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import AppUser, FiscalPeriod, Organisation

SGT = ZoneInfo("Asia/Singapore")
# The window's frozen instant, UTC-shaped (timezone.now() returns UTC):
# 2026-12-31 16:30 UTC == 2027-01-01 00:30 SGT — now().date() says
# 2026-12-31, localdate() says 2027-01-01, for the whole 8-hour window.
FROZEN_INSTANT = datetime(2026, 12, 31, 16, 30, tzinfo=UTC)


class TestOverdueSweepDateLineP119:
    @pytest.mark.django_db
    def test_the_sweep_uses_the_singapore_date(self, test_organisation) -> None:
        """A document due yesterday-Singapore (2026-12-31, still
        2026-12-31 under the UTC clock at 16:30) must be OVERDUE under
        the frozen clock — only ``timezone.localdate()`` (2027-01-01)
        sees it as past due."""
        from apps.peppol.tasks import mark_overdue_documents_task

        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            issue_date=date(2026, 12, 1),
            due_date=date(2026, 12, 31),
        )

        with patch(
            "apps.peppol.tasks.timezone.now", return_value=FROZEN_INSTANT
        ):
            mark_overdue_documents_task()

        invoice.refresh_from_db()
        assert invoice.status == "OVERDUE", (
            "the overdue sweep must run on the Singapore date "
            "(timezone.localdate()): a document due 2026-12-31 is past due "
            "at 2027-01-01 00:30 SGT even while the UTC clock still reads "
            "2026-12-31 — the P84 date-line doctrine, the L-01 fix"
        )

    @pytest.mark.django_db
    def test_a_document_due_today_singapore_stays_unmarked(self, test_organisation) -> None:
        """The same frozen clock must not sweep a document due
        today-Singapore (2027-01-01) — the localdate fix does not
        over-sweep."""
        from apps.peppol.tasks import mark_overdue_documents_task

        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            issue_date=date(2026, 12, 1),
            due_date=date(2027, 1, 1),
        )

        with patch(
            "apps.peppol.tasks.timezone.now", return_value=FROZEN_INSTANT
        ):
            mark_overdue_documents_task()

        invoice.refresh_from_db()
        assert invoice.status == "APPROVED"


class TestPdpaRetentionFloorDateLineP119:
    @pytest.mark.django_db
    def test_the_retention_floor_uses_the_singapore_date(
        self, test_organisation: Organisation, test_user: AppUser, test_fiscal_period: FiscalPeriod
    ) -> None:
        """A 2021 document's IRAS floor ends 2026-12-31 (five years after
        the year of transaction) — from 2027-01-01 the record is past
        floor. At 2027-01-01 00:30 SGT the UTC clock still reads
        2026-12-31: under ``now().date()`` the fail-closed gate keeps
        refusing the erase for eight more hours (over-retention past the
        Singapore calendar date); under ``localdate()`` the floor has
        lapsed at Singapore midnight and the hard delete proceeds."""
        from apps.core.services.pdpa_service import ErasureService

        contact = create_test_contact(test_organisation)
        # a 2021-dated document anchors the contact until 2026-12-31
        create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            document_number="INV-P119-RETRO",
            issue_date=date(2021, 6, 15),
            due_date=date(2021, 7, 15),
            total_excl=Decimal("100.00"),
            gst_total=Decimal("9.00"),
            total_incl=Decimal("109.00"),
        )
        retention_until = ErasureService.contact_retention_until(contact)
        assert retention_until == date(2026, 12, 31)

        with patch(
            "apps.core.services.pdpa_service.timezone.now",
            return_value=FROZEN_INSTANT,
        ):
            ErasureService._hard_delete(
                contact, user_id=test_user.id, retention_until=retention_until
            )
        # the floor lapsed at Singapore midnight — the hard delete went
        # through (under the pre-P119 UTC date the fail-closed gate
        # would still be refusing: retention_until >= today holds for
        # eight more hours)
        from apps.core.models import Contact

        assert not Contact.objects.filter(id=contact.id).exists()
