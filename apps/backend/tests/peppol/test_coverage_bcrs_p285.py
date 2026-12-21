"""P285 Wave B3 — the BCRS deposit pass-through (reports 4 F-H06,
6 M02; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

The audits' verified find: an ordinary SR invoice carrying a BCRS
(Beverage Container Recovery Scheme) deposit line — ``is_bcrs_deposit``
with the OS code, GST-exempt by statute — classified
``MIXED_REVIEW_REQUIRED`` because ``_component_amounts`` scanned the
deposit line as an OUT_OF_SCOPE component. The F5 engine's own
exclusion (``calculation_service`` — a BCRS deposit is a GST-exempt
pass-through, never a supply family) never rode the coverage seam.
The fix mirrors it: the deposit line skips the component scan; a
deposit-only document reads OUT_OF_SCOPE (the pass-through, never a
confident supply label); a genuinely mixed document keeps its review
verdict.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover — the annotation-only imports
    from apps.core.models import Organisation

import pytest

from apps.peppol.services.coverage_service import (
    _component_amounts,
    _supply_type,
)

pytestmark = pytest.mark.django_db


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P285-B3 Contact",
        uen=f"2026P285{(org.uen or '')[-4:]}",
    )


def _account(org: Organisation) -> Any:
    from apps.core.models import Account

    existing = Account.objects.filter(org=org).first()
    if existing is not None:
        return existing
    return Account.objects.create(
        org=org,
        code="4700",
        name="P285 B3 Fixture Account",
        account_type="INCOME",
    )


def _make_document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    net: Decimal,
    gst: Decimal,
) -> Any:
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=date(2026, 1, 15),
        due_date=date(2026, 1, 31),
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        supply_class="STANDARD",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        amount_paid=Decimal("0"),
        status="SENT",
    )


def _add_line(
    org: Organisation,
    doc: Any,
    account: Any,
    *,
    code: str,
    rate: Decimal,
    charged: bool,
    net: Decimal,
    line_number: int,
    is_bcrs_deposit: bool = False,
) -> None:
    from apps.core.models import InvoiceLine, TaxCode

    tax_code = TaxCode.objects.create(
        org=org,
        code=f"{code}-P285-{line_number}",
        name=f"P285 code {code} {line_number}",
        rate=rate,
        is_gst_charged=charged,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )
    gst_amount = (net * rate).quantize(Decimal("0.0001"))
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=line_number,
        description=f"P285 line {code}",
        account=account,
        quantity=Decimal("1"),
        unit_price=net,
        tax_code=tax_code,
        tax_rate=rate,
        line_amount=net,
        gst_amount=gst_amount,
        total_amount=net + gst_amount,
        is_bcrs_deposit=is_bcrs_deposit,
    )


class TestTheBcrsDepositPassThroughP285:
    def test_b3a_sr_with_a_bcrs_deposit_reads_standard_rated(
        self, test_organisation: Organisation
    ) -> None:
        """The audits' exact exhibit: an ordinary SR invoice with a
        BCRS deposit line — MIXED_REVIEW_REQUIRED was the finding;
        STANDARD_RATED is the honest verdict (the deposit is a
        GST-exempt pass-through, the F5 engine's own exclusion)."""
        contact = _contact(test_organisation)
        account = _account(test_organisation)
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-P285-B3A",
            net=Decimal("150.0000"),
            gst=Decimal("9.0000"),
        )
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.09"), charged=True,
            net=Decimal("100.0000"), line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="OS", rate=Decimal("0"), charged=False,
            net=Decimal("50.0000"), line_number=2,
            is_bcrs_deposit=True,
        )
        assert _supply_type(doc) == "STANDARD_RATED", (
            "P285 B3a RED: an SR invoice with a BCRS deposit reads "
            f"{_supply_type(doc)} — the deposit line must skip the "
            "component scan (reports 4 F-H06 / 6 M02)"
        )
        components = _component_amounts(doc)
        assert set(components) == {"SR"}, (
            "the deposit line contributes no component family"
        )

    def test_b3b_zr_with_a_bcrs_deposit_reads_zero_rated(
        self, test_organisation: Organisation
    ) -> None:
        contact = _contact(test_organisation)
        account = _account(test_organisation)
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-P285-B3B",
            net=Decimal("150.0000"),
            gst=Decimal("0"),
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0"), charged=True,
            net=Decimal("120.0000"), line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="OS", rate=Decimal("0"), charged=False,
            net=Decimal("30.0000"), line_number=2,
            is_bcrs_deposit=True,
        )
        assert _supply_type(doc) == "ZERO_RATED"
        assert set(_component_amounts(doc)) == {"ZR"}

    def test_b3c_a_deposit_only_document_reads_out_of_scope(
        self, test_organisation: Organisation
    ) -> None:
        """The pass-through's own document: nothing but deposits —
        OUT_OF_SCOPE (never a confident supply label, never the
        unknown-review marker over a statutory exemption)."""
        contact = _contact(test_organisation)
        account = _account(test_organisation)
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-P285-B3C",
            net=Decimal("50.0000"),
            gst=Decimal("0"),
        )
        _add_line(
            test_organisation, doc, account,
            code="OS", rate=Decimal("0"), charged=False,
            net=Decimal("50.0000"), line_number=1,
            is_bcrs_deposit=True,
        )
        assert _supply_type(doc) == "OUT_OF_SCOPE", (
            "a deposit-only document is the statutory pass-through — "
            "OUT_OF_SCOPE, not a review marker"
        )

    def test_b3d_a_genuinely_mixed_document_keeps_the_review_verdict(
        self, test_organisation: Organisation
    ) -> None:
        """The no-regression arm: SR + ZR without any deposit still
        reads MIXED_REVIEW_REQUIRED (the P280 doctrine untouched)."""
        contact = _contact(test_organisation)
        account = _account(test_organisation)
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-P285-B3D",
            net=Decimal("200.0000"),
            gst=Decimal("9.0000"),
        )
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.09"), charged=True,
            net=Decimal("100.0000"), line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0"), charged=True,
            net=Decimal("100.0000"), line_number=2,
        )
        assert _supply_type(doc) == "MIXED_REVIEW_REQUIRED"
