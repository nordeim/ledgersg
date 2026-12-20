"""P243 — the ADR-7 family (the dashboard revenue truth): report
``_18_4``'s M03 row (LIVE-VERIFIED on the public mirror:
``docs/Independent_Code_Review_Audit_Report_2026-12-18_4.md`` §6.1
E17).

The pre-fix posture (validated at source + live): ``query_revenue_ytd``
— the input of the dashboard's ``current_turnover`` headline, the GST
registration threshold monitor's own figure — sums only
``SALES_INVOICE``/``SALES_DEBIT_NOTE`` rows in
``APPROVED``/``PARTIALLY_PAID``/``PAID``. Two defects (the live gap:
the dashboard reported 1,500.00 while the books' GL revenue and F5
Box 1 read 1,300.00 — a 200.00 credit note never netted):

1. an approved ``SALES_CREDIT_NOTE`` is never subtracted (the aged
   twin ``_netted_outstanding`` and the aged report DO net credit
   notes — their own docstring says the surfaces must mirror each
   other);
2. an invoice flipped to ``OVERDUE`` (the beat task's own transition)
   DROPS OUT of the turnover figure — the headline undercounts
   exactly when collections are weakest.

The fix (ADR-P243 §ADR-7): the status set gains ``OVERDUE`` and the
same-window ``SALES_CREDIT_NOTE`` total is subtracted (straight
netting — a period revenue figure is never floored per-invoice; the
outstanding twin keeps its own per-document flooring doctrine).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from apps.core.models import (
    FiscalYear,
    InvoiceDocument,
    Organisation,
)
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _org() -> Organisation:
    return Organisation.objects.create(
        name=f"P243 Rev Org {uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _fy(org: Organisation) -> FiscalYear:
    return FiscalYear.objects.create(
        org=org,
        label="FY2026",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )


def _invoice(
    org: Organisation,
    number: str,
    *,
    dtype: str = "SALES_INVOICE",
    status: str = "APPROVED",
    net: str = "1000.00",
    when: date = date(2026, 6, 1),
) -> InvoiceDocument:
    from apps.core.models import Contact

    contact = Contact.objects.filter(org=org).first()
    if contact is None:
        contact = Contact.objects.create(
            org=org,
            name="P243 Rev Customer",
            contact_type="CUSTOMER",
            email="p243-rev@example.com",
            is_customer=True,
        )
    return InvoiceDocument.objects.create(
        org=org,
        document_type=dtype,
        document_number=number,
        status=status,
        issue_date=when,
        total_excl=Decimal(net),
        base_total_amount=(Decimal(net)),
        base_total_gst=Decimal("0"),
        total_incl=Decimal(net),
        gst_total=Decimal("0"),
        currency="SGD",
        contact=contact,
    )


class TestTheRevenueTruthP243:
    def test_f1_the_credit_note_nets(
        self, test_organisation: Organisation
    ) -> None:
        """The headline row (the live 1,500-vs-1,300 shape): the
        revenue figure SUBTRACTS the same-window approved credit note
        — the dashboard headline agrees with the books. RED on the
        unfixed tree (the gross 1,500.00)."""
        fy = _fy(test_organisation)
        _invoice(test_organisation, "P243-F1-INV", net="1500.00")
        _invoice(
            test_organisation, "P243-F1-CN",
            dtype="SALES_CREDIT_NOTE", net="200.00",
        )
        result = DashboardService().query_revenue_ytd(
            str(test_organisation.id), str(fy.id)
        )
        assert result == Decimal("1300.0000"), (
            "the credit note must net: the books read 1300.00 "
            f"(got {result})"
        )

    def test_f2_the_overdue_inclusion(
        self, test_organisation: Organisation
    ) -> None:
        """The aging row: an invoice flipped to ``OVERDUE`` (the beat
        task's own transition) stays in the turnover figure. RED on
        the unfixed tree (the OVERDUE status drops out)."""
        fy = _fy(test_organisation)
        _invoice(test_organisation, "P243-F2-INV", status="OVERDUE")
        result = DashboardService().query_revenue_ytd(
            str(test_organisation.id), str(fy.id)
        )
        assert result == Decimal("1000.0000"), (
            f"an OVERDUE invoice is still revenue (got {result})"
        )

    def test_f3_the_no_cn_control(
        self, test_organisation: Organisation
    ) -> None:
        """The control: the no-credit-note shape is byte-unchanged
        (the existing suite's own figures hold)."""
        fy = _fy(test_organisation)
        _invoice(test_organisation, "P243-F3-INV")
        _invoice(
            test_organisation, "P243-F3-INV2", status="PARTIALLY_PAID",
            net="500.00",
        )
        result = DashboardService().query_revenue_ytd(
            str(test_organisation.id), str(fy.id)
        )
        assert result == Decimal("1500.0000")

    def test_f4_the_draft_and_void_exclusions_control(
        self, test_organisation: Organisation
    ) -> None:
        """The control: DRAFT and VOID documents stay excluded (the
        counted-statuses doctrine — only the APPROVED-family and
        OVERDUE rows count)."""
        fy = _fy(test_organisation)
        _invoice(test_organisation, "P243-F4-OK")
        _invoice(test_organisation, "DRAFT-P243-F4", status="DRAFT")
        _invoice(test_organisation, "P243-F4-VOID", status="VOID")
        _invoice(
            test_organisation, "DRAFT-P243-F4CN",
            dtype="SALES_CREDIT_NOTE", status="DRAFT", net="100.00",
        )
        result = DashboardService().query_revenue_ytd(
            str(test_organisation.id), str(fy.id)
        )
        assert result == Decimal("1000.0000")
