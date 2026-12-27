"""P310 (Wave D1) — the bank account's ledger-derived current balance
(the 2026-12-26 audit reports 4/5's H-03/H-07 row, r4 verified live:
after a S$327 receipt the Banking card read "S$ 0.00" — the OPENING
balance shown as the account's balance — while the ledger account and
the dashboard carried 327.00).

The fix: ``BankAccountSerializer`` gains the read-only
``current_balance`` (the GL account's live balance — the same source
the ledger page reads, via ``AccountService.get_account_balance``);
the web card's headline consumes it with the opening balance labeled
as the opening figure.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from apps.banking.serializers.bank_account import BankAccountSerializer
from apps.core.models import Account, BankAccount

pytestmark = pytest.mark.django_db


def _bank(
    org: Any, accounts: dict[str, Account], opening: Decimal = Decimal("0.0000")
) -> BankAccount:
    return BankAccount.objects.create(
        org=org,
        account_name="P310 Current Balance Bank",
        bank_name="Test Bank",
        account_number="P310-0001",
        currency="SGD",
        gl_account=accounts["1200"],
        opening_balance=opening,
        is_active=True,
    )


class TestTheCurrentBalanceP310:
    def test_a1_the_serializer_carries_the_current_balance(
        self, test_organisation: Any, test_accounts: dict[str, Account]
    ) -> None:
        """The read serializer's field set carries the
        ledger-derived figure (the 2dp wire shape)."""
        bank = _bank(test_organisation, test_accounts)
        data = BankAccountSerializer(bank).data
        assert "current_balance" in data, (
            "the Banking card's honest figure must ride the payload"
        )
        assert data["current_balance"] == "0.00"

    def test_a2_the_balance_is_ledger_derived_not_the_opening_figure(
        self,
        test_organisation: Any,
        test_user: Any,
        test_accounts: dict[str, Account],
        test_fiscal_period: Any,
    ) -> None:
        """The audit's exact exhibit class: a posted receipt moves the
        GL account — the current balance MOVES with it while the
        opening balance stays put (r4's live 0.00-vs-327.00 shape)."""
        from tests.conftest import create_test_contact, create_test_invoice

        org = test_organisation
        bank = _bank(org, test_accounts, opening=Decimal("0.0000"))
        customer = create_test_contact(org, is_customer=True)

        invoice = create_test_invoice(
            org,
            customer,
            document_type="SALES_INVOICE",
            issue_date=test_fiscal_period.start_date,
            due_date=test_fiscal_period.end_date,
            status="APPROVED",
            total_excl=Decimal("327.00"),
            gst_total=Decimal("0.00"),
            total_incl=Decimal("327.00"),
            document_number="INV-P310-CB",
            currency="SGD",
        )
        from apps.core.models import InvoiceLine, TaxCode

        # a GST-free SR-mirror code (the line's tax_code_id is NOT NULL)
        sr0 = TaxCode.objects.create(
            org=org,
            code="SR-P310CB",
            name="SR zero mirror",
            description="P310 zero-rated mirror",
            rate=Decimal("0.0000"),
            is_gst_charged=False,
            is_input=False,
            is_output=True,
            is_claimable=True,
            f5_supply_box=1,
            f5_tax_box=6,
            is_active=True,
            effective_from=test_fiscal_period.start_date,
        )
        InvoiceLine.objects.create(
            org=org,
            document=invoice,
            line_number=1,
            description="P310 revenue line",
            account=test_accounts["4000"],
            tax_code=sr0,
            tax_rate=Decimal("0.0000"),
            quantity=Decimal("1"),
            unit_price=Decimal("327.00"),
            line_amount=Decimal("327.00"),
            gst_amount=Decimal("0.00"),
            total_amount=Decimal("327.00"),
            base_line_amount=Decimal("327.00"),
            base_gst_amount=Decimal("0.00"),
        )

        from apps.journal.services import JournalService

        JournalService.post_invoice(org.id, invoice, user_id=test_user.id)

        data = BankAccountSerializer(bank).data
        # the GL account 1200 (AR) is debited 327.00 — the ledger
        # movement the balance derives from; the bank's own GL figure
        # stays 0.00 (the receipt has not been recorded yet), and the
        # OPENING figure the card previously showed stays 0.00 too —
        # the honest divergence the audit named is now VISIBLE: the
        # card can no longer pass the opening figure off as the
        # balance, and a receipt into the bank account moves the
        # figure:
        assert data["opening_balance"] == "0.0000"
        gl_balance = _gl_balance(test_accounts["1200"])
        assert gl_balance == Decimal("327.0000"), (
            "the fixture's own control: the AR GL moved"
        )

        # the receipt side: a journal entry on the bank's GL account
        # (the cash side)
        JournalService.create_entry(
            org_id=org.id,
            entry_date=test_fiscal_period.start_date,
            source_type="PAYMENT_RECEIVED",
            narration="P310 receipt into the bank",
            lines=[
                {
                    "account_id": bank.gl_account_id,
                    "debit": Decimal("327.00"),
                    "credit": Decimal("0.00"),
                    "description": "receipt",
                },
                {
                    "account_id": test_accounts["1200"].id,
                    "debit": Decimal("0.00"),
                    "credit": Decimal("327.00"),
                    "description": "AR clear",
                },
            ],
            user_id=test_user.id,
        )
        data = BankAccountSerializer(bank).data
        assert data["current_balance"] == "327.00", (
            "the ledger-derived figure moved with the receipt — the "
            "0.00 the card previously showed (the opening figure) was "
            "the audit's exhibit exactly"
        )
        assert data["opening_balance"] == "0.0000", (
            "the opening figure stays the opening figure"
        )




    def test_a3_the_list_row_stays_budget_neutral_p312(
        self, test_organisation: Any, test_accounts: dict[str, Account]
    ) -> None:
        """P312/D9 (the fresh-eyes I-3 row): the list seam's
        budget-neutrality claim is now PINNED — the current_balance
        annotate never added a per-row query (the P310 N+1 hoist's
        own invariant, asserted at the query-count grain)."""
        from apps.core.models import BankAccount

        # three rows — the budget claim must hold at N>1 (the N+1 class
        # only shows with multiple rows)
        for i in range(3):
            BankAccount.objects.create(
                org=test_organisation,
                account_name=f"P312 Budget Bank {i}",
                bank_name="Test Bank",
                account_number=f"P312-{i:04d}",
                currency="SGD",
                gl_account=test_accounts["1200"],
                opening_balance=Decimal("0.0000"),
                is_active=True,
            )
        # the LIST seam (the P310 budget-neutral source): the service's
        # own annotated queryset — the honest pin is at the service
        # grain the P310/D1 claim made (ONE query for N rows)
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        from apps.banking.services.bank_account_service import (
            BankAccountService,
        )

        with CaptureQueriesContext(connection) as ctx:
            list(BankAccountService.list(test_organisation.id))
        assert len(ctx.captured_queries) == 1, (
            f'the list seam must stay budget-neutral: 1 query for N rows, '
            f'got {len(ctx.captured_queries)} '
            '(the N+1 class returns at N>1)'
        )


def _gl_balance(account: Account) -> Decimal:
    """The fixture's control: the GL account's ledger-derived balance
    (the same source the serializer's current_balance reads)."""
    from apps.coa.services import AccountService

    return AccountService.get_account_balance(account.org_id, account.id)
