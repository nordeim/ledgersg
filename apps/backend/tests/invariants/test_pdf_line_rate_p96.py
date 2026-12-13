"""P96 — the per-line GST rate on the tax-invoice PDF (audit A16).

The audit (Reg 11 content): a mixed-rate invoice must show WHICH
supplies carry WHICH treatment. The line table renders the tax code
(``{{ line.tax_code.code }}``) but never the RATE — an SR line and a
future rate-change era are indistinguishable on paper.

The fix (T5): the Tax cell renders the code AND the rate
(``SR (9%)`` / ``ZR (0%)``), and the line table gains the per-line GST
amount column.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.invoicing.services.document_service import DocumentService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, FiscalPeriod, Organisation, TaxCode


class TestInvoicePdfLineRate:
    @pytest.mark.django_db
    def test_mixed_rate_lines_render_code_and_rate(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(test_organisation, contact, issue_date=date(2024, 6, 1))
        DocumentService.add_line(
            org_id=test_organisation.id,
            document_id=invoice.id,
            account_id=test_accounts["4000"].id,
            description="Standard-rated consulting",
            quantity=Decimal("1"),
            unit_price=Decimal("1000.00"),
            tax_code_id=test_tax_codes["SR"].id,
        )
        DocumentService.add_line(
            org_id=test_organisation.id,
            document_id=invoice.id,
            account_id=test_accounts["4000"].id,
            description="Zero-rated export",
            quantity=Decimal("1"),
            unit_price=Decimal("500.00"),
            tax_code_id=test_tax_codes["ZR"].id,
        )

        context = DocumentService._get_pdf_context(test_organisation.id, invoice.id)
        # the display-rate property (the template's source; the unit pin
        # the dead-contract gate also reads)
        sr_line = invoice.lines.order_by("line_number").first()
        assert sr_line.tax_rate_pct == "9", "the SR line renders 9%"
        zr_line = invoice.lines.order_by("line_number").last()
        assert zr_line.tax_rate_pct == "0", "the ZR line renders 0%"

        rendered = _render(context)

        assert "SR (9%)" in rendered, (
            "the tax-invoice line must show the code AND the rate — "
            "Reg 11 mixed-rate content (got the bare code instead)"
        )
        assert "ZR (0%)" in rendered, "the zero-rated line must carry its treatment visibly"
        # the per-line GST amount column (the mixed-rate evidence)
        assert "90.00" in rendered, "the SR line's GST amount must render per line"

    @pytest.mark.django_db
    def test_the_line_table_gains_a_gst_amount_column(self) -> None:
        from pathlib import Path

        template = Path("apps/invoicing/templates/invoicing/invoice_pdf.html").read_text()
        assert "gst_amount" in template, (
            "the line table must render the per-line GST amount "
            "(the Reg 11 mixed-rate evidence column)"
        )


def _render(context) -> str:
    from django.template.loader import render_to_string

    return render_to_string("invoicing/invoice_pdf.html", context)
