"""P179 / Leg J (audit report 1's AUD-09 — ``amend_return`` has no
step-up gate):

``file_return`` (the FILED mutation) and ``pay_return`` (the
settlement) are step-up gated; ``amend_return`` — the IRREVERSIBLE
FILED → AMENDED transition (no way back; only the F7 disclosure
follows) — carries ``CanFileGST`` only, and DEPLOYMENT §12.10's
"four sensitive seams" list omits it. The audit's remedy: parity —
the amendment rides the same step-up window as the filing it amends
(the fifth seam).
"""

from __future__ import annotations

import time
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.core.services import mfa_service
from apps.gst.services import GSTReturnService
from common.exceptions import MfaStepUpRequired

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _enabled_device(user: Any) -> str:
    import pyotp

    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    code = pyotp.TOTP(secret).now()
    mfa_service.confirm_enrollment(user, code, _OLD_PW)["recovery_codes"]
    return str(secret)


def _fresh_step_code(secret: str) -> str:
    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return str(pyotp.TOTP(secret).at(next_step))


def _filed_return(org: Organisation) -> GSTReturn:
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


class TestTheAmendStepUpP179:
    def test_an_mfa_actor_without_a_window_is_refused(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """RED at base: the MFA-confirmed actor with NO step-up window
        amending a FILED return must hit the typed gate (today the
        mutation rides the password-grade token alone)."""
        filed_return = _filed_return(test_organisation)
        _enabled_device(test_user)
        with pytest.raises(MfaStepUpRequired):
            GSTReturnService.amend_return(
                org_id=filed_return.org_id,
                return_id=filed_return.id,
                reason="credit note discovered post-filing",
                filer_id=test_user.id,
                actor_sid="p179-amend-lineage",
            )
        filed_return.refresh_from_db()
        assert filed_return.status == "FILED", "the gate precedes the write"

    def test_the_fresh_bound_window_opens_the_amend_seam(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The happy path: a fresh, sid-bound window (the P173 pay
        seam's own shape) lets the amendment proceed."""
        filed_return = _filed_return(test_organisation)
        secret = _enabled_device(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid="p179-amend-lineage",
            scope="gst_amend",
        )
        row = GSTReturnService.amend_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            reason="credit note discovered post-filing",
            filer_id=test_user.id,
            actor_sid="p179-amend-lineage",
        )
        row.refresh_from_db()
        assert row.status == "AMENDED", "the mutation lands inside the window"

    def test_the_foreign_lineage_still_refuses(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The fail-closed contract: a stamp bound to ANOTHER lineage
        never opens this seam (the P149 doctrine, pinned beside the new
        happy path)."""
        filed_return = _filed_return(test_organisation)
        secret = _enabled_device(test_user)
        mfa_service.step_up(
            test_user, _fresh_step_code(secret), sid="p179-other-lineage"
        )
        with pytest.raises(MfaStepUpRequired):
            GSTReturnService.amend_return(
                org_id=filed_return.org_id,
                return_id=filed_return.id,
                reason="credit note discovered post-filing",
                filer_id=test_user.id,
                actor_sid="p179-amend-lineage",
            )

    def test_the_view_threads_the_callers_sid(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The endpoint's own seam: a sid-bearing token + a stamp bound
        to THAT token's lineage amends through the real endpoint (the
        typed 403 arms are the step-up family's own shape)."""
        import jwt as pyjwt
        from rest_framework.test import APIClient

        from apps.core.services.auth_service import generate_tokens

        filed_return = _filed_return(test_organisation)
        # P231 (C3 — the flake closure): the arm-first order — the TOTP
        # arm STAMPS the P229 cutoff, so the client token is minted
        # AFTER it (the p173/p174 siblings' own coin flip; the P230
        # _enroll_passkey doctrine applied to the TOTP family).
        secret = _enabled_device(test_user)
        tokens = generate_tokens(test_user)
        payload = pyjwt.decode(
            tokens["access"], options={"verify_signature": False}
        )
        sid = payload.get("sid")
        assert isinstance(sid, str)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        mfa_service.step_up(test_user, _fresh_step_code(secret), sid=sid, scope="gst_amend")
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/"
            f"{filed_return.id}/amend/",
            {"reason": "credit note discovered post-filing"},
            format="json",
        )
        assert response.status_code == 200, response.content
        filed_return.refresh_from_db()
        assert filed_return.status == "AMENDED"
