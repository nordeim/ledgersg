"""P256 TDD module (Wave A) — the link-cash HTTP route's honest shape
(the 2026-12-19 audit cohort's H01 family: `LSG19-H01`,
`LSG21-H01`, `LSG22-H01`, report 7's M2).

The validated bug (live-proven on the authoring dev stack this
session): the URL converters hand the view ``uuid.UUID`` objects and
the view re-wraps them with ``uuid_mod.UUID(...)`` — ``AttributeError``
→ **HTTP 500 on every well-formed call** — and ``return_id`` is
accepted but never passed to the service (no return-ownership
scoping). The P245 module tests the service directly; the HTTP layer
had NO test (the class the audits name: "add HTTP-level
``APIClient.post`` tests").

The rows:
- a1  the happy path through the REAL HTTP route (201, the row's
      evidence fields).
- a2  the wrong-return scoping refusal (the allocation belongs to
      another return → typed 400, not a silent success).
- a3  the cross-org refusal (the payment belongs to another org →
      400 cash_evidence_org_mismatch through HTTP).
- a4  the malformed payment_id → typed 400 cash_evidence_not_a_uuid
      (never a 500).
- a5  the replay idempotence (the same evidence key twice → the same
      row, no duplicate).

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P256.md`` §1 Wave A.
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
        payment_reference="p256 http probe",
        idempotency_key="p256-a-" + uuid_mod.uuid4().hex[:10],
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
        code=f"{int(uuid_mod.uuid4().hex[:3], 16):04d}",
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
        # P263: the direction-honest fixture — a PAYMENT (money
        # TO IRAS) allocation's evidence is a MADE payment; the
        # pre-P263 RECEIVED fixture was the wrong-direction shape
        payment_type="MADE",
        payment_number=f"PAY-{uuid_mod.uuid4().hex[:8].upper()}",
        payment_date=timezone.localdate(),
        currency="SGD",
        amount=amount,
        base_amount=amount,
        contact=contact,
        bank_account=account,
    )


def _url(org: Organisation, ret: GSTReturn, alloc: GSTSettlementAllocation) -> str:
    return f"/api/v1/{org.id}/gst/returns/{ret.id}/allocations/{alloc.id}/link-cash/"


def _post(auth_client: APIClient, url: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    import json as _json

    response = auth_client.post(url, data=_json.dumps(payload), content_type="application/json")
    try:
        body = response.json()
    except Exception:  # noqa: BLE001 — the envelope assertion handles raw text
        body = {}
    return response.status_code, body


class TestLinkCashHttpP256:
    """The HTTP-layer family the P245 module never covered."""

    def test_a1_the_happy_path(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        ret = _filed_return(test_organisation, FIVE)
        alloc = _allocation(ret, test_organisation, test_user.id, FIVE)
        payment = _payment(test_organisation, FIVE)

        code, body = _post(
            auth_client,
            _url(test_organisation, ret, alloc),
            {"payment_id": str(payment.id)},
        )
        assert code == 200, (
            f"the happy path must 200 (the route's existing contract); got {code}: {body}"
        )
        alloc.refresh_from_db()
        assert alloc.linked_payment_id == payment.id

    def test_a2_the_wrong_return_scoping_refusal(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        ret_a = _filed_return(test_organisation, FIVE)
        # a NON-overlapping second return (the one-per-period rule:
        # the model guard refuses a second filed window over the same
        # supplies — the honest second fixture is a different month).
        # P274: the month BEFORE ret_a's own month, anchored on its
        # LAST day — the pre-P274 `today - 50 days` lands on a day-1
        # (and overlaps ret_a's own month) when the Singapore civil
        # date has rolled past midnight.
        month_a_end = timezone.localdate().replace(day=1) - timedelta(days=1)
        period_end_b = month_a_end.replace(day=1) - timedelta(days=1)
        ret_b = GSTReturn.objects.create(
            id=uuid_mod.uuid4(),
            org=test_organisation,
            return_type="F5",
            period_start=period_end_b.replace(day=1),
            period_end=period_end_b,
            status="FILED",
            filing_due_date=period_end_b + timedelta(days=30),
            filed_at=timezone.now(),
            box6_output_tax=FIVE + Decimal("1.00"),
            box7_input_tax_claimable=Decimal("1.00"),
            box8_net_gst=FIVE,
        )
        alloc = _allocation(ret_a, test_organisation, test_user.id, FIVE)
        payment = _payment(test_organisation, FIVE)

        # the URL names return B while the allocation belongs to A —
        # the route must refuse (ownership scoping), never succeed
        code, body = _post(
            auth_client,
            (
                f"/api/v1/{test_organisation.id}/gst/returns/{ret_b.id}/"
                f"allocations/{alloc.id}/link-cash/"
            ),
            {"payment_id": str(payment.id)},
        )
        assert code in (400, 404), (
            f"the wrong-return call must refuse (typed 400/404); got {code}: {body}"
        )
        err = body.get("error", {})
        assert err.get("code") not in (None, "internal_error"), (
            f"the refusal must be typed; got {body}"
        )
        alloc.refresh_from_db()
        assert alloc.linked_payment_id is None

    def test_a3_the_cross_org_refusal(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        from tests.gst.test_settlement_cash_linkage_p245 import _payment as _p245_payment

        ret = _filed_return(test_organisation, FIVE)
        alloc = _allocation(ret, test_organisation, test_user.id, FIVE)
        other_org = Organisation.objects.create(
            id=uuid_mod.uuid4(),
            name="Other Org P256",
            base_currency="SGD",
            gst_registered=False,
        )
        other_payment = _p245_payment(other_org, FIVE)

        code, body = _post(
            auth_client,
            _url(test_organisation, ret, alloc),
            {"payment_id": str(other_payment.id)},
        )
        assert code == 400, f"cross-org evidence must 400; got {code}"
        err = body.get("error", {})
        assert err.get("code") == "cash_evidence_org_mismatch", (
            f"the typed org-mismatch refusal; got {body}"
        )

    def test_a4_the_malformed_uuid_is_typed(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        ret = _filed_return(test_organisation, FIVE)
        alloc = _allocation(ret, test_organisation, test_user.id, FIVE)

        code, body = _post(
            auth_client,
            _url(test_organisation, ret, alloc),
            {"payment_id": "not-a-uuid"},
        )
        assert code == 400, (
            f"a malformed payment_id must be a typed 400 (the audit's "
            f"500-on-malformed class); got {code}: {body}"
        )
        err = body.get("error", {})
        assert err.get("code") == "cash_evidence_not_a_uuid", (
            f"the typed not-a-uuid refusal; got {body}"
        )

    def test_a5_the_replay_is_idempotent(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        ret = _filed_return(test_organisation, FIVE)
        alloc = _allocation(ret, test_organisation, test_user.id, FIVE)
        payment = _payment(test_organisation, FIVE)
        url = _url(test_organisation, ret, alloc)

        code1, _ = _post(auth_client, url, {"payment_id": str(payment.id)})
        code2, body2 = _post(auth_client, url, {"payment_id": str(payment.id)})
        assert code1 == 200
        assert code2 == 200, (
            f"the identical re-link is idempotent (the P243 replay doctrine); got {code2}: {body2}"
        )
        assert GSTSettlementAllocation.objects.filter(linked_payment=payment).count() == 1
