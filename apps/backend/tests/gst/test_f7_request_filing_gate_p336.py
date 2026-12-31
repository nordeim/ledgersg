"""P336 / B1 — the F7 request and the amend path carry BOTH halves of the
filing gate (the 2026-12-31_1 report's REG-01, HIGH; the 2026-12-30_4
report's M-01; the P335 P237 ruling's parity gap; re-validated at
source this wave).

The defect: ``request_f7(org_id, return_id, reason)`` took NO actor —
the view passed none — so an F7 amendment request (a statutory
submission to IRAS, with its 14-day filing clock) could be created by a
stolen session with no second factor at all; ``amend_return`` carried
only the step-up half (under ``REQUIRE_FILING_MFA`` a factor-less
privileged actor still amended a filed return inside the enrolment
grace).

The contract (the ``extend_f7_deadline`` shape verbatim — the ruling
decided in the plan's §0): both seams demand the ``filing``-scope
step-up window for a factor-holding actor AND honour the strict
``REQUIRE_FILING_MFA`` refusal for a factor-less privileged actor; the
unprivileged tier and the non-strict profiles keep the opt-in contract.
"""

from __future__ import annotations

import time
from datetime import date
from decimal import Decimal

import pytest
from django.test import override_settings
from django.utils import timezone as dj_timezone

from apps.core.models import AppUser, GSTReturn, Organisation, TotpDevice
from apps.gst.services import GSTReturnService
from common.exceptions import MfaStepUpRequired, ValidationError
from common.mfa_crypto import seal

pytestmark = pytest.mark.django_db

_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        filed_at=dj_timezone.now(),
        computed_at=dj_timezone.now(),
        **_BOXES,
    )


def _fresh_code(secret: str) -> str:
    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return str(pyotp.TOTP(secret).at(next_step))


def _totp(user: AppUser) -> str:
    import pyotp

    secret = pyotp.random_base32()
    TotpDevice.objects.create(user=user, secret=seal(secret), confirmed_at=dj_timezone.now())
    return secret


def _window(user: AppUser, secret: str, scope: str, sid: str = "sid-p336") -> None:
    from apps.core.services import mfa_service

    mfa_service.step_up(user, _fresh_code(secret), sid=sid, scope=scope)


class TestTheF7RequestCarriesBothHalves:
    def test_a_factor_holding_actor_needs_the_filing_window(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        source = _filed_f5(test_organisation)
        _totp(test_user)
        with pytest.raises(MfaStepUpRequired) as excinfo:
            GSTReturnService.request_f7(
                org_id=test_organisation.id,
                return_id=source.id,
                reason="P336: understated output tax",
                actor_id=test_user.id,
                actor_sid="sid-p336",
            )
        assert excinfo.value.details["scope"] == "filing", (
            "an F7 request is a statutory submission — the filing scope"
        )
        assert not GSTReturn.objects.filter(org=test_organisation, return_type="F7").exists()

    def test_the_filing_window_opens_the_request(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        source = _filed_f5(test_organisation)
        secret = _totp(test_user)
        _window(test_user, secret, "filing")

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=source.id,
            reason="P336: understated output tax",
            actor_id=test_user.id,
            actor_sid="sid-p336",
        )

        assert f7.return_type == "F7" and f7.status in ("DRAFT", "COMPUTED")

    @override_settings(REQUIRE_FILING_MFA=True)
    def test_the_strict_flag_refuses_a_factorless_privileged_actor(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        source = _filed_f5(test_organisation)
        # the conftest substrate's active enrolment window: the step-up
        # half passes, the strict half must still refuse
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.request_f7(
                org_id=test_organisation.id,
                return_id=source.id,
                reason="P336: understated output tax",
                actor_id=test_user.id,
                actor_sid="sid-p336",
            )
        assert excinfo.value.code == "filing_mfa_required"
        # P337 (I2): the refusal copy is operator-facing — it reads as
        # prose ("before requesting an F7 amendment"), never the P336 typo
        assert str(excinfo.value) == (
            "Multi-factor authentication is required before requesting an "
            "F7 amendment — this deployment refuses a factor-less privileged "
            "actor (the enrolment grace does not carry a statutory "
            "submission). Enrol a second factor first (POST /api/v1/auth/mfa/ "
            "— TOTP or a passkey), verify it, and re-submit with the fresh "
            "step-up window."
        )

    def test_a_sid_less_actor_still_cannot_open_a_factor_holding_request(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The view always threads the lineage; a caller without one is
        refused fail-closed (the P149 rule) — never an ungated path."""
        source = _filed_f5(test_organisation)
        _totp(test_user)
        with pytest.raises(MfaStepUpRequired):
            GSTReturnService.request_f7(
                org_id=test_organisation.id,
                return_id=source.id,
                reason="P336: understated output tax",
                actor_id=test_user.id,
            )


class TestAmendReturnCarriesTheStrictHalf:
    @override_settings(REQUIRE_FILING_MFA=True)
    def test_a_factorless_privileged_actor_is_refused_inside_the_grace(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        source = _filed_f5(test_organisation)
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.amend_return(
                org_id=test_organisation.id,
                return_id=source.id,
                reason="P336: amend",
                filer_id=test_user.id,
                actor_sid="sid-p336",
            )
        assert excinfo.value.code == "filing_mfa_required"
        source.refresh_from_db()
        assert source.status == "FILED"

    @override_settings(REQUIRE_FILING_MFA=True)
    def test_a_factor_holding_actor_with_the_window_amends(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        source = _filed_f5(test_organisation)
        secret = _totp(test_user)
        _window(test_user, secret, "gst_amend")

        amended = GSTReturnService.amend_return(
            org_id=test_organisation.id,
            return_id=source.id,
            reason="P336: amend",
            filer_id=test_user.id,
            actor_sid="sid-p336",
        )

        assert amended.status == "AMENDED"
