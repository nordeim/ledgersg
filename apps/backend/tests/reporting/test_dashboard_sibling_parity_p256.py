"""P256 TDD module (Wave D) — the dashboard's sibling-query parity
(the 2026-12-19 audit cohort's M01 family: `LSG19-M01`,
`LSG20-M01`, `LSG21-M02`, `LSG22-M01`, report 4's FIN-02, report
7's M4).

The validated bug: P243 fixed ``query_revenue_ytd`` (adds OVERDUE +
nets SALES_CREDIT_NOTE) but the two siblings —
``query_revenue_mtd`` and ``query_gst_threshold_status`` — still
filter ``status__in=["APPROVED","PARTIALLY_PAID","PAID"]`` only and
never net credit notes (the audits' live proof: ``revenue_ytd``
1300.00 vs ``current_turnover`` 1500.00 on the demo org — the
200.00 credit note un-netted; MTD 500.00 where the honest figure
was 300.00).

The rows:
- d1  ``query_revenue_mtd`` nets the credit note + includes
       OVERDUE (the ytd parity).
- d2  ``query_gst_threshold_status``'s ``current_turnover`` the
       same parity (the S$1M threshold monitor must not overstate).
- d3  the three-surface agreement: ytd / mtd-window / threshold
       over the SAME window and population agree.

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P256.md`` §1 Wave D.
"""

from __future__ import annotations

from datetime import UTC, date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from contextlib import AbstractContextManager

from django.utils import timezone

from apps.core.models import FiscalYear, InvoiceDocument, Organisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _invoice(
    org: Organisation,
    number: str,
    *,
    dtype: str = "SALES_INVOICE",
    status: str = "APPROVED",
    net: str = "100.00",
    when: date | None = None,
) -> InvoiceDocument:
    from apps.core.models import Contact

    contact = Contact.objects.filter(org=org).first()
    if contact is None:
        contact = Contact.objects.create(
            org=org,
            name="P256 Rev Customer",
            contact_type="CUSTOMER",
            email="p256-rev@example.com",
            is_customer=True,
        )
    return InvoiceDocument.objects.create(
        org=org,
        document_type=dtype,
        document_number=number,
        status=status,
        issue_date=when or _today(),
        total_excl=Decimal(net),
        base_total_amount=(Decimal(net)),
        base_total_gst=Decimal("0"),
        total_incl=Decimal(net),
        gst_total=Decimal("0"),
        currency="SGD",
        contact=contact,
    )


def _today() -> date:
    # P341 (the 2027-01-01 rollover class): the 15th of the run month, so the
    # "-N days" fixtures stay inside the month-to-date window on the first
    # days of a month; the dashboard services read the REAL clock, so every
    # service call in this module runs under _clock_at(_today()).
    return timezone.localdate().replace(day=15)


def _clock_at(as_of: date) -> AbstractContextManager[None]:
    from contextlib import contextmanager
    from datetime import datetime
    from datetime import time as dt_time
    from unittest.mock import patch

    frozen = datetime.combine(as_of, dt_time(12, 0), tzinfo=UTC)

    @contextmanager
    def _frozen() -> Iterator[None]:
        with (
            patch.object(timezone, "localdate", return_value=as_of),
            patch.object(timezone, "now", return_value=frozen),
        ):
            yield

    return _frozen()


def _fy(org: Organisation) -> FiscalYear:
    return FiscalYear.objects.create(
        org=org,
        label="FY-current",
        start_date=_today().replace(month=1, day=1),
        end_date=_today().replace(month=12, day=31),
    )


class TestDashboardSiblingParityP256:
    def test_d1_the_mtd_nets_the_credit_note_and_overdue(
        self, test_organisation: Organisation
    ) -> None:
        """The mtd sibling must net the credit note and count the
        OVERDUE invoice (the ytd's own P243 parity). Two probes: (i)
        APPROVED invoice + credit note — the unfixed mtd keeps the
        gross 100.00; (ii) an OVERDUE invoice added — the unfixed mtd
        drops it. RED on the unfixed tree (the audits' live
        500-vs-300 shape)."""
        _invoice(
            test_organisation,
            "D1-INV-1",
            net="100.00",
            when=_today() - timedelta(days=5),
        )
        _invoice(
            test_organisation,
            "D1-CN-1",
            dtype="SALES_CREDIT_NOTE",
            net="100.00",
            when=_today() - timedelta(days=2),
        )
        with _clock_at(_today()):
            mtd = DashboardService().query_revenue_mtd(str(test_organisation.id), _today())
        assert mtd == Decimal("0.00"), (
            f"P256 d1 RED: revenue_mtd must net the credit note "
            f"(100 - 100 = 0); got {mtd} — the gross shape"
        )
        _invoice(
            test_organisation,
            "D1-INV-2",
            status="OVERDUE",
            net="100.00",
            when=_today() - timedelta(days=3),
        )
        with _clock_at(_today()):
            mtd2 = DashboardService().query_revenue_mtd(str(test_organisation.id), _today())
        assert mtd2 == Decimal("100.00"), (
            f"P256 d1 RED: revenue_mtd must count the OVERDUE invoice "
            f"(0 + 100 = 100); got {mtd2} — the dropped-status shape"
        )

    def test_d2_the_threshold_turnover_parity(self, test_organisation: Organisation) -> None:
        """The threshold sibling's rolling turnover must net the
        credit note and count the OVERDUE invoice. RED on the
        unfixed tree (the audits' live 1500-vs-1300 shape — the
        S$1M threshold monitor overstating)."""
        _invoice(
            test_organisation,
            "D2-INV-1",
            net="100.00",
            when=_today() - timedelta(days=100),
        )
        _invoice(
            test_organisation,
            "D2-CN-1",
            dtype="SALES_CREDIT_NOTE",
            net="100.00",
            when=_today() - timedelta(days=2),
        )
        _invoice(
            test_organisation,
            "D2-INV-2",
            status="OVERDUE",
            net="200.00",
            when=_today() - timedelta(days=30),
        )
        with _clock_at(_today()):
            position = DashboardService().query_gst_threshold_status(str(test_organisation.id))
        assert position["amount"] == Decimal("200.00"), (
            f"P256 d2 RED: current_turnover must net the credit note "
            f"and count the OVERDUE invoice (100+200-100 = 200); got "
            f"{position['amount']}"
        )

    def test_d3_the_three_surface_agreement(self, test_organisation: Organisation) -> None:
        """The same window and population must agree across the three
        surfaces (the audits' one-honest-figure ask)."""
        fy = _fy(test_organisation)
        _invoice(
            test_organisation,
            "D3-INV-1",
            status="OVERDUE",
            net="200.00",
            when=_today() - timedelta(days=10),
        )
        _invoice(
            test_organisation,
            "D3-CN-1",
            dtype="SALES_CREDIT_NOTE",
            net="200.00",
            when=_today() - timedelta(days=2),
        )
        ytd = DashboardService().query_revenue_ytd(str(test_organisation.id), str(fy.id))
        with _clock_at(_today()):
            mtd = DashboardService().query_revenue_mtd(str(test_organisation.id), _today())
        threshold = DashboardService().query_gst_threshold_status(str(test_organisation.id))
        assert ytd == Decimal("0.00")
        assert mtd == Decimal("0.00")
        assert threshold["amount"] == Decimal("0.00"), (
            f"the three surfaces must agree on the same population "
            f"(all zero with a 200 invoice fully netted by a 200 "
            f"credit note): ytd={ytd} mtd={mtd} "
            f"threshold={threshold['amount']}"
        )
