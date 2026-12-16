"""P173 / Leg A — the gst_payment sid seam (this cycle's audit
re-validation found it live: the P149 sid-lineage doctrine's own
payment seam never threaded the sid).

The finding (confirmed at ``0a9d6f09``): ``pay_return`` calls
``require_step_up(actor_id, scope="gst_payment")`` with NO ``sid``
while its own template (``file_return``) threads ``sid=actor_sid``
sourced from the view's verified token (``mfa_service.actor_sid``).
The P149 gate requires ``sid is not None and stamp_sid == sid`` — so
an MFA-ENABLED actor with a fresh, correctly-bound step-up stamp is
ALWAYS refused: fail-closed, never a security hole, but the happy
path is unreachable by construction. The only pinned arm was the
refusal (``test_gst_payment_p149.py:129``); the API guide's P149
addendum promised a window the API could never accept.

The fix (this sprint): ``pay_return`` gains ``actor_sid`` (the
template's parameter shape), the view threads
``mfa_service.actor_sid(request)``, and the web pay surface gains the
typed-403 step-up prompt + verified retry (the P137 banking-forms
doctrine — its tests live in the web suite).
"""

from __future__ import annotations

import re
import time
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.core.services import mfa_service
from apps.gst.services import GSTReturnService
from common.exceptions import MfaStepUpRequired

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


def _filed_return(org: Organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p149 fixture's own shape —
    the box figures satisfy the derived-box CHECKs)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


def _client_with_sid(user: Any) -> tuple[Any, str]:
    """A DRF client authenticated through the REAL login seam, plus
    the token's sid claim (the lineage the step-up stamp must bind
    to — the conftest auth_client's own doctrine, surfaced here
    because the test must KNOW the sid it binds)."""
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


class TestTheSidSeamP173:
    def test_the_fresh_bound_window_opens_the_payment_seam(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """THE defect: an MFA-confirmed actor whose step-up stamp is
        FRESH and bound to the caller's own lineage CAN pay — the
        seam's happy path, unreachable before the fix."""
        filed_return = _filed_return(test_organisation)
        secret = _enabled_device(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid="p173-pay-lineage",
            scope="gst_payment",
        )
        row = GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            actor_sid="p173-pay-lineage",
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-2026-01",
        )
        row.refresh_from_db()
        assert row.paid_at is not None, "the settlement stamp lands"
        assert row.payment_reference == "GIRO-2026-01"

    def test_the_foreign_lineage_still_refuses_at_the_service(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The fail-closed contract rides the threading: a stamp bound
        to ANOTHER lineage never opens this seam (the P149 doctrine,
        pinned beside the new happy path)."""
        filed_return = _filed_return(test_organisation)
        secret = _enabled_device(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid="p173-other-lineage"
        )
        with pytest.raises(MfaStepUpRequired):
            GSTReturnService.pay_return(
                org_id=filed_return.org_id,
                return_id=filed_return.id,
                actor_id=test_user.id,
                actor_sid="p173-pay-lineage",
                payment_date=date(2026, 2, 15),
                payment_amount=Decimal("900.00"),
                payment_reference="GIRO-2026-01",
            )
        filed_return.refresh_from_db()
        assert filed_return.paid_at is None, "the gate precedes the write"


class TestTheViewThreadingP173:
    def test_the_view_threads_the_callers_sid(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The endpoint: a sid-bearing token + a stamp bound to THAT
        token's lineage records the payment (before the fix the view
        dropped the sid and the gate refused every MFA caller)."""
        gst_return = _filed_return(test_organisation)
        # P231 (C3 — the flake closure): the TOTP arm STAMPS the P229
        # cutoff — the client token must be minted AFTER it (the
        # second-boundary coin flip the session-467 baseline run landed
        # on; the P230 _enroll_passkey doctrine applied to the TOTP
        # family — the arm first, then the lineage).
        secret = _enabled_device(test_user)
        client, sid = _client_with_sid(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid=sid, scope="gst_payment"
        )
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{gst_return.id}/pay/",
            {
                "payment_date": "2026-02-15",
                "payment_amount": "900.00",
                "payment_reference": "GIRO-2026-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.content
        gst_return.refresh_from_db()
        assert gst_return.paid_at is not None, (
            "the settlement lands through the real endpoint"
        )

    def test_the_view_refuses_the_foreign_lineage(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The endpoint's fail-closed arm: a stamp bound to a lineage
        the token does not carry is a typed 403 (the refusal body IS
        the disclosure — the web prompt's own contract)."""
        gst_return = _filed_return(test_organisation)
        # P231 (C3 — the flake closure): the arm-first order (the
        # token minted post-arm — the sibling row's own comment).
        secret = _enabled_device(test_user)
        client, _sid = _client_with_sid(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid="p173-foreign-lineage"
        )
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{gst_return.id}/pay/",
            {
                "payment_date": "2026-02-15",
                "payment_amount": "900.00",
                "payment_reference": "GIRO-2026-01",
            },
            format="json",
        )
        assert response.status_code == 403, response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "mfa_step_up_required"
        gst_return.refresh_from_db()
        assert gst_return.paid_at is None, "the gate precedes the write"


class TestTheSourcePinsP173:
    def test_the_service_threads_the_sid(self) -> None:
        service = Path("apps/gst/services/return_service.py").read_text(
            encoding="utf-8"
        )
        body = re.search(
            r"def pay_return.*?(?=\n    @staticmethod|\n\ndef |\Z)",
            service,
            re.S,
        )
        assert body is not None, "pay_return exists"
        assert "actor_sid: str | None = None" in body.group(0), (
            "the template's parameter shape"
        )
        assert 'scope="gst_payment", sid=actor_sid' in body.group(0), (
            "the sid rides the seam's own gate call"
        )

    def test_the_view_sources_the_sid(self) -> None:
        views = Path("apps/gst/views.py").read_text(encoding="utf-8")
        body = re.search(
            r"class GSTReturnPayView.*?(?=\nclass |\Z)", views, re.S
        )
        assert body is not None, "the pay view exists"
        assert "actor_sid=mfa_service.actor_sid(request)" in body.group(0), (
            "the filing view's own sourcing"
        )
