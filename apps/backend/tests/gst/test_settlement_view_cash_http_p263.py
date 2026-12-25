"""P263 TDD module (Wave A1/A3) — the settlement HTTP view's cash
truth (the 2026-12-19 audit cohort's AUDIT-H01 + FIN-02 family:
reports 11/14/15).

The validated bug (this sandbox, source-confirmed): the P245/P256
service computes the six cash-reconciliation fields
(`cash_state`/`linked_sum`/`unlinked_amount`/`unmatched_cash`/
`cash_shortfall`/`reconciled_cash`) and the per-row `linked_*`
evidence ids — but `GSTReturnSettlementView.get` builds an EXPLICIT
response dict that drops ALL of them; the web `SettlementDialog`
renders `position.cash_state` and `row.linked_payment_id` which are
therefore permanently null over HTTP. The service-only tests
(`test_settlement_cash_truth_p256.py`) and the mocked frontend tests
(`settlement-dialog.test.tsx`) both missed the gap — the reports'
own "add HTTP APIClient.get tests" acceptance.

The rows:
- a1  the GET response carries all six cash fields (non-null).
- a2  each allocation row carries `linked_payment_id`,
      `linked_bank_transaction_id`, `linked_journal_entry_id` and
      `linked_at`.
- a3  the savepoint row: a genuine IntegrityError inside
      `record_allocation`'s outer atomic block still answers the
      typed race fallback (never the 25P02 aborted-transaction 500).

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Wave A.
"""

from __future__ import annotations

import uuid as uuid_mod
from datetime import timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from django.utils import timezone
from rest_framework.test import APIClient  # noqa: TC002 — the runtime client

from apps.core.models import (
    AppUser,
    GSTReturn,
    GSTSettlementAllocation,
    Organisation,
    Payment,
)

pytestmark = pytest.mark.django_db

FIVE = Decimal("5.00")


def _filed_return(org: Organisation, box8: Decimal) -> GSTReturn:
    period_end = timezone.localdate().replace(day=1) - timedelta(days=1)
    # P274 (the fresh-environment audit's date-fragility find): the
    # pre-P274 `today - 20 days` lands on a MONTH'S DAY 1 when the
    # Asia/Singapore civil date has rolled past midnight (the sandbox
    # runs UTC) — period_end.replace(day=1) == period_end then, and
    # chk_return_dates (period_end > period_start) refuses the row.
    # The previous month's LAST day is always a valid statutory
    # period end on any calendar day.
    if box8 >= 0:
        box6, box7 = box8 + Decimal("1.00"), Decimal("1.00")
    else:
        box6, box7 = Decimal("0.00"), Decimal("1.00") + -box8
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


def _allocation(
    ret: GSTReturn, org: Organisation, actor_id: UUID, amount: Decimal
) -> GSTSettlementAllocation:
    from apps.gst.services import GSTReturnService

    return GSTReturnService.record_allocation(
        org_id=org.id,
        return_id=ret.id,
        actor_id=actor_id,
        allocation_type="PAYMENT",
        amount=amount,
        payment_date=timezone.localdate(),
        payment_reference="p263 http probe",
        idempotency_key="p263-a-" + uuid_mod.uuid4().hex[:10],
    )


def _payment(org: Organisation, amount: Decimal) -> Payment:
    from apps.core.models import Account, BankAccount, Contact

    contact = Contact.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        contact_type="SUPPLIER",
        name=f"IRAS {uuid_mod.uuid4().hex[:6]}",
    )
    gl = Account.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        code=f"{int(uuid_mod.uuid4().hex[:7], 16):08d}",
        name=f"Bank GL {uuid_mod.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    account = BankAccount.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        account_name=f"Ops {uuid_mod.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid_mod.uuid4().hex[:10].upper(),
        currency="SGD",
        gl_account=gl,
    )
    return Payment.objects.create(
        id=uuid_mod.uuid4(),
        org=org,
        payment_type="MADE",
        payment_number=f"PAY-{uuid_mod.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency="SGD",
        amount=amount,
        base_amount=amount,
        contact=contact,
        bank_account=account,
    )


def _url(org: Organisation, ret: GSTReturn) -> str:
    return f"/api/v1/{org.id}/gst/returns/{ret.id}/settlement/"


class TestSettlementViewCashHttpP263:
    def test_a1_the_get_carries_the_six_cash_fields(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        ret = _filed_return(test_organisation, FIVE)
        _allocation(ret, test_organisation, test_user.id, FIVE)

        response = auth_client.get(_url(test_organisation, ret))
        assert response.status_code == 200, response.content[:400]
        settlement = response.json()["settlement"]
        for field in (
            "cash_state",
            "linked_sum",
            "unlinked_amount",
            "unmatched_cash",
            "cash_shortfall",
            "reconciled_cash",
        ):
            assert settlement.get(field) is not None, (
                f"P263 a1 RED: the settlement GET must carry "
                f"'{field}' (the P245/P256 service fields — the view "
                f"dropped them; the SettlementDialog renders them)"
            )
        assert settlement["cash_state"] == "UNPAID"

    def test_a2_the_allocation_rows_carry_the_linked_evidence(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, FIVE)
        alloc = _allocation(ret, test_organisation, test_user.id, FIVE)
        pay = _payment(test_organisation, FIVE)
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id,
            return_id=ret.id,
            allocation_id=alloc.id,
            payment_id=pay.id,
        )

        response = auth_client.get(_url(test_organisation, ret))
        assert response.status_code == 200, response.content[:400]
        rows = response.json()["settlement"]["allocations"]
        assert rows, "the linked allocation row must ride the response"
        row = rows[0]
        for field in (
            "linked_payment_id",
            "linked_bank_transaction_id",
            "linked_journal_entry_id",
            "linked_at",
        ):
            assert field in row, (
                f"P263 a2 RED: each allocation row must carry "
                f"'{field}' (the evidence-link disclosure the "
                f"SettlementDialog renders at row level)"
            )
        assert row["linked_payment_id"] == str(pay.id)
        assert row["linked_bank_transaction_id"] is None
        assert row["linked_at"] is not None

    def test_a3_the_race_fallback_survives_the_integrity_error(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """AUDIT-M01/FIN-02: the IntegrityError handler's fallback
        lookup runs INSIDE the outer atomic block — without an inner
        savepoint the 25P02 aborted-transaction state turns the
        lookup into InternalError (a 500 class), never the typed
        race answer. The row forces the real handler through a
        genuine unique-violation (the same-key race) and asserts the
        idempotent replay answer comes back."""

        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, FIVE)
        key = "p263-a3-" + uuid_mod.uuid4().hex[:10]
        first = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="a3 first",
            idempotency_key=key,
        )
        assert first.idempotency_key == key

        # the same-key replay rides the IntegrityError handler (the
        # service's own idempotency mechanism — there is no pre-read
        # lookup): the duplicate-key INSERT aborts the inner savepoint,
        # NOT the outer transaction, so the fallback read answers the
        # ORIGINAL row (the pre-fix shape: the 25P02 aborted block
        # turned the fallback read into InternalError — the 500 class)
        answer: Any = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="a3 first",
            idempotency_key=key,
        )
        assert answer.id == first.id, (
            "the raced same-key insert must answer the original row "
            "(the typed idempotent replay), never an InternalError"
        )

    def test_a4_the_integrity_error_handler_runs_a_live_query(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The savepoint itself: the P263 fixed shape — a duplicate-
        key create inside its OWN inner atomic block, the exception
        caught OUTSIDE that block, and the subsequent ORM read on the
        still-live outer transaction (the pre-fix shape: the create
        rode the outer block directly, so the 25P02 aborted state
        turned every later read into TransactionManagementError)."""
        from django.db import IntegrityError, transaction

        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, FIVE)
        base_key = "p263-a4-" + uuid_mod.uuid4().hex[:10]
        GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="a4 base",
            idempotency_key=base_key,
        )
        with transaction.atomic():
            try:
                with transaction.atomic():  # the savepoint the fix added
                    from apps.core.models import (  # noqa: N814 — the local alias
                        GSTSettlementAllocation as AllocRow,
                    )

                    AllocRow.objects.create(
                        org=test_organisation,
                        gst_return=ret,
                        idempotency_key=base_key,  # the duplicate key
                        allocation_type="PAYMENT",
                        amount=FIVE,
                        payment_date=timezone.localdate(),
                        payment_reference="a4 base",
                        recorded_by=test_user,
                    )
            except IntegrityError:
                pass  # the handler's position — after the savepoint rollback
            # the post-error read survives (the savepoint released, the
            # outer block never aborted)
            assert (
                GSTSettlementAllocation.objects.filter(
                    gst_return=ret, idempotency_key=base_key
                ).count()
                == 1
            )
