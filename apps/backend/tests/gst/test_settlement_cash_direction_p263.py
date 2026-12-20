"""P263 TDD module (Wave A2) — the settlement cash DIRECTION truth
(the 2026-12-19 audit cohort's FIN-01/GST-01(r15)/M04(r12/r14)
family: reports 11/12/14/15).

The validated bug (this sandbox, arithmetic traced at source):
`get_settlement_position`'s cash block reads the linked bank
transaction's RAW SIGNED amount (positive = credit in, negative =
debit out per the BankTransaction model) straight into
`reconciled += ev` — an ordinary S$100 outgoing payment (a −100
debit) on a S$100 liability produced reconciled −100, shortfall 200,
PARTIAL_CASH_LINKED (the reports' own exhibit). The same block also
never checks evidence direction, void state or (for bank rows)
currency, and counts reversed journal entries in full.

The rows (the reports' own acceptance matrix):
- d1  a correctly-directed bank DEBIT (−100) on a PAYMENT allocation
      reconciles its magnitude (min(allocation, |evidence|)).
- d2  a WRONG-direction bank credit (+100) on a PAYMENT allocation
      contributes ZERO (never a negative reconciliation).
- d3  a voided payment contributes ZERO.
- d4  a wrong-direction payment type (RECEIVED on a PAYMENT
      allocation) contributes ZERO.
- d5  a bank txn in a foreign-currency account contributes ZERO.
- d6  a reversed journal entry contributes ZERO.
- d7  excess evidence (a −150 debit on a 100 allocation) reconciles
      100 and surfaces the 50 unmatched.

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Wave A.
"""

from __future__ import annotations

import uuid as uuid_mod
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import (
    Account,
    AppUser,
    BankAccount,
    BankTransaction,
    Contact,
    GSTReturn,
    Organisation,
    Payment,
)

pytestmark = pytest.mark.django_db

HUNDRED = Decimal("100.00")


def _filed_return(org: Organisation, box8: Decimal) -> GSTReturn:
    period_end = timezone.localdate().replace(day=1) - timedelta(days=1)
    # P274 (the fresh-environment audit's date-fragility find): the
    # pre-P274 `today - 20 days` lands on a MONTH'S DAY 1 when the
    # Asia/Singapore civil date has rolled past midnight (the sandbox
    # runs UTC) — period_end.replace(day=1) == period_end then, and
    # chk_return_dates (period_end > period_start) refuses the row.
    # The previous month's LAST day is always a valid statutory
    # period end on any calendar day.
    # the chk_box8_net parity: box8 = box6 − box7, always
    if box8 >= 0:
        box6, box7 = box8 + Decimal("1.00"), Decimal("1.00")
    else:
        box6, box7 = Decimal("0.00"), -box8
    return GSTReturn.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        return_type="F5",
        period_start=period_end.replace(day=1),
        period_end=period_end,
        status="FILED",
        filing_due_date=period_end + timedelta(days=30),
        filed_at=timezone.now(),
        box6_output_tax=box6,
        box7_input_tax_claimable=box7,
        box8_net_gst=box8,
    )


def _bank_account(org: Organisation, currency: str = "SGD") -> BankAccount:
    gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Bank GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    return BankAccount.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        account_name=f"Ops {uuid_mod.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid_mod.uuid4().hex[:10].upper(),
        currency=currency,
        gl_account=gl,
    )


def _bank_txn(org: Organisation, account: BankAccount, amount: Decimal) -> BankTransaction:
    return BankTransaction.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        bank_account=account,
        transaction_date=timezone.localdate(),
        description=f"p263 {amount}",
        amount=amount,
    )


def _payment(
    org: Organisation,
    amount: Decimal,
    ptype: str = "MADE",
    void: bool = False,
) -> Payment:
    contact = Contact.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        contact_type="SUPPLIER",
        name=f"IRAS {uuid_mod.uuid4().hex[:6]}",
    )
    account = _bank_account(org)
    return Payment.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        payment_type=ptype,
        payment_number=f"PAY-{uuid_mod.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency="SGD",
        amount=amount,
        base_amount=amount,
        contact=contact,
        bank_account=account,
        is_voided=void,
    )


def _journal_entry(
    org: Organisation, user: AppUser, reversed_entry: bool = False
) -> Any:
    from apps.core.models import FiscalPeriod, FiscalYear, JournalEntry

    year = FiscalYear.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        label=f"FY{timezone.localdate().year}",
        start_date=timezone.localdate().replace(month=1, day=1),
        end_date=timezone.localdate().replace(month=12, day=31),
    )
    period = FiscalPeriod.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        fiscal_year=year,
        label=f"P{timezone.localdate().month}",
        period_number=timezone.localdate().month,
        start_date=timezone.localdate().replace(day=1),
        end_date=timezone.localdate(),
    )
    from apps.core.models import JournalLine

    cash_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"Cash GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    gst_gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
        name=f"GST GL {uuid_mod.uuid4().hex[:6]}",
        account_type="LIABILITY",
    )

    def _entry(reversed_by: Any = None, is_reversed: bool = False) -> Any:
        entry = JournalEntry.objects.create(
            id=uuid_mod.uuid4(),
            org=org,
            entry_number=uuid_mod.uuid4().int % 900000 + 100000,
            entry_date=timezone.localdate(),
            source_type="MANUAL",
            reference="p263 journal",
            narration="p263 cash leg",
            fiscal_year=year,
            fiscal_period=period,
            posted_at=timezone.now(),
            posted_by=user,
            is_reversed=is_reversed,
            reversed_by=reversed_by,
        )
        # the ≥2-line + balanced contract the P243 deferred trigger
        # enforces on every entry
        JournalLine.objects.create(
            id=uuid_mod.uuid4(),
            org=org,
            entry=entry,
            line_number=1,
            account=cash_gl,
            description="cash leg",
            debit=Decimal("100.00"),
            credit=Decimal("0.00"),
            base_debit=Decimal("100.00"),
            base_credit=Decimal("0.00"),
        )
        JournalLine.objects.create(
            id=uuid_mod.uuid4(),
            org=org,
            entry=entry,
            line_number=2,
            account=gst_gl,
            description="gst leg",
            debit=Decimal("0.00"),
            credit=Decimal("100.00"),
            base_debit=Decimal("0.00"),
            base_credit=Decimal("100.00"),
        )
        return entry

    if not reversed_entry:
        return _entry()
    # a REVERSED entry is immutable evidence of its own undoing: the
    # chk_reversal_consistency pair (is_reversed=true requires the
    # reversed_by pointer) — the reversal entry exists first, then the
    # reversed original points at it
    reversal = _entry()
    return _entry(reversed_by=reversal, is_reversed=True)


def _position(org: Organisation, ret: GSTReturn) -> dict[str, Any]:
    from apps.gst.services import GSTReturnService

    return GSTReturnService.get_settlement_position(org_id=org.id, return_id=ret.id)


class TestSettlementCashDirectionP263:
    def test_d1_the_directed_bank_debit_reconciles(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d1",
            idempotency_key="p263-d1-" + uuid_mod.uuid4().hex[:10],
        )
        txn = _bank_txn(test_organisation, _bank_account(test_organisation), Decimal("-100.00"))
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            bank_transaction_id=txn.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == HUNDRED, (
            "P263 d1 RED: a correctly-directed −100 bank debit on a "
            "100 payable must reconcile 100 (got "
            f"{position['reconciled_cash']} — the signed-amount bug "
            "reads it as a negative reconciliation)"
        )
        assert position["cash_shortfall"] == Decimal("0.00")
        assert position["cash_state"] == "CASH_RECONCILED"

    def test_d2_the_wrong_direction_bank_credit_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d2",
            idempotency_key="p263-d2-" + uuid_mod.uuid4().hex[:10],
        )
        txn = _bank_txn(test_organisation, _bank_account(test_organisation), Decimal("100.00"))
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            bank_transaction_id=txn.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "an incoming credit cannot settle an outgoing payable "
            f"(got reconciled {position['reconciled_cash']})"
        )
        assert position["cash_shortfall"] == HUNDRED
        assert position["cash_state"] == "PARTIAL_CASH_LINKED"

    def test_d3_the_voided_payment_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d3",
            idempotency_key="p263-d3-" + uuid_mod.uuid4().hex[:10],
        )
        pay = _payment(test_organisation, HUNDRED, void=True)
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            payment_id=pay.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "a voided payment is not cash evidence "
            f"(got {position['reconciled_cash']})"
        )
        assert position["cash_state"] == "PARTIAL_CASH_LINKED"

    def test_d4_the_wrong_direction_payment_type_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d4",
            idempotency_key="p263-d4-" + uuid_mod.uuid4().hex[:10],
        )
        pay = _payment(test_organisation, HUNDRED, ptype="RECEIVED")
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            payment_id=pay.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "a RECEIVED payment cannot settle a PAYMENT allocation "
            f"(got {position['reconciled_cash']})"
        )

    def test_d5_the_foreign_currency_bank_txn_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d5",
            idempotency_key="p263-d5-" + uuid_mod.uuid4().hex[:10],
        )
        usd = _bank_account(test_organisation, currency="USD")
        txn = _bank_txn(test_organisation, usd, Decimal("-100.00"))
        # P274: the SERVICE refuses a NEW foreign-currency link (the
        # typed cash_evidence_currency_mismatch — the link-time half
        # of R1-MED-04); this row's own arm is the READ-side
        # defense-in-depth over a pre-P274 population, linked directly
        from apps.core.models import GSTSettlementAllocation as _AllocORM

        _AllocORM.objects.filter(id=alloc.id).update(
            linked_bank_transaction_id=txn.id,
            linked_at=timezone.now(),
            linked_by="p263-d5",
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "a USD-denominated bank movement cannot settle an SGD "
            f"liability at face value (got {position['reconciled_cash']})"
        )

    def test_d6_the_reversed_journal_entry_contributes_zero(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d6",
            idempotency_key="p263-d6-" + uuid_mod.uuid4().hex[:10],
        )
        entry = _journal_entry(test_organisation, test_user, reversed_entry=True)
        # P274: the SERVICE refuses a NEW reversed-journal link (the
        # typed cash_evidence_journal_reversed); this row's arm is
        # the READ-side defense-in-depth over a pre-P274 population
        from apps.core.models import GSTSettlementAllocation as _AllocORM

        _AllocORM.objects.filter(id=alloc.id).update(
            linked_journal_entry_id=entry.id,
            linked_at=timezone.now(),
            linked_by="p263-d6",
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == Decimal("0.00"), (
            "a reversed journal entry is not cash evidence "
            f"(got {position['reconciled_cash']})"
        )

    def test_d7_the_excess_debit_is_capped_and_surfaced(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d7",
            idempotency_key="p263-d7-" + uuid_mod.uuid4().hex[:10],
        )
        txn = _bank_txn(
            test_organisation, _bank_account(test_organisation), Decimal("-150.00")
        )
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            bank_transaction_id=txn.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == HUNDRED, (
            "the evidence magnitude is capped by the allocation "
            f"(got {position['reconciled_cash']})"
        )
        assert position["cash_state"] == "CASH_RECONCILED"
        assert position["unmatched_cash"] == Decimal("50.00"), (
            "the excess 50 must surface as unmatched cash "
            f"(got {position['unmatched_cash']})"
        )

    def test_d8_the_refund_credit_reconciles(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, Decimal("-100.00"))
        # the chk_box8_net parity: box8 = box6 − box7 (the helper
        # writes box7 = 1 + |box8|, so the honest liability read via
        # box8 stays the test's own −100)
        alloc = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="REFUND",
            amount=HUNDRED,
            payment_date=timezone.localdate(),
            payment_reference="d8",
            idempotency_key="p263-d8-" + uuid_mod.uuid4().hex[:10],
        )
        txn = _bank_txn(test_organisation, _bank_account(test_organisation), Decimal("100.00"))
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            bank_transaction_id=txn.id,
        )
        position = _position(test_organisation, ret)
        assert position["reconciled_cash"] == HUNDRED, (
            "a REFUND allocation expects an incoming credit "
            f"(got {position['reconciled_cash']})"
        )
        assert position["cash_state"] == "CASH_RECONCILED"
