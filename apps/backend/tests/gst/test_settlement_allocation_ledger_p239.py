"""P239 — the M05-deeper settlement-allocation ledger (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P239.md``).

The pre-fix posture (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06 —
all "Verified live and at source"): the pay seam is one-shot
exact-or-refuse (the P237 floor) — no partial, over, refund or
correction state, no idempotency key, no reconciliation surface. The
reports' recommended fix: append-only settlement allocations with
full/partial/over/refund states, idempotency keys, liability/cash
reconciliation and controlled corrections, kept separate from the
statutory amounts.

This wave (ADR-P239): the ``gst.settlement_allocation`` rung
(v1.2.78 — one table, three policies: the census moves 42/141 →
43/144), the reconciliation state machine (the position read with
the IRAS sub-S$5 disregard — iras.gov.sg "Completing GST returns":
a net GST payable or refundable below S$5 needs no payment or
refund and is not carried forward), the idempotency-first allocation
seam, the controlled-correction flow (REVERSED target evidence
retained, the replacement POSTED in the same transaction), and the
``pay_return`` ledger append (the one-shot contract unchanged — its
evidence and the ledger never diverge).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest
from django.db import transaction
from django.db.utils import DatabaseError, IntegrityError
from django.utils import timezone as dj_tz
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import (
    AppUser,
    GSTReturn,
    GSTSettlementAllocation,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError
from tests.conftest import mint_refresh

pytestmark = pytest.mark.django_db

FIVE = Decimal("5.00")


def _filed_f5(org: Organisation, box8: str, status: str = "FILED") -> GSTReturn:
    """A filed-shape F5 for Jan 2026 at the given net-GST liability (the
    derived-box CHECKs hold: box8 == box6-box7, box18 == box8)."""
    box8d = Decimal(box8)
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status=status,
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=box8d,
        box8_net_gst=box8d,
        box18_net_gst_copy=box8d,
        box20_total_tax=box8d,
    )


def _allocate(
    row: GSTReturn,
    actor: AppUser,
    amount: str,
    key: str,
    type_: str = "PAYMENT",
    when: date | None = None,
    reference: str = "GIRO-P239",
    reverses: uuid.UUID | None = None,
) -> GSTSettlementAllocation:
    return GSTReturnService.record_allocation(
        org_id=row.org_id,
        return_id=row.id,
        actor_id=actor.id,
        allocation_type=type_,
        amount=Decimal(amount),
        payment_date=when or date(2026, 2, 15),
        payment_reference=reference,
        idempotency_key=key,
        reverses_allocation_id=reverses,
    )


def _position(row: GSTReturn) -> dict[str, object]:
    return GSTReturnService.get_settlement_position(
        org_id=row.org_id, return_id=row.id
    )


# ---------------------------------------------------------------------------
# Leg A — the rung (v1.2.78): the table, the append-only trigger, RLS
# ---------------------------------------------------------------------------


class TestTheRungP239:
    def test_a1_the_table_exists_with_the_contract_columns(self) -> None:
        """The ledger table: the idempotency UNIQUE, the type/status
        CHECKs, the positive-amount CHECK — the append-only shape."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT column_name, data_type FROM information_schema.columns "
                "WHERE table_schema = 'gst' AND table_name = 'settlement_allocation' "
                "ORDER BY ordinal_position"
            )
            columns = dict(cur.fetchall())
        expected = {
            "id": "uuid",
            "org_id": "uuid",
            "return_id": "uuid",
            "idempotency_key": "character varying",
            "allocation_type": "character varying",
            "amount": "numeric",
            "payment_date": "date",
            "payment_reference": "character varying",
            # P243 in-step: the idempotency payload fingerprint column
            "request_hash": "character varying",
            # P245 in-step (v1.2.84): the linked-evidence family
            "linked_payment_id": "uuid",
            "linked_bank_transaction_id": "uuid",
            "linked_journal_entry_id": "uuid",
            "linked_at": "timestamp with time zone",
            "linked_by": "character varying",
            "status": "character varying",
            "reverses_allocation_id": "uuid",
            "recorded_by": "uuid",
            "recorded_at": "timestamp with time zone",
            "created_at": "timestamp with time zone",
            "updated_at": "timestamp with time zone",
        }
        assert columns == expected, f"the ledger's column contract: {columns}"
        with connection.cursor() as cur:
            cur.execute(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'gst.settlement_allocation'::regclass "
                "AND contype IN ('u', 'c') ORDER BY conname"
            )
            defs = dict(cur.fetchall())
        assert any(
            "UNIQUE (return_id, idempotency_key)" in body for body in defs.values()
        ), "the duplicate-retry contract: UNIQUE (return_id, idempotency_key)"
        joined = " | ".join(defs.values())
        assert "PAYMENT" in joined and "REFUND" in joined, (
            "the type CHECK carries both money directions"
        )
        assert "POSTED" in joined and "REVERSED" in joined, (
            "the status CHECK carries the append-only pair"
        )
        assert any(
            "amount > (0)::numeric" in body or "amount > 0" in body
            for body in defs.values()
        ), (
            "the amount CHECK is strictly positive (the TYPE carries the direction)"
        )

    def test_a2_the_idempotency_unique_refuses_a_second_row(
        self, test_organisation: Organisation
    ) -> None:
        """The DB backstop of the duplicate-retry contract: the same
        (return_id, idempotency_key) never lands twice."""
        row = _filed_f5(test_organisation, "900.00")
        key = f"p239-unique-{uuid.uuid4().hex[:8]}"
        GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=key,
            allocation_type="PAYMENT",
            amount=Decimal("900.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-P239",
        )
        with pytest.raises(IntegrityError):
            GSTSettlementAllocation.objects.create(
                org=test_organisation,
                gst_return=row,
                idempotency_key=key,
                allocation_type="PAYMENT",
                amount=Decimal("900.0000"),
                payment_date=date(2026, 2, 15),
                payment_reference="GIRO-P239",
            )

    def test_a3_delete_refuses_the_append_only_doctrine(
        self, test_organisation: Organisation
    ) -> None:
        """A DELETE never lands — immutable evidence is the doctrine
        (the DB-level guarantee, not a service courtesy)."""
        row = _filed_f5(test_organisation, "900.00")
        alloc = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=f"p239-del-{uuid.uuid4().hex[:8]}",
            allocation_type="PAYMENT",
            amount=Decimal("100.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-P239",
        )
        with pytest.raises(DatabaseError), transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=alloc.id).delete()
        assert GSTSettlementAllocation.objects.filter(id=alloc.id).exists()

    def test_a4_an_amount_update_refuses_only_the_status_flip_lands(
        self, test_organisation: Organisation
    ) -> None:
        """UPDATE allows ONLY the POSTED→REVERSED flip: an amount edit
        refuses; the correction flip is the sole legal mutation."""
        row = _filed_f5(test_organisation, "900.00")
        alloc = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=f"p239-upd-{uuid.uuid4().hex[:8]}",
            allocation_type="PAYMENT",
            amount=Decimal("100.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-P239",
        )
        with pytest.raises(DatabaseError), transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                amount=Decimal("999.0000")
            )
        with transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                status="REVERSED"
            )
        alloc.refresh_from_db()
        assert alloc.status == "REVERSED"
        assert alloc.amount == Decimal("100.0000"), (
            "the flipped row's evidence is retained untouched"
        )
        # the resurrection is refused too: REVERSED is terminal
        with pytest.raises(DatabaseError), transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                status="POSTED"
            )

    def test_a5_a_correction_insert_needs_a_posted_same_return_target(
        self, test_organisation: Organisation
    ) -> None:
        """The controlled-correction precondition at the DB level: the
        reverses target must be POSTED on the same return."""
        row = _filed_f5(test_organisation, "900.00")
        # a NON-overlapping second period (the P193 overlap trigger: one
        # filed F5 window per period — `other` is the February row)
        other = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 2, 1),
            period_end=date(2026, 2, 28),
            filing_due_date=date(2026, 3, 31),
            status="FILED",
            box1_std_rated_supplies=Decimal("10000.0000"),
            box4_total_supplies=Decimal("10000.0000"),
            box6_output_tax=Decimal("100.0000"),
            box8_net_gst=Decimal("100.0000"),
            box18_net_gst_copy=Decimal("100.0000"),
            box20_total_tax=Decimal("100.0000"),
        )
        target = GSTSettlementAllocation.objects.create(
            org=test_organisation,
            gst_return=row,
            idempotency_key=f"p239-cor-{uuid.uuid4().hex[:8]}",
            allocation_type="PAYMENT",
            amount=Decimal("500.0000"),
            payment_date=date(2026, 2, 15),
            payment_reference="WRONG-BANK-FIG",
        )
        # a different return's row is not correctable here: the
        # correction rides `other`, the target sits on `row`
        with pytest.raises(DatabaseError), transaction.atomic():
            GSTSettlementAllocation.objects.create(
                org=test_organisation,
                gst_return=other,
                idempotency_key=f"p239-x-{uuid.uuid4().hex[:8]}",
                allocation_type="PAYMENT",
                amount=Decimal("50.0000"),
                payment_date=date(2026, 2, 15),
                payment_reference="TRUE-FIG",
                reverses_allocation=target,
            )
        assert other is not None
        # a REVERSED target is not correctable (terminal)
        with transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=target.id).update(
                status="REVERSED"
            )
        with pytest.raises(DatabaseError), transaction.atomic():
            GSTSettlementAllocation.objects.create(
                org=test_organisation,
                gst_return=row,
                idempotency_key=f"p239-y-{uuid.uuid4().hex[:8]}",
                allocation_type="PAYMENT",
                amount=Decimal("50.0000"),
                payment_date=date(2026, 2, 15),
                payment_reference="TRUE-FIG",
                reverses_allocation=target,
            )

    def test_a6_the_rls_posture_three_policies_no_delete(self) -> None:
        """org-scoped SELECT/INSERT/UPDATE policies — and NO DELETE
        policy (append-only is the doctrine, absence is the backstop
        beside the trigger)."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT cmd FROM pg_policies WHERE schemaname = 'gst' "
                "AND tablename = 'settlement_allocation' ORDER BY cmd"
            )
            cmds = sorted(cmd for (cmd,) in cur.fetchall())
        assert cmds == ["INSERT", "SELECT", "UPDATE"], (
            f"three org-scoped policies, never a DELETE: {cmds}"
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'gst' AND c.relname = 'settlement_allocation'"
            )
            rls_on, rls_forced = cur.fetchone()
        assert (bool(rls_on), bool(rls_forced)) == (True, True)

    def test_a7_the_app_role_grant_carries_no_delete(self) -> None:
        """ledgersg_app: SELECT/INSERT/UPDATE — the DELETE grant is
        absent by design (the p103 live no-gap class read the other
        way: a table with no delete grant can never be mass-purged
        by the runtime role)."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT privilege_type FROM information_schema.role_table_grants "
                "WHERE table_schema = 'gst' "
                "AND table_name = 'settlement_allocation' "
                "AND grantee = 'ledgersg_app' ORDER BY privilege_type"
            )
            grants = sorted(priv for (priv,) in cur.fetchall())
        assert grants == ["INSERT", "SELECT", "UPDATE"], (
            f"the append-only grant posture: {grants}"
        )

    def test_a8_the_census_moves_to_43_144(self) -> None:
        """The rung's own arithmetic: one table, three policies — the
        p207 probe re-measured (the first census move since P197)."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal',"
                "'invoicing','banking','audit') "
                "AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            objects = int(cur.fetchone()[0])
            cur.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname IN "
                "('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = int(cur.fetchone()[0])
        # P240 in-step: 43/144 -> 44/147 (the claim-then-verify
        # lifecycle rung — core.uen_claim + its THREE §17b policies).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47/154 → 48/157 — core.session_revoke + its THREE §17b policies).
        assert (objects, policies) == (48, 158), (  # P285 in-step (the RLS purge rung)
            f"the census at the v1.2.79 rung reads 44/147 — "
            f"got {objects}/{policies}"
        )


# ---------------------------------------------------------------------------
# Leg B — the reconciliation state machine (the position read)
# ---------------------------------------------------------------------------


class TestThePositionReadP239:
    def test_b1_outstanding_on_a_fresh_liability(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        pos = _position(row)
        assert pos["state"] == "OUTSTANDING"
        assert pos["liability"] == Decimal("900.0000")
        assert pos["payments_total"] == Decimal("0")
        assert pos["outstanding"] == Decimal("900.0000")

    def test_b2_partial_then_settled_to_the_cent(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        _allocate(row, test_user, "500.00", "p239-p1")
        pos = _position(row)
        assert pos["state"] == "PARTIAL"
        assert pos["outstanding"] == Decimal("400.0000")
        _allocate(row, test_user, "400.00", "p239-p2")
        pos = _position(row)
        assert pos["state"] == "SETTLED", "500 + 400 reconciles to the cent"
        assert pos["outstanding"] == Decimal("0")

    def test_b3_overpaid_then_the_credit_refunded(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        _allocate(row, test_user, "1000.00", "p239-o1")
        pos = _position(row)
        assert pos["state"] == "OVERPAID"
        assert pos["credit"] == Decimal("100.0000")
        _allocate(row, test_user, "100.00", "p239-r1", type_="REFUND")
        pos = _position(row)
        assert pos["state"] == "SETTLED", "the refund brought the credit home"

    def test_b4_the_refund_exceeding_the_credit_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError) as raised:
            _allocate(row, test_user, "50.00", "p239-r2", type_="REFUND")
        assert raised.value.code == "refund_exceeds_credit"
        assert "50.00" in str(raised.value) and "0" in str(raised.value)

    def test_b5_the_sub_sgbfive_payable_reads_no_payment_required(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The IRAS disregard (iras.gov.sg, Completing GST returns): a
        net GST payable below S$5 needs no payment — the position
        discloses it, never an outstanding demand."""
        row = _filed_f5(test_organisation, "3.00")
        pos = _position(row)
        assert pos["state"] == "NO_PAYMENT_REQUIRED"
        assert pos["sub_sgbfive_disregard"] is True
        # the boundary row rides a NON-overlapping second period (the
        # P193 overlap trigger — one filed F5 window per period)
        row2 = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="FILED",
            box1_std_rated_supplies=Decimal("10000.0000"),
            box4_total_supplies=Decimal("10000.0000"),
            box6_output_tax=Decimal("5.0000"),
            box8_net_gst=Decimal("5.0000"),
            box18_net_gst_copy=Decimal("5.0000"),
            box20_total_tax=Decimal("5.0000"),
        )
        pos2 = _position(row2)
        assert pos2["state"] == "OUTSTANDING", "exactly S$5 is NOT sub-S$5"
        assert pos2["sub_sgbfive_disregard"] is False

    def test_b6_nothing_payable_on_a_zero_liability(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "0.00")
        pos = _position(row)
        assert pos["state"] == "NOTHING_PAYABLE"

    def test_b7_the_refund_position_states(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "-81.00")
        pos = _position(row)
        assert pos["state"] == "REFUND_PENDING"
        assert pos["refund_outstanding"] == Decimal("81.0000")
        with pytest.raises(ValidationError) as raised:
            _allocate(row, test_user, "81.00", "p239-x1")
        assert raised.value.code == "nothing_payable", (
            "a refund position takes no money-to-IRAS evidence"
        )
        _allocate(row, test_user, "81.00", "p239-rf1", type_="REFUND")
        pos = _position(row)
        assert pos["state"] == "REFUND_RECEIVED"

    def test_b8_the_sub_sgbfive_refund_position_reads_no_refund_made(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The disregard's refund side: a net refund below S$5 is never
        paid — IRAS keeps it; the position says so."""
        row = _filed_f5(test_organisation, "-3.00")
        pos = _position(row)
        assert pos["state"] == "NO_REFUND_MADE"
        assert pos["sub_sgbfive_disregard"] is True

    def test_b9_a_refund_beyond_the_refund_position_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "-81.00")
        with pytest.raises(ValidationError) as raised:
            _allocate(row, test_user, "82.00", "p239-rf2", type_="REFUND")
        assert raised.value.code == "refund_exceeds_credit"

    def test_b10_the_unfiled_row_refuses_the_read(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00", status="DRAFT")
        with pytest.raises(ValidationError):
            _position(row)


# ---------------------------------------------------------------------------
# Leg C — the allocation seam: idempotency, corrections, the pay bridge
# ---------------------------------------------------------------------------


class TestTheAllocationSeamP239:
    def test_c1_the_duplicate_retry_returns_the_same_row(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The duplicate-retry contract: a retried POST with the same
        idempotency key answers the SAME row — never a second
        contribution (the audit's own scenario)."""
        row = _filed_f5(test_organisation, "900.00")
        key = f"p239-idem-{uuid.uuid4().hex[:8]}"
        first = _allocate(row, test_user, "900.00", key)
        second = _allocate(row, test_user, "900.00", key)
        assert second.id == first.id, "the retry is idempotent"
        assert GSTSettlementAllocation.objects.filter(gst_return=row).count() == 1
        pos = _position(row)
        assert pos["payments_total"] == Decimal("900.0000"), "counted once"

    def test_c2_two_keys_two_allocations_both_land(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The concurrent-payment scenario: different keys are different
        money — the signed sum reconciles."""
        row = _filed_f5(test_organisation, "900.00")
        _allocate(row, test_user, "300.00", "p239-k1", reference="GIRO-A")
        _allocate(row, test_user, "600.00", "p239-k2", reference="GIRO-B")
        pos = _position(row)
        assert pos["state"] == "SETTLED"
        assert len(pos["allocations"]) == 2  # type: ignore[arg-type]

    def test_c3_the_correction_reverses_and_replaces(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The controlled-correction scenario: a mistaken 500 (the true
        bank figure was 50) — the target flips REVERSED with its
        evidence retained, the replacement POSTED, the position
        re-reads to the cent."""
        row = _filed_f5(test_organisation, "900.00")
        mistaken = _allocate(
            row, test_user, "500.00", "p239-m1", reference="WRONG-BANK"
        )
        replacement = _allocate(
            row,
            test_user,
            "50.00",
            "p239-c1",
            reference="TRUE-FIG",
            reverses=mistaken.id,
        )
        mistaken.refresh_from_db()
        assert mistaken.status == "REVERSED", "the mistaken row is retired"
        assert mistaken.amount == Decimal("500.0000"), "its evidence is retained"
        assert replacement.status == "POSTED"
        assert replacement.reverses_allocation_id == mistaken.id
        pos = _position(row)
        assert pos["payments_total"] == Decimal("50.0000"), (
            "the REVERSED row contributes zero"
        )
        assert pos["state"] == "PARTIAL"
        assert pos["outstanding"] == Decimal("850.0000")

    def test_c4_correcting_a_reversed_row_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        mistaken = _allocate(row, test_user, "500.00", "p239-m2")
        _allocate(
            row, test_user, "50.00", "p239-c2", reverses=mistaken.id
        )
        with pytest.raises(ValidationError) as raised:
            _allocate(
                row,
                test_user,
                "60.00",
                "p239-c3",
                reverses=mistaken.id,
            )
        assert raised.value.code == "allocation_not_correctable"

    def test_c5_the_correction_retry_is_idempotent(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The idempotency-first ordering: a retried correction answers
        the SAME replacement row even though the target is already
        REVERSED (the retry can never hit the target gate)."""
        row = _filed_f5(test_organisation, "900.00")
        mistaken = _allocate(row, test_user, "500.00", "p239-m3")
        key = f"p239-cr-{uuid.uuid4().hex[:8]}"
        first = _allocate(
            row, test_user, "50.00", key, reverses=mistaken.id
        )
        second = _allocate(
            row, test_user, "50.00", key, reverses=mistaken.id
        )
        assert second.id == first.id
        assert GSTSettlementAllocation.objects.filter(gst_return=row).count() == 2

    def test_c6_the_expired_tombstone_keeps_its_own_copy(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00", status="EXPIRED")
        with pytest.raises(ValidationError) as raised:
            _allocate(row, test_user, "900.00", "p239-e1")
        assert raised.value.code == "return_expired_unpayable"

    def test_c7_the_future_date_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError) as raised:
            _allocate(
                row,
                test_user,
                "900.00",
                "p239-fd",
                when=dj_tz.localdate() + timedelta(days=1),
            )
        assert raised.value.code == "future_dated_payment"

    def test_c8_the_non_positive_amount_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError):
            _allocate(row, test_user, "0", "p239-np")

    def test_c9_the_pay_seam_appends_its_ledger_row(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The one-shot /pay/ contract is unchanged AND its evidence
        lands on the ledger — the two surfaces never diverge."""
        row = _filed_f5(test_organisation, "900.00")
        GSTReturnService.pay_return(
            org_id=row.org_id,
            return_id=row.id,
            actor_id=test_user.id,
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-PAY-SEAM",
        )
        seam = GSTSettlementAllocation.objects.filter(
            gst_return=row, idempotency_key=f"pay-seam:{row.id}"
        )
        assert seam.count() == 1, "the pay seam writes its own ledger row"
        pos = _position(row)
        assert pos["state"] == "SETTLED"
        assert pos["payments_total"] == Decimal("900.0000"), (
            "the stamp and the ledger row are the same money, counted once"
        )

    def test_c10_the_pay_seam_refuses_when_allocations_hold_the_liability(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The two-surface honesty: when the ledger already carries the
        settlement, the pay seam refuses with the typed redirect (the
        stamps would double-count the same money)."""
        row = _filed_f5(test_organisation, "900.00")
        _allocate(row, test_user, "900.00", "p239-g1")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.pay_return(
                org_id=row.org_id,
                return_id=row.id,
                actor_id=test_user.id,
                payment_date=date(2026, 2, 15),
                payment_amount=Decimal("900.00"),
                payment_reference="GIRO-DOUBLE",
            )
        assert raised.value.code == "already_settled_via_allocations"

    def test_c11_the_legacy_stamp_contributes_implicitly(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The pre-rung bridge: a row paid before the ledger existed
        (the P149 stamps, no ledger row) still reconciles — the legacy
        payment contributes implicitly and is disclosed."""
        row = _filed_f5(test_organisation, "900.00")
        row.paid_at = dj_tz.make_aware(datetime(2026, 2, 15, 0, 0))
        row.payment_amount = Decimal("900.0000")
        row.payment_reference = "GIRO-PRE-RUNG"
        row.save(update_fields=["paid_at", "payment_amount", "payment_reference"])
        pos = _position(row)
        assert pos["state"] == "SETTLED", "the legacy stamp is settlement evidence"
        legacy = pos["legacy_payment_evidence"]
        assert isinstance(legacy, dict)
        assert legacy["payment_reference"] == "GIRO-PRE-RUNG"

    def test_c12_a_reversed_seam_row_leaves_the_stamp_to_the_bridge(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """F8 (the follow-up audit of the pay seam): the legacy bridge
        asked only whether a ``pay-seam:{id}`` row EXISTS. Once that row
        is REVERSED (the controlled correction retired it) the ledger
        contributes zero POSTED — yet ``paid_at`` still says the return
        was paid — and the position read the return as UNPAID: a stamp
        the reports ignored. The bridge recognises a POSTED seam row
        only; a REVERSED one leaves the stamp to contribute, exactly as
        if no seam row existed."""
        row = _filed_f5(test_organisation, "900.00")
        GSTReturnService.pay_return(
            org_id=row.org_id,
            return_id=row.id,
            actor_id=test_user.id,
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-PAY-SEAM",
        )
        seam = GSTSettlementAllocation.objects.get(
            gst_return=row, idempotency_key=f"pay-seam:{row.id}"
        )
        # the sole legal UPDATE (the a4 row): the correction flip
        with transaction.atomic():
            GSTSettlementAllocation.objects.filter(id=seam.id).update(status="REVERSED")
        row.refresh_from_db()
        assert row.paid_at is not None, "the stamp still says the return was paid"

        payments, refunds, legacy = GSTReturnService._ledger_figures(row)
        assert payments == Decimal("900.0000"), (
            "a REVERSED seam row contributes nothing — the legacy stamp is the "
            f"settlement evidence (payments={payments}, refunds={refunds})",
        )
        assert refunds == Decimal("0")
        assert legacy is not None, "the bridge must disclose the legacy stamp"
        assert legacy["payment_reference"] == "GIRO-PAY-SEAM"

        pos = _position(row)
        assert pos["state"] == "SETTLED", pos
        assert pos["payments_total"] == Decimal("900.0000"), pos
        assert isinstance(pos["legacy_payment_evidence"], dict), pos


# ---------------------------------------------------------------------------
# Leg D — the API surface (POST allocations / GET settlement)
# ---------------------------------------------------------------------------

VIEWER = {
    "can_manage_org": False,
    "can_manage_users": False,
    "can_manage_coa": False,
    "can_create_invoices": False,
    "can_approve_invoices": False,
    "can_void_invoices": False,
    "can_create_journals": False,
    "can_manage_banking": False,
    "can_file_gst": False,
    "can_view_reports": True,
    "can_export_data": False,
}

FILER = {**VIEWER, "can_file_gst": True}


def _org_with_role(role_flags: dict[str, bool]) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p239alloc_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P239 Allocation Probe",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P239 Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )
    role = Role.objects.create(
        org=org, name="Custom", description="p239 probe", **role_flags
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )
    return user, org


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = mint_refresh(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _enrolled_client_with_step_up(
    user: AppUser, scope: str = "gst_payment"
) -> APIClient:
    """The p232 a2 ceremony shape for the API rows: the privileged
    actor's full TOTP enrolment + the scope-stamped step-up window
    bound to the minted token's own sid (the P149 lineage doctrine —
    a factor-less privileged actor is the typed enrolment refusal,
    never a silent pass)."""
    import time as time_mod

    import jwt as pyjwt
    import pyotp

    from apps.core.services import mfa_service
    from apps.core.services.auth_service import generate_tokens

    user.set_password("testpassword123")
    user.save(update_fields=["password"])
    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    mfa_service.confirm_enrollment(
        user, pyotp.TOTP(secret).now(), "testpassword123"
    )
    client = APIClient()
    tokens = generate_tokens(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    sid = pyjwt.decode(tokens["access"], options={"verify_signature": False})[
        "sid"
    ]
    next_step = (int(time_mod.time() // 30) + 1) * 30
    mfa_service.step_up(
        user,
        str(pyotp.TOTP(secret).at(next_step)),
        sid=sid,
        scope=scope,
    )
    return client


class TestTheAllocationApiP239:
    def test_d1_the_filer_records_and_reads(self) -> None:
        user, org = _org_with_role(FILER)
        row = _filed_f5(org, "900.00")
        client = _enrolled_client_with_step_up(user)
        response = client.post(
            f"/api/v1/{org.id}/gst/returns/{row.id}/allocations/",
            {
                "allocation_type": "PAYMENT",
                "amount": "500.00",
                "payment_date": "2026-02-15",
                "payment_reference": "GIRO-API",
                "idempotency_key": f"p239-api-{uuid.uuid4().hex[:8]}",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED, response.content
        body = response.json()
        data = body["allocation"]
        assert data["status"] == "POSTED"
        read = client.get(f"/api/v1/{org.id}/gst/returns/{row.id}/settlement/")
        assert read.status_code == status.HTTP_200_OK, read.content
        position = read.json()["settlement"]
        assert position["state"] == "PARTIAL"
        assert position["outstanding"] == "400.00"

    def test_d2_the_viewer_reads_but_cannot_write(self) -> None:
        user, org = _org_with_role(VIEWER)
        row = _filed_f5(org, "900.00")
        client = _client(user)
        read = client.get(f"/api/v1/{org.id}/gst/returns/{row.id}/settlement/")
        assert read.status_code == status.HTTP_200_OK, (
            "the settlement read is member-open (the P210 read doctrine)"
        )
        write = client.post(
            f"/api/v1/{org.id}/gst/returns/{row.id}/allocations/",
            {
                "allocation_type": "PAYMENT",
                "amount": "900.00",
                "payment_date": "2026-02-15",
                "payment_reference": "GIRO-VIEWER",
                "idempotency_key": f"p239-v-{uuid.uuid4().hex[:8]}",
            },
            format="json",
        )
        assert write.status_code == status.HTTP_403_FORBIDDEN

    def test_d3_the_api_retry_is_idempotent(self) -> None:
        user, org = _org_with_role(FILER)
        row = _filed_f5(org, "900.00")
        client = _enrolled_client_with_step_up(user)
        key = f"p239-api2-{uuid.uuid4().hex[:8]}"
        payload = {
            "allocation_type": "PAYMENT",
            "amount": "900.00",
            "payment_date": "2026-02-15",
            "payment_reference": "GIRO-API",
            "idempotency_key": key,
        }
        first = client.post(
            f"/api/v1/{org.id}/gst/returns/{row.id}/allocations/",
            payload,
            format="json",
        )
        assert first.status_code == status.HTTP_201_CREATED
        retry = client.post(
            f"/api/v1/{org.id}/gst/returns/{row.id}/allocations/",
            payload,
            format="json",
        )
        assert retry.status_code == status.HTTP_201_CREATED, (
            "the retry answers the same row, not a 409"
        )
        assert (
            GSTSettlementAllocation.objects.filter(gst_return=row).count() == 1
        )


# ---------------------------------------------------------------------------
# The controls — the P237 floor stays green (the contract unchanged)
# ---------------------------------------------------------------------------


class TestTheP237FloorStaysGreenP239:
    def test_z1_the_exact_payment_still_records(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        paid = GSTReturnService.pay_return(
            org_id=row.org_id,
            return_id=row.id,
            actor_id=test_user.id,
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P239",
        )
        assert paid.paid_at is not None

    def test_z2_the_mismatch_still_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.pay_return(
                org_id=row.org_id,
                return_id=row.id,
                actor_id=test_user.id,
                payment_date=date(2026, 2, 15),
                payment_amount=Decimal("0.01"),
                payment_reference="GIRO-P239",
            )
        assert raised.value.code == "settlement_amount_mismatch"

    def test_z3_the_nothing_payable_floor_holds(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "0.00")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.pay_return(
                org_id=row.org_id,
                return_id=row.id,
                actor_id=test_user.id,
                payment_date=date(2026, 2, 15),
                payment_amount=Decimal("0.01"),
                payment_reference="GIRO-P239",
            )
        assert raised.value.code == "nothing_payable"
