"""P111-E — the parallel-approval proof (audit 2's M-02 residue).

R2-M-02 (re-validated 2026-12-07 against the P110 code): "number-
allocation concurrency not uniformly proven" — the P96 sprint proved
the RAW allocator atomic (8 threads × 25 allocations, unique and
contiguous), and P100 proved the number-at-approval contract
single-threaded, but the COMPOSITION — N concurrent approve_document
calls racing the row lock, the SQL allocator, the journal posting and
the UNIQUE(org, document_type, document_number) backstop — was never
executed. The auditor's own remedy names exactly this test:
"parallel-approval uniqueness test".

Expected GREEN (the composition is sound: the approval runs under
`transaction.atomic` + `select_for_update` on the document row and
the SQL allocator is FOR UPDATE-atomic inside one plpgsql call) —
this file is the MISSING PROOF, pinning the composition so a future
refactor that lifts the lock outside the allocation fails loudly
here (the P96 precedent: proof, not fix).

Contract (TransactionTestCase — the threads must see committed
fixtures, the P96 doctrine):

- N=4 concurrent approve_document calls on N DISTINCT DRAFT fiscal
  documents of the SAME org → every call SUCCEEDS;
- every allocated legal number is UNIQUE (no duplicate legal invoice
  numbers — the IRAS seriality duty);
- the issued series is CONTIGUOUS (no gaps: the sequence started at
  1, so the set is exactly {1..N});
- every approval posted its journal entry (balanced, the standard
  double-entry invariant).
"""

from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal

from django.test import TransactionTestCase

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    DocumentSequence,
    FiscalPeriod,
    FiscalYear,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from apps.invoicing.services import DocumentService

THREADS = 4


class ParallelApprovalP111(TransactionTestCase):
    """The M-02 parallel-approval proof — 4 concurrent approvals, one
    org, unique contiguous legal numbers, journals posted."""

    @staticmethod
    def _cleanup(org_id) -> None:
        # the self-cleanup the unmanaged tables never get (the P96
        # precedent — committed rows must not leak into the next run)
        from django.db import connection

        with connection.cursor() as cursor:
            # the immutable-line trigger is a DML guard, not a privilege
            # guard: a TEST teardown disables it for the scoped delete
            # (the immutability CONTRACT itself is pinned by
            # test_immutability_contract.py — this cleanup does not
            # weaken it; it only removes this run's throwaway rows).
            cursor.execute("ALTER TABLE journal.line DISABLE TRIGGER trg_journal_line_immutable")
            try:
                cursor.execute("DELETE FROM journal.line WHERE org_id = %s", [str(org_id)])
            finally:
                cursor.execute(
                    "ALTER TABLE journal.line ENABLE TRIGGER trg_journal_line_immutable"
                )
            cursor.execute("DELETE FROM invoicing.document WHERE org_id = %s", [str(org_id)])
            # P119: the same scoped-disable for the entry-header guard
            # (§11e — the throwaway rows go, the contract itself stays
            # pinned by test_statutory_immutability_p119.py)
            cursor.execute(
                "ALTER TABLE journal.entry DISABLE TRIGGER trg_journal_entry_no_delete"
            )
            try:
                cursor.execute("DELETE FROM journal.entry WHERE org_id = %s", [str(org_id)])
            finally:
                cursor.execute(
                    "ALTER TABLE journal.entry ENABLE TRIGGER trg_journal_entry_no_delete"
                )
            cursor.execute("DELETE FROM invoicing.contact WHERE org_id = %s", [str(org_id)])
            cursor.execute("DELETE FROM core.document_sequence WHERE org_id = %s", [str(org_id)])
            cursor.execute("DELETE FROM core.fiscal_period WHERE org_id = %s", [str(org_id)])
            cursor.execute("DELETE FROM core.fiscal_year WHERE org_id = %s", [str(org_id)])
            cursor.execute("DELETE FROM core.organisation WHERE id = %s", [str(org_id)])

    def setUp(self) -> None:

        self.org = Organisation.objects.create(
            name="Parallel Approval Org",
            legal_name="Parallel Approval Pte Ltd",
            # unique per run (the unmanaged-table teardown doctrine)
            uen=f"{uuid.uuid4().int % 10**9:09d}K",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M91111111X",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        DocumentSequence.objects.create(
            org=self.org,
            document_type="SALES_INVOICE",
            prefix="INV",
            next_number=1,
            padding=5,
        )
        # the journal-entry sequence the posting path allocates from
        DocumentSequence.objects.create(
            org=self.org,
            document_type="JOURNAL_ENTRY",
            prefix="JE",
            next_number=1,
            padding=5,
        )
        # the approving user (the journal posting stamps posted_by)
        self.user = AppUser.objects.create(
            email=f"parallel-{uuid.uuid4().hex[:8]}@ledgersg.sg",
            password="pbkdf2_sha256$fixed$hashvalue",
            is_active=True,
        )

        # the open fiscal period the approval guard requires
        fy = FiscalYear.objects.create(
            org=self.org,
            label="FY2026",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
        )
        FiscalPeriod.objects.create(
            org=self.org,
            fiscal_year=fy,
            label="2026-03",
            period_number=3,
            start_date=date(2026, 3, 1),
            end_date=date(2026, 3, 31),
            is_open=True,
        )

        # the accounting substrate the posting path resolves
        self.contact = Contact.objects.create(
            org=self.org,
            name="Parallel Customer",
            contact_type="CUSTOMER",
            email="parallel@example.com",
        )
        self.gst_output = Account.objects.create(
            org=self.org,
            code="2600",
            name="GST Output Tax",
            account_type="LIABILITY_CURRENT",
            is_system=True,
            is_active=True,
        )
        self.gst_input = Account.objects.create(
            org=self.org,
            code="1600",
            name="GST Input Tax",
            account_type="ASSET_CURRENT",
            is_system=True,
            is_active=True,
        )
        self.sales = Account.objects.create(
            org=self.org,
            code="4000",
            name="Sales Revenue",
            account_type="REVENUE",
            is_system=True,
            is_active=True,
        )
        self.ar = Account.objects.create(
            org=self.org,
            code="1200",
            name="Accounts Receivable",
            account_type="ASSET_CURRENT",
            is_system=True,
            is_active=True,
        )
        self.sr = TaxCode.objects.create(
            org=self.org,
            code="SR",
            name="Standard-Rated",
            description="Standard-Rated Supply",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            is_claimable=True,
            f5_supply_box=1,
            f5_tax_box=6,
            is_active=True,
            effective_from=date(2024, 1, 1),
        )

        # the N DRAFT fiscal documents the threads approve
        self.drafts = []
        for _ in range(THREADS):
            doc = InvoiceDocument.objects.create(
                org=self.org,
                contact=self.contact,
                document_type="SALES_INVOICE",
                document_number=f"DRAFT-{uuid.uuid4().hex[:12]}",
                issue_date=date(2026, 3, 10),
                due_date=date(2026, 4, 10),
                status="DRAFT",
                currency="SGD",
                exchange_rate=Decimal("1.0000"),
                total_excl=Decimal("100.00"),
                gst_total=Decimal("9.00"),
                total_incl=Decimal("109.00"),
            )
            InvoiceLine.objects.create(
                org=self.org,
                document=doc,
                line_number=1,
                description="parallel approval line",
                account=self.sales,
                quantity=Decimal("1"),
                unit_price=Decimal("100.00"),
                tax_code=self.sr,
                tax_rate=Decimal("0.0900"),
                line_amount=Decimal("100.00"),
                gst_amount=Decimal("9.00"),
                total_amount=Decimal("109.00"),
                base_line_amount=Decimal("100.00"),
                base_gst_amount=Decimal("9.00"),
            )
            self.drafts.append(doc)

    def tearDown(self) -> None:
        self._cleanup(self.org.id)

    def test_parallel_approvals_are_unique_and_contiguous(self) -> None:
        outcomes: list[tuple[bool, object]] = []

        def approve(doc_id):
            try:
                approved = DocumentService.approve_document(
                    org_id=self.org.id, document_id=doc_id, user=self.user
                )
                return True, approved.document_number
            except Exception as exc:  # noqa: BLE001 — the proof must NAME failures
                return False, f"{type(exc).__name__}: {exc}"

        with ThreadPoolExecutor(max_workers=THREADS) as pool:
            outcomes = list(pool.map(approve, [d.id for d in self.drafts]))

        failures = [o for ok, o in outcomes if not ok]
        assert not failures, f"a parallel approval failed: {failures}"

        numbers = [outcome for _, outcome in outcomes]
        assert len(set(numbers)) == THREADS, (
            f"DUPLICATE legal numbers allocated — the IRAS seriality defect "
            f"the audit named: {numbers}"
        )
        # contiguity: the sequence started at 1 → exactly {INV-00001..00004}
        expected = {f"INV-{i:05d}" for i in range(1, THREADS + 1)}
        assert set(numbers) == expected, (
            f"the issued series must be contiguous (no gaps): got {sorted(numbers)}"
        )

        # every approval posted its balanced journal entry
        from apps.core.models import JournalEntry

        entries = JournalEntry.objects.filter(org=self.org).all()
        assert entries.count() == THREADS, (
            f"each approval must post its journal entry: {entries.count()} != {THREADS}"
        )
        from apps.core.models import JournalLine

        for entry in entries:
            lines = JournalLine.objects.filter(entry=entry)
            debits = sum((line.debit or Decimal("0") for line in lines), Decimal("0"))
            credit_total = sum((line.credit or Decimal("0") for line in lines), Decimal("0"))
            assert debits == credit_total, (
                f"unbalanced journal {entry.reference}: {debits} != {credit_total}"
            )
