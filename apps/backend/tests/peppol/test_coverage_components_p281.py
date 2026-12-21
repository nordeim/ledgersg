"""P281 — the component composition (report 2's LSG26-M03 FIRST fix
shape; ``docs/REMEDIATION_PLAN_2026-12-20_P281.md`` §1).

P280 landed the marker (``MIXED_REVIEW_REQUIRED`` — the honest
verdict, the position's exclusion bucket); this wave lands the
deeper rung: the per-family amounts persisted at the coverage row
(``component_{sr,zr,es,os}_{net,gst}`` — NULL = the family absent),
derived by the SAME identity-driven scan, riding the build's own
desired/diff/bulk machinery. A MIXED row now carries its full
composition for the operator's resolution — the evidence is no
longer lost.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from apps.core.models.gst_return import GSTReturn

if TYPE_CHECKING:
    from apps.core.models import Organisation
from apps.peppol.services.coverage_service import (
    _component_amounts,
    build_coverage_ledger,
    coverage_position,
)

pytestmark = pytest.mark.django_db


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P281-C Contact",
        uen=f"2026P281{(org.uen or '')[-4:]}",
    )


def _account(org: Organisation) -> Any:
    from apps.core.models import Account

    existing = Account.objects.filter(org=org).first()
    if existing is not None:
        return existing
    return Account.objects.create(
        org=org,
        code="4700",
        name="P281 Fixture Account",
        account_type="INCOME",
    )


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
    )


def _make_document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    net: Decimal = Decimal("100.0000"),
    gst: Decimal = Decimal("0"),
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
    net: Decimal = Decimal("100.0000"),
    line_number: int = 1,
) -> None:
    from apps.core.models import InvoiceLine, TaxCode

    tax_code = TaxCode.objects.create(
        org=org,
        code=f"{code}-P281-{line_number}",
        name=f"P281 code {code} {line_number}",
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
        description=f"P281 line {code}",
        account=account,
        quantity=Decimal("1"),
        unit_price=net,
        tax_code=tax_code,
        tax_rate=rate,
        line_amount=net,
        gst_amount=gst_amount,
        total_amount=net + gst_amount,
    )


class TestTheComponentDerivation:
    """The identity scan's per-family sums — the SAME dispatch
    _supply_type uses, returning the amounts (never a verdict
    alone)."""

    def test_a1_the_mixed_document_carries_both_families(
        self, test_organisation: Any
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A1",
            net=Decimal("200.0000"),
            gst=Decimal("9.0000"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.0900"), charged=True,
            net=Decimal("100.0000"), line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True,
            net=Decimal("100.0000"), line_number=2,
        )
        components = _component_amounts(doc)
        assert set(components) == {"SR", "ZR"}
        assert components["SR"] == (
            Decimal("100.0000"), Decimal("9.0000")
        )
        assert components["ZR"] == (
            Decimal("100.0000"), Decimal("0.0000")
        )

    def test_a2_the_pure_sr_document_carries_its_single_component(
        self, test_organisation: Any
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A2",
            gst=Decimal("9.0000"),
        )
        _add_line(
            test_organisation, doc, _account(test_organisation),
            code="SR", rate=Decimal("0.0900"), charged=True,
        )
        components = _component_amounts(doc)
        assert set(components) == {"SR"}
        assert components["SR"] == (
            Decimal("100.0000"), Decimal("9.0000")
        )

    def test_a3_the_aggregate_only_document_carries_the_sr_component(
        self, test_organisation: Any
    ) -> None:
        """Positive GST with NO line evidence: the charged GST is
        the SR component's own evidence (the P280 doctrine — the
        composition agrees with the verdict by construction)."""
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A3",
            net=Decimal("150.0000"),
            gst=Decimal("13.5000"),
        )
        components = _component_amounts(doc)
        assert set(components) == {"SR"}
        assert components["SR"] == (
            Decimal("150.0000"), Decimal("13.5000")
        )

    def test_a4_the_absent_evidence_carries_no_components(
        self, test_organisation: Any
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A4",
        )
        assert _component_amounts(doc) == {}


class TestTheBuildWritesTheComposition:
    """The eight columns ride the build's own desired/diff/bulk
    machinery — the row carries its composition for the operator's
    resolution."""

    def _build_and_get(
        self, org: Organisation, ret: GSTReturn, ref: str
    ) -> Any:
        from apps.peppol.models import InvoiceNowCoverageDocument

        build_coverage_ledger(org, ret)
        return InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref=ref
        )

    def test_a5_the_mixed_row_persists_the_composition(
        self, test_organisation: Any
    ) -> None:
        ret = _make_return(test_organisation)
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A5",
            net=Decimal("200.0000"),
            gst=Decimal("9.0000"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.0900"), charged=True,
            line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True,
            line_number=2,
        )
        row = self._build_and_get(test_organisation, ret, "INV-P281-A5")
        assert row.supply_type == "MIXED_REVIEW_REQUIRED"
        assert row.component_sr_net == Decimal("100.0000")
        assert row.component_sr_gst == Decimal("9.0000")
        assert row.component_zr_net == Decimal("100.0000")
        assert row.component_zr_gst == Decimal("0.0000")
        assert row.component_es_net is None
        assert row.component_os_gst is None

    def test_a6_the_position_exposes_the_components_list(
        self, test_organisation: Any
    ) -> None:
        ret = _make_return(test_organisation)
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A6",
            net=Decimal("200.0000"),
            gst=Decimal("9.0000"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.0900"), charged=True,
            line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True,
            line_number=2,
        )
        build_coverage_ledger(test_organisation, ret)
        position = coverage_position(
            org=test_organisation, gst_return=ret
        )
        row = next(
            r for r in position["rows"]
            if r["document_ref"] == "INV-P281-A6"
        )
        assert row["components"] == [
            {
                "family": "SR",
                "net": "100.0000",
                "gst": "9.0000",
            },
            {
                "family": "ZR",
                "net": "100.0000",
                "gst": "0.0000",
            },
        ]

    def test_a7_the_manual_row_carries_no_components(
        self, test_organisation: Any
    ) -> None:
        """The composition is a BUILD artifact: the operator's
        declaration is a whole-document verdict (the P264/A04
        ownership doctrine — the build never touches a manual row)."""
        from apps.peppol.models import InvoiceNowCoverageDocument

        ret = _make_return(test_organisation)
        InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P281-A7",
            document_date=date(2026, 1, 15),
            counterparty_name="P281 Manual Co",
            supply_type="STANDARD_RATED",
            net_amount="100.0000",
            gst_amount="9.0000",
            deadline=date(2026, 1, 31),
            is_manual=True,
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="INV-P281-A7"
        )
        assert row.is_manual is True
        assert row.component_sr_net is None
        assert row.component_zr_net is None

    def test_a8_the_rebuild_keeps_the_composition_fresh(
        self, test_organisation: Any
    ) -> None:
        """A ZR line added to a pure SR document re-materialises the
        row: the composition AND the MIXED verdict (the P270
        content-comparison drift — the changed fields include the
        components)."""
        from apps.core.models import InvoiceLine
        from apps.peppol.models import InvoiceNowCoverageDocument

        ret = _make_return(test_organisation)
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P281-A8",
            net=Decimal("200.0000"),
            gst=Decimal("9.0000"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.0900"), charged=True,
            line_number=1,
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            gst_return=ret, document_ref="INV-P281-A8"
        )
        assert row.supply_type == "STANDARD_RATED"
        assert row.component_zr_net is None

        # the ZR line lands — the rebuild re-materialises
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True,
            line_number=2,
        )
        build_coverage_ledger(test_organisation, ret)
        row.refresh_from_db()
        assert row.supply_type == "MIXED_REVIEW_REQUIRED"
        assert row.component_zr_net == Decimal("100.0000")
        assert InvoiceLine.objects.filter(document=doc).count() == 2
