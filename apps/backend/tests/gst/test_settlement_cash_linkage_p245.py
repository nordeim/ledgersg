"""P245 TDD module — the settlement cash/GL linkage (the M03
closure: reports _18_1#LSG16-M03, _18_2#M03, _18_5#M03 — the P244
register's settlement row; the plan:
``docs/REMEDIATION_PLAN_2026-12-18_P245.md``).

P239 landed the allocation ledger; P242 the one-active reversal
backstop; P243 the payload fingerprint. THIS rung lands the
linked-evidence half: the cash-object linkage (the banking.payment /
bank_transaction / journal.entry FK trio + the duplicate-reuse
backstops) + the DECLARED_SETTLED vs CASH_RECONCILED split on the
position read — the DB proof that money moved.
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from django.utils import timezone

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the TEST_PG_HOST seam
from apps.core.models import (
    AppUser,
    BankTransaction,
    GSTReturn,
    GSTSettlementAllocation,
    Organisation,
    Payment,
)
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

FIVE = Decimal("5.00")
EIGHT = Decimal("8.00")


def _filed_return(org: Organisation, box8: Decimal) -> GSTReturn:
    period_end = timezone.localdate().replace(day=1) - timedelta(days=1)
    # P274 (the fresh-environment audit's date-fragility find): the
    # pre-P274 `today - 20 days` lands on a MONTH'S DAY 1 when the
    # Asia/Singapore civil date has rolled past midnight (the sandbox
    # runs UTC) — period_end.replace(day=1) == period_end then, and
    # chk_return_dates (period_end > period_start) refuses the row.
    # The previous month's LAST day is always a valid statutory
    # period end on any calendar day.
    # the chk_box8_net identity (v1.2.7's derived-box discipline):
    # box8 = box6 - box7 — the fixture's honest pair
    if box8 >= 0:
        box6, box7 = box8 + Decimal("1.00"), Decimal("1.00")
    else:
        box6, box7 = Decimal("0.00"), Decimal("1.00") + -box8
    return GSTReturn.objects.create(
        id=uuid.uuid4(), org=org, return_type="F5",
        period_start=period_end.replace(day=1),
        period_end=period_end,
        status="FILED",
        filing_due_date=period_end + timedelta(days=30),
        filed_at=timezone.now(),
        box6_output_tax=box6,
        box7_input_tax_claimable=box7,
        box8_net_gst=box8,
    )


def _payment(org: Organisation, amount: Decimal, currency: str = "SGD") -> Payment:
    from apps.core.models import Account, BankAccount, Contact

    contact = Contact.objects.create(
        id=uuid.uuid4(), org=org, contact_type="SUPPLIER",
        name=f"IRAS {uuid.uuid4().hex[:6]}",
    )
    gl = Account.objects.create(
        id=uuid.uuid4(), org=org,
        code=f"{int(uuid.uuid4().hex[:7], 16):08d}",
        name=f"Bank GL {uuid.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    account = BankAccount.objects.create(
        id=uuid.uuid4(), org=org,
        account_name=f"Ops {uuid.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid.uuid4().hex[:10].upper(),
        currency=currency,
        gl_account=gl,
    )
    return Payment.objects.create(
        id=uuid.uuid4(), org=org,
        # P263: the direction-honest fixture — a PAYMENT (money
        # TO IRAS) allocation's evidence is a MADE payment; the
        # pre-P263 RECEIVED fixture was the wrong-direction shape
        payment_type="MADE",
        payment_number=f"PAY-{uuid.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency=currency,
        amount=amount, base_amount=amount,
        contact=contact, bank_account=account,
    )


class TestTheLinkageRungP245:
    """a1 — the linkage column family + the at-most-one CHECK + the
    three duplicate-reuse partial uniques (the census HOLDS 46/151:
    columns and indexes move neither count)."""

    def test_a1_the_column_family_and_backstops(self) -> None:
        import psycopg

        # PR-4/FIX-2 (P307/Wave A): the DSN host segment rides the
        # TEST_PG_HOST seam — unset answers the historical 127.0.0.1
        # default byte-identically.
        dsn = (
            "host=" + _pg_seams.pg_test_host() + " port=" + _pg_seams.pg_test_port()
            + " dbname=test_ledgersg_dev "
            "user=ledgersg password=ledgersg_secret_to_change"
        )
        with psycopg.connect(dsn) as conn:
            row_a: Any = conn.execute(
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='gst' "
                "AND table_name='settlement_allocation' "
                "AND column_name IN ('linked_payment_id', "
                "'linked_bank_transaction_id', "
                "'linked_journal_entry_id', 'linked_at', 'linked_by')"
            ).fetchone()
            cols = (row_a or (0,))[0]
            assert cols == 5, "the five linkage columns exist"
            row_b: Any = conn.execute(
                "SELECT count(*) FROM pg_constraint "
                "WHERE conname="
                "'chk_settlement_cash_one_evidence'"
            ).fetchone()
            chk = (row_b or (0,))[0]
            assert chk == 1, "the at-most-one CHECK exists"
            row_c: Any = conn.execute(
                "SELECT count(*) FROM pg_indexes "
                "WHERE schemaname='gst' "
                "AND tablename='settlement_allocation' "
                "AND indexname IN ("
                "'uq_settlement_allocation_payment', "
                "'uq_settlement_allocation_bank_txn', "
                "'uq_settlement_allocation_journal')"
            ).fetchone()
            idx = (row_c or (0,))[0]
            assert idx == 3, "the three duplicate-reuse backstops exist"


@pytest.mark.django_db
class TestTheLinkServiceP245:
    """b-family — the link_cash_evidence seam: the accept, the typed
    refusal family (the audit's own order: org, reuse, the
    at-most-one discipline, the reversal discipline)."""

    def _filed_with_allocations(
        self, org: Organisation, actor_id: UUID
    ) -> tuple[GSTReturn, GSTSettlementAllocation]:
        ret = _filed_return(org, FIVE)
        alloc = GSTReturnService.record_allocation(
            org_id=org.id, return_id=ret.id, actor_id=actor_id,
            allocation_type="PAYMENT", amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="p245 probe",
            idempotency_key="p245-a-" + uuid.uuid4().hex[:8],
        )
        return ret, alloc

    def test_b1_the_accept_stamps_the_link(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret, alloc = self._filed_with_allocations(test_organisation, test_user.id)
        pay = _payment(test_organisation, FIVE)
        linked = GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id, allocation_id=alloc.id,
            payment_id=pay.id, linked_by="p245 probe",
        )
        assert linked.linked_payment_id == pay.id
        assert linked.linked_at is not None
        assert linked.linked_by == "p245 probe"
        # the position's cash arm moves
        pos = GSTReturnService.get_settlement_position(
            test_organisation.id, ret.id
        )
        assert pos["cash_state"] == "CASH_RECONCILED"
        assert pos["linked_sum"] == FIVE
        assert pos["unlinked_amount"] == Decimal("0.00")

    def test_b2_the_reuse_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret, alloc = self._filed_with_allocations(test_organisation, test_user.id)
        pay = _payment(test_organisation, FIVE)
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id, allocation_id=alloc.id,
            payment_id=pay.id,
        )
        # a SECOND allocation linking the SAME payment refuses
        alloc2 = GSTReturnService.record_allocation(
            org_id=test_organisation.id, return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT", amount=Decimal("3.00"),
            payment_date=timezone.localdate(),
            payment_reference="p245 second",
            idempotency_key="p245-b-" + uuid.uuid4().hex[:8],
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id, allocation_id=alloc2.id,
                payment_id=pay.id,
            )
        assert raised.value.code == "cash_evidence_already_linked"

    def test_b3_the_org_mismatch_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret, alloc = self._filed_with_allocations(test_organisation, test_user.id)
        other = Organisation.objects.create(
            name=f"P245 Other {uuid.uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
        )
        foreign_pay = _payment(other, FIVE)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id, allocation_id=alloc.id,
                payment_id=foreign_pay.id,
            )
        assert raised.value.code == "cash_evidence_org_mismatch"

    def test_b4_the_one_only_discipline(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret, alloc = self._filed_with_allocations(test_organisation, test_user.id)
        pay = _payment(test_organisation, FIVE)
        from apps.core.models import Account as _Acc
        from apps.core.models import BankAccount

        txn_account = BankAccount.objects.create(
            id=uuid.uuid4(), org=test_organisation,
            account_name=f"Txn {uuid.uuid4().hex[:6]}",
            bank_name="DBS",
            account_number=uuid.uuid4().hex[:10].upper(),
            currency="SGD",
            gl_account=_Acc.objects.create(
                id=uuid.uuid4(), org=test_organisation,
                code=f"{int(uuid.uuid4().hex[:7], 16):08d}",
                name=f"Txn GL {uuid.uuid4().hex[:6]}",
                account_type="ASSET",
            ),
        )
        txn = BankTransaction.objects.create(
            id=uuid.uuid4(), org=test_organisation,
            transaction_date=timezone.localdate(),
            description="p245 txn",
            bank_account=txn_account,
            amount=Decimal("1.00"),
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id, allocation_id=alloc.id,
                payment_id=pay.id, bank_transaction_id=txn.id,
            )
        assert raised.value.code == "cash_evidence_one_only"

    def test_b5_the_reversed_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret, alloc = self._filed_with_allocations(test_organisation, test_user.id)
        GSTReturnService.record_allocation(
            org_id=test_organisation.id, return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT", amount=Decimal("5.00"),
            payment_date=timezone.localdate(),
            payment_reference="p245 reversal",
            idempotency_key="p245-r-" + uuid.uuid4().hex[:8],
            reverses_allocation_id=alloc.id,
        )
        alloc.refresh_from_db()
        assert alloc.status == "REVERSED"
        pay = _payment(test_organisation, FIVE)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.link_cash_evidence(
                org_id=test_organisation.id, allocation_id=alloc.id,
                payment_id=pay.id,
            )
        assert raised.value.code == "allocation_reversed"

    def test_c1_the_position_cash_arm(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """c1 — the unlinked residue + the unmatched-cash figure: a
        half-linked position answers PARTIAL_CASH_LINKED with the
        unlinked amount; the bank-side over-payment answers the
        unmatched_cash figure."""
        ret = _filed_return(test_organisation, EIGHT)
        GSTReturnService.record_allocation(
            org_id=test_organisation.id, return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT", amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="linked part",
            idempotency_key="p245-c1a-" + uuid.uuid4().hex[:8],
        )
        GSTReturnService.record_allocation(
            org_id=test_organisation.id, return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT", amount=Decimal("3.00"),
            payment_date=timezone.localdate(),
            payment_reference="unlinked part",
            idempotency_key="p245-c1b-" + uuid.uuid4().hex[:8],
        )
        pos0 = GSTReturnService.get_settlement_position(
            test_organisation.id, ret.id
        )
        # P256: the no-evidence posture is UNPAID (the honest read —
        # the pre-fix DECLARED_SETTLED mislabelled an unpaid return)
        assert pos0["cash_state"] == "UNPAID"
        # link the first allocation to a payment that OVER-covers it
        # (the unmatched-cash residue: the bank side pays 6.00 for a
        # 5.00 allocation)
        alloc_a = (
            GSTSettlementAllocation.objects.filter(
                org=test_organisation, gst_return_id=ret.id,
                status="POSTED",
            )
            .order_by("-amount")
            .first()
        )
        assert alloc_a is not None
        pay = _payment(test_organisation, Decimal("6.00"))
        GSTReturnService.link_cash_evidence(
            org_id=test_organisation.id, allocation_id=alloc_a.id,
            payment_id=pay.id,
        )
        pos = GSTReturnService.get_settlement_position(
            test_organisation.id, ret.id
        )
        assert pos["cash_state"] == "PARTIAL_CASH_LINKED"
        assert pos["unlinked_amount"] == Decimal("3.00")
        assert pos["unmatched_cash"] == Decimal("1.00")
