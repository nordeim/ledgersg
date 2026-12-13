"""P95 — the FX precision + presentation pair (audit A07 + A06).

A07 (Medium, the audit's arithmetic executed live): ``create_entry``
quantises the line exchange rate through ``money()`` (4 dp) while the
document basis stamps carry the full 6-dp rate (NUMERIC(12,6)) — a JPY
1,000,000 line at 0.009123 books 9,100.00 in the GL while the document
base columns say 9,123.00: a S$23.00 divergence between the subledger
and the ledger.

A06 (High): the tax-invoice PDF renders ``TOTAL ({{ org.base_currency }})``
with ``{{ document.total_incl }}`` — the DOCUMENT-currency amount under
an always-SGD label — and never shows the SGD GST (IRAS requires the
GST amount in SGD on foreign-currency tax invoices).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.invoicing.services.document_service import DocumentService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation


@pytest.mark.django_db
def test_fx_line_rate_keeps_six_decimals(
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_user: AppUser,
    test_fiscal_period: FiscalPeriod,
) -> None:
    """RED for A07: the journal line's exchange_rate must keep the full
    6-dp resolution (NUMERIC(12,6)) — the money() 4-dp truncation loses
    up to S$23 per million on JPY-class rates."""
    entry = JournalService.create_entry(
        org_id=test_organisation.id,
        entry_date=date(2024, 1, 15),
        source_type="MANUAL",
        narration="JPY FX entry",
        # the explicit period — the auto-detection is order-dependent in
        # the full suite; the fixture's January period is what this
        # entry belongs to.
        fiscal_period_id=test_fiscal_period.id,
        user_id=test_user.id,
        lines=[
            {
                "account_id": test_accounts["1200"].id,
                "debit": Decimal("1000000.00"),
                "credit": 0,
                "currency": "JPY",
                "exchange_rate": Decimal("0.009123"),
            },
            {
                "account_id": test_accounts["4000"].id,
                "debit": 0,
                "credit": Decimal("1000000.00"),
                "currency": "JPY",
                "exchange_rate": Decimal("0.009123"),
            },
        ],
    )
    # the DEBIT line by number — .first() ordering is undefined and
    # intermittently returned the credit line (base_debit 0)
    line = entry.lines.get(line_number=1)
    assert line.exchange_rate == Decimal("0.009123"), (
        f"the line rate must keep 6-dp resolution — got {line.exchange_rate} "
        f"(the 4-dp money() truncation is the A07 finding)"
    )
    assert line.base_debit == Decimal("9123.0000"), (
        f"the GL base must equal 1,000,000 × 0.009123 = 9123.0000 — got "
        f"{line.base_debit} (the 4-dp rate books 9100.0000: the S$23 "
        f"subledger/ledger divergence the audit executed)"
    )


@pytest.mark.django_db
def test_rate_quantiser_exists_and_is_six_dp() -> None:
    """The 6-dp rate quantiser exists in decimal_utils (the A07 fix's
    own seam — rates are NUMERIC(12,6), not money (19,4))."""
    from common.decimal_utils import rate

    assert rate("0.0091234") == Decimal("0.009123"), "rate() must quantise to 6 dp"
    assert rate("1.3456789") == Decimal("1.345679"), "rate() must round HALF_UP at the 6th decimal"


class TestInvoicePdfFxPresentationP95:
    """RED for A06: the foreign-currency PDF must show the document
    currency + amount AND the SGD GST (+ the rate); the SGD invoice's
    rendering is unchanged."""

    @pytest.mark.django_db
    def test_usd_pdf_context_carries_sgd_gst_and_rate(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            currency="USD",
            exchange_rate=Decimal("1.350000"),
            base_subtotal=Decimal("1350.00"),
            base_total_gst=Decimal("121.50"),
            base_total_amount=Decimal("1471.50"),
        )
        context = DocumentService._get_pdf_context(test_organisation.id, invoice.id)
        # the template reads the base fields off the document itself
        # ({{ document.base_total_gst }} / {{ document.exchange_rate }})
        # — the context must carry the document and the org with the
        # stamped FX basis.
        assert context["document"].currency == "USD"
        assert context["document"].base_total_gst == Decimal("121.50")
        assert context["document"].exchange_rate == Decimal("1.350000")
        assert context["org"].base_currency == "SGD"
        # the template must render the SGD GST + the rate (A06)
        from pathlib import Path

        template = Path("apps/invoicing/templates/invoicing/invoice_pdf.html").read_text()
        assert "base_total_gst" in template or "GST in" in template, (
            "the PDF template must render the SGD GST amount for FX "
            "documents (IRAS: the GST amount in SGD)"
        )
        assert "exchange_rate" in template, (
            "the PDF template must show the exchange rate used (IRAS "
            "foreign-currency tax-invoice requirements)"
        )
        # the FX branch labels the total in the DOCUMENT currency; the
        # {% else %} branch keeps the base-currency label for SGD
        # documents (correct for them — audit A06 is about the mismatch)
        assert "TOTAL ({{ document.currency }})" in template, (
            "the FX branch must label the total in the DOCUMENT currency (audit A06)"
        )

    @pytest.mark.django_db
    def test_rendered_usd_pdf_shows_sgd_gst(self, test_organisation, test_accounts, test_user):
        """The rendered HTML itself: the document currency labels the
        total, and the SGD GST line exists (the rendered-content
        contract, not just the context)."""
        from django.template.loader import render_to_string

        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            currency="USD",
            exchange_rate=Decimal("1.350000"),
            base_subtotal=Decimal("1350.00"),
            base_total_gst=Decimal("121.50"),
            base_total_amount=Decimal("1471.50"),
        )
        context = DocumentService._get_pdf_context(test_organisation.id, invoice.id)
        html = render_to_string("invoicing/invoice_pdf.html", context)
        assert "TOTAL (USD)" in html, (
            "the total line must carry the DOCUMENT currency for FX "
            "documents (audit A06: 'TOTAL (SGD) 10,000.00' on a USD "
            "invoice is a misstated legal document)"
        )
        assert "121.50" in html, "the SGD GST (base_total_gst) must be rendered on the FX PDF"
        assert "1.350000" in html or "1.35" in html, (
            "the exchange rate used must be rendered on the FX PDF"
        )
