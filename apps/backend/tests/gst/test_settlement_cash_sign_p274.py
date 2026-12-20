"""P274 — the settlement cash arm's SIGN truth and the journal arm's
MEASURED cash leg (the eight reports' convergent settlement findings:
R1-HIGH-02 / R2-LSG24-H02 for the REFUND sign, and R1-FIN-01 /
R2-LSG24-H02 / R5-R16-H07 / R6-LSG27-H09 / R7-M02 / R8-AUD-H06 for
the journal arm, plus R1-MED-04's link-time guards).

**The findings (validated at source):**
1. ``get_settlement_position`` summed ``a.amount`` over ALL linked
   rows with no allocation-type sign adjustment — a REFUND allocation
   beside PAYMENTs against a positive liability INFLATED the
   reconciled figure (R1's live exhibit: liability 72, PAYMENT
   allocations 30+20 linked, REFUND allocation 20 linked →
   ``reconciled_cash=70.00`` instead of 30.00, shortfall 2.00
   instead of 42.00).
2. The journal arm credited the FULL allocation for any non-reversed
   linked journal entry without measuring its cash leg — a sales
   journal with NO bank/cash movement flipped a return to
   CASH_RECONCILED (R8's live exhibit E29b).
3. ``link_cash_evidence`` enforced the currency guard only for
   ``payment_id`` — a foreign-currency bank transaction linked with
   200 then evaluated to 0.00 at read; a journal with no cash leg
   linked without any guard at all.
"""

from __future__ import annotations

import uuid as uuid_mod
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import (
    Account,
    AppUser,
    BankAccount,
    GSTReturn,
    Organisation,
)
from common.exceptions import ValidationError
from tests.gst.test_settlement_cash_direction_p263 import (
    _bank_account,
    _bank_txn,
    _filed_return,
    _payment,
)

pytestmark = pytest.mark.django_db

HUNDRED = Decimal("100.00")
TWENTY = Decimal("20.00")
THIRTY = Decimal("30.00")


def _allocate(
    org: Organisation, user: AppUser, ret: GSTReturn, kind: str, amount: Decimal, ref: str
) -> Any:
    from apps.gst.services import GSTReturnService

    return GSTReturnService.record_allocation(
        org_id=org.id,
        return_id=ret.id,
        actor_id=user.id,
        allocation_type=kind,
        amount=amount,
        payment_date=timezone.localdate(),
        payment_reference=ref,
        idempotency_key="p274-" + ref + "-" + uuid_mod.uuid4().hex[:10],
    )


def _position(org: Organisation, ret: GSTReturn) -> dict[str, Any]:
    from apps.gst.services import GSTReturnService

    return GSTReturnService.get_settlement_position(org_id=org.id, return_id=ret.id)


def _fiscal_scaffolding(org: Organisation, user: AppUser) -> tuple[Any, Any]:
    """One shared FiscalYear/FiscalPeriod per org (the unique keys —
    (org, label) AND (org, start_date) — mean two journals in one
    test must never mint two fiscal years)."""
    from apps.core.models import FiscalPeriod, FiscalYear

    today = timezone.localdate()
    year = FiscalYear.objects.filter(
        org=org, start_date=today.replace(month=1, day=1)
    ).first()
    if year is None:
        year = FiscalYear.objects.create(
            id=uuid_mod.uuid4(),
            org=org,
            label=f"FY{today.year}-{uuid_mod.uuid4().hex[:6]}",
            start_date=today.replace(month=1, day=1),
            end_date=today.replace(month=12, day=31),
        )
    period = FiscalPeriod.objects.filter(
        org=org, fiscal_year=year, start_date=today.replace(day=1)
    ).first()
    if period is None:
        period = FiscalPeriod.objects.create(
            id=uuid_mod.uuid4(),
            org=org,
            fiscal_year=year,
            label=f"P{today.month}",
            period_number=today.month,
            start_date=today.replace(day=1),
            end_date=today,
        )
    return year, period


def _cash_journal(
    org: Organisation,
    user: AppUser,
    cash_amount: Decimal,
    *,
    cash_side: str = "credit",
    reversed_by: Any = None,
    is_reversed: bool = False,
) -> Any:
    """A POSTED, unreversed journal whose CASH leg is
    ``cash_amount`` on a bank/cash GL account — the credit side is
    money OUT (a PAYMENT), the debit side money IN (a REFUND)."""
    from apps.core.models import JournalEntry, JournalLine

    today = timezone.localdate()
    year, period = _fiscal_scaffolding(org, user)
    cash_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Cash GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    # P274: the cash account is IDENTIFIED the way the production
    # measurement identifies it — a BankAccount wrapping the GL
    # account (the standalone GL row would be an ordinary asset)
    BankAccount.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        account_name=f"Ops {uuid_mod.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid_mod.uuid4().hex[:10].upper(),
        currency="SGD",
        gl_account=cash_gl,
    )
    other_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Other GL {uuid_mod.uuid4().hex[:6]}",
        account_type="LIABILITY",
    )
    entry = JournalEntry.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry_number=uuid_mod.uuid4().int % 900000 + 100000,
        entry_date=today,
        source_type="MANUAL",
        reference="p274 measured cash leg",
        narration="p274",
        fiscal_year=year,
        fiscal_period=period,
        posted_at=timezone.now(),
        posted_by=user,
        is_reversed=is_reversed,
        reversed_by=reversed_by,
    )
    if cash_side == "credit":
        cash_credit, cash_debit = cash_amount, Decimal("0.00")
        other_credit, other_debit = Decimal("0.00"), cash_amount
    else:
        cash_credit, cash_debit = Decimal("0.00"), cash_amount
        other_credit, other_debit = cash_amount, Decimal("0.00")
    JournalLine.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry=entry,
        line_number=1,
        account=cash_gl,
        description="cash leg",
        debit=cash_debit,
        credit=cash_credit,
        base_debit=cash_debit,
        base_credit=cash_credit,
    )
    JournalLine.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry=entry,
        line_number=2,
        account=other_gl,
        description="offset leg",
        debit=other_debit,
        credit=other_credit,
        base_debit=other_debit,
        base_credit=other_credit,
    )
    return entry


def _non_cash_journal(org: Organisation, user: AppUser, amount: Decimal) -> Any:
    """A POSTED journal whose lines are BOTH non-cash GL accounts
    (the sales-invoice shape: AR against revenue — NO bank/cash
    movement at all)."""
    from apps.core.models import JournalEntry, JournalLine

    today = timezone.localdate()
    year, period = _fiscal_scaffolding(org, user)
    ar_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"AR GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    revenue_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Revenue GL {uuid_mod.uuid4().hex[:6]}",
        account_type="INCOME",
    )
    entry = JournalEntry.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry_number=uuid_mod.uuid4().int % 900000 + 100000,
        entry_date=today,
        source_type="MANUAL",
        reference="p274 non-cash journal",
        narration="p274",
        fiscal_year=year,
        fiscal_period=period,
        posted_at=timezone.now(),
        posted_by=user,
    )
    JournalLine.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry=entry,
        line_number=1,
        account=ar_gl,
        description="ar leg",
        debit=amount,
        credit=Decimal("0.00"),
        base_debit=amount,
        base_credit=Decimal("0.00"),
    )
    JournalLine.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        entry=entry,
        line_number=2,
        account=revenue_gl,
        description="revenue leg",
        debit=Decimal("0.00"),
        credit=amount,
        base_debit=Decimal("0.00"),
        base_credit=amount,
    )
    return entry


class TestRefundSignP274:
    def test_r1_a_refund_allocation_nets_against_payments(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A REFUND allocation beside PAYMENTs against a positive
        liability nets against them (the refund is legal here: the
        operator overpaid — the unlinked 42 PAYMENT allocation is
        the credit IRAS owes). The pre-P274 shape summed every
        allocation POSITIVELY: 30+20+20 = 70 reconciled instead of
        the honest 30 (R1's live exhibit class)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, Decimal("72.00"))
        a1 = _allocate(test_organisation, test_user, ret, "PAYMENT", THIRTY, "r1a")
        a2 = _allocate(test_organisation, test_user, ret, "PAYMENT", TWENTY, "r1b")
        # the overpay: an UNLINKED payment allocation creating the
        # refundable credit (payments 92 − liability 72 = 20)
        _allocate(
            test_organisation, test_user, ret, "PAYMENT", Decimal("42.00"), "r1d"
        )
        a3 = _allocate(test_organisation, test_user, ret, "REFUND", TWENTY, "r1c")
        pay1 = _payment(test_organisation, THIRTY)
        pay2 = _payment(test_organisation, TWENTY)
        refund_pay = _payment(test_organisation, TWENTY, ptype="RECEIVED")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=a1.id,
            payment_id=pay1.id,
        )
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=a2.id,
            payment_id=pay2.id,
        )
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=a3.id,
            payment_id=refund_pay.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == THIRTY, (
            "P274 r1 RED: the REFUND allocation must NET against the "
            f"payments (got reconciled {position['reconciled_cash']})"
        )
        assert position["cash_shortfall"] == Decimal("42.00")
        assert position["linked_sum"] == THIRTY, (
            "the linked_sum carries the same sign-adjusted basis "
            f"(got {position['linked_sum']})"
        )

    def test_r2_a_negative_liability_counts_refunds_positively(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A refund-pending return (liability −20): a REFUND
        allocation linked to a RECEIVED payment reconciles 20; a
        PAYMENT allocation against it nets DOWN (the mirror arm)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, Decimal("-20.00"))
        refund_alloc = _allocate(
            test_organisation, test_user, ret, "REFUND", TWENTY, "r2a"
        )
        refund_pay = _payment(test_organisation, TWENTY, ptype="RECEIVED")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=refund_alloc.id,
            payment_id=refund_pay.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == TWENTY
        assert position["cash_state"] == "CASH_RECONCILED"


class TestJournalMeasuredCashLegP274:
    def test_j1_a_non_cash_journal_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """R8's live exhibit: the sales journal (AR/revenue — no
        bank/cash movement) must NOT reconcile cash (the
        measured-journal doctrine replaces the explicit-journal
        doctrine)."""

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "j1")
        entry = _non_cash_journal(test_organisation, test_user, HUNDRED)
        # the SERVICE refuses an unmeasurable link (l2's own row) —
        # this row exercises the READ's defense-in-depth: a row that
        # already carries a non-cash link (the pre-P274 population)
        # must still measure ZERO, never the full allocation
        from apps.core.models import GSTSettlementAllocation as _Alloc

        _Alloc.objects.filter(id=alloc.id).update(
            linked_journal_entry_id=entry.id,
            linked_at=timezone.now(),
            linked_by="p274-j1",
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "P274 j1 RED: a non-cash journal must contribute ZERO "
            f"reconciled cash (got {position['reconciled_cash']})"
        )
        assert position["cash_state"] != "CASH_RECONCILED"

    def test_j2_a_matching_cash_leg_reconciles_up_to_its_magnitude(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A posted journal whose CASH leg is a credit (money OUT —
        the PAYMENT direction) reconciles up to that leg's
        magnitude."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "j2")
        entry = _cash_journal(test_organisation, test_user, HUNDRED, cash_side="credit")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=alloc.id,
            journal_entry_id=entry.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == HUNDRED
        assert position["cash_state"] == "CASH_RECONCILED"

    def test_j3_a_partial_cash_leg_caps_recognition(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A 40 cash leg on a 100 allocation reconciles 40 (the
        min(allocation, eligible cash) cap — never the declared
        allocation)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "j3")
        entry = _cash_journal(test_organisation, test_user, Decimal("40.00"), cash_side="credit")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=alloc.id,
            journal_entry_id=entry.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("40.00")
        assert position["cash_shortfall"] == Decimal("60.00")

    def test_j4_an_opposite_direction_cash_leg_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A DEBIT cash leg (money IN) on a PAYMENT allocation is
        the wrong direction — contributes ZERO."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "j4")
        entry = _cash_journal(test_organisation, test_user, HUNDRED, cash_side="debit")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=alloc.id,
            journal_entry_id=entry.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00")

    def test_j5_a_refund_allocation_needs_an_inbound_cash_leg(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The mirror: a REFUND allocation reconciles on a DEBIT cash
        leg (money back IN), never a credit."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, Decimal("-20.00"))
        alloc = _allocate(test_organisation, test_user, ret, "REFUND", TWENTY, "j5")
        entry = _cash_journal(test_organisation, test_user, TWENTY, cash_side="debit")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            allocation_id=alloc.id,
            journal_entry_id=entry.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == TWENTY


class TestLinkTimeGuardsP274:
    def test_l1_a_foreign_currency_bank_txn_is_refused_at_link_time(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """R1-MED-04: the bank-transaction arm enforces the SAME
        base-currency rule the payment arm enforces — at LINK time
        (never the link-200-then-read-0 shape)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "l1")
        usd_account = _bank_account(test_organisation, currency="USD")
        txn = _bank_txn(test_organisation, usd_account, Decimal("-100.00"))
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id,
                allocation_id=alloc.id,
                bank_transaction_id=txn.id,
            )
        assert exc.value.code == "cash_evidence_currency_mismatch"

    def test_l2_a_journal_without_a_cash_leg_is_refused_at_link_time(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The journal arm requires a measurable cash leg at LINK
        time (a non-cash journal is an attestation, not cash
        evidence)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "l2")
        entry = _non_cash_journal(test_organisation, test_user, HUNDRED)
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id,
                allocation_id=alloc.id,
                journal_entry_id=entry.id,
            )
        assert exc.value.code == "cash_evidence_journal_no_cash_leg"

    def test_l3_a_reversed_journal_is_refused_at_link_time(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A reversed journal entry is no evidence at all — refused
        at the link seam (the corrections-are-reversals doctrine)."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "l3")
        # the immutable-entries doctrine: the reversed pair is born
        # at CREATE time (a later UPDATE refuses at the trigger)
        reversal = _cash_journal(
            test_organisation, test_user, HUNDRED, cash_side="debit"
        )
        entry = _cash_journal(
            test_organisation,
            test_user,
            HUNDRED,
            cash_side="credit",
            reversed_by=reversal,
            is_reversed=True,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id,
                allocation_id=alloc.id,
                journal_entry_id=entry.id,
            )
        assert exc.value.code == "cash_evidence_journal_reversed"
