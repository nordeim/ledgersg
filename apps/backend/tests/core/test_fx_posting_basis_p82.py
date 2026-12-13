"""P82/CORE — the FX posting-basis suite (audit report 2's F-04).

The verified finding: foreign-currency documents post unconverted —
``journal_service.post_invoice`` aggregates the document's TRANSACTION
amounts and posts journal lines with no currency / exchange_rate /
base_* (the DB columns exist, default 0, and are never written); the
``core.exchange_rate`` table (the documented IRAS rate store) has ZERO
service consumers; payments hardcode ``fx_gain_loss=0.0000``. A USD
invoice in an SGD org mixes currencies in the trial balance.

The P82 contract (the schema's own documented design — base_* is "for
reporting", SGD is the platform base):

- **T1 — rate resolution** (``ExchangeRateService.resolve_rate``): the
  rate table's first consumer. SGD → 1.0 by definition; foreign → the
  latest row at-or-before the date (the IRAS "consistent rate source
  per invoice date" doctrine); NO rate → a typed ValidationError
  (fail-closed — a foreign document must NEVER post at a silent 1.0).
- **T2 — the document posting basis**: ``post_invoice`` resolves the
  rate at the document date, stamps the document's exchange_rate +
  base_* totals + each line's base_* amounts, and posts every journal
  line with currency / exchange_rate / base_debit / base_credit; the
  entry BALANCES in base currency (the double-entry invariant, in both
  dimensions).
- **T5 — the fail-closed gate**: a foreign document with no resolvable
  rate raises a typed ValidationError naming the currency + date.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from apps.core.models import ExchangeRate
from common.decimal_utils import money

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _rate_row(org, currency: str, d: date, rate: str) -> None:
    ExchangeRate.objects.create(
        org=org,
        currency_code=currency,
        rate_date=d,
        rate=Decimal(rate),
        source="manual",
    )


class TestRateResolution:
    """T1: the rate table's first consumer."""

    def test_sgd_is_one_by_definition(self, test_organisation) -> None:
        """SGD is the platform base — no rate row needed, rate = 1."""
        from apps.core.services.exchange_rate_service import ExchangeRateService

        rate = ExchangeRateService.resolve_rate(str(test_organisation.id), "SGD", date(2024, 1, 15))
        assert rate == Decimal("1.000000")

    def test_exact_date_hit(self, test_organisation) -> None:
        from apps.core.services.exchange_rate_service import ExchangeRateService

        _rate_row(test_organisation, "USD", date(2024, 1, 15), "1.350000")
        rate = ExchangeRateService.resolve_rate(str(test_organisation.id), "USD", date(2024, 1, 15))
        assert rate == Decimal("1.350000")

    def test_at_or_before_fallback(self, test_organisation) -> None:
        """No row on the exact date → the LATEST row at-or-before (the
        IRAS consistent-source doctrine — a weekend invoice uses
        Friday's rate, never a silent 1.0)."""
        from apps.core.services.exchange_rate_service import ExchangeRateService

        _rate_row(test_organisation, "USD", date(2024, 1, 12), "1.348000")
        _rate_row(test_organisation, "USD", date(2024, 1, 15), "1.350000")
        rate = ExchangeRateService.resolve_rate(str(test_organisation.id), "USD", date(2024, 1, 17))
        assert rate == Decimal("1.350000"), "the latest at-or-before row wins"

    def test_no_rate_fails_closed(self, test_organisation) -> None:
        """A foreign currency with no rate row raises a typed
        ValidationError naming the currency — NEVER a silent 1.0 (the
        pre-P82 behaviour that mixed currencies in the TB)."""
        from apps.core.services.exchange_rate_service import ExchangeRateService
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as exc_info:
            ExchangeRateService.resolve_rate(str(test_organisation.id), "EUR", date(2024, 1, 15))
        assert "EUR" in str(exc_info.value)

    def test_rate_is_org_scoped(self, test_organisation) -> None:
        """Another org's rate rows are invisible (RLS-scoped lookup)."""
        from apps.core.models import Organisation
        from apps.core.services.exchange_rate_service import ExchangeRateService
        from common.exceptions import ValidationError

        other = Organisation.objects.create(name="P82-Other-Org")
        _rate_row(other, "USD", date(2024, 1, 15), "9.999999")
        with pytest.raises(ValidationError):
            ExchangeRateService.resolve_rate(str(test_organisation.id), "USD", date(2024, 1, 15))

    def test_future_rows_are_not_used(self, test_organisation) -> None:
        """A rate dated AFTER the document date is not a fallback (a
        future rate is not a posting rate)."""
        from apps.core.services.exchange_rate_service import ExchangeRateService
        from common.exceptions import ValidationError

        _rate_row(test_organisation, "USD", date(2024, 1, 20), "1.400000")
        with pytest.raises(ValidationError):
            ExchangeRateService.resolve_rate(str(test_organisation.id), "USD", date(2024, 1, 15))


class TestDocumentPostingBasis:
    """T2: the foreign-currency document posts a truthful base."""

    def _fx_invoice(self, org, contact, account, tax_code):
        """The proven integration-suite shape (tax_code required by the
        document_line DDL), carrying the document's TRANSACTION currency."""
        from apps.core.models import InvoiceDocument, InvoiceLine

        doc = InvoiceDocument.objects.create(
            org=org,
            document_type="SALES_INVOICE",
            document_number=f"DRAFT-{uuid4().hex[:12]}",
            status="DRAFT",
            contact=contact,
            currency="USD",
            issue_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            total_excl=Decimal("100.00"),
            gst_total=Decimal("0.00"),
            total_incl=Decimal("100.00"),
        )
        InvoiceLine.objects.create(
            org=org,
            document=doc,
            line_number=1,
            description="P82 FX consulting",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("100.00"),
            tax_code=tax_code,
            tax_rate=Decimal("0.09"),
            line_amount=Decimal("100.0000"),
            gst_amount=Decimal("0.0000"),
            total_amount=Decimal("100.0000"),
        )
        return doc

    def test_usd_invoice_posts_converted_lines(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A USD invoice at a resolved rate of 1.35 posts journal lines
        carrying currency=USD, exchange_rate=1.35, and base amounts =
        transaction x rate; the entry balances in BOTH dimensions."""
        from apps.core.models import Contact
        from apps.core.services.exchange_rate_service import ExchangeRateService  # noqa: F401
        from apps.journal.services.journal_service import JournalService

        _rate_row(test_organisation, "USD", date(2024, 1, 15), "1.350000")
        contact = Contact.objects.create(
            org=test_organisation,
            name="P82 FX Buyer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        account = test_accounts["4000"]
        assert account, "the fixture chart must carry the 4000 revenue account"

        doc = self._fx_invoice(test_organisation, contact, account, test_tax_codes["SR"])
        from tests.conftest import issue_test_document

        issue_test_document(doc)

        entry = JournalService.post_invoice(str(test_organisation.id), doc, user_id=test_user.id)

        lines = list(entry.lines.all())
        assert lines, "the entry must carry lines"

        for line in lines:
            assert line.currency == "USD"
            assert line.exchange_rate == Decimal("1.350000")
            assert line.base_debit == money(line.debit * Decimal("1.35")), (
                "base_debit = debit x rate"
            )
            assert line.base_credit == money(line.credit * Decimal("1.35")), (
                "base_credit = credit x rate"
            )

        total_base_debit = sum(ln.base_debit for ln in lines)
        total_base_credit = sum(ln.base_credit for ln in lines)
        assert total_base_debit == total_base_credit, (
            "the entry must balance in the BASE dimension too "
            "(the double-entry invariant, both dimensions)"
        )

    def test_document_base_totals_stamped(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The document's own base_* columns are stamped at posting
        (pre-P82: DEFAULT 0, never written)."""
        from apps.core.models import Account, Contact, InvoiceDocument
        from apps.journal.services.journal_service import JournalService

        _rate_row(test_organisation, "USD", date(2024, 1, 15), "1.350000")
        contact = Contact.objects.create(
            org=test_organisation,
            name="P82 FX Buyer 2",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        account = Account.objects.filter(
            org=test_organisation,
            is_header=False,
            is_active=True,
            account_type__in=("REVENUE", "INCOME"),
        ).first()

        doc = self._fx_invoice(test_organisation, contact, account, test_tax_codes["SR"])
        from tests.conftest import issue_test_document

        issue_test_document(doc)

        JournalService.post_invoice(str(test_organisation.id), doc, user_id=test_user.id)

        stamped = InvoiceDocument.objects.get(id=doc.id)
        assert stamped.exchange_rate == Decimal("1.350000")
        assert stamped.base_total_amount == money(Decimal("100.0000") * Decimal("1.35")), (
            "base_total_amount = total_incl x rate"
        )

    def test_sgd_invoice_is_unchanged(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The SGD path (every substrate document, the 1306-baseline
        inertness): rate 1.0, base == transaction — byte-identical
        postings to the pre-P82 behaviour."""
        from apps.core.models import Account, Contact
        from apps.journal.services.journal_service import JournalService

        contact = Contact.objects.create(
            org=test_organisation,
            name="P82 SGD Buyer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        account = Account.objects.filter(
            org=test_organisation,
            is_header=False,
            is_active=True,
            account_type__in=("REVENUE", "INCOME"),
        ).first()

        doc = self._fx_invoice(test_organisation, contact, account, test_tax_codes["SR"])
        doc.currency = "SGD"
        # P100/A18: the legal number lands WITH the approval — one atomic
        # save (an intermediate DRAFT+legal-number save would violate the
        # allocation CHECK).

        doc.document_number = "P82-SGD-001"
        doc.status = "APPROVED"
        doc.save(update_fields=["status", "document_number"])

        entry = JournalService.post_invoice(str(test_organisation.id), doc, user_id=test_user.id)
        for line in entry.lines.all():
            assert line.currency == "SGD"
            assert line.exchange_rate == Decimal("1.000000")
            assert line.base_debit == line.debit
            assert line.base_credit == line.credit

    def test_foreign_document_without_rate_fails_closed(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """T5: a USD document with NO rate row raises the typed
        ValidationError naming the currency and date — the posting is
        refused, never silently converted at 1.0."""
        from apps.core.models import Account, Contact
        from apps.journal.services.journal_service import JournalService
        from common.exceptions import ValidationError

        contact = Contact.objects.create(
            org=test_organisation,
            name="P82 NoRate Buyer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        account = Account.objects.filter(
            org=test_organisation,
            is_header=False,
            is_active=True,
            account_type__in=("REVENUE", "INCOME"),
        ).first()

        doc = self._fx_invoice(test_organisation, contact, account, test_tax_codes["SR"])
        from tests.conftest import issue_test_document

        issue_test_document(doc)

        with pytest.raises(ValidationError) as exc_info:
            JournalService.post_invoice(str(test_organisation.id), doc, user_id=test_user.id)
        assert "USD" in str(exc_info.value)
        assert "2024-01-15" in str(exc_info.value), (
            "the error names the missing rate's date (the operator's "
            "actionable fix: seed a rate at-or-before that date)"
        )
