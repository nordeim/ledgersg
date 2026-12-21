"""P257 Wave C — the coverage ledger's supply-type classification
(report 1's supply-type row, the P256 plan's REGISTERED follow-on).

**Validated at source:** `_supply_type(net_gst)` classified any
zero-tax document as ``ZERO_RATED`` regardless of the document's own
tax treatment — an EXEMPT (ES) or out-of-scope supply collapses into
the zero-rated label (report 1 line 165 names it: "`_supply_type`
maps `ES`/`OS`/`RS` documents to `ZERO_RATED`").

The fix: a document-level read — the document's own lines' tax codes
map to the IRAS coverage vocabulary (the quartet), with the honest
amount fallback when no line carries a tax code. The mapping:

- a line whose tax code charges GST (is_gst_charged, rate > 0) →
  ``STANDARD_RATED``;
- a line whose tax code is EXEMPT (rate 0, not gst charged, the
  ES-class family) → ``EXEMPT``;
- the supply_class OVR family (IMPORTED_SERVICE / IMPORTED_LVG /
  REMOTE_SERVICE / LVG) → ``ZERO_RATED`` (the OVR quartet is the
  IRAS "out of scope for GST but reported" family);
- a zero-tax document with no tax-code evidence → the honest
  ``ZERO_RATED`` fallback (no invented classification — the audits'
  own recommendation order: never guess);
- a taxed document → ``STANDARD_RATED`` (unchanged).

Rows:
- c1  an EXEMPT-class document (the ES tax-code family) reads
      ``EXEMPT`` — not the pre-fix ``ZERO_RATED`` collapse.
- c2  an OVR-family document (supply_class LVG) reads
      ``ZERO_RATED`` — the correct label for that family.
- c3  a STANDARD document with a GST-charging line reads
      ``STANDARD_RATED`` (unchanged shape).
- c4  a zero-tax document with NO line tax-code evidence keeps the
      honest ``ZERO_RATED`` fallback (never an invented label).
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
    )


def _make_document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    supply_class: str = "STANDARD",
    gst: Decimal = Decimal("0"),
    with_exempt_line: bool = False,
) -> Any:
    from apps.core.models import InvoiceDocument

    doc = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=date(2026, 11, 1),
        due_date=date(2026, 12, 1),
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        supply_class=supply_class,
        total_excl=Decimal("100.0000"),
        gst_total=gst,
        total_incl=Decimal("100.0000") + gst,
        amount_paid=Decimal("0"),
        status="SENT",
    )
    if with_exempt_line:
        from apps.core.models import InvoiceLine, TaxCode

        tax_code = TaxCode.objects.create(
            org=org,
            code="ES",
            name="Exempt supply",
            rate=Decimal("0.0000"),
            is_gst_charged=False,
            is_input=False,
            is_output=True,
            effective_from=date(2026, 1, 1),
        )
        # the line needs an account (the FK is required): reuse the
        # org's first revenue account or mint one
        from apps.core.models import Account

        account = Account.objects.filter(org=org).first()
        if account is None:
            account = Account.objects.create(
                org=org,
                code="4999",
                name="P257 Fixture Account",
                account_type="INCOME",
            )
        InvoiceLine.objects.create(
            org=org,
            document=doc,
            line_number=1,
            description="P257 exempt line",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("100.0000"),
            tax_code=tax_code,
            tax_rate=Decimal("0.0000"),
            line_amount=Decimal("100.0000"),
            gst_amount=Decimal("0"),
            total_amount=Decimal("100.0000"),
        )
    return doc


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P257-C Contact",
        uen="2026P257CX",
    )


class TestSupplyTypeClassificationP257:
    """The quartet vocabulary at the document level."""

    def test_c1_exempt_class_document_reads_exempt(self, test_organisation: Any) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(test_organisation)
        _make_document(
            test_organisation,
            contact,
            number="C1-EXEMPT",
            gst=Decimal("0"),  # zero-tax — the pre-fix collapse class
            with_exempt_line=True,
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="C1-EXEMPT"
        )
        assert row.supply_type == "EXEMPT", (
            f"P257 c1: the ES (exempt) tax-code document must read "
            f"EXEMPT — the pre-fix shape collapsed every zero-tax "
            f"document to ZERO_RATED; got {row.supply_type}"
        )

    def test_c2_ovr_family_document_reads_zero_rated(self, test_organisation: Any) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(test_organisation)
        _make_document(
            test_organisation,
            contact,
            number="C2-LVG",
            supply_class="LVG",  # the OVR B2C family
            gst=Decimal("0"),
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="C2-LVG"
        )
        assert row.supply_type == "ZERO_RATED", (
            f"P257 c2: the OVR-family document reads ZERO_RATED (the "
            f"out-of-scope-but-reported family's correct label); got "
            f"{row.supply_type}"
        )

    def test_c3_standard_document_reads_standard_rated(self, test_organisation: Any) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(test_organisation)
        _make_document(
            test_organisation,
            contact,
            number="C3-STD",
            gst=Decimal("9"),  # a taxed document
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="C3-STD"
        )
        assert row.supply_type == "STANDARD_RATED", (
            f"P257 c3: the taxed document reads STANDARD_RATED "
            f"(unchanged shape); got {row.supply_type}"
        )

    def test_c4_zero_tax_without_evidence_keeps_the_fallback(self, test_organisation: Any) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(test_organisation)
        _make_document(
            test_organisation,
            contact,
            number="C4-NOLINE",
            gst=Decimal("0"),  # zero-tax, no line evidence at all
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="C4-NOLINE"
        )
        # P280 (R2's LSG26-M03) re-aim: the audit found the P257-era
        # ZERO_RATED fallback WAS the invented label — absent evidence
        # now reads the explicit UNKNOWN_REVIEW_REQUIRED marker (the
        # position excludes it from the compliant/overdue
        # denominators until the evidence is resolved)
        assert row.supply_type == "UNKNOWN_REVIEW_REQUIRED", (
            f"P257 c4 (re-aimed at P280): a zero-tax document with NO "
            f"line tax-code evidence carries the explicit unknown "
            f"(never an invented zero-rated assertion); "
            f"got {row.supply_type}"
        )
