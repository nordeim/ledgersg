"""P89 contract gates — the N+1 perf batch (the P87 sweep's registered
notes, closed at the seam the P29 doctrine prescribes).

The three registered sites (each re-verified live at P89 plan time):

1. **The payment-void recompute** — ``payment_service.void`` re-derives
   ``amount_paid`` with ONE ``PaymentAllocation`` SUM **per document**
   (``payment_service.py:526-533`` at plan time). Gate: the void's SELECTs
   touching ``banking.payment_allocation`` are document-count-independent.
   Counter-pin: the recomputed ``amount_paid``/``status`` per document
   stay byte-identical (0 + the pre-payment status restoration).

2. **The dashboard cash-position** — ``calculate_cash_on_hand`` ran TWO
   aggregates **per bank account** (``dashboard_service.py:355-375`` at
   plan time) — O(2N). Gate: SELECTs touching ``banking.payment`` are
   account-count-independent. Counter-pin: the org-wide total is
   byte-identical (opening + received − made).

3. **The invoicing status counts** — ``DocumentSummaryView.get`` ran a
   COUNT **per status value + per type value** (~11 queries) plus a
   Python-side SUM over a materialised queryset (``invoicing/views.py:
   519-543`` at plan time). Gate: SELECTs touching ``invoicing.document``
   are bounded at 5 regardless of row mix. Counter-pin: the response body
   stays byte-identical.

The gates run RED on the base code (the multiplication is visible at 3
rows), GREEN after the fixes — the P29 doctrine: the response bytes are
pinned by the existing suites; only the query-level truth needed gates.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from rest_framework import status

pytestmark = pytest.mark.django_db


def _selects_touching(ctx: CaptureQueriesContext, anchor: str) -> list[str]:
    """The SELECT queries whose SQL mentions the anchor table (P29)."""
    sqls = [q["sql"] for q in ctx.captured_queries]
    return [s for s in sqls if anchor in s and s.lstrip().upper().startswith("SELECT")]


# ---------------------------------------------------------------------------
# the shared banking substrate (the apps/banking/tests fixture shapes,
# self-contained here — the P29 file's own convention)
# ---------------------------------------------------------------------------


@pytest.fixture
def banking_fx(test_user):
    """An org with the Owner role, the payment sequences, the fiscal
    period, the deposit/AR/bank GL accounts, a bank account and a
    customer — the minimum substrate for create_received + allocate."""
    from apps.core.models import (
        Account,
        BankAccount,
        Contact,
        FiscalPeriod,
        FiscalYear,
        Organisation,
        Role,
        UserOrganisation,
    )

    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P89 N+1 Org",
        legal_name="P89 N+1 Org Pte Ltd",
        uen="P89N1ORG",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    owner_role = Role.objects.create(
        org=org,
        name="Owner",
        description="Full access",
        can_manage_users=True,
        is_system=True,
    )
    UserOrganisation.objects.create(
        user=test_user,
        org=org,
        role=owner_role,
        is_default=True,
        invited_at=date(2024, 1, 1),
        accepted_at=date(2024, 1, 1),
    )
    from django.db import connection as db_conn

    with db_conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO core.document_sequence
                (org_id, document_type, prefix, next_number, padding)
            VALUES
                (%s, 'PAYMENT_RECEIVED', 'RCP-', 1, 5),
                (%s, 'PAYMENT_MADE', 'PAY-', 1, 5),
                (%s, 'SALES_INVOICE', 'INV-', 1, 5),
                (%s, 'JOURNAL_ENTRY', 'JE-', 1, 6)
            ON CONFLICT (org_id, document_type) DO NOTHING
            """,
            [str(org.id)] * 4,
        )
    fiscal_year = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year_id=fiscal_year.id,
        label="Jan 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )
    Account.objects.create(
        org=org,
        code="2510",
        name="Deposits Received",
        account_type="LIABILITY",
        description="Customer advances",
        is_active=True,
    )
    Account.objects.create(
        org=org,
        code="1410",
        name="Deposits Paid",
        account_type="ASSET",
        description="Supplier advances",
        is_active=True,
    )
    ar_account = Account.objects.create(
        org=org,
        code="1200",
        name="Accounts Receivable",
        account_type="ASSET",
        description="AR",
        is_active=True,
    )
    bank_gl = Account.objects.create(
        org=org,
        code="1000",
        name="Cash at Bank",
        account_type="ASSET",
        description="Cash",
        is_active=True,
    )
    bank = BankAccount.objects.create(
        org=org,
        account_name="P89 Main Account",
        bank_name="DBS Bank",
        account_number="003-89",
        gl_account=bank_gl,
        is_active=True,
        paynow_type=None,
        paynow_id=None,
    )
    customer = Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P89 Customer Pte Ltd",
        company_name="P89 Customer Pte Ltd",
        email="p89-customer@example.com",
        is_customer=True,
        is_supplier=False,
        payment_terms_days=30,
        receivable_account=ar_account,
    )
    return {"org": org, "bank": bank, "customer": customer, "ar": ar_account}


def _invoice(banking_fx, number: str, total: Decimal):
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=banking_fx["org"],
        document_type="SALES_INVOICE",
        document_number=number,
        contact=banking_fx["customer"],
        issue_date=date(2024, 1, 1),
        due_date=date(2024, 1, 31),
        total_excl=total,
        gst_total=Decimal("0.0000"),
        total_incl=total,
        status="APPROVED",
    )


# ---------------------------------------------------------------------------
# 1 — the payment-void recompute
# ---------------------------------------------------------------------------


class TestVoidRecomputeQueryCountP89:
    """A void over N documents must not cost N allocation SUMs."""

    ALLOCATION = 'banking"."payment_allocation'

    def test_void_recompute_is_document_count_independent(self, banking_fx, test_user):
        from apps.banking.services import PaymentService

        org = banking_fx["org"]
        invoices = [
            _invoice(banking_fx, f"INV-P89-{i}", Decimal("100.0000"))
            for i in range(1, 4)  # THREE documents — the N that must not multiply
        ]
        payment = PaymentService.create_received(
            org_id=org.id,
            data={
                "contact_id": banking_fx["customer"].id,
                "bank_account_id": banking_fx["bank"].id,
                "payment_date": date(2024, 1, 15),
                "amount": Decimal("300.00"),
                "payment_method": "BANK_TRANSFER",
            },
            user_id=test_user.id,
        )
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("100.00")}
                for invoice in invoices
            ],
            user_id=test_user.id,
        )

        with CaptureQueriesContext(connection) as ctx:
            PaymentService.void(
                org_id=org.id,
                payment_id=payment.id,
                reason="P89 N+1 gate void",
                user_id=test_user.id,
            )

        # the affected-docs lookup + ONE grouped recompute SUM — never
        # one SUM per document (RED on base: 1 + 3 per-document walks)
        allocation_selects = _selects_touching(ctx, self.ALLOCATION)
        assert len(allocation_selects) <= 2, (
            f"the void recompute walked payment_allocation "
            f"{len(allocation_selects)} times over 3 documents — the "
            f"per-document N+1: {[s[:160] for s in allocation_selects]}"
        )

        # counter-pin: the recomputed state is byte-identical — every
        # document released back to its pre-payment state
        for invoice in invoices:
            invoice.refresh_from_db()
            assert invoice.amount_paid == Decimal("0.0000")
            assert invoice.status == "APPROVED"


# ---------------------------------------------------------------------------
# 2 — the dashboard cash-position
# ---------------------------------------------------------------------------


class TestCashPositionQueryCountP89:
    """The cash position must not cost two aggregates per bank account."""

    PAYMENT = 'banking"."payment'

    def test_cash_position_is_account_count_independent(self, test_organisation, test_user) -> None:
        from apps.core.models import Account, BankAccount, Contact, Payment
        from apps.reporting.services.dashboard_service import DashboardService

        org = test_organisation
        bank_gl = Account.objects.create(
            org=org,
            code="1000",
            name="Cash at Bank",
            account_type="ASSET",
            description="Cash",
            is_active=True,
        )
        contact = Contact.objects.create(
            org=org,
            contact_type="CUSTOMER",
            name="P89 Cash Contact",
            company_name="P89 Cash Contact",
            email="p89-cash@example.com",
            is_customer=True,
            is_supplier=False,
            payment_terms_days=30,
        )
        # THREE accounts — the N that must not multiply
        accounts = [
            BankAccount.objects.create(
                org=org,
                account_name=f"P89 Bank {i}",
                bank_name="DBS",
                account_number=f"003-89{i}",
                gl_account=bank_gl,
                is_active=True,
                paynow_type=None,
                paynow_id=None,
                opening_balance=Decimal(f"{1000 * i}.0000"),
                opening_balance_date=date(2024, 1, 1),
            )
            for i in range(1, 4)
        ]
        # payments on every account: one received + one made each
        for i, account in enumerate(accounts, start=1):
            Payment.objects.create(
                org=org,
                payment_type="RECEIVED",
                payment_number=f"RCP-P89-{i}",
                payment_date=date(2024, 1, 10),
                contact=contact,
                bank_account=account,
                amount=Decimal("50.0000"),
                base_amount=Decimal("50.0000"),
            )
            Payment.objects.create(
                org=org,
                payment_type="MADE",
                payment_number=f"PAY-P89-{i}",
                payment_date=date(2024, 1, 12),
                contact=contact,
                bank_account=account,
                amount=Decimal("20.0000"),
                base_amount=Decimal("20.0000"),
            )

        with CaptureQueriesContext(connection) as ctx:
            result = DashboardService().calculate_cash_on_hand(str(org.id))

        # ONE received-aggregate + ONE made-aggregate — never two per
        # account (RED on base: 3 accounts x 2 = 6 walks)
        payment_selects = _selects_touching(ctx, self.PAYMENT)
        assert len(payment_selects) <= 2, (
            f"calculate_cash_on_hand walked payment "
            f"{len(payment_selects)} times over 3 bank accounts — the "
            f"per-account N+1: {[s[:160] for s in payment_selects]}"
        )

        # counter-pin: the org-wide total is byte-identical —
        # openings (1000+2000+3000) + received (150) - made (60)
        assert result == Decimal("6090.0000")


# ---------------------------------------------------------------------------
# 3 — the invoicing status counts
# ---------------------------------------------------------------------------


class TestDocumentSummaryQueryCountP89:
    """The summary view must not pay one COUNT per enum value."""

    DOCUMENT = 'invoicing"."document'

    def test_summary_query_count_is_bounded(self, auth_client, test_organisation):
        from apps.core.models import InvoiceDocument
        from tests.conftest import create_test_contact

        contact = create_test_contact(test_organisation)

        def _make(number, doc_status, total):
            return InvoiceDocument.objects.create(
                org=test_organisation,
                document_type="SALES_INVOICE",
                document_number=number,
                contact=contact,
                issue_date=timezone.localdate() - timedelta(days=5),
                due_date=timezone.localdate() + timedelta(days=25),
                status=doc_status,
                total_incl=Decimal(total),
            )

        # a status mix that exercises every branch of the summary
        _make("INV-P89-A", "APPROVED", "100.0000")
        _make("INV-P89-B", "APPROVED", "200.0000")
        _make("INV-P89-C", "PARTIALLY_PAID", "50.0000")
        # P100/A18: the DRAFT row carries its non-legal reference.
        _make("DRAFT-P89-D", "DRAFT", "999.0000")

        url = f"/api/v1/{test_organisation.id}/invoicing/documents/summary/"
        with CaptureQueriesContext(connection) as ctx:
            response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()

        # one grouped status-count + one grouped type-count + the P217
        # AR/AP split's four walks (the AR/AP rows pair + the CN-netting
        # pair) + one overdue-COUNT — never one COUNT per enum value
        # (RED on base: ~11; P217 re-aim: the netting split's own four).
        document_selects = _selects_touching(ctx, self.DOCUMENT)
        assert len(document_selects) <= 7, (
            f"DocumentSummaryView walked invoicing.document "
            f"{len(document_selects)} times — the per-enum-value COUNT "
            f"class: {[s[:160] for s in document_selects]}"
        )

        # counter-pin: the response body is byte-identical
        assert body["total_count"] == 4
        assert body["by_status"] == {"APPROVED": 2, "PARTIALLY_PAID": 1, "DRAFT": 1}
        assert body["by_type"] == {"SALES_INVOICE": 4}
        assert body["total_outstanding"] == "350.00"
        assert body["overdue_count"] == 0
