"""P98/M-04 — the two-currency FX-to-GL GOLDEN TEST.

The independent audit's M-04 ("realised FX computed but GL posting
untraced — pin with a two-currency golden test"): the P82 suite pins
the entry CONSTRUCTION (``fx_gain_loss`` computed, a leg touching
7500/8100) but no test ever tied the whole BOOK — the control-account
balance, the FX P&L balance, the bank balance, and the trial balance —
to the realized difference.

The golden story (RECEIVED, USD 100 booked at 1.30, paid at 1.35):

    invoice:   Dr AR 130   / Cr Revenue 130        (booked base)
    payment:   Dr Bank 135 / Cr AR 135             (payment base)
    recognition: Dr AR 5 / Cr 7500 5              (the realized GAIN)

- the AR control account nets to ZERO (the receivable cleared exactly),
- the bank carries 135 (the cash truth),
- 7500 Foreign Exchange Gain carries exactly the +5 P&L credit,
- the trial balance ties with the P&L impact present.

The RED state this file was written against: the recognition entry's
"balancing leg" landed on the FX ACCOUNT itself (Dr 7500 5 / Cr 7500 5 —
net P&L zero, AR left carrying the -5 credit) and ``create_made``
recognised nothing at all. The MADE twin (USD 100 booked 1.30, paid
1.35 → loss) is pinned in the same file.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import Account, BankAccount, JournalLine
from common.decimal_utils import money

if TYPE_CHECKING:
    from apps.core.models import AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _ensure_payment_sequences(org) -> None:
    from apps.core.models import DocumentSequence

    for doc_type, prefix in (("PAYMENT_RECEIVED", "RCV-"), ("PAYMENT_MADE", "PAY-")):
        if not DocumentSequence.objects.filter(org=org, document_type=doc_type).exists():
            DocumentSequence.objects.create(
                org=org,
                document_type=doc_type,
                prefix=prefix,
                next_number=1,
                padding=5,
            )


def _usd_invoice(org, contact, account, tax_code, rate_row_date, rate, user_id):
    """A posted USD invoice (the P82 document seam stamps the booked rate)."""
    from apps.core.models import ExchangeRate, InvoiceLine
    from apps.journal.services.journal_service import JournalService
    from tests.conftest import create_test_invoice

    ExchangeRate.objects.create(
        org=org,
        currency_code="USD",
        rate_date=rate_row_date,
        rate=Decimal(rate),
        source="manual",
    )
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
        exchange_rate=Decimal(rate),
    )
    InvoiceLine.objects.create(
        org=org,
        document=invoice,
        line_number=1,
        description="P98 golden FX services",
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
    JournalService.post_invoice(org.id, invoice, user_id=user_id)
    invoice.refresh_from_db()
    return invoice


def _usd_purchase(org, contact, account, tax_code, rate_row_date, rate, user_id):
    """A posted USD purchase invoice (the payable twin of the golden story)."""
    from apps.core.models import ExchangeRate, InvoiceLine
    from apps.journal.services.journal_service import JournalService
    from tests.conftest import create_test_invoice

    ExchangeRate.objects.create(
        org=org,
        currency_code="USD",
        rate_date=rate_row_date,
        rate=Decimal(rate),
        source="manual",
    )
    purchase = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        currency="USD",
        issue_date=rate_row_date,
        due_date=rate_row_date,
        status="DRAFT",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("0.00"),
        total_incl=Decimal("100.00"),
        exchange_rate=Decimal(rate),
    )
    InvoiceLine.objects.create(
        org=org,
        document=purchase,
        line_number=1,
        description="P98 golden FX purchase",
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

    issue_test_document(purchase)
    JournalService.post_invoice(org.id, purchase, user_id=user_id)
    purchase.refresh_from_db()
    return purchase


def _bank(org, gl_account, name) -> BankAccount:
    return BankAccount.objects.create(
        org=org,
        account_name=name,
        account_number=f"{name}-ACC",
        bank_name=name,
        currency="USD",
        gl_account=gl_account,
        paynow_type=None,
        is_active=True,
    )


def _balance(org, code: str) -> Decimal:
    """The uncached BASE-currency GL balance of the account with this
    code (Σ base_debit − Σ base_credit straight from journal.line — the
    schema's own "for reporting" columns, no service cache)."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT COALESCE(SUM(l.base_debit), 0) - COALESCE(SUM(l.base_credit), 0)
            FROM journal.line l
            JOIN journal.entry e ON e.id = l.entry_id
            JOIN coa.account a ON a.id = l.account_id
            WHERE e.org_id = %s AND a.code = %s
            """,
            [str(org.id), code],
        )
        row = cursor.fetchone()
    return money(row[0]) if row else Decimal("0.0000")


def _tb_ties(org) -> bool:
    """The whole-book trial-balance invariant in BASE currency:
    Σ base_debit == Σ base_credit."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT COALESCE(SUM(l.base_debit), 0), COALESCE(SUM(l.base_credit), 0)
            FROM journal.line l
            JOIN journal.entry e ON e.id = l.entry_id
            WHERE e.org_id = %s
            """,
            [str(org.id)],
        )
        debit, credit = cursor.fetchone()
    return money(debit) == money(credit)


class TestReceivedGainGoldenP98:
    """USD 100 booked at 1.30, paid at 1.35 — the +5 realized GAIN."""

    def test_the_whole_book(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        from apps.banking.services.payment_service import PaymentService
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)
        contact = create_test_contact(
            test_organisation,
            name="P98 Golden Payer",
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
        cash, _ = Account.objects.get_or_create(
            org=test_organisation,
            code="1020",
            defaults={
                "name": "Cash at Bank (P98 golden)",
                "account_type": "ASSET_CURRENT",
                "is_active": True,
            },
        )
        bank = _bank(test_organisation, cash, "P98 Bank")
        assert Account.objects.filter(
            org=test_organisation, code="7500", is_active=True
        ).exists(), "the seeded FX gain account must be in the fixture chart"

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
                    {"document_id": str(invoice.id), "allocated_amount": Decimal("100.00")}
                ],
            },
            user_id=test_user.id,
        )
        payment.refresh_from_db()

        expected_gain = money(Decimal("100.00") * Decimal("1.35")) - money(
            Decimal("100.00") * Decimal("1.30")
        )
        assert payment.fx_gain_loss == expected_gain

        # THE GOLDEN BOOK (the M-04 pin):
        assert _balance(test_organisation, "1200") == Decimal("0.0000"), (
            "the AR control account must net to ZERO after the settlement — "
            "the FX difference may not stand as a residual AR credit/debit"
        )
        assert _balance(test_organisation, "7500") == -expected_gain, (
            "the realized GAIN must sit in the 7500 P&L account as a CREDIT "
            "balance (debit-minus-credit = -gain) — not net to zero on a "
            "same-account balancing leg"
        )
        assert _balance(test_organisation, "1020") == money(Decimal("135.0000")), (
            "the bank GL carries the settled base (the cash truth)"
        )
        assert _balance(test_organisation, "4000") == money(Decimal("-130.0000")), (
            "the revenue carries the booked base"
        )
        assert _tb_ties(test_organisation), "the whole book must tie"


class TestReceivedLossGoldenP98:
    """USD 100 booked at 1.30, paid at 1.25 — the -5 realized LOSS."""

    def test_the_whole_book(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        from apps.banking.services.payment_service import PaymentService
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)
        contact = create_test_contact(
            test_organisation,
            name="P98 Loss Payer",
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
        cash, _ = Account.objects.get_or_create(
            org=test_organisation,
            code="1020",
            defaults={
                "name": "Cash at Bank (P98 golden)",
                "account_type": "ASSET_CURRENT",
                "is_active": True,
            },
        )
        bank = _bank(test_organisation, cash, "P98 Loss Bank")

        payment = PaymentService.create_received(
            str(test_organisation.id),
            {
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20),
                "amount": Decimal("100.00"),
                "currency": "USD",
                "exchange_rate": Decimal("1.250000"),
                "payment_method": "BANK_TRANSFER",
                "allocations": [
                    {"document_id": str(invoice.id), "allocated_amount": Decimal("100.00")}
                ],
            },
            user_id=test_user.id,
        )
        payment.refresh_from_db()

        expected_loss = money(Decimal("100.00") * Decimal("1.25")) - money(
            Decimal("100.00") * Decimal("1.30")
        )
        assert payment.fx_gain_loss == expected_loss

        assert _balance(test_organisation, "1200") == Decimal("0.0000"), (
            "AR nets to zero — the loss may not stand as residual AR"
        )
        assert _balance(test_organisation, "8100") == -expected_loss, (
            "the realized LOSS must sit as the 8100 P&L debit"
        )
        assert _balance(test_organisation, "1020") == money(Decimal("125.0000"))
        assert _tb_ties(test_organisation)


class TestMadeLossGoldenP98:
    """USD 100 booked at 1.30, paid at 1.35 — the MADE twin (a realized
    loss on settlement: more base left than was booked)."""

    def test_the_whole_book(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        from apps.banking.services.payment_service import PaymentService
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)
        contact = create_test_contact(
            test_organisation,
            name="P98 Vendor",
            contact_type="SUPPLIER",
            is_supplier=True,
        )
        purchase = _usd_purchase(
            test_organisation,
            contact,
            test_accounts["6100"],
            test_tax_codes["SR"],
            date(2024, 1, 15),
            "1.300000",
            test_user.id,
        )
        cash, _ = Account.objects.get_or_create(
            org=test_organisation,
            code="1020",
            defaults={
                "name": "Cash at Bank (P98 golden)",
                "account_type": "ASSET_CURRENT",
                "is_active": True,
            },
        )
        bank = _bank(test_organisation, cash, "P98 Made Bank")

        payment = PaymentService.create_made(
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
                    {"document_id": str(purchase.id), "allocated_amount": Decimal("100.00")}
                ],
            },
            user_id=test_user.id,
        )
        payment.refresh_from_db()

        expected_loss = money(Decimal("100.00") * Decimal("1.35")) - money(
            Decimal("100.00") * Decimal("1.30")
        )
        assert payment.fx_gain_loss == -expected_loss, (
            "create_made must recognize the FX difference like its RECEIVED "
            "twin, with the MADE sign (paying more base than booked is a "
            "LOSS — fx_gain_loss negative; pre-P98 it was hardcoded 0.0000 "
            "on the MADE path)"
        )

        assert _balance(test_organisation, "2100") == Decimal("0.0000"), (
            "the AP control account must net to ZERO after the settlement"
        )
        assert _balance(test_organisation, "8100") == expected_loss, (
            "the realized LOSS sits as the 8100 P&L debit"
        )
        assert _balance(test_organisation, "1020") == money(Decimal("-135.0000"))
        assert _tb_ties(test_organisation)


class TestRecognitionReversesOnVoidP98:
    """The recognition entry carries source_id = the payment, so the void
    path's whole-entry-set reversal nets the book back — pinned."""

    def test_void_nets_the_book(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        from apps.banking.services.payment_service import PaymentService
        from tests.conftest import create_test_contact

        _ensure_payment_sequences(test_organisation)
        contact = create_test_contact(
            test_organisation,
            name="P98 Void Payer",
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
        cash, _ = Account.objects.get_or_create(
            org=test_organisation,
            code="1020",
            defaults={
                "name": "Cash at Bank (P98 golden)",
                "account_type": "ASSET_CURRENT",
                "is_active": True,
            },
        )
        bank = _bank(test_organisation, cash, "P98 Void Bank")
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
                    {"document_id": str(invoice.id), "allocated_amount": Decimal("100.00")}
                ],
            },
            user_id=test_user.id,
        )
        assert JournalLine.objects.filter(
            org_id=test_organisation.id,
            entry__source_id=payment.id,
            account__code="7500",
        ).exists(), "the recognition entry rides the payment's source_id"

        PaymentService.void(
            str(test_organisation.id), payment.id, "P98 golden void", user_id=test_user.id
        )
        # the void reverses the payment's WHOLE entry set (creation +
        # recognition): 7500 nets back to zero, AR back to the booked 130.
        assert _balance(test_organisation, "7500") == Decimal("0.0000")
        assert _balance(test_organisation, "1200") == money(Decimal("130.0000"))
        assert _tb_ties(test_organisation)
