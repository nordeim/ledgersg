"""
P47/BE-P47-M2: the deposit-based posting for unallocated payments.

An unallocated RECEIVED payment posts `Cr AR` for its FULL amount while
no receivable is reduced (`_create_payment_journal_entry` posts the full
amount to the AR control account at creation; the allocations that
update the documents' amount_paid are a separate later step that posts
nothing) — the AR control account permanently disagrees with the
per-invoice subledger by the unapplied remainder. The live demo books:
19 unallocated RECEIVED payments x 10.90 = 207.10 of standing divergence
(the P44 journey's guard payments; the receive-payment form saves
unallocated payments for real users too).

The model this sprint ships (on the record in the P47 plan): the
allocation-aware posting. At creation, `Cr AR` only for the initial
allocations' total and the REMAINDER `Cr 2510 Deposits Received` (the
account seed_default_accounts creates for every org,
database_schema.sql §2902); the MADE twin `Dr AP` allocated / `Dr 1410
Deposits Paid` remainder. `allocate()` posts the clearing entry
(`Dr 2510 / Cr AR`, `Cr 1410 / Dr AP`) bounded by the payment's derived
deposit balance; `unallocate()` reverses the released slice; `void()`
reverses ALL the payment's entries. Backward-compatible by construction:
a payment posted under the old model (no deposit lines) derives deposit
balance 0, so no clearing is ever posted for it.
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest
from django.contrib.auth.hashers import make_password
from django.utils import timezone

from apps.banking.services import PaymentService
from apps.core.models import (
    Account,
    AppUser,
    BankAccount,
    Contact,
    FiscalPeriod,
    FiscalYear,
    InvoiceDocument,
    JournalEntry,
    Organisation,
    Payment,
    PaymentAllocation,
    Role,
    UserOrganisation,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    user_id = uuid.uuid4()
    user = AppUser.objects.create(
        id=user_id,
        email=f"p47_{user_id.hex[:8]}@example.com",
        full_name="P47 Deposit Posting User",
        is_active=True,
    )
    user.password = make_password("testpassword123")
    user.save()
    return user


@pytest.fixture
def org(user):
    org_id = uuid.uuid4()
    org = Organisation.objects.create(
        id=org_id,
        name="P47 Deposit Posting Org",
        uen="P47DEPOS1",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M87654321",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name="Owner", description="Full access")
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=date(2024, 1, 1),
        accepted_at=date(2024, 1, 1),
    )
    from apps.core.models import DocumentSequence

    for doc_type, prefix in [
        ("PAYMENT_RECEIVED", "RCPT-"),
        ("PAYMENT_MADE", "PAY-"),
        ("JOURNAL_ENTRY", "JE-"),
        ("SALES_INVOICE", "INV-"),
        ("PURCHASE_INVOICE", "BILL-"),
    ]:
        DocumentSequence.objects.create(
            org=org, document_type=doc_type, prefix=prefix, next_number=1, padding=5,
        )
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="Jan 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="Feb 2024",
        period_number=2,
        start_date=date(2024, 2, 1),
        end_date=date(2024, 2, 29),
        is_open=True,
    )
    return org


@pytest.fixture
def accounts(org):
    """The control set including the deposit accounts 2510/1410 (the
    ones seed_default_accounts creates for every real org)."""
    bank = Account.objects.create(
        org=org, code="1100", name="Bank Account", account_type="ASSET", is_bank=True
    )
    ar = Account.objects.create(
        org=org, code="1200", name="Accounts Receivable", account_type="ASSET"
    )
    deposits_paid = Account.objects.create(
        org=org, code="1410", name="Deposits Paid", account_type="ASSET"
    )
    ap = Account.objects.create(
        org=org, code="2100", name="Accounts Payable", account_type="LIABILITY"
    )
    deposits_received = Account.objects.create(
        org=org, code="2510", name="Deposits Received", account_type="LIABILITY"
    )
    return {
        "bank": bank,
        "ar": ar,
        "deposits_paid": deposits_paid,
        "ap": ap,
        "deposits_received": deposits_received,
    }


@pytest.fixture
def bank_account(org, accounts):
    return BankAccount.objects.create(
        org=org,
        account_name="Main Operating Account",
        bank_name="DBS Bank",
        account_number="1234567890",
        gl_account=accounts["bank"],
        is_active=True,
        paynow_type=None,
        paynow_id=None,
    )


@pytest.fixture
def customer(org):
    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P47 Customer Pte Ltd",
        email="customer@p47.example",
        is_customer=True,
        is_supplier=False,
        payment_terms_days=30,
    )


@pytest.fixture
def supplier(org):
    return Contact.objects.create(
        org=org,
        contact_type="SUPPLIER",
        name="P47 Supplier Pte Ltd",
        email="supplier@p47.example",
        is_customer=False,
        is_supplier=True,
        payment_terms_days=30,
    )


def _approved_invoice(org, contact, total_incl=Decimal("1090.0000"),
                       doc_type="SALES_INVOICE"):
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=f"{doc_type[:3]}-{uuid.uuid4().hex[:6].upper()}",
        contact=contact,
        issue_date=date(2024, 1, 1),
        due_date=date(2024, 1, 31),
        total_excl=(total_incl / Decimal("1.09")).quantize(Decimal("0.0001")),
        gst_total=(total_incl - total_incl / Decimal("1.09")).quantize(
            Decimal("0.0001")
        ),
        total_incl=total_incl,
        status="APPROVED",
    )


def _entry_lines(entry):
    return {
        line.account.code: (line.debit, line.credit)
        for line in entry.lines.select_related("account")
    }


class TestReceivedDepositPostingP47:
    def _create(self, org, bank_account, customer, user, amount,
                allocations=None):
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": amount,
            "payment_method": "BANK_TRANSFER",
        }
        if allocations is not None:
            data["allocations"] = allocations
        return PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )

    def _ar_credit(self, payment):
        entry = payment.journal_entry
        return sum(
            (line.credit for line in entry.lines.all()
             if line.account.code == "1200"),
            Decimal("0.0000"),
        )

    def test_unallocated_received_posts_to_deposits_not_ar(
        self, org, accounts, bank_account, customer, user
    ):
        """(i) RED: an unallocated RECEIVED payment posts Dr Bank full /
        Cr 2510 full and NO AR line (today: Cr AR full — the divergence
        source)."""
        payment = self._create(org, bank_account, customer, user,
                               Decimal("10.9000"))

        lines = _entry_lines(payment.journal_entry)
        assert lines[accounts["bank"].code][0] == Decimal("10.9000")
        ar_credit = lines.get(
            accounts["ar"].code, (Decimal("0.0000"), Decimal("0.0000"))
        )[1]
        assert ar_credit == Decimal("0.0000"), (
            "an unallocated payment must not touch the AR control account"
        )
        assert lines[accounts["deposits_received"].code][1] == Decimal("10.9000"), (
            "the unallocated remainder belongs in 2510 Deposits Received"
        )

    def test_fully_allocated_creation_posts_ar_only(
        self, org, accounts, bank_account, customer, user
    ):
        """(ii) The compat contract: a payment created WITH full
        allocations posts `Cr AR` for the allocated total and NO deposit
        line — byte-identical to the pre-P47 posting for this case."""
        invoice = _approved_invoice(org, customer)
        payment = self._create(
            org, bank_account, customer, user, Decimal("109.0000"),
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("109.0000")}
            ],
        )

        lines = _entry_lines(payment.journal_entry)
        assert lines[accounts["ar"].code][1] == Decimal("109.0000")
        assert accounts["deposits_received"].code not in lines, (
            "a fully-allocated payment posts no deposit line (compat)"
        )

    def test_partially_allocated_creation_splits(
        self, org, accounts, bank_account, customer, user
    ):
        """(iii) 100 with 40 allocated at creation: Cr AR 40 / Cr 2510 60."""
        invoice = _approved_invoice(org, customer)
        payment = self._create(
            org, bank_account, customer, user, Decimal("100.0000"),
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}
            ],
        )

        lines = _entry_lines(payment.journal_entry)
        assert lines[accounts["ar"].code][1] == Decimal("40.0000")
        assert lines[accounts["deposits_received"].code][1] == Decimal("60.0000")

    def test_later_allocate_posts_the_clearing_entry(
        self, org, accounts, bank_account, customer, user
    ):
        """(iv) allocate() on a deposit-carried payment posts the
        clearing `Dr 2510 / Cr AR` for the allocated slice; a second
        partial allocate (a different document — one allocation per
        payment-document pair) nets the remainder."""
        invoice = _approved_invoice(org, customer)
        invoice2 = _approved_invoice(org, customer)
        payment = self._create(org, bank_account, customer, user,
                               Decimal("100.0000"))

        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}
            ],
            user_id=user.id,
        )
        clearings = JournalEntry.objects.filter(
            org_id=org.id, source_id=payment.id,
        ).exclude(id=payment.journal_entry_id)
        clearing_lines = {
            line.account.code: (line.debit, line.credit)
            for entry in clearings
            for line in entry.lines.select_related("account")
        }
        assert clearing_lines[accounts["deposits_received"].code][0] == Decimal(
            "40.0000"
        )
        assert clearing_lines[accounts["ar"].code][1] == Decimal("40.0000")

        # the second slice clears the remainder (a different document —
        # the one-allocation-per-pair rule)
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice2.id, "allocated_amount": Decimal("60.0000")}
            ],
            user_id=user.id,
        )
        deposit_debits = sum(
            (
                line.debit
                for entry in JournalEntry.objects.filter(
                    org_id=org.id, source_id=payment.id
                ).exclude(id=payment.journal_entry_id)
                for line in entry.lines.all()
                if line.account.code == accounts["deposits_received"].code
            ),
            Decimal("0.0000"),
        )
        assert deposit_debits == Decimal("100.0000")

    def test_unallocate_reverses_the_released_slice(
        self, org, accounts, bank_account, customer, user
    ):
        """(vi) unallocate() posts the slice's return entry (Dr AR /
        Cr 2510) — the state returns to deposit-carried."""
        invoice = _approved_invoice(org, customer)
        payment = self._create(org, bank_account, customer, user,
                               Decimal("100.0000"))
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}
            ],
            user_id=user.id,
        )
        allocation = PaymentAllocation.objects.get(
            payment=payment, document=invoice
        )

        PaymentService.unallocate(
            org_id=org.id, allocation_id=allocation.id, user_id=user.id
        )

        # net across ALL the payment's entries: the deposit is back to
        # the full 100 and AR back to 0 (the state before the allocate)
        ar_net = sum(
            (
                line.credit - line.debit
                for entry in JournalEntry.objects.filter(
                    org_id=org.id, source_id=payment.id
                )
                for line in entry.lines.all()
                if line.account.code == accounts["ar"].code
            ),
            Decimal("0.0000"),
        )
        deposit_net = sum(
            (
                line.credit - line.debit
                for entry in JournalEntry.objects.filter(
                    org_id=org.id, source_id=payment.id
                )
                for line in entry.lines.all()
                if line.account.code == accounts["deposits_received"].code
            ),
            Decimal("0.0000"),
        )
        assert ar_net == Decimal("0.0000")
        assert deposit_net == Decimal("100.0000")

    def test_void_reverses_all_the_payments_entries(
        self, org, accounts, bank_account, customer, user
    ):
        """(vii) void() reverses the creation AND the clearings — the
        ledger nets back to zero across the payment's whole entry set
        (each original's reversal rides reversed_by)."""
        invoice = _approved_invoice(org, customer)
        payment = self._create(org, bank_account, customer, user,
                               Decimal("100.0000"))
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}
            ],
            user_id=user.id,
        )

        PaymentService.void(
            org_id=org.id, payment_id=payment.id,
            reason="P47 void test", user_id=user.id,
        )

        payment_entries = list(
            JournalEntry.objects.filter(
                org_id=org.id, source_id=payment.id
            ) | JournalEntry.objects.filter(id=payment.journal_entry_id)
        )
        # the reversals: each original's reversed_by (immutability —
        # corrections are reversals, never edits)
        for entry in list(payment_entries):
            if entry.reversed_by_id:
                payment_entries.append(entry.reversed_by)
        for code in ("1100", "1200", "2510"):
            net = sum(
                (
                    line.debit - line.credit
                    for entry in payment_entries
                    for line in entry.lines.select_related("account")
                    if line.account.code == code
                ),
                Decimal("0.0000"),
            )
            assert net == Decimal("0.0000"), (
                f"the void must reverse the payment's whole entry set "
                f"(account {code} nets {net})"
            )

    def test_old_model_payment_allocates_without_a_clearing(
        self, org, accounts, bank_account, customer, user
    ):
        """(viii) COMPAT: a payment whose entries carry NO deposit lines
        (the old-model shape) derives deposit balance 0 — allocate() posts
        NO clearing for it (the old semantics preserved). The old shape
        is constructed directly through the ORM (entries are immutable —
        the mutation trigger blocks edits; INSERTs are the service's own
        path)."""
        invoice = _approved_invoice(org, customer)
        # build the old-model payment directly: a payment row + the
        # old-shape entry (Cr AR full, no deposit line)

        payment = Payment.objects.create(
            org=org,
            payment_type="RECEIVED",
            payment_number="RCP-OLD01",
            payment_date=date(2024, 1, 15),
            contact=customer,
            bank_account=bank_account,
            currency="SGD",
            exchange_rate=Decimal("1.000000"),
            amount=Decimal("100.0000"),
            base_amount=Decimal("100.0000"),
            fx_gain_loss=Decimal("0.0000"),
            payment_method="BANK_TRANSFER",
            payment_reference="",
            notes="",
            is_reconciled=False,
            is_voided=False,
        )
        from apps.core.models import JournalLine

        entry = JournalEntry.objects.create(
            org=org,
            fiscal_year_id=FiscalPeriod.objects.get(
                org=org, start_date=date(2024, 1, 1)
            ).fiscal_year_id,
            fiscal_period=FiscalPeriod.objects.get(
                org=org, start_date=date(2024, 1, 1)
            ),
            entry_number=1,
            entry_date=date(2024, 1, 15),
            source_type="PAYMENT_RECEIVED",
            narration="old-model entry (fixture)",
            source_id=payment.id,
            posted_by=user,
            posted_at=timezone.now(),
        )
        JournalLine.objects.create(
            org=org,
            entry=entry,
            account=accounts["bank"],
            debit=Decimal("100.0000"),
            credit=Decimal("0.0000"),
            line_number=1,
            description="old-model bank line (fixture)",
        )
        JournalLine.objects.create(
            org=org,
            entry=entry,
            account=accounts["ar"],
            debit=Decimal("0.0000"),
            credit=Decimal("100.0000"),
            line_number=2,
            description="old-model AR line (fixture)",
        )
        payment.journal_entry = entry
        payment.save()

        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": invoice.id, "allocated_amount": Decimal("100.0000")}
            ],
            user_id=user.id,
        )

        clearings = JournalEntry.objects.filter(
            org_id=org.id, source_id=payment.id
        ).exclude(id=payment.journal_entry_id)
        assert clearings.count() == 0, (
            "an old-model payment (no deposit lines) must keep its old "
            "allocate semantics — no clearing entry"
        )


class TestMadeDepositPostingP47:
    def test_unallocated_made_posts_to_deposits_paid_not_ap(
        self, org, accounts, bank_account, supplier, user
    ):
        """(v) The MADE twin: Dr 1410 full, no AP line; a later allocate
        clears Cr 1410 / Dr AP."""
        payment = PaymentService.create_made(
            org_id=org.id,
            data={
                "contact_id": supplier.id,
                "bank_account_id": bank_account.id,
                "payment_date": date(2024, 1, 15),
                "amount": Decimal("100.0000"),
                "payment_method": "BANK_TRANSFER",
            },
            user_id=user.id,
        )

        lines = _entry_lines(payment.journal_entry)
        assert lines[accounts["deposits_paid"].code][0] == Decimal("100.0000")
        assert lines.get(accounts["ap"].code, (0, 0))[0] == Decimal("0.0000")

        bill = _approved_invoice(org, supplier, doc_type="PURCHASE_INVOICE")
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[
                {"document_id": bill.id, "allocated_amount": Decimal("100.0000")}
            ],
            user_id=user.id,
        )
        clearing_lines = {
            line.account.code: (line.debit, line.credit)
            for entry in JournalEntry.objects.filter(
                org_id=org.id, source_id=payment.id
            ).exclude(id=payment.journal_entry_id)
            for line in entry.lines.select_related("account")
        }
        assert clearing_lines[accounts["deposits_paid"].code][1] == Decimal(
            "100.0000"
        )
        assert clearing_lines[accounts["ap"].code][0] == Decimal("100.0000")
