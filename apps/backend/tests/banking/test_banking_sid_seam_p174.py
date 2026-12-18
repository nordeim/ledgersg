"""P174 / Leg A — the banking create-with-allocations sid seam (this
cycle's audit re-validation found it live: the P173 defect class, on
the banking twin).

The finding (confirmed at ``d2b09625``): the dedicated
``PaymentAllocateView`` threads ``actor_sid=mfa_service.actor_sid(request)``
(``views.py:397-406``) — but the CREATE path
(``create_received_with_allocations`` / ``create_made_with_
allocations``, ``payment_service.py:1019-1049``) calls the SAME
sid-gated ``PaymentService.allocate`` with NO ``actor_sid`` (and no
parameter slot to pass one). The P149 gate
(``mfa_service.py:698-712``) requires ``sid is not None and
stamp_sid == sid`` — so an MFA-ENABLED actor creating a payment WITH
allocations is ALWAYS refused 403 ``mfa_step_up_required``: fail-
closed, never a security hole, but the happy path unreachable by
construction. The web's only allocation UX (the AllocationSection
riding both create forms) sits on exactly this path; its verified
retry then fails the same way and the form's ``catch`` closes the
prompt.

The fix (this sprint, the P173 ``pay_return`` template mirrored):
both create services gain ``actor_sid`` (the slot after ``user_id``)
and thread it into the internal ``allocate`` call; the two views
source ``mfa_service.actor_sid(request)``; the web retry's catch
re-arms the typed-403 branch (a second refusal re-opens the prompt —
never a silent dead end; its tests live in the web suite).
"""

from __future__ import annotations

import re
import time
import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from apps.core.models import BankAccount, DocumentSequence, FiscalPeriod
from apps.core.services import mfa_service
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _totp_for(secret: str) -> Any:
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: Any) -> str:
    """The full enrollment + activation through the service seam —
    returns the secret (the P149 helper shape)."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    code = _totp_for(secret).now()
    mfa_service.confirm_enrollment(user, code, _OLD_PW)["recovery_codes"]
    return str(secret)


def _fresh_step_code(secret: str) -> str:
    """A code from the NEXT timestep (deterministic under the shared
    anti-replay counter — the P149 helper shape)."""
    next_step = (int(time.time() // 30) + 1) * 30
    return str(_totp_for(secret).at(next_step))


def _client_with_sid(user: Any) -> tuple[Any, str]:
    """A DRF client authenticated through the REAL login seam, plus
    the token's sid claim (the lineage the step-up stamp must bind
    to — the P173 helper shape)."""
    import jwt as pyjwt
    from rest_framework.test import APIClient

    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(user)
    payload = pyjwt.decode(
        tokens["access"], options={"verify_signature": False}
    )
    sid = payload.get("sid")
    assert isinstance(sid, str), "the login seam mints the sid claim"
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client, sid


@pytest.fixture
def payment_world(
    test_organisation: Any, test_user: Any, test_accounts: Any,
    test_fiscal_period: Any,
) -> dict[str, Any]:
    """The no-crossing world (the p134 fixture's own shape, compact):
    an open FY2024 with Feb+Mar periods, a bank account, a customer
    with a 109.00 approved SALES invoice and a supplier with a 109.00
    approved PURCHASE invoice — the payment dated inside the open
    March period, so the ONLY gate under test is the step-up seam."""
    org = test_organisation
    for doc_type, prefix in [
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("PAYMENT_RECEIVED", "PAY-"),
        ("PAYMENT_MADE", "PAYM-"),
    ]:
        DocumentSequence.objects.get_or_create(
            org=org, document_type=doc_type,
            defaults={"prefix": prefix, "next_number": 1},
        )
    fy = test_fiscal_period.fiscal_year
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="February 2024", period_number=2,
        start_date=date(2024, 2, 1), end_date=date(2024, 2, 29), is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="March 2024", period_number=3,
        start_date=date(2024, 3, 1), end_date=date(2024, 3, 31), is_open=True,
    )
    bank = BankAccount.objects.create(
        org=org,
        gl_account=test_accounts["1200"],
        account_name="P174 Seam Bank",
        bank_name="Test Bank",
        account_number=f"001-{uuid.uuid4().int % 100000:05d}",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )
    customer = create_test_contact(org, is_customer=True)
    invoice = create_test_invoice(
        org,
        customer,
        document_number=f"INV-P174-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 2, 10),
        due_date=date(2024, 3, 10),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    supplier = create_test_contact(
        org, name="P174 Vendor", contact_type="SUPPLIER", is_supplier=True
    )
    bill = create_test_invoice(
        org,
        supplier,
        document_type="PURCHASE_INVOICE",
        document_number=f"BILL-P174-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 2, 10),
        due_date=date(2024, 3, 10),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    return {
        "org": org,
        "user": test_user,
        "bank": bank,
        "customer": customer,
        "invoice": invoice,
        "supplier": supplier,
        "bill": bill,
    }


def _receive_payload(fx: dict[str, Any], amount: str = "109.00") -> dict[str, Any]:
    return {
        "contact_id": str(fx["customer"].id),
        "bank_account_id": str(fx["bank"].id),
        "payment_date": date(2024, 3, 10).isoformat(),
        "amount": amount,
        "currency": "SGD",
        "exchange_rate": "1.000000",
        "payment_method": "BANK_TRANSFER",
        "allocations": [
            {
                "document_id": str(fx["invoice"].id),
                "allocated_amount": amount,
            }
        ],
    }


def _made_payload(fx: dict[str, Any], amount: str = "109.00") -> dict[str, Any]:
    return {
        "contact_id": str(fx["supplier"].id),
        "bank_account_id": str(fx["bank"].id),
        "payment_date": date(2024, 3, 10).isoformat(),
        "amount": amount,
        "currency": "SGD",
        "exchange_rate": "1.000000",
        "payment_method": "BANK_TRANSFER",
        "allocations": [
            {
                "document_id": str(fx["bill"].id),
                "allocated_amount": amount,
            }
        ],
    }


class TestTheSidSeamP174:
    def test_the_fresh_bound_window_opens_the_receive_create_seam(
        self, payment_world: dict[str, Any]
    ) -> None:
        """THE defect: an MFA-confirmed actor whose step-up stamp is
        FRESH and bound to the caller's own lineage CAN create a
        received payment WITH allocations — the seam's happy path,
        unreachable before the fix (the web's own allocation UX)."""
        from apps.banking.services import PaymentService

        fx = payment_world
        secret = _enabled_device(fx["user"])
        mfa_service.step_up(
            fx["user"], _fresh_step_code(secret), sid="p174-pay-lineage",
            scope="payments",
        )
        payment = PaymentService.create_received_with_allocations(
            org_id=fx["org"].id,
            data=_receive_payload(fx),
            user_id=fx["user"].id,
            actor_sid="p174-pay-lineage",
        )
        fx["invoice"].refresh_from_db()
        assert payment.amount == Decimal("109.00")
        assert fx["invoice"].amount_paid == Decimal("109.0000"), (
            "the allocation leg lands through the opened seam"
        )

    def test_the_fresh_bound_window_opens_the_made_create_seam(
        self, payment_world: dict[str, Any]
    ) -> None:
        """The MADE twin: the same fresh sid-bound window opens the
        supplier-payment create path (the twin's own seam — the
        AllocationSection's second surface)."""
        from apps.banking.services import PaymentService

        fx = payment_world
        secret = _enabled_device(fx["user"])
        mfa_service.step_up(
            fx["user"], _fresh_step_code(secret), sid="p174-pay-lineage",
            scope="payments",
        )
        payment = PaymentService.create_made_with_allocations(
            org_id=fx["org"].id,
            data=_made_payload(fx),
            user_id=fx["user"].id,
            actor_sid="p174-pay-lineage",
        )
        fx["bill"].refresh_from_db()
        assert payment.payment_type == "MADE"
        assert fx["bill"].amount_paid == Decimal("109.0000"), (
            "the supplier allocation leg lands through the opened seam"
        )

    def test_the_foreign_lineage_still_refuses_at_the_create(
        self, payment_world: dict[str, Any]
    ) -> None:
        """The fail-closed contract rides the threading: a stamp bound
        to ANOTHER lineage never opens this seam (the P149 doctrine,
        pinned beside the new happy path — the refusal precedes every
        write: no orphaned payment)."""
        from apps.banking.services import PaymentService
        from apps.core.models import Payment
        from common.exceptions import MfaStepUpRequired

        fx = payment_world
        secret = _enabled_device(fx["user"])
        mfa_service.step_up(
            fx["user"], _fresh_step_code(secret), sid="p174-other-lineage"
        )
        with pytest.raises(MfaStepUpRequired):
            PaymentService.create_received_with_allocations(
                org_id=fx["org"].id,
                data=_receive_payload(fx),
                user_id=fx["user"].id,
                actor_sid="p174-pay-lineage",
            )
        assert not Payment.objects.filter(
            org=fx["org"], contact=fx["customer"]
        ).exists(), "the gate precedes the write — no orphaned payment"


class TestTheViewThreadingP174:
    def test_the_view_threads_the_callers_sid(
        self, payment_world: dict[str, Any]
    ) -> None:
        """The endpoint: a sid-bearing token + a stamp bound to THAT
        token's lineage creates the payment WITH its allocations
        (before the fix the view dropped the sid and the gate refused
        every MFA caller — the only pinned arm was the refusal)."""
        fx = payment_world
        # P231 (C3 — the flake closure): the arm-first order — the TOTP
        # arm STAMPS the P229 cutoff, so the client token is minted
        # AFTER it (the p173 sibling's own coin flip; the P230
        # _enroll_passkey doctrine applied to the TOTP family).
        secret = _enabled_device(fx["user"])
        client, sid = _client_with_sid(fx["user"])
        mfa_service.step_up(fx["user"], _fresh_step_code(secret), sid=sid, scope="payments")
        response = client.post(
            f"/api/v1/{fx['org'].id}/banking/payments/receive/",
            _receive_payload(fx),
            format="json",
        )
        assert response.status_code == 201, response.content
        fx["invoice"].refresh_from_db()
        assert fx["invoice"].amount_paid == Decimal("109.0000"), (
            "the allocation lands through the real endpoint"
        )

    def test_the_view_refuses_the_foreign_lineage(
        self, payment_world: dict[str, Any]
    ) -> None:
        """The endpoint's fail-closed arm: a stamp bound to a lineage
        the token does not carry is a typed 403 (the refusal body IS
        the disclosure — the web prompt's own contract)."""
        fx = payment_world
        # P243: the device enrolment (the arm) bumps the security
        # epoch — the client must mint AFTER it (the pre-arm lineage's
        # tv is stale; the foreign-lineage arm is the step-up binding,
        # never the epoch)
        secret = _enabled_device(fx["user"])
        client, _sid = _client_with_sid(fx["user"])
        mfa_service.step_up(
            fx["user"], _fresh_step_code(secret), sid="p174-foreign-lineage"
        )
        response = client.post(
            f"/api/v1/{fx['org'].id}/banking/payments/receive/",
            _receive_payload(fx),
            format="json",
        )
        assert response.status_code == 403, response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "mfa_step_up_required"
        fx["invoice"].refresh_from_db()
        assert fx["invoice"].amount_paid == Decimal("0.0000"), (
            "the gate precedes the write"
        )


class TestTheSourcePinsP174:
    def test_the_service_threads_the_sid(self) -> None:
        service = Path("apps/banking/services/payment_service.py").read_text(
            encoding="utf-8"
        )
        for name in (
            "create_received_with_allocations",
            "create_made_with_allocations",
        ):
            body = re.search(
                rf"def {name}.*?(?=\n    @staticmethod|\n\ndef |\Z)",
                service,
                re.S,
            )
            assert body is not None, f"{name} exists"
            assert "actor_sid: str | None = None" in body.group(0), (
                f"{name}: the template's parameter shape"
            )
            assert "actor_sid=actor_sid" in body.group(0), (
                f"{name}: the sid rides the internal allocate call"
            )

    def test_the_views_source_the_sid(self) -> None:
        views = Path("apps/banking/views.py").read_text(encoding="utf-8")
        for name in ("ReceivePaymentView", "MakePaymentView"):
            body = re.search(
                rf"class {name}.*?(?=\nclass |\Z)", views, re.S
            )
            assert body is not None, f"the {name} exists"
            assert "actor_sid=mfa_service.actor_sid(request)" in body.group(0), (
                f"{name}: the allocate view's own sourcing"
            )
