"""P100/A18 — the number-at-approval batch.

The independent audit's A18 ("Document numbers are consumed at draft
creation"): ``DocumentService.create_document`` consumed a LEGAL sequence
number for a DRAFT row — an abandoned draft left a permanent,
unexplainable gap in the issued series (IRAS expects tax invoices serially
numbered with gaps explainable; voids-after-issue retain their numbers —
that part was already right). The fix per the audit's own recommendation:
the legal number is ALLOCATED at approval; a DRAFT carries a separate,
clearly non-legal reference.

The contract this file pins (RED first, then GREEN):

- a DRAFT fiscal document (SALES_INVOICE … PURCHASE_DEBIT_NOTE) carries a
  ``DRAFT-`` reference and CONSUMES no sequence number (the counter
  unmoved);
- the NON-fiscal types (SALES_QUOTE, PURCHASE_ORDER) keep creation-time
  numbering (their number is the customer-facing identifier by design —
  a pre-green pin of the existing behaviour);
- ``approve_document`` allocates the legal number from the sequence,
  inside the same transaction, BEFORE the journal posting — the entry
  narration carries the legal number (``{type} {number}`` at
  ``journal_service.py:607``);
- the generic ``transition_status`` path allocates identically at the
  APPROVED step only (DRAFT → SENT keeps the reference);
- the gap thesis: an abandoned draft never consumes — the issued series
  stays gap-free;
- the DB truth (schema v1.2.9): ``chk_document_number_allocation`` on
  ``invoicing.document`` — fiscal DRAFT/SENT rows must carry ``DRAFT-%``,
  fiscal APPROVED/settled rows must NOT, non-fiscal types are exempt
  (their numbering is creation-time by design), and VOID accepts either
  history (voided-after-issue retains the legal number; voided-as-draft
  never had one).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import IntegrityError, connection

from apps.core.models import DocumentSequence, InvoiceDocument
from apps.invoicing.services.document_service import DocumentService
from tests.conftest import create_test_contact

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db

DRAFT_REF_RE = re.compile(r"^DRAFT-[0-9a-f]{12}$")


def _line(account, tax_code) -> dict:
    return {
        "account_id": account.id,
        "description": "Consulting services",
        "quantity": Decimal("1"),
        "unit_price": Decimal("100.00"),
        "tax_code_id": tax_code.id,
    }


def _sequences(org, doc_type: str) -> DocumentSequence:
    DocumentSequence.objects.get_or_create(
        org=org,
        document_type=doc_type,
        defaults={"prefix": "INV-", "next_number": 1, "padding": 5},
    )
    return DocumentSequence.objects.get(org=org, document_type=doc_type)


class TestDraftReference:
    """The creation-time contract: fiscal drafts carry references."""

    def test_draft_invoice_carries_reference_and_consumes_nothing(self, test_organisation) -> None:
        """A18: a DRAFT SALES_INVOICE carries a non-legal ``DRAFT-``
        reference and the INV sequence counter is UNMOVED."""
        seq = _sequences(test_organisation, "SALES_INVOICE")
        counter_before = seq.next_number
        contact = create_test_contact(test_organisation)

        invoice = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
        )

        assert DRAFT_REF_RE.match(invoice.document_number), (
            f"a DRAFT fiscal document carries a DRAFT- reference, got '{invoice.document_number}'"
        )
        seq.refresh_from_db()
        assert seq.next_number == counter_before, (
            "a draft creation must not consume the legal sequence"
        )

    def test_quote_keeps_creation_numbering(self, test_organisation) -> None:
        """The carve-out: SALES_QUOTE is a NON-fiscal document — its
        number IS the customer-facing identifier (the quote PDF heading,
        the conversion's "Quote QT-…" reference) and stays creation-time.
        (A pre-green pin of the existing behaviour — the A11-era pin.)"""
        _sequences(test_organisation, "SALES_QUOTE")
        contact = create_test_contact(test_organisation)

        quote = DocumentService.create_document(
            test_organisation.id,
            "SALES_QUOTE",
            contact.id,
            issue_date=date(2024, 1, 15),
        )

        assert quote.document_number == "QT-00001", quote.document_number
        DocumentSequence.objects.get(
            org=test_organisation, document_type="SALES_QUOTE"
        ).refresh_from_db()
        assert (
            DocumentSequence.objects.get(
                org=test_organisation, document_type="SALES_QUOTE"
            ).next_number
            == 2
        )


class TestApprovalAllocation:
    """The approval-time contract: the legal number lands at APPROVED."""

    def test_approval_allocates_the_legal_number_and_the_journal_carries_it(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """A18: ``approve_document`` allocates INV-00001 from the
        sequence (the draft consumed nothing), and the journal entry's
        narration carries the LEGAL number — the posting follows the
        allocation inside the same transaction."""
        from apps.core.models import JournalEntry

        _sequences(test_organisation, "SALES_INVOICE")
        contact = create_test_contact(test_organisation)
        invoice = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
            lines=[
                _line(test_accounts["4000"], test_tax_codes["SR"]),
                _line(test_accounts["4000"], test_tax_codes["SR"]),
            ],
        )
        assert DRAFT_REF_RE.match(invoice.document_number)

        approved = DocumentService.approve_document(test_organisation.id, invoice.id, test_user)

        approved.refresh_from_db()
        assert approved.status == "APPROVED"
        assert approved.document_number == "INV-00001", approved.document_number
        entry = JournalEntry.objects.get(id=approved.journal_entry_id)
        assert "INV-00001" in entry.narration, entry.narration

    def test_abandoned_draft_leaves_no_gap(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The A18 thesis, end to end: two drafts are created, one is
        abandoned (never approved), the other is approved — the ISSUED
        series carries no gap (INV-00001), and the next approval gets
        INV-00002 (the abandoned draft consumed nothing)."""
        _sequences(test_organisation, "SALES_INVOICE")
        contact = create_test_contact(test_organisation)
        abandoned = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
        )
        kept = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
            lines=[_line(test_accounts["4000"], test_tax_codes["SR"])],
        )

        approved = DocumentService.approve_document(test_organisation.id, kept.id, test_user)
        assert approved.document_number == "INV-00001"

        third = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 16),
            lines=[_line(test_accounts["4000"], test_tax_codes["SR"])],
        )
        third_approved = DocumentService.approve_document(test_organisation.id, third.id, test_user)
        assert third_approved.document_number == "INV-00002", (
            "the abandoned draft left no gap in the issued series — "
            f"got {third_approved.document_number}"
        )
        abandoned.refresh_from_db()
        assert DRAFT_REF_RE.match(abandoned.document_number)

    def test_transition_status_allocates_at_approved_only(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The generic endpoint's path: DRAFT → SENT retains the
        reference; SENT → APPROVED allocates the legal number."""
        _sequences(test_organisation, "SALES_INVOICE")
        contact = create_test_contact(test_organisation)
        invoice = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
            lines=[_line(test_accounts["4000"], test_tax_codes["SR"])],
        )
        reference = invoice.document_number
        assert DRAFT_REF_RE.match(reference)

        sent = DocumentService.transition_status(
            test_organisation.id, invoice.id, "SENT", user_id=test_user.id
        )
        assert sent.document_number == reference, (
            "a SENT document is still pre-approval — the reference stays"
        )

        approved = DocumentService.transition_status(
            test_organisation.id, invoice.id, "APPROVED", user_id=test_user.id
        )
        approved.refresh_from_db()
        assert approved.status == "APPROVED"
        assert approved.document_number == "INV-00001", approved.document_number


class TestTheAllocatorGate:
    """P100/H-1 extension: the payment allocator refuses a SENT document
    still carrying its pre-approval reference — unissued, unbilled, never
    journal-posted (money settles only against issued documents; the
    pre-A18 world held this by construction — every SENT carried its
    creation-time number)."""

    def test_sent_with_reference_is_refused_at_allocation(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        from apps.banking.services.payment_service import PaymentService
        from apps.core.models import BankAccount
        from common.exceptions import ValidationError as LedgerSGError

        contact = create_test_contact(test_organisation, is_customer=True)
        bank = BankAccount.objects.create(
            org=test_organisation,
            gl_account=test_accounts["1200"],
            account_name="Test Operating",
            bank_name="Test Bank",
            account_number="001-234-567",
            currency="SGD",
            paynow_type=None,
            is_active=True,
        )
        _sequences(test_organisation, "SALES_INVOICE")
        DocumentSequence.objects.get_or_create(
            org=test_organisation,
            document_type="PAYMENT_RECEIVED",
            defaults={"prefix": "PAY-", "next_number": 1, "padding": 5},
        )
        invoice = DocumentService.create_document(
            test_organisation.id,
            "SALES_INVOICE",
            contact.id,
            issue_date=date(2024, 1, 15),
        )
        sent = DocumentService.transition_status(
            test_organisation.id, invoice.id, "SENT", user_id=test_user.id
        )
        assert DRAFT_REF_RE.match(sent.document_number)

        payment = PaymentService.create_received(
            org_id=test_organisation.id,
            data={
                "contact_id": str(contact.id),
                "bank_account_id": str(bank.id),
                "payment_date": date(2024, 1, 20).isoformat(),
                "amount": "40.00",
                "currency": "SGD",
                "exchange_rate": "1.000000",
                "payment_method": "BANK_TRANSFER",
            },
            user_id=test_user.id,
        )
        with pytest.raises(LedgerSGError) as excinfo:
            PaymentService.allocate(
                org_id=test_organisation.id,
                payment_id=payment.id,
                allocations=[{"document_id": str(sent.id), "allocated_amount": Decimal("40.00")}],
            )
        assert "not yet issued" in str(excinfo.value)


class TestTheDBTruth:
    """Schema v1.2.9: ``chk_document_number_allocation`` on
    ``invoicing.document`` (the type-aware, status-gated CHECK)."""

    def _row(self, org, contact, doc_type, number, status):
        return InvoiceDocument.objects.create(
            org=org,
            document_type=doc_type,
            document_number=number,
            contact=contact,
            issue_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            status=status,
        )

    def test_fiscal_draft_with_legal_number_is_refused(self, test_organisation) -> None:
        """The CHECK bites: a fiscal DRAFT row carrying a legal-looking
        number violates the allocation contract."""
        contact = create_test_contact(test_organisation)
        with pytest.raises(IntegrityError):
            self._row(test_organisation, contact, "SALES_INVOICE", "INV-99999", "DRAFT")

    def test_quote_draft_with_own_number_is_accepted(self, test_organisation) -> None:
        """The carve-out: a non-fiscal DRAFT row carries its creation-time
        number lawfully."""
        contact = create_test_contact(test_organisation)
        quote = self._row(test_organisation, contact, "SALES_QUOTE", "QT-00001", "DRAFT")
        assert quote.document_number == "QT-00001"

    def test_fiscal_approved_with_reference_is_refused(self, test_organisation) -> None:
        """The CHECK bites the other way: an APPROVED fiscal row must
        carry its legal number — everything downstream (journal, email
        PDF, Peppol) sits behind APPROVED."""
        contact = create_test_contact(test_organisation)
        with pytest.raises(IntegrityError):
            self._row(
                test_organisation,
                contact,
                "SALES_INVOICE",
                "DRAFT-abc123def456",
                "APPROVED",
            )

    def test_fiscal_void_accepts_either_history(self, test_organisation) -> None:
        """VOID accepts both lawful histories: the voided-after-issue row
        retains its legal number; the voided-as-draft row never had one
        (the audit's own "voids retain numbers (good)" plus the new
        abandoned-draft class). SENT is the same dual-history class (a
        pre-approval DRAFT→SENT row carries its reference; a post-approval
        InvoiceNow-transmitted row — e.g. the unallocation restore —
        retains its legal number)."""
        contact = create_test_contact(test_organisation)
        voided_issued = self._row(test_organisation, contact, "SALES_INVOICE", "INV-00005", "VOID")
        voided_draft = self._row(
            test_organisation, contact, "SALES_INVOICE", "DRAFT-abc123def456", "VOID"
        )
        sent_pre = self._row(
            test_organisation, contact, "SALES_INVOICE", "DRAFT-abc123def457", "SENT"
        )
        sent_post = self._row(test_organisation, contact, "SALES_INVOICE", "INV-00006", "SENT")
        assert voided_issued.status == voided_draft.status == "VOID"
        assert sent_pre.status == sent_post.status == "SENT"

    def test_the_check_exists_in_the_schema(self) -> None:
        """The DB-shape proof: the constraint is present on a fresh load."""
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT conname FROM pg_constraint
                WHERE conrelid = 'invoicing.document'::regclass
                  AND contype = 'c' AND conname = 'chk_document_number_allocation'
                """
            )
            assert cursor.fetchone() is not None, (
                "chk_document_number_allocation must exist on invoicing.document"
            )
