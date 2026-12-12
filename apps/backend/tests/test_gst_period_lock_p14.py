"""
P14/H-3 — no posting into a GST-filed period.

Once an F5 return covering a period has been FILED (or AMENDED), the
ledger for that period is the statutory basis of the filed figures:
- documents must not APPROVE or VOID with dates inside the filed period
- manual journal entries must not post into it
- payment voids must not date their reversal inside it
Corrections go through the amendment flow / post-filing voluntary
disclosure, never silent back-posting.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import (
    DocumentSequence,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
)
from apps.gst.services import GSTReturnService
from apps.invoicing.services import DocumentService
from apps.journal.services import JournalService
from common.exceptions import ValidationError
from tests.conftest import create_test_contact

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation, TaxCode


@pytest.fixture
def filed_period_fixture(
    test_organisation, test_user, test_accounts, test_tax_codes, test_fiscal_period
):
    """An org with a FILED GST return covering January 2024 and an open
    fiscal period covering it (so ONLY the GST lock can refuse).

    Session-30 fix: reuse the FY2024 + January period the conftest's
    test_fiscal_period fixture already created (creating a second fiscal
    year starting 2024-01-01 violates fiscal_year_org_id_start_date_key
    — the fixture errors the interrupted session diagnosed)."""
    org = test_organisation

    DocumentSequence.objects.get_or_create(
        org=org, document_type="SALES_INVOICE", defaults={"prefix": "INV-", "next_number": 1}
    )

    # The OPEN January period + its fiscal year (from the conftest fixture)
    # — the only guard that can refuse a Jan-2024 posting after the fix is
    # the GST lock.
    jan_period = test_fiscal_period
    fy = jan_period.fiscal_year

    # A February period in the same fiscal year (the after-period control).
    FiscalPeriod.objects.get_or_create(
        org=org,
        fiscal_year=fy,
        label="Feb 2024 (lock)",
        period_number=2,
        defaults={
            "start_date": date(2024, 2, 1),
            "end_date": date(2024, 2, 29),
            "is_open": True,
        },
    )

    gst_return = GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="COMPUTED",
        box1_std_rated_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box13_total_revenue=Decimal("0"),
    )
    filed = GSTReturnService.file_return(
        org_id=org.id,
        return_id=gst_return.id,
        filed_by_id=test_user.id,
        filing_reference="IRAS-LOCK-001",
    )

    contact = create_test_contact(org, is_customer=True)

    return {
        "org": org,
        "user": test_user,
        "accounts": test_accounts,
        "tax_codes": test_tax_codes,
        "contact": contact,
        "filed_return": filed,
        "jan_period": jan_period,
        "fy": fy,
    }


def _make_invoice(fx, issue_date):
    from apps.core.models import InvoiceLine

    doc = InvoiceDocument.objects.create(
        org=fx["org"],
        document_type="SALES_INVOICE",
        contact=fx["contact"],
        document_number=f"DRAFT-H3-{uuid.uuid4().hex[:6]}",
        issue_date=issue_date,
        due_date=issue_date + timedelta(days=30),
        status="DRAFT",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    # Session-30 fix (the session-29 lesson): the approve path posts a
    # journal entry built from the document's LINES — a line-less invoice
    # fails with "must have at least 2 lines" at the journal seam, before
    # the GST-lock guard can be exercised.
    InvoiceLine.objects.create(
        org=fx["org"],
        document=doc,
        line_number=1,
        account=fx["accounts"]["4000"],
        description="Lock probe service",
        quantity=Decimal("1"),
        unit_price=Decimal("100.0000"),
        line_amount=Decimal("100.0000"),
        gst_amount=Decimal("9.0000"),
        total_amount=Decimal("109.0000"),
        tax_code=fx["tax_codes"]["SR"],
        tax_rate=Decimal("0.0900"),
    )
    return doc


class TestGSTLockP14:
    @pytest.mark.django_db
    def test_document_approve_into_filed_period_is_refused(self, filed_period_fixture):
        """RED for H-3: an invoice dated inside the filed period cannot be
        approved (the posting would diverge the ledger from the filed
        figures)."""
        fx = filed_period_fixture
        doc = _make_invoice(fx, date(2024, 1, 15))

        with pytest.raises(ValidationError) as excinfo:
            DocumentService.approve_document(
                org_id=fx["org"].id, document_id=doc.id, user=fx["user"]
            )
        assert "GST" in str(excinfo.value) or "filed" in str(excinfo.value).lower()

        doc.refresh_from_db()
        assert doc.status == "DRAFT"

    @pytest.mark.django_db
    def test_document_approve_after_filed_period_is_allowed(self, filed_period_fixture):
        """H-3 control: February postings stay green (the lock covers the
        filed period only)."""
        fx = filed_period_fixture
        # The February period was created by the fixture (same fiscal year).
        doc = _make_invoice(fx, date(2024, 2, 15))

        DocumentService.approve_document(org_id=fx["org"].id, document_id=doc.id, user=fx["user"])
        doc.refresh_from_db()
        assert doc.status == "APPROVED"

    @pytest.mark.django_db
    def test_manual_journal_into_filed_period_is_refused(self, filed_period_fixture):
        """RED for H-3: a manual journal dated inside the filed period is
        refused."""
        fx = filed_period_fixture
        with pytest.raises(ValidationError) as excinfo:
            JournalService.create_entry(
                org_id=fx["org"].id,
                entry_date=date(2024, 1, 10),
                source_type="MANUAL",
                narration="post-filing backpost probe",
                lines=[
                    {
                        "account_id": fx["accounts"]["4000"].id,
                        "debit": Decimal("10.00"),
                        "credit": Decimal("0"),
                    },
                    {
                        "account_id": fx["accounts"]["1200"].id,
                        "debit": Decimal("0"),
                        "credit": Decimal("10.00"),
                    },
                ],
                user_id=fx["user"].id,
            )
        assert "GST" in str(excinfo.value) or "filed" in str(excinfo.value).lower()

    @pytest.mark.django_db
    def test_document_void_inside_filed_period_is_refused(self, filed_period_fixture):
        """H-3: voiding a document dated inside the filed period is refused
        (the reversal would diverge the filed basis)."""
        fx = filed_period_fixture
        doc = _make_invoice(fx, date(2024, 1, 15))
        # Put it in a voidable pre-approved state by direct DB write (the
        # approve path is itself locked now — that's the point).
        doc.status = "SENT"
        doc.save()

        with pytest.raises(ValidationError) as excinfo:
            DocumentService.void_document(
                org_id=fx["org"].id,
                document_id=doc.id,
                user=fx["user"],
                reason="post-filing void probe",
            )
        assert "GST" in str(excinfo.value) or "filed" in str(excinfo.value).lower()


class TestPaymentVoidLockP16:
    """P16/B12 — the advertised-but-missing payment-void lock spec.

    A payment created BEFORE the period was filed (its original journal
    entry sits inside the period). Voiding it afterwards: the reversal
    prefers TODAY's period; when none exists (the fixture reality — only
    FY2024 periods are seeded) it falls back to the ORIGINAL entry date,
    which now sits inside the filed period — the transitive lock through
    JournalService.create_entry must refuse the void.
    """

    @pytest.mark.django_db
    def test_payment_void_into_filed_period_is_refused(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:

        from apps.banking.services import PaymentService
        from apps.core.models import BankAccount, GSTReturn
        from apps.gst.services import GSTReturnService
        from common.exceptions import ValidationError

        org = test_organisation
        # The documented conftest convention: the org fixture seeds
        # sequences only for the types it uses — payment creation needs
        # PAYMENT_RECEIVED (the P14 allocation fixture does the same).
        from apps.core.models import DocumentSequence

        DocumentSequence.objects.get_or_create(
            org=org,
            document_type="PAYMENT_RECEIVED",
            defaults={"prefix": "PAY-", "next_number": 1},
        )
        bank = BankAccount.objects.create(
            org=org,
            gl_account=test_accounts["1200"],
            account_name="Void Lock Bank",
            bank_name="Test Bank",
            account_number="001-777-001",
            currency="SGD",
            paynow_type=None,
            is_active=True,
        )
        contact = create_test_contact(org, is_customer=True)

        # 1. The payment predates the filing (dated inside Jan 2024).
        payment = PaymentService.create_received(
            org_id=org.id,
            data={
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": "2024-01-20",
                "amount": "50.00",
                "currency": "SGD",
                "exchange_rate": "1.000000",
                "payment_method": "BANK_TRANSFER",
            },
            user_id=test_user.id,
        )

        # 2. File the return covering Jan 2024.
        gst_return = GSTReturn.objects.create(
            org_id=org.id,
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            filing_due_date=date(2024, 2, 29),
            status="COMPUTED",
            box1_std_rated_supplies=Decimal("0"),
            box4_total_supplies=Decimal("0"),
            box6_output_tax=Decimal("0"),
            box8_net_gst=Decimal("0"),
            box13_total_revenue=Decimal("0"),
        )
        GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-VOIDLOCK-001",
        )

        # 3. The void: no open period for TODAY exists (only FY2024 is
        # seeded), so the reversal falls back to the original entry date
        # — inside the filed period. The transitive lock must refuse.
        with pytest.raises(ValidationError, match="(?i)filed|lock|period"):
            PaymentService.void(
                org_id=org.id,
                payment_id=payment.id,
                reason="P16 payment-void lock probe",
                user_id=test_user.id,
            )
