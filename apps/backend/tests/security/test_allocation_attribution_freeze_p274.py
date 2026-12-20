"""P274 — the allocation attribution freeze (schema rung v1.2.90, the
six reports' convergent finding: R1-DB-01 / R2-M01 / R5-R16-M03 /
R6-LSG27-M01 / R7-M01 / R8-AUD-M01).

**The finding (validated at source, database_schema.sql's fast
path):** ``gst.enforce_allocation_append_only`` stripped
``linked_at``/``linked_by`` from the jsonb comparison and carried NO
predicate on them — after the first attachment a rewrite of WHO
attached the cash evidence and WHEN passed the trigger (the audits'
direct-SQL exhibit). The v1.2.90 rung freezes the attribution tuple
once ANY ``linked_*`` FK is set; it may be written only WITH the
first attachment. The census HOLDS 48/157 (trigger-only).
"""

from __future__ import annotations

import uuid as uuid_mod
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.db import DatabaseError
from django.utils import timezone

from apps.core.models import AppUser, GSTSettlementAllocation, Organisation
from tests.gst.test_settlement_cash_direction_p263 import (
    _filed_return,
    _payment,
)

pytestmark = pytest.mark.django_db

HUNDRED = Decimal("100.00")


def _allocate(
    org: Organisation, user: AppUser, ret: Any, kind: str, amount: Decimal, ref: str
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
        idempotency_key="p274-freeze-" + uuid_mod.uuid4().hex[:10],
    )


def _link_payment(org: Organisation, alloc: Any, amount: Decimal) -> None:
    from apps.gst.services import GSTReturnService

    pay = _payment(org, amount)
    GSTReturnService.link_cash_evidence(
        org_id=org.id,
        allocation_id=alloc.id,
        payment_id=pay.id,
        linked_by="p274-freeze",
    )


class TestAllocationAttributionFreezeP274:
    def test_a_the_first_attachment_stamps_its_attribution(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: the FIRST attachment sets linked_at/linked_by
        alongside the FK — the freeze never blocks the legitimate
        first link."""
        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "fa")
        _link_payment(test_organisation, alloc, HUNDRED)
        row = GSTSettlementAllocation.objects.get(id=alloc.id)
        assert row.linked_payment_id is not None
        assert row.linked_at is not None
        assert row.linked_by is not None

    def test_b_a_post_attachment_attribution_rewrite_is_refused(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The freeze: after the first attachment a rewrite of
        WHO linked the evidence (linked_by alone, the IDs unchanged)
        is refused at the trigger — the pre-v1.2.90 fast path let it
        through (the audits' direct-SQL exhibit)."""
        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "fb")
        _link_payment(test_organisation, alloc, HUNDRED)
        with pytest.raises(DatabaseError, match="UPDATE refused"):
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                linked_by="someone-else"
            )

    def test_c_a_post_attachment_linked_at_rewrite_is_refused(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "fc")
        _link_payment(test_organisation, alloc, HUNDRED)
        with pytest.raises(DatabaseError, match="UPDATE refused"):
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                linked_at=timezone.now() - timedelta(days=3)
            )

    def test_d_the_reversal_flip_keeps_the_attribution_frozen(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The POSTED→REVERSED correction flip must not become the
        attribution rewrite's side door — a flip carrying a linked_by
        change is refused by the drift check."""
        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "fd")
        _link_payment(test_organisation, alloc, HUNDRED)
        with pytest.raises(DatabaseError, match="UPDATE refused"):
            GSTSettlementAllocation.objects.filter(id=alloc.id).update(
                status="REVERSED", linked_by="someone-else"
            )

    def test_e_the_reversal_correction_row_still_works(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: the honest correction (a REVERSED replacement
        row naming its target) still lands — the freeze never blocks
        the corrections-are-reversals doctrine."""
        from apps.gst.services import GSTReturnService

        ret = _filed_return(test_organisation, HUNDRED)
        alloc = _allocate(test_organisation, test_user, ret, "PAYMENT", HUNDRED, "fe")
        replacement = GSTReturnService.record_allocation(
            org_id=test_organisation.id,
            return_id=ret.id,
            actor_id=test_user.id,
            allocation_type="PAYMENT",
            amount=Decimal("99.00"),
            payment_date=timezone.localdate(),
            payment_reference="fe-replacement",
            reverses_allocation_id=alloc.id,
            idempotency_key="p274-freeze-repl-" + uuid_mod.uuid4().hex[:10],
        )
        alloc.refresh_from_db()
        assert alloc.status == "REVERSED"
        assert replacement.reverses_allocation_id == alloc.id
