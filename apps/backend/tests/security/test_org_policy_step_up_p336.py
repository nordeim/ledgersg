"""P336 / A2 — the organisation policy PUT joins the step-up-gated family
(the 2026-12-31_1 report's MFA-02, HIGH; re-validated at source this wave).

The defect: ``OrganisationPolicyPutView`` was gated by ``CanManageOrg``
alone — a stolen session (an access token, no password) could weaken the
org's MFA policy (``require_mfa_for_roles`` → ``[]``), flip the GST
classification or disarm four-eyes filing with ONE request. Every other
management write of that weight (role grants, the MFA disarm, filing)
demands a fresh second-factor window.

The contract pinned here (the central seam's own doctrines, unchanged):
- a factor-HOLDING actor needs a window stamped for ``org_policy`` — the
  scope is STAMPED (the P202 crown-jewel rule: a window opened for
  another scope never covers it) and lineage-bound (the P149 sid rule);
- a factor-LESS actor rides the P150 countdown (within the 14-day
  enrolment window the seam passes; past or without it the typed
  ``mfa_enrolment_required`` carries the remedy — the enrolment route
  itself stays open, the A1 deadlock lesson).
"""

from __future__ import annotations

import time
from datetime import timedelta
from typing import TYPE_CHECKING

import pyotp
import pytest
from django.utils import timezone as dj_tz
from rest_framework.test import APIClient

if TYPE_CHECKING:
    from rest_framework.response import Response

from apps.core.models import AppUser, Organisation, OrganisationSetting
from apps.core.services import mfa_service
from common.mfa_crypto import seal

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _totp_for(secret: str) -> pyotp.TOTP:
    return pyotp.TOTP(secret)


def _fresh_code(secret: str) -> str:
    next_step = (int(time.time() // 30) + 1) * 30
    return str(_totp_for(secret).at(next_step))


def _confirmed_totp(user: AppUser) -> str:
    from apps.core.models import TotpDevice

    secret = pyotp.random_base32()
    TotpDevice.objects.create(user=user, secret=seal(secret), confirmed_at=dj_tz.now())
    return secret


def _sid_of(access_token: str) -> str:
    import base64
    import json

    payload = access_token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    claims: object = json.loads(base64.urlsafe_b64decode(payload))
    assert isinstance(claims, dict)
    return str(claims["sid"])


def _client_for(user: AppUser) -> tuple[APIClient, str]:
    """An authenticated client minted through the real token seam — the
    session carries the sid the window must be stamped for."""
    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(user)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client, _sid_of(tokens["access"])


def _put(
    client: APIClient, org: Organisation, key: str = "require_mfa_for_roles"
) -> Response:
    body: dict[str, object] = (
        {"roles": ["Owner"]}
        if key == "require_mfa_for_roles"
        else {"classification": "standard"}
    )
    return client.put(
        f"/api/v1/{org.id}/settings/policies/{key}/", body, format="json"
    )


class TestAFactorHoldingActorNeedsTheOrgPolicyWindow:
    def test_without_a_window_the_put_is_the_typed_403(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        _confirmed_totp(test_user)
        client, _sid = _client_for(test_user)
        response = _put(client, test_organisation)
        assert response.status_code == 403, response.data
        error = response.data["error"]
        assert error["code"] == "mfa_step_up_required"
        assert error["details"]["scope"] == "org_policy", (
            "the refusal names ITS scope — a stale window for another "
            "scope must never open the policy write"
        )
        assert error["details"]["factor"] == "totp"
        assert not OrganisationSetting.objects.filter(
            org=test_organisation, setting_key="require_mfa_for_roles"
        ).exists(), "nothing is written behind the refusal"

    def test_a_window_stamped_for_another_scope_does_not_open_it(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        secret = _confirmed_totp(test_user)
        client, sid = _client_for(test_user)
        mfa_service.step_up(test_user, _fresh_code(secret), sid=sid, scope="filing")
        response = _put(client, test_organisation)
        assert response.status_code == 403
        assert response.data["error"]["details"]["scope"] == "org_policy"

    def test_a_window_stamped_for_another_lineage_does_not_open_it(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P149/Leg B rule: the window is the caller's own session's."""
        secret = _confirmed_totp(test_user)
        client, _sid = _client_for(test_user)
        mfa_service.step_up(
            test_user, _fresh_code(secret), sid="another-session", scope="org_policy"
        )
        response = _put(client, test_organisation)
        assert response.status_code == 403

    def test_the_fresh_org_policy_window_opens_the_put(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        secret = _confirmed_totp(test_user)
        client, sid = _client_for(test_user)
        mfa_service.step_up(test_user, _fresh_code(secret), sid=sid, scope="org_policy")
        response = _put(client, test_organisation)
        assert response.status_code == 200, response.data
        assert response.data["setting_value"] == {"roles": ["Owner"]}

    def test_every_policy_key_rides_the_gate(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The classification key is a statutory setting on the same
        seam — it is gated identically (one view, one gate)."""
        _confirmed_totp(test_user)
        client, _sid = _client_for(test_user)
        response = _put(client, test_organisation, key="gst_org_classification")
        assert response.status_code == 403
        assert response.data["error"]["details"]["scope"] == "org_policy"

    def test_org_policy_is_a_registered_stamped_scope(self) -> None:
        assert "org_policy" in mfa_service.STEP_UP_SCOPES
        assert "org_policy" in mfa_service.STEP_UP_STAMPED_SCOPES, (
            "the policy write demands a window stamped for ITSELF"
        )


class TestAFactorLessActorRidesTheP150Countdown:
    def test_within_the_enrolment_window_the_put_passes(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_enrolment_deadline=dj_tz.now() + timedelta(days=10)
        )
        client, _sid = _client_for(test_user)
        response = _put(client, test_organisation)
        assert response.status_code == 200, response.data

    def test_past_or_without_the_window_the_typed_enrolment_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        AppUser.objects.filter(pk=test_user.pk).update(mfa_enrolment_deadline=None)
        client, _sid = _client_for(test_user)
        response = _put(client, test_organisation)
        assert response.status_code == 403, response.data
        assert response.data["error"]["code"] == "mfa_enrolment_required"
        assert not OrganisationSetting.objects.filter(
            org=test_organisation, setting_key="require_mfa_for_roles"
        ).exists()
