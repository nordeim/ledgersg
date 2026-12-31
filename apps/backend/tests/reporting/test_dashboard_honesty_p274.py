"""P274 — the dashboard's base-currency revenue and the overdue
filing alert (R1-MED-05 and R5-R16-H02, both validated at source).

**The findings:**
1. ``query_revenue_mtd``/``query_revenue_ytd``/``query_gst_threshold_status``
   aggregate ``Sum("total_excl")`` — the DOCUMENT currency — while the
   model carries the base-currency ``base_total_amount``/
   ``base_total_gst`` pair (populated at posting time by the journal
   service): a multi-currency org gets a mixed-currency sum labelled
   SGD.
2. ``generate_compliance_alerts`` keyed the GST alert on
   ``0 < days_remaining <= 14`` — the OVERDUE unfiled state (the
   penalty-bearing one) raised NO alert at all (a 295-day-late
   COMPUTED return never surfaced).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import Contact, InvoiceDocument, Organisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _today() -> date:
    return timezone.localdate()


def _doc(
    org: Organisation,
    number: str,
    *,
    net: str,
    base_amount: str,
    base_gst: str = "0",
    currency: str = "SGD",
    dtype: str = "SALES_INVOICE",
    when: date | None = None,
) -> InvoiceDocument:
    contact = Contact.objects.filter(org=org).first()
    if contact is None:
        contact = Contact.objects.create(
            org=org,
            name="P274 Rev Customer",
            contact_type="CUSTOMER",
            email="p274-rev@example.com",
            is_customer=True,
        )
    return InvoiceDocument.objects.create(
        org=org,
        document_type=dtype,
        document_number=number,
        status="APPROVED",
        issue_date=when or _today(),
        total_excl=Decimal(net),
        total_incl=Decimal(net),
        gst_total=Decimal("0"),
        currency=currency,
        exchange_rate=Decimal("1.000000"),
        base_total_amount=Decimal(base_amount),
        base_total_gst=Decimal(base_gst),
        contact=contact,
    )


class TestBaseCurrencyRevenueP274:
    def test_a_mtd_sums_the_base_currency_figures(
        self, test_organisation: Organisation
    ) -> None:
        """An SGD 100 document beside a USD 100 document (base SGD
        140 at the 1.4 rate) sums SGD 240 — the base-currency
        figures, never the mixed document-currency 200."""
        _doc(test_organisation, "P274-INV-SGD", net="100.00", base_amount="100.0000")
        _doc(
            test_organisation,
            "P274-INV-USD",
            net="100.00",
            base_amount="140.0000",
            currency="USD",
        )
        mtd = DashboardService().query_revenue_mtd(
            str(test_organisation.id), _today()
        )
        assert mtd == Decimal("240.0000"), (
            "P274 RED: the MTD revenue must sum the BASE-currency "
            f"figures (got {mtd} — the document-currency mix)"
        )

    def test_b_the_threshold_monitor_sums_the_base_currency_figures(
        self, test_organisation: Organisation
    ) -> None:
        _doc(
            test_organisation,
            "P274-TH-SGD",
            net="400.00",
            base_amount="400.0000",
        )
        _doc(
            test_organisation,
            "P274-TH-USD",
            net="300.00",
            base_amount="420.0000",
            currency="USD",
        )
        position = DashboardService().query_gst_threshold_status(
            str(test_organisation.id)
        )
        assert position["amount"] == Decimal("820.0000"), (
            "the rolling monitor must sum the BASE-currency figures "
            f"(got {position['amount']})"
        )

    def test_c_a_same_currency_period_is_unchanged(
        self, test_organisation: Organisation
    ) -> None:
        """The control: an all-SGD period (base == document figures)
        keeps the same figure as the pre-P274 read."""
        _doc(
            test_organisation,
            "P274-CTRL-SGD",
            net="150.00",
            base_amount="150.0000",
            base_gst="13.5000",
        )
        mtd = DashboardService().query_revenue_mtd(
            str(test_organisation.id), _today()
        )
        assert mtd == Decimal("136.5000"), (
            "an SGD document's net revenue is base_total_amount − "
            f"base_total_gst (got {mtd})"
        )


class TestOverdueFilingAlertP274:
    def test_d_an_overdue_unfiled_return_alerts_high(
        self, test_organisation: Organisation
    ) -> None:
        """A return past its OWN due date and still unfiled raises
        the HIGH-severity overdue alert naming the days late — the
        pre-P274 ``days_remaining > 0`` bound (the prescribed
        calendar alone) hid it entirely (R16-H02's 295-day-late
        exhibit)."""
        from apps.core.models import GSTReturn

        # the org's own filing posture so the prescribed calendar is
        # determinate
        test_organisation.gst_registered = True
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_filing_frequency"]
        )
        # an OLD unfiled return: the October period, due November 30 —
        # long past on any December today
        prev_month_end = _today().replace(day=1) - timedelta(days=1)
        october_end = prev_month_end.replace(day=1) - timedelta(days=1)
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=october_end.replace(day=1),
            period_end=october_end,
            filing_due_date=october_end + timedelta(days=30),
            status="COMPUTED",
        )
        alerts = DashboardService().generate_compliance_alerts(
            str(test_organisation.id)
        )
        gst_alerts = [a for a in alerts if a["id"].startswith("gst_filing")]
        assert gst_alerts, (
            "P274 RED: an overdue unfiled return must raise the GST "
            "filing alert (the penalty-bearing state is exactly the "
            "one the alert must not hide)"
        )
        overdue = [a for a in gst_alerts if "overdue" in a["title"].lower()]
        assert overdue, "the overdue arm carries its own title"
        assert overdue[0]["severity"] == "HIGH"

    def test_e_a_filed_return_raises_no_gst_alert(
        self, test_organisation: Organisation
    ) -> None:
        from apps.core.models import GSTReturn

        test_organisation.gst_registered = True
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_filing_frequency"]
        )
        period_end = _today().replace(day=1) - timedelta(days=1)
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=period_end.replace(day=1),
            period_end=period_end,
            filing_due_date=period_end + timedelta(days=30),
            status="FILED",
        )
        alerts = DashboardService().generate_compliance_alerts(
            str(test_organisation.id)
        )
        assert not [a for a in alerts if a["id"].startswith("gst_filing")], (
            "a FILED return raises no filing alert"
        )

    def test_f_the_approaching_window_keeps_its_medium_arm(
        self, test_organisation: Organisation
    ) -> None:
        from apps.core.models import GSTReturn

        test_organisation.gst_registered = True
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_filing_frequency"]
        )
        # P336/B4 (DASH-01): the row is re-anchored to a FROZEN clock —
        # the alert reads the CALENDAR due date (a month end), so on a
        # real month end this row met the due-day arm (HIGH) instead of
        # the approaching arm it pins. 2027-01-21 → due 2027-01-31 (10
        # days out): the MEDIUM arm is the subject on every real date.
        from unittest.mock import patch

        frozen = date(2027, 1, 21)
        period_end = date(2026, 12, 31)
        due = date(2027, 1, 31)  # inside the 14-day window
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=period_end.replace(day=1),
            period_end=period_end,
            filing_due_date=due,
            status="DRAFT",
        )
        with patch(
            "apps.reporting.services.dashboard_service.timezone.localdate",
            return_value=frozen,
        ):
            alerts = DashboardService().generate_compliance_alerts(
                str(test_organisation.id)
            )
        approaching = [
            a for a in alerts if a["id"].startswith("gst_filing")
        ]
        assert approaching, "the 14-day approaching window keeps its arm"
        assert approaching[0]["severity"] == "MEDIUM"
