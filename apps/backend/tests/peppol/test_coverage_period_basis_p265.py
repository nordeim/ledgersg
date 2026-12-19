"""P265 TDD module (Wave B) — the coverage period-basis alignment
(N-08, the P264 register's tax-point row).

The validated gap (this sandbox, source-confirmed against ``155c2334``):

``build_coverage_ledger`` filters the period's source documents on
``issue_date`` alone (``coverage_service.py:230-234``), while the F5
return's own computation gates the SAME period on
``COALESCE(tax_point_date, document_date)`` — the IRAS earlier-of
basis (``calculation_service.py:335``), the same ``period_basis``
idiom the staleness gate already uses (``return_service.py:2240-2253``).
The ledger therefore holds a DIFFERENT document set than the return it
reconciles against:

1. a document issued BEFORE the period whose payment moved its tax
   point INTO the period (the P179 IRAS earlier-of scenario) sits in
   the F5 boxes but is MISSING from the coverage ledger — the Peppol
   coverage of the return's own supplies reads understated;
2. a document issued IN the period whose tax point sits in a DIFFERENT
   period (the payment landed outside the period) appears in the
   ledger but NOT in the return's boxes — the ledger overcounts;
3. a document with no tax point at all (NULL) keeps the issue-date
   fallback — the COALESCE arm.

The plan: ``docs/REMEDIATION_PLAN_2026-12-20_P265.md`` §2 Wave B.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 10, 1),
        period_end=date(2026, 12, 31),
        filing_due_date=date(2027, 1, 31),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
        status="COMPUTED",
        filed_at=None,
    )


def _document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    issue_date: date,
    tax_point_date: date | None,
) -> Any:
    from apps.core.models import Account, InvoiceDocument, InvoiceLine, TaxCode

    doc = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=issue_date,
        due_date=issue_date,
        tax_point_date=tax_point_date,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        supply_class="STANDARD",
        total_excl=Decimal("100.0000"),
        gst_total=Decimal("9.0000"),
        total_incl=Decimal("109.0000"),
        amount_paid=Decimal("0"),
        status="SENT",
    )
    tax_code = TaxCode.objects.create(
        org=org,
        code=f"SR-{number[-4:]}",
        name=f"P265 {number}",
        rate=Decimal("0.0900"),
        is_gst_charged=True,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )
    account = Account.objects.filter(org=org, account_type="INCOME").first()
    if account is None:
        account = Account.objects.create(
            org=org,
            code="4999",
            name="P265 Fixture Revenue",
            account_type="INCOME",
        )
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description=f"P265 {number} line",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.0000"),
        tax_code=tax_code,
        tax_rate=Decimal("0.0900"),
        line_amount=Decimal("100.0000"),
        gst_amount=Decimal("9.0000"),
        total_amount=Decimal("109.0000"),
    )
    return doc


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name=f"P265 Buyer {org.id}",
    )


def _ledger_refs(org: Organisation, gst_return: GSTReturn) -> set[str]:
    from apps.peppol.models import InvoiceNowCoverageDocument

    return set(
        InvoiceNowCoverageDocument.objects.filter(
            org=org, gst_return=gst_return, is_manual=False
        ).values_list("document_ref", flat=True)
    )


class TestCoveragePeriodBasisP265:
    """N-08 — the ledger must mirror the return's own COALESCE basis."""

    def test_b1_tax_point_moved_into_the_period_appears(
        self, test_organisation: Organisation
    ) -> None:
        """The P179 scenario: issued BEFORE the period, payment moved
        the tax point INTO it — the F5 boxes carry the supply, so the
        ledger must carry the row (pre-P265 the issue_date filter
        excluded it: understated coverage)."""
        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P265-MOVED-IN",
            issue_date=date(2026, 9, 15),  # BEFORE the period
            tax_point_date=date(2026, 11, 20),  # IN the period
        )
        from apps.peppol.services.coverage_service import build_coverage_ledger

        build_coverage_ledger(test_organisation, ret)
        refs = _ledger_refs(test_organisation, ret)
        assert "INV-P265-MOVED-IN" in refs, (
            "P265 B1 RED: a document whose tax point moved into the "
            "period (issue_date before it) is MISSING from the ledger "
            "while the F5 boxes carry it — the ledger must mirror the "
            "computation's COALESCE(tax_point_date, document_date) "
            f"basis (ledger refs: {refs})"
        )

    def test_b2_issue_in_period_tax_point_outside_is_absent(
        self, test_organisation: Organisation
    ) -> None:
        """The inverse arm: issued IN the period but the tax point
        sits in a DIFFERENT period — the F5 boxes exclude it, so the
        ledger must exclude it too (pre-P265 the issue_date filter
        included it: overcounted coverage)."""
        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P265-OUTSIDE",
            issue_date=date(2026, 11, 1),  # IN the period
            tax_point_date=date(2027, 1, 15),  # OUTSIDE the period
        )
        from apps.peppol.services.coverage_service import build_coverage_ledger

        build_coverage_ledger(test_organisation, ret)
        refs = _ledger_refs(test_organisation, ret)
        assert "INV-P265-OUTSIDE" not in refs, (
            "P265 B2 RED: a document whose tax point sits OUTSIDE the "
            "period (issue_date inside it) appears in the ledger while "
            "the F5 boxes exclude it — the ledger must mirror the "
            "computation's own basis, not the issue date "
            f"(ledger refs: {refs})"
        )

    def test_b3_null_tax_point_keeps_issue_date_fallback(
        self, test_organisation: Organisation
    ) -> None:
        """The COALESCE control: no tax point at all — the issue date
        drives both the boxes and the ledger (the arm that already
        worked; pinned so the basis change never regresses it)."""
        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P265-NULL-TP",
            issue_date=date(2026, 11, 1),
            tax_point_date=None,
        )
        from apps.peppol.services.coverage_service import build_coverage_ledger

        build_coverage_ledger(test_organisation, ret)
        refs = _ledger_refs(test_organisation, ret)
        assert "INV-P265-NULL-TP" in refs, (
            "P265 B3 control: a NULL tax point must keep the "
            "issue-date fallback (the COALESCE arm) — the row belongs "
            f"in the ledger (ledger refs: {refs})"
        )

    def test_b4_the_row_keeps_its_own_document_date_provenance(
        self, test_organisation: Organisation
    ) -> None:
        """The membership key moves; the PROVENANCE does not: the
        row's document_date stays the document's own issue date
        (what the operator sees on the invoice), never the tax point
        that keyed its membership."""
        ret = _make_return(test_organisation)
        doc = _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P265-PROV",
            issue_date=date(2026, 9, 15),
            tax_point_date=date(2026, 11, 20),
        )
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            org=test_organisation,
            gst_return=ret,
            document_ref="INV-P265-PROV",
        )
        assert row.document_date == doc.issue_date, (
            "P265 B4: the row's document_date is the provenance field "
            "(the document's own issue date), never the membership "
            f"key (got {row.document_date}, want {doc.issue_date})"
        )
