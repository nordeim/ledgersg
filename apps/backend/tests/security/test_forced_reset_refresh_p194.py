"""
P194 (report 2's M-05) — the forced-reset re-check at refresh.

The audit's finding: login refuses when ``password_reset_required_at``
is set, but the refresh path loads the user row ONLY for the P157
org-policy gate — a session established BEFORE the breach flag can
keep rotating refresh tokens after later password logins are refused.
The forced-reset control is therefore incomplete for already-active
sessions.

The fix's shape (the audit's "re-check forced-reset state at refresh
and revoke rather than rotate when set"):

  * the refresh attempt of a flagged user BLACKLISTS the presented
    token and answers the typed ``password_reset_required`` — the
    session lineage dies at the next refresh (the minted access token
    lives out its short life; the audit accepts that exposure);
  * an unflagged user's refresh rotates unchanged (the control row).
"""

from __future__ import annotations

import pytest
from django.utils import timezone as dj_tz
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import auth_service

pytestmark = pytest.mark.django_db

LOGIN_URL = "/api/v1/auth/login/"
REFRESH_URL = "/api/v1/auth/refresh/"
API_CLIENT_HEADER = {"HTTP_X_LEDGERSG_API_CLIENT": "v1"}
_OLD_PW = "testpassword123"


def _login(api_client, test_user):
    """Login through the public endpoint on the API-client channel
    (P194/H-05: the body pair renders only with the header)."""
    return api_client.post(
        LOGIN_URL,
        {"email": test_user.email, "password": _OLD_PW},
        format="json",
        **API_CLIENT_HEADER,
    )


class TestForcedResetRefreshGateP194:
    def test_a_flagged_user_after_issuance_cannot_refresh(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The audit's own named row: flag the user AFTER session
        issuance, then attempt refresh — the rotation is refused with
        the typed password_reset_required (never a successor mint)."""
        login_response = _login(api_client, test_user)
        assert login_response.status_code == 200, login_response.data
        body_refresh = login_response.data["tokens"]["refresh"]

        # the breach flag lands mid-session (the P141 semantics: the
        # NEXT login is refused — and now the NEXT refresh too)
        AppUser.objects.filter(pk=test_user.pk).update(
            password_reset_required_at=dj_tz.now()
        )

        response = api_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json",
            **API_CLIENT_HEADER,
        )
        assert response.status_code == 401, (
            "a flagged user's refresh must refuse — the session cannot "
            "outlive the forced-reset demand"
        )
        assert response.data["error"]["code"] == "password_reset_required"

    def test_the_refusal_revokes_rather_than_rotates(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The audit's remedy — 'revoke rather than rotate': the
        presented token is BLACKLISTED by the refusal (a replay of the
        same token answers the revoked refusal, never a rotation)."""
        login_response = _login(api_client, test_user)
        body_refresh = login_response.data["tokens"]["refresh"]

        AppUser.objects.filter(pk=test_user.pk).update(
            password_reset_required_at=dj_tz.now()
        )

        fresh_client = APIClient()
        first = fresh_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json",
            **API_CLIENT_HEADER,
        )
        assert first.status_code == 401
        assert first.data["error"]["code"] == "password_reset_required"

        # the same token again: the refusal's own blacklist consumed it
        # (the P112 typed message — the revocation the first refusal made)
        second = fresh_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json",
            **API_CLIENT_HEADER,
        )
        assert second.status_code == 401
        assert "revoked" in str(second.data["error"]["message"]), (
            "the presented token was blacklisted by the first refusal — "
            "the revoke, not a bare refuse"
        )

    def test_the_service_seam_refuses_the_flagged_rotation(
        self, test_user: AppUser
    ) -> None:
        """The service-level row: ``refresh_access_token`` itself
        refuses the flagged user's rotation (typed
        password_reset_required) — the view is a thin wrapper."""
        tokens = auth_service.generate_tokens(test_user)
        AppUser.objects.filter(pk=test_user.pk).update(
            password_reset_required_at=dj_tz.now()
        )
        with pytest.raises(auth_service.ValidationError) as raised:
            auth_service.refresh_access_token(tokens["refresh"])
        assert raised.value.code == "password_reset_required"

    def test_an_unflagged_user_rotates_unchanged(self, api_client, test_user) -> None:
        """The control row: the re-check is additive — the unflagged
        user's rotation keeps the standing shape (new pair, sid
        preserved)."""
        login_response = _login(api_client, test_user)
        body_refresh = login_response.data["tokens"]["refresh"]

        response = api_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json",
            **API_CLIENT_HEADER,
        )
        assert response.status_code == 200, response.data
        assert "access" in response.data["tokens"]
        assert "refresh" in response.data["tokens"]
        assert response.data["tokens"]["refresh"] != body_refresh
