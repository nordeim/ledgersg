"""
P48/BE-P48-M1+M2+M3: the posting-basis truth — the recognition seam.

The P47 deposit-posting model shipped three defects in the entry-level
posting code (each reproduced by execution on the base tree through the
scratch probes before this file was written):

M1 (High) — the creation-recognition double-post: a payment created WITH
partial allocations posts the allocated slice's AR/AP leg TWICE — once in
the creation entry (correct), once as a spurious clearing from the
follow-on allocate() call inside create_*_with_allocations. Probe: a
100.00 RECEIVED payment with 40.00 allocated at creation posts 2 entries;
the AR net is -80.00 (should be -40.00); the 2510 net is 20.00 (should be
60.00). Real-user-reachable: the receive/make-payment forms submit inline
allocations with the create payload.

M2 (Medium) — the FX-basis mismatch: at exchange_rate != 1 the P47
arithmetic mixes the payment-currency and base-currency bases (the
initial-allocated total, the clearing bound, the unallocate return). Probe:
a USD 1,000.00 payment at 1.350000 with 600.00 allocated posts
AR -1,200.00 / 2510 +150.00 (should be -810.00 / +540.00).

M3 (Medium) — the unallocate return misses the creation-recognized slice:
releasing an allocation whose AR/AP leg was recognized AT CREATION leaves
the control account credited while no subledger allocation backs it (R
must equal the allocations' base total; the release path broke the
identity). Probe: after the release, the AR net is -40.00 with the
allocation deleted (should be 0.00 — the payment returns to a pure
advance).

The gates below assert the entry sets ACROSS ALL the payment's entries
(the source_id=payment.id join), not just the creation entry — the P47
gate class that let the double-post through asserted the creation entry
only.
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
    DocumentSequence,
    FiscalPeriod,
    FiscalYear,
    InvoiceDocument,
    JournalEntry,
    JournalLine,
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
        email=f"p48_{user_id.hex[:8]}@example.com",
        full_name="P48 Posting Basis User",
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
        name="P48 Posting Basis Org",
        uen="P48BASIS1",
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
    for doc_type, prefix in [
        ("PAYMENT_RECEIVED", "RCPT-"),
        ("PAYMENT_MADE", "PAY-"),
        ("JOURNAL_ENTRY", "JE-"),
        ("SALES_INVOICE", "INV-"),
        ("PURCHASE_INVOICE", "BILL-"),
    ]:
        DocumentSequence.objects.create(
            org=org,
            document_type=doc_type,
            prefix=prefix,
            next_number=1,
            padding=5,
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
        name="P48 Customer Pte Ltd",
        email="customer@p48.example",
        is_customer=True,
        is_supplier=False,
        payment_terms_days=30,
    )


@pytest.fixture
def supplier(org):
    return Contact.objects.create(
        org=org,
        contact_type="SUPPLIER",
        name="P48 Supplier Pte Ltd",
        email="supplier@p48.example",
        is_customer=False,
        is_supplier=True,
        payment_terms_days=30,
    )


def _approved_document(org, contact, total_incl=Decimal("1090.0000"), doc_type="SALES_INVOICE"):
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=f"{doc_type[:3]}-{uuid.uuid4().hex[:6].upper()}",
        contact=contact,
        issue_date=date(2024, 1, 1),
        due_date=date(2024, 1, 31),
        total_excl=(total_incl / Decimal("1.09")).quantize(Decimal("0.0001")),
        base_total_amount=(total_incl / Decimal("1.09")).quantize(Decimal("0.0001")),
        base_total_gst=Decimal("0"),
        gst_total=(total_incl - total_incl / Decimal("1.09")).quantize(Decimal("0.0001")),
        total_incl=total_incl,
        status="APPROVED",
    )


def _payment_entries(payment):
    """Every journal entry the payment owns (the void path's own
    convention): the source_id join + the creation entry, and each
    original's reversal (immutability — corrections are reversals,
    never edits; the reversals ride reversed_by and do NOT carry
    source_id themselves)."""
    entries = list(
        JournalEntry.objects.filter(org_id=payment.org_id, source_id=payment.id)
        | JournalEntry.objects.filter(id=payment.journal_entry_id)
    )
    for entry in list(entries):
        if entry.reversed_by_id:
            entries.append(entry.reversed_by)
    return entries


def _net(payment, code):
    """The net debit flow of `code` across ALL the payment's entries —
    the P48 gates assert totals over the whole entry set, never just the
    creation entry (the P47 gate class that let the double-post
    through)."""
    debit = Decimal("0.0000")
    credit = Decimal("0.0000")
    for line in JournalLine.objects.filter(entry__in=_payment_entries(payment), account__code=code):
        debit += line.debit
        credit += line.credit
    return debit - credit


class TestReceivedCreationRecognitionP48:
    """M1: the partial-allocation-at-creation single-entry contract."""

    def _create(self, org, bank_account, customer, user, amount, allocations=None, **extra):
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": amount,
            "payment_method": "BANK_TRANSFER",
            **extra,
        }
        if allocations is not None:
            data["allocations"] = allocations
        return PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )

    def test_partial_allocation_at_creation_posts_one_entry(
        self, org, accounts, bank_account, customer, user
    ):
        """(i) M1: 100.00 with 40.00 allocated at creation posts exactly
        ONE entry; the AR net across the payment's whole entry set is
        -40.00; the 2510 net is +60.00 (today: 2 entries, -80.00,
        +20.00)."""
        invoice = _approved_document(org, customer)
        payment = self._create(
            org,
            bank_account,
            customer,
            user,
            Decimal("100.0000"),
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}],
        )

        assert len(_payment_entries(payment)) == 1, (
            "the create-payload allocations' AR leg is posted at creation; "
            "the follow-on allocate() must not post a clearing for the "
            "same slice (the double-post)"
        )
        assert _net(payment, "1200") == Decimal("-40.0000"), (
            "the AR recognition must equal the allocated slice, exactly once"
        )
        assert _net(payment, "2510") == Decimal("-60.0000"), (
            "the deposit standing must equal the unallocated remainder"
        )
        assert _net(payment, "1100") == Decimal("100.0000")

    def test_fully_allocated_creation_unchanged(self, org, accounts, bank_account, customer, user):
        """(control — the P47 compat contract holds after the fix): a
        payment created WITH full allocations posts AR only, no deposit
        line, one entry."""
        invoice = _approved_document(org, customer)
        payment = self._create(
            org,
            bank_account,
            customer,
            user,
            Decimal("109.0000"),
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("109.0000")}],
        )
        assert len(_payment_entries(payment)) == 1
        assert _net(payment, "1200") == Decimal("-109.0000")
        assert _net(payment, "2510") == Decimal("0.0000")

    def test_made_t_partial_allocation_at_creation_one_entry(
        self, org, accounts, bank_account, supplier, user
    ):
        """(ii) M1 twin: the MADE path's own creation-allocated slice —
        one entry; AP net +40.00; 1410 net -60.00."""
        bill = _approved_document(org, supplier, doc_type="PURCHASE_INVOICE")
        data = {
            "contact_id": supplier.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("100.0000"),
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": bill.id, "allocated_amount": Decimal("40.0000")}],
        }
        payment = PaymentService.create_made_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )
        assert len(_payment_entries(payment)) == 1, "the MADE twin of (i)"
        assert _net(payment, "2100") == Decimal("40.0000")
        assert _net(payment, "1410") == Decimal("60.0000")
        assert _net(payment, "1100") == Decimal("-100.0000")


class TestFxBasisP48:
    """M2: the base basis on the FX paths (one basis per thread — the
    PaymentAllocation.base_allocated_amount convention)."""

    def _create_fx(self, org, bank_account, customer, user, amount, rate, allocations=None):
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": amount,
            "currency": "USD",
            "exchange_rate": rate,
            "payment_method": "BANK_TRANSFER",
        }
        if allocations is not None:
            data["allocations"] = allocations
        return PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )

    def test_fx_partial_allocation_at_creation_posts_base(
        self, org, accounts, bank_account, customer, user
    ):
        """(iii) M1+M2: a USD 1,000.00 payment at 1.350000 with 600.00
        USD allocated at creation posts the AR leg in the BASE basis
        (810.00) and the deposit the BASE remainder (540.00); one entry
        (today: AR -1,200.00 / 2510 +150.00 across 2 entries — both
        defects stacked)."""
        invoice = _approved_document(org, customer)
        payment = self._create_fx(
            org,
            bank_account,
            customer,
            user,
            Decimal("1000.00"),
            Decimal("1.350000"),
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("600.00")}],
        )
        assert payment.base_amount == Decimal("1350.0000")

        assert len(_payment_entries(payment)) == 1
        assert _net(payment, "1200") == Decimal("-810.0000"), (
            "the AR leg must post the allocated slice in the base basis "
            "(600.00 x 1.35 = 810.00), never the payment-currency total"
        )
        assert _net(payment, "2510") == Decimal("-540.0000"), (
            "the deposit remainder must be the base-basis difference (1,350.00 - 810.00 = 540.00)"
        )
        assert _net(payment, "1100") == Decimal("1350.0000")

    def test_fx_later_allocate_clears_in_base(self, org, accounts, bank_account, customer, user):
        """(iv) M2: a USD payment created unallocated, then a LATER
        400.00 USD allocation: the clearing posts the BASE 540.00 on
        both legs (today: 400.00 — the payment-currency total min'd
        against the base standing)."""
        invoice = _approved_document(org, customer)
        payment = self._create_fx(
            org,
            bank_account,
            customer,
            user,
            Decimal("1000.00"),
            Decimal("1.350000"),
        )

        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("400.00")}],
            user_id=user.id,
        )

        clearings = [e for e in _payment_entries(payment) if e.id != payment.journal_entry_id]
        clearing_lines = {
            line.account.code: (line.debit, line.credit)
            for entry in clearings
            for line in entry.lines.select_related("account")
        }
        assert clearing_lines["2510"][0] == Decimal("540.0000"), (
            "the clearing must post the base-basis allocated slice (400.00 x 1.35 = 540.00)"
        )
        assert clearing_lines["1200"][1] == Decimal("540.0000")

    def test_fx_allocation_stores_base_amount(self, org, bank_account, customer, user):
        """(M2 companion): the allocation row's base_allocated_amount
        is the same 810.00 the entry posts (the one-basis invariant —
        the subledger and the control leg must be able to tie)."""
        invoice = _approved_document(org, customer)
        payment = self._create_fx(
            org,
            bank_account,
            customer,
            user,
            Decimal("1000.00"),
            Decimal("1.350000"),
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("600.00")}],
        )
        alloc = PaymentAllocation.objects.get(payment=payment)
        assert alloc.base_allocated_amount == Decimal("810.0000")
        assert _net(payment, "1200") == Decimal("-810.0000")


class TestUnallocateRecognitionP48:
    """M3: the release path returns the creation-recognized slice."""

    def test_unallocate_initial_allocation_returns_recognition(
        self, org, accounts, bank_account, customer, user
    ):
        """(v) M3: the 100.00/40.00 creation-allocated payment, then
        UNALLOCATE the 40.00: the AR net across the payment's whole
        entry set returns to 0.00 and the 2510 net to +100.00 (the
        payment returns to a pure advance; today: -40.00 / +60.00 — the
        creation slice stays recognized with no allocation backing
        it)."""
        invoice = _approved_document(org, customer)
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("100.0000"),
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}],
        }
        payment = PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )
        allocation = PaymentAllocation.objects.get(payment=payment)

        PaymentService.unallocate(org_id=org.id, allocation_id=allocation.id, user_id=user.id)

        assert _net(payment, "1200") == Decimal("0.0000"), (
            "releasing the creation-recognized slice must return the AR "
            "recognition — the payment becomes a pure advance again"
        )
        assert _net(payment, "2510") == Decimal("-100.0000")
        invoice.refresh_from_db()
        assert invoice.amount_paid == Decimal("0.0000")

    def test_fx_unallocate_returns_base(self, org, accounts, bank_account, customer, user):
        """(vi) M3+M2: the FX twin — the return posts in the base basis
        (the released slice's 810.00 returns to 2510)."""
        invoice = _approved_document(org, customer)
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("1000.00"),
            "currency": "USD",
            "exchange_rate": Decimal("1.350000"),
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": invoice.id, "allocated_amount": Decimal("600.00")}],
        }
        payment = PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )
        allocation = PaymentAllocation.objects.get(payment=payment)

        PaymentService.unallocate(org_id=org.id, allocation_id=allocation.id, user_id=user.id)

        assert _net(payment, "1200") == Decimal("0.0000")
        assert _net(payment, "2510") == Decimal("-1350.0000")

    def test_unallocate_later_allocation_still_clears_back(
        self, org, accounts, bank_account, customer, user
    ):
        """(vii) control — the P47 gate class must stay green: a payment
        created unallocated then allocated later then unallocated: the
        return reverses the clearing exactly (AR net 0; the deposit
        returns to full standing)."""
        invoice = _approved_document(org, customer)
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("100.0000"),
            "payment_method": "BANK_TRANSFER",
        }
        payment = PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )
        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}],
            user_id=user.id,
        )
        allocation = PaymentAllocation.objects.get(payment=payment)

        PaymentService.unallocate(org_id=org.id, allocation_id=allocation.id, user_id=user.id)

        assert _net(payment, "1200") == Decimal("0.0000")
        assert _net(payment, "2510") == Decimal("-100.0000")

    def test_old_model_payment_unallocates_without_return(
        self, org, accounts, bank_account, customer, user
    ):
        """(viii) control — the P47 compat contract: a payment whose
        entries carry NO deposit lines (the old-model shape) allocates
        without a clearing and unallocates without a return (the
        old-model semantics preserved by construction)."""
        invoice = _approved_document(org, customer)
        payment = Payment.objects.create(
            org=org,
            payment_type="RECEIVED",
            payment_number="RCP-OLD48",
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
            fiscal_period=FiscalPeriod.objects.get(org=org, start_date=date(2024, 1, 1)),
            entry_number=1,
            entry_date=date(2024, 1, 15),
            source_type="PAYMENT_RECEIVED",
            narration="old-model entry (fixture)",
            source_id=payment.id,
            posted_by=user,
            posted_at=timezone.now(),
        )
        # P236: base columns explicit (rate 1 ⇒ base = transaction) —
        # the validate_balance per-line consistency arm refuses a
        # zeroed-base line at SET CONSTRAINTS ALL IMMEDIATE.
        JournalLine.objects.create(
            org=org,
            entry=entry,
            account=accounts["bank"],
            debit=Decimal("100.0000"),
            credit=Decimal("0.0000"),
            base_debit=Decimal("100.0000"),
            base_credit=Decimal("0.0000"),
            line_number=1,
            description="old-model bank line (fixture)",
        )
        JournalLine.objects.create(
            org=org,
            entry=entry,
            account=accounts["ar"],
            debit=Decimal("0.0000"),
            credit=Decimal("100.0000"),
            base_debit=Decimal("0.0000"),
            base_credit=Decimal("100.0000"),
            line_number=2,
            description="old-model AR line (fixture)",
        )
        payment.journal_entry = entry
        payment.save()

        PaymentService.allocate(
            org_id=org.id,
            payment_id=payment.id,
            allocations=[{"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}],
            user_id=user.id,
        )
        assert len(_payment_entries(payment)) == 1, "no clearing for old model"

        allocation = PaymentAllocation.objects.get(payment=payment)
        PaymentService.unallocate(org_id=org.id, allocation_id=allocation.id, user_id=user.id)
        assert len(_payment_entries(payment)) == 1, (
            "no return for old model — the old semantics preserved"
        )
        assert _net(payment, "1200") == Decimal("-100.0000")

    def test_fully_allocated_at_creation_unallocate_no_return(
        self, org, accounts, bank_account, customer, user
    ):
        """(ix) control — the registered residual (INFO-48-1): a
        FULLY-allocated-at-creation payment's entry shape is
        byte-identical to the old model's (the P47 compat contract), so
        unallocating one posts no return — the conservative
        never-re-raise choice; the attribution is impossible without
        persisted recognition state."""
        invoice = _approved_document(org, customer)
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("109.0000"),
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": invoice.id, "allocated_amount": Decimal("109.0000")}],
        }
        payment = PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )
        allocation = PaymentAllocation.objects.get(payment=payment)

        PaymentService.unallocate(org_id=org.id, allocation_id=allocation.id, user_id=user.id)
        assert len(_payment_entries(payment)) == 1, (
            "no return for the fully-allocated-at-creation shape — "
            "indistinguishable from the old model (INFO-48-1)"
        )

    def test_void_reverses_the_whole_creation_allocated_set(
        self, org, accounts, bank_account, customer, user
    ):
        """(x) regression: VOID on the creation-allocated payment
        reverses the whole entry set — every account returns to its
        pre-payment balance."""
        invoice = _approved_document(org, customer)
        data = {
            "contact_id": customer.id,
            "bank_account_id": bank_account.id,
            "payment_date": date(2024, 1, 15),
            "amount": Decimal("100.0000"),
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": invoice.id, "allocated_amount": Decimal("40.0000")}],
        }
        payment = PaymentService.create_received_with_allocations(
            org_id=org.id, data=data, user_id=user.id
        )

        PaymentService.void(
            org_id=org.id,
            payment_id=payment.id,
            reason="P48 void regression gate",
            user_id=user.id,
        )

        assert _net(payment, "1200") == Decimal("0.0000")
        assert _net(payment, "2510") == Decimal("0.0000")
        assert _net(payment, "1100") == Decimal("0.0000")
