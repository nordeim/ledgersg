"""P120 — the F5 FX-fallback disclosure (audit 2's H-02 / audit 1's L-02).

The 2026-12-07 independent audits caught the F5 computation reading
``SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))`` — an
unstamped (pre-P82 or direct-created) row silently falls back to the
TRANSACTION-currency column, so legacy FX history can misstate every
SGD statutory box with **no signal to the filer**. Audit 2's fix: "make
the fallback loud (count + surface)".

P120 lands the loud surface (backend, persistent):

- ``get_f5_box_amounts`` returns ``legacy_fallback_rows`` — the count
  of contributing rows whose base amount is missing (NULL/0) while the
  line amount is non-zero (the exact rows the transaction-currency
  COALESCE fallback reads);
- ``gst.return.legacy_fallback_rows`` stores it at compute (the detail
  serializer surfaces it — the filer sees it on every read);
- ``generate_f5`` logs a WARNING when the count fires (the operator
  channel).

The fallback ARITHMETIC is unchanged (disclosure-only — the exclusion/
gating legs are registered forward as data remediation).
"""

from __future__ import annotations

import logging
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn, InvoiceLine
from apps.gst.services import GSTCalculationService, GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation, TaxCode

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


def _stamped_sale(org, contact, tax_code, account, net, gst):
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15), due_date=date(2024, 2, 15),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"INV-P120S-{_hex()}", currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="stamped",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    return doc


def _legacy_unstamped_sale(org, contact, tax_code, account, net, gst):
    """A pre-P82 shape: base columns missing (0) — the COALESCE
    fallback reads the transaction-currency columns."""
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 20), due_date=date(2024, 2, 20),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"INV-P120L-{_hex()}", currency="USD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="legacy unstamped",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=Decimal("0"), base_gst_amount=Decimal("0"),
    )
    return doc


def _draft_return(org):
    return GSTReturn.objects.create(
        org=org, return_type="F5",
        period_start=date(2024, 1, 1), period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29), status="DRAFT",
    )


class TestFallbackDisclosureP120:
    def test_a_stamped_period_counts_zero(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["legacy_fallback_rows"] == 0, (
            "a fully-stamped period carries no fallback rows"
        )

    def test_a_legacy_unstamped_row_is_counted(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _legacy_unstamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["legacy_fallback_rows"] == 1, (
            "H-02: the row reading the transaction-currency fallback is "
            "COUNTED — the silent misstatement risk becomes a visible "
            "figure (audit 2: 'make the fallback loud')"
        )
        # the fallback ARITHMETIC is unchanged (disclosure-only)
        assert boxes["box1"] == "1000.00"

    def test_the_count_persists_on_the_computed_return(
        self, test_organisation, test_accounts, test_tax_codes, caplog
    ):
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _legacy_unstamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("500.00"), Decimal("45.00"),
        )
        ret = _draft_return(org)
        with caplog.at_level(logging.WARNING, logger="apps.gst"):
            computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.legacy_fallback_rows == 1, (
            "the count persists on the return row — the detail serializer "
            "surfaces it on every read"
        )
        assert any(
            "legacy fallback" in r.message.lower() and r.levelno == logging.WARNING
            for r in caplog.records
        ), "generate_f5 must WARN when a period rides fallback rows"

    def test_the_detail_serializer_surfaces_the_count(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _legacy_unstamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("500.00"), Decimal("45.00"),
        )
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        from apps.gst.serializers import GSTReturnDetailSerializer

        payload = GSTReturnDetailSerializer(computed).data
        assert int(payload["apportionment"]["legacy_fallback_rows"]) == 1, (
            "the F5 read surface carries the fallback count (the "
            "apportionment block — the partial-exemption workings' own "
            "disclosure surface)"
        )

    def test_the_schema_carries_the_column(self) -> None:
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "legacy_fallback_rows" in sql, (
            "gst.return must carry the legacy_fallback_rows column "
            "(the persistent disclosure surface)"
        )
        assert "ADD COLUMN IF NOT EXISTS legacy_fallback_rows" in sql, (
            "the idempotent upgrade path must exist for existing hosts "
            "(the §13 ladder re-runs it)"
        )
