"""P265 TDD module (Wave C) — the allocation linkage re-pointing guard
(R14 M04's residual; P263 §3 item 5 — the P264 wave closed only the
COVERAGE sibling of the immutability family).

The validated gap (this sandbox, source-confirmed against ``155c2334``):

the P245 cash-evidence linkage carve-out in
``gst.enforce_allocation_append_only`` (``database_schema.sql:9986-``)
admits ANY status-unchanged UPDATE whose only drift is the ``linked_*``
family — including **value → different value (re-pointing)** and
**value → NULL (unlinking)**. The service seam already refuses the
re-link typed (``cash_evidence_already_linked``, P245) — the DB
trigger is the missing twin: at the database, a live allocation's
cash evidence must be attachable ONCE and never re-pointable and
never erasable. The declared figures were already frozen (P239);
the evidence linkage is the same append-only doctrine.

The plan: ``docs/REMEDIATION_PLAN_2026-12-20_P265.md`` §2 Wave C.
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation

pytestmark = pytest.mark.django_db

FIVE = Decimal("5.00")
THREE = Decimal("3.00")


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


def _payment(org: Organisation, amount: Decimal) -> Any:
    from apps.core.models import Account, BankAccount, Contact, Payment

    contact = Contact.objects.create(
        id=uuid.uuid4(), org=org, contact_type="SUPPLIER",
        name=f"IRAS {uuid.uuid4().hex[:6]}",
    )
    gl = Account.objects.create(
        id=uuid.uuid4(), org=org,
        code=f"{int(uuid.uuid4().hex[:3], 16):04d}",
        name=f"Bank GL {uuid.uuid4().hex[:6]}",
        account_type="ASSET",
    )
    account = BankAccount.objects.create(
        id=uuid.uuid4(), org=org,
        account_name=f"Ops {uuid.uuid4().hex[:6]}",
        bank_name="DBS",
        account_number=uuid.uuid4().hex[:10].upper(),
        currency="SGD",
        gl_account=gl,
    )
    return Payment.objects.create(
        id=uuid.uuid4(), org=org,
        payment_type="MADE",
        payment_number=f"PAY-{uuid.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency="SGD",
        amount=amount, base_amount=amount,
        contact=contact, bank_account=account,
    )


def _attached_allocation(
    org: Organisation, actor_id: UUID
) -> tuple[GSTReturn, Any, Any]:
    """A FILED return's allocation with ONE cash evidence attached
    (the link_cash_evidence seam — the only legal attachment path)."""
    from apps.gst.services import GSTReturnService

    ret = _filed_return(org, FIVE)
    alloc = GSTReturnService.record_allocation(
        org_id=org.id, return_id=ret.id, actor_id=actor_id,
        allocation_type="PAYMENT", amount=FIVE,
        payment_date=timezone.localdate(),
        payment_reference="p265 probe",
        idempotency_key="p265-c-" + uuid.uuid4().hex[:8],
    )
    pay = _payment(org, FIVE)
    GSTReturnService.link_cash_evidence(
        org_id=org.id, allocation_id=alloc.id,
        payment_id=pay.id, linked_by="p265 probe",
    )
    alloc.refresh_from_db()
    return ret, alloc, pay


class TestLinkageRepointingGuardP265:
    """C1 — the DB-level twin of the service's already-linked refusal."""

    def test_c1_fresh_attachment_is_admitted(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: the NULL → value attachment (the only legal
        linkage mutation) still lands through the trigger."""
        _ret, alloc, pay = _attached_allocation(
            test_organisation, test_user.id
        )
        alloc.refresh_from_db()
        assert alloc.linked_payment_id == pay.id, (
            "P265 C1 control: the fresh NULL → value attachment must "
            "keep landing (the carve-out's whole purpose)"
        )

    def test_c2_repointing_a_linked_payment_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The validated defect: a live allocation whose payment link
        moves to a DIFFERENT payment — the evidence re-write refuses
        at the DB (the correction row is the remedy, never a re-point)."""
        from django.db import connection

        _ret, alloc, pay = _attached_allocation(
            test_organisation, test_user.id
        )
        other = _payment(test_organisation, FIVE)
        with (
            pytest.raises(Exception, match="re-point|append-only|linkage"),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "UPDATE gst.settlement_allocation "
                "SET linked_payment_id = %s "
                "WHERE id = %s",
                [other.id, alloc.id],
            )

    def test_c3_unlinking_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The evidence-erasure arm: linked → NULL is the same
        append-only violation (the re-point's mirror)."""
        from django.db import connection

        _ret, alloc, _pay = _attached_allocation(
            test_organisation, test_user.id
        )
        with (
            pytest.raises(Exception, match="re-point|append-only|linkage"),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "UPDATE gst.settlement_allocation "
                "SET linked_payment_id = NULL "
                "WHERE id = %s",
                [alloc.id],
            )

    def test_c4_the_correction_flip_still_lands(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The regression control: the POSTED → REVERSED correction
        flip (the P239 legal mutation) is untouched by the linkage
        guard — a linked row can still be reversed by a correction."""
        from apps.gst.services import GSTReturnService

        ret, alloc, _pay = _attached_allocation(
            test_organisation, test_user.id
        )
        correction = GSTReturnService.record_allocation(
            org_id=test_organisation.id, return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT", amount=FIVE,
            payment_date=timezone.localdate(),
            payment_reference="p265 correction",
            idempotency_key="p265-c4-" + uuid.uuid4().hex[:8],
            reverses_allocation_id=alloc.id,
        )
        assert correction.status == "POSTED", (
            "P265 C4 control: the correction row lands and the linked "
            "target flips to REVERSED — the linkage guard must never "
            "block the P239 correction discipline"
        )
