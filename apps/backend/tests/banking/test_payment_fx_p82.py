"""P82/BANKING — the payment FX recognition suite (audit F-04's payment seam).

The verified finding: ``payment_service`` computes ``base_amount`` at
the payment-date rate correctly, but hardcodes ``fx_gain_loss=0.0000``
— a foreign-currency payment allocated against a foreign-currency
invoice settles the AR leg at the payment rate while the invoice was
BOOKED at the invoice-date rate, and the realized difference vanishes
(pre-P82: the two bases silently disagreed).

The P82 contract (the realized-gain/loss doctrine):

- The AR/AP subledger leg settles at the INVOICE's booked base (the
  document's stamped ``exchange_rate`` — the P82 document seam).
- The cash leg settles at the PAYMENT's rate (the bank's actual rate —
  the correct source for money that moved).
- The difference is REALIZED and lands in ``payment.fx_gain_loss`` +
  posts to the seeded FX accounts (7500 Foreign Exchange Gain / 8100
  Foreign Exchange Loss) as a third balancing leg of the recognition
  entry.
- Same rate → 0, untouched (the 1306-baseline SGD inertness).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import ExchangeRate
from common.decimal_utils import money

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _ensure_payment_sequences(org) -> None:
    """The conftest chart creates document sequences for the invoicing
    types only; the payment numbering needs its own rows."""
    from apps.core.models import DocumentSequence

    for doc_type, prefix in (
        ("PAYMENT_RECEIVED", "RCV-"),
        ("PAYMENT_MADE", "PAY-"),
    ):
        if not DocumentSequence.objects.filter(org=org, document_type=doc_type).exists():
            DocumentSequence.objects.create(
                org=org,
                document_type=doc_type,
                prefix=prefix,
                next_number=1,
                padding=5,
            )


def _rate_row(org, currency: str, d: date, rate: str) -> None:
    ExchangeRate.objects.create(
        org=org,
        currency_code=currency,
        rate_date=d,
        rate=Decimal(rate),
        source="manual",
    )


def _usd_invoice(org, contact, account, tax_code, rate_row_date, rate, user_id):
    """A posted USD invoice (the P82 document seam already stamps its
    booked rate + base totals)."""
    from apps.core.models import InvoiceLine
    from apps.journal.services.journal_service import JournalService
    from tests.conftest import create_test_invoice

    _rate_row(org, "USD", rate_row_date, rate)
    invoice = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        currency="USD",
        issue_date=rate_row_date,
        due_date=rate_row_date,
        status="DRAFT",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("0.00"),
        total_incl=Decimal("100.00"),
    )
    InvoiceLine.objects.create(
        org=org,
        document=invoice,
        line_number=1,
        description="P82 FX services",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=tax_code,
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("100.0000"),
        gst_amount=Decimal("0.0000"),
        total_amount=Decimal("100.0000"),
    )
    from tests.conftest import issue_test_document

    issue_test_document(invoice)

    # the realistic path: an APPROVED invoice is POSTED before it can be
    # settled — post_invoice stamps the booked rate + base totals (the
    # P82 document seam)
    JournalService.post_invoice(org.id, invoice, user_id=user_id)

    invoice.refresh_from_db()
    return invoice


class TestPaymentFxRecognition:
    """T4: the realized difference is recognized, not vanished."""

    def test_rate_difference_lands_in_fx_gain_loss(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """A USD invoice booked at 1.30, paid at 1.35: the AR leg
        settles at the booked base (130 SGD), the cash leg at the
        payment base (135 SGD) — the 5 SGD difference is a realized FX
        LOSS? No — the customer paid MORE base than booked: for a
        RECEIVED payment the extra base is a realized GAIN (the
        receivable clears for more than booked). The sign convention:
        fx_gain_loss = payment_base - booked_base (positive = gain)."""
        from apps.banking.services.payment_service import PaymentService
        from apps.core.models import BankAccount
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)

        contact = create_test_contact(
            test_organisation,
            name="P82 FX Payer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        invoice = _usd_invoice(
            test_organisation,
            contact,
            test_accounts["4000"],
            test_tax_codes["SR"],
            date(2024, 1, 15),
            "1.300000",
            test_user.id,
        )

        bank = BankAccount.objects.create(
            org=test_organisation,
            account_name="P82 Bank",
            account_number="P82-ACC",
            bank_name="P82 Bank",
            currency="USD",
            gl_account=test_accounts["1200"],
            paynow_type=None,
            is_active=True,
        )

        payment = PaymentService.create_received(
            str(test_organisation.id),
            {
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20),
                "amount": Decimal("100.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.350000"),
                "payment_method": "BANK_TRANSFER",
                "allocations": [
                    {
                        "document_id": str(invoice.id),
                        "allocated_amount": Decimal("100.00"),
                    }
                ],
            },
            user_id=test_user.id,
        )

        payment.refresh_from_db()
        booked_base = money(Decimal("100.00") * Decimal("1.30"))
        payment_base = money(Decimal("100.00") * Decimal("1.35"))
        expected = payment_base - booked_base
        assert payment.fx_gain_loss == expected, (
            f"the realized difference ({expected}) must land in "
            "fx_gain_loss, not vanish (pre-P82: hardcoded 0.0000)"
        )

    def test_fx_leg_posts_to_seeded_fx_accounts(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The recognition entry carries the FX leg to the seeded chart's
        FX accounts (7500 Gain / 8100 Loss — verified in the live seed)."""
        from apps.banking.services.payment_service import PaymentService
        from apps.core.models import Account, BankAccount
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)

        # the seeded FX accounts must exist in the test chart too (the
        # fixture chart mirrors the real seed)
        fx_gain = Account.objects.filter(org=test_organisation, code="7500").first()
        fx_loss = Account.objects.filter(org=test_organisation, code="8100").first()
        if not (fx_gain and fx_loss):
            pytest.skip(
                "the test chart does not mirror the FX accounts — the "
                "recognition resolves them by code; this test requires "
                "the seeded 7500/8100 pair"
            )

        contact = create_test_contact(
            test_organisation,
            name="P82 FX Payer 2",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        invoice = _usd_invoice(
            test_organisation,
            contact,
            test_accounts["4000"],
            test_tax_codes["SR"],
            date(2024, 1, 15),
            "1.300000",
            test_user.id,
        )
        bank = BankAccount.objects.create(
            org=test_organisation,
            account_name="P82 Bank 2",
            account_number="P82-ACC-2",
            bank_name="P82 Bank 2",
            currency="USD",
            gl_account=test_accounts["1200"],
            paynow_type=None,
            is_active=True,
        )

        payment = PaymentService.create_received(
            str(test_organisation.id),
            {
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20),
                "amount": Decimal("100.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.350000"),
                "payment_method": "BANK_TRANSFER",
                "allocations": [
                    {
                        "document_id": str(invoice.id),
                        "allocated_amount": Decimal("100.00"),
                    }
                ],
            },
            user_id=test_user.id,
        )

        # the recognition entry's FX leg touched the FX account
        from apps.core.models import JournalLine

        fx_lines = JournalLine.objects.filter(
            org_id=test_organisation.id,
            entry__source_id=payment.id,
            account__code__in=("7500", "8100"),
        )
        assert fx_lines.exists(), (
            "the realized difference must post a leg to the FX gain/loss account (7500/8100)"
        )

    def test_same_rate_is_zero(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """Invoice booked at 1.35, paid at 1.35 → fx_gain_loss 0 (the
        inertness: no difference, no leg, nothing changes)."""
        from apps.banking.services.payment_service import PaymentService
        from apps.core.models import BankAccount
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)

        contact = create_test_contact(
            test_organisation,
            name="P82 SameRate Payer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        invoice = _usd_invoice(
            test_organisation,
            contact,
            test_accounts["4000"],
            test_tax_codes["SR"],
            date(2024, 1, 15),
            "1.350000",
            test_user.id,
        )
        bank = BankAccount.objects.create(
            org=test_organisation,
            account_name="P82 Bank 3",
            account_number="P82-ACC-3",
            bank_name="P82 Bank 3",
            currency="USD",
            gl_account=test_accounts["1200"],
            paynow_type=None,
            is_active=True,
        )

        payment = PaymentService.create_received(
            str(test_organisation.id),
            {
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20),
                "amount": Decimal("100.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.350000"),
                "payment_method": "BANK_TRANSFER",
                "allocations": [
                    {
                        "document_id": str(invoice.id),
                        "allocated_amount": Decimal("100.00"),
                    }
                ],
            },
            user_id=test_user.id,
        )
        payment.refresh_from_db()
        assert payment.fx_gain_loss == Decimal("0.0000")

    def test_sgd_payment_untouched(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The SGD path: no rate difference can exist, fx_gain_loss
        stays 0 — the 1306-baseline inertness (every substrate payment
        is SGD)."""
        from apps.banking.services.payment_service import PaymentService
        from apps.core.models import BankAccount
        from tests.conftest import create_test_contact, create_test_invoice

        _ensure_payment_sequences(test_organisation)

        contact = create_test_contact(
            test_organisation,
            name="P82 SGD Payer",
            contact_type="CUSTOMER",
            is_customer=True,
        )
        invoice = create_test_invoice(
            test_organisation,
            contact,
            document_type="SALES_INVOICE",
            currency="SGD",
            issue_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            status="DRAFT",
            total_excl=Decimal("100.00"),
            gst_total=Decimal("0.00"),
            total_incl=Decimal("100.00"),
        )
        from tests.conftest import issue_test_document

        issue_test_document(invoice)
        bank = BankAccount.objects.create(
            org=test_organisation,
            account_name="P82 Bank 4",
            account_number="P82-ACC-4",
            bank_name="P82 Bank 4",
            currency="SGD",
            gl_account=test_accounts["1200"],
            paynow_type=None,
            is_active=True,
        )

        payment = PaymentService.create_received(
            str(test_organisation.id),
            {
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20),
                "amount": Decimal("100.00"),
                "currency": "SGD",
                "payment_method": "BANK_TRANSFER",
                "allocations": [
                    {
                        "document_id": str(invoice.id),
                        "allocated_amount": Decimal("100.00"),
                    }
                ],
            },
            user_id=test_user.id,
        )
        payment.refresh_from_db()
        assert payment.fx_gain_loss == Decimal("0.0000")
