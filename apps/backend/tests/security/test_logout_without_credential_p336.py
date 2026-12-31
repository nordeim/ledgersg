"""P336 / A3 — the credential-less logout revokes the caller's OWN lineage
(the 2026-12-30_4 report's M-02, verified live by that auditor; the
2026-12-31_1 report's LOGOUT-01; re-validated at source this wave).

The defect: ``POST /api/v1/auth/logout/`` with NO refresh credential (no
body ``refresh`` on the API-client channel, no HttpOnly cookie) skipped
``logout_user`` whole — yet emitted the LOGOUT audit row and answered
``{"message": "Logged out successfully"}``. Nothing was revoked: the
caller's access token kept answering until its TTL, the lineage's refresh
token kept rotating. The audit trail recorded a sign-out that never
happened.

The contract pinned here: no credential → the access token's own ``sid``
names the lineage to kill (the P251 fence row — the same write the
credential path lands) and THEN the truthful success. The P149 rule makes
the branch total: the authentication class refuses a sid-less access
token before the view runs, so a credential-less caller always has a
lineage to revoke. Logout stays a per-session act (the P105 doctrine): a
sibling session — a DIFFERENT sid — survives.
"""

from __future__ import annotations

from typing import Any

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, AuditEventLog, SessionRevoke
from apps.core.services import auth_service

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
LOGOUT = "/api/v1/auth/logout/"
REFRESH = "/api/v1/auth/refresh/"
PW = "p336-credential-less-logout-pass"
API_CLIENT_HEADERS = {"X-LedgerSG-API-Client": "v1"}


def _user(email: str) -> AppUser:
    from django.utils import timezone

    user = AppUser.objects.create(
        email=email,
        full_name=f"P336 {email}",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _login_pair(api: APIClient, email: str) -> dict[str, Any]:
    resp = api.post(
        "/api/v1/auth/login/",
        {"email": email, "password": PW},
        format="json",
        headers=API_CLIENT_HEADERS,
    )
    assert resp.status_code == status.HTTP_200_OK, resp.content
    tokens: dict[str, Any] = resp.json()["tokens"]
    return tokens


def _sid_of(token: str) -> str:
    from rest_framework_simplejwt.state import token_backend

    payload: dict[str, Any] = token_backend.decode(token, verify=False)  # type: ignore[arg-type]
    return str(payload["sid"])


def _bearer(access: str) -> dict[str, str]:
    return {"HTTP_AUTHORIZATION": f"Bearer {access}"}


def _credential_less(access: str) -> APIClient:
    """A FRESH client holding ONLY the bearer header — the login response
    sets the refresh cookie on the shared client, and a logout posted
    from it rides the cookie path (the confound the first RED run
    exposed: four rows passed before any change)."""
    client = APIClient()
    client.credentials(**_bearer(access))
    return client


class TestTheCredentialLessLogoutRevokesTheCallersLineage:
    def test_the_fence_row_lands_for_the_access_tokens_sid(
        self, api_client: APIClient
    ) -> None:
        user = _user("p336-a3-fence@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        assert not SessionRevoke.objects.filter(user=user).exists()

        response = _credential_less(pair["access"]).post(LOGOUT, format="json")

        assert response.status_code == status.HTTP_200_OK, response.content
        row = SessionRevoke.objects.get(user=user, sid=_sid_of(pair["access"]))
        assert row.reason == "LOGOUT"

    def test_the_access_token_is_refused_afterwards(self, api_client: APIClient) -> None:
        user = _user("p336-a3-access@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        _credential_less(pair["access"]).post(LOGOUT, format="json")

        response = _credential_less(pair["access"]).get(ME)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED, response.content
        assert "sign in again" in str(response.data).lower()

    def test_the_lineage_refresh_token_cannot_rotate(self, api_client: APIClient) -> None:
        """The cross-artifact fence: the refresh token was never
        blacklisted on this path — the typed lineage refusal surfaces."""
        user = _user("p336-a3-refresh@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        _credential_less(pair["access"]).post(LOGOUT, format="json")

        response = api_client.post(
            REFRESH, {"refresh": pair["refresh"]}, format="json",
            headers=API_CLIENT_HEADERS,
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED, response.content
        assert response.json()["error"]["code"] == "refresh_revoked"

    def test_a_sibling_session_survives(self, api_client: APIClient) -> None:
        user = _user("p336-a3-sibling@ledgersg.example")
        first = _login_pair(api_client, user.email)
        second = _login_pair(api_client, user.email)
        assert _sid_of(first["access"]) != _sid_of(second["access"])

        _credential_less(first["access"]).post(LOGOUT, format="json")
        response = _credential_less(second["access"]).get(ME)

        assert response.status_code == status.HTTP_200_OK, response.content

    def test_the_logout_audit_row_lands(self, api_client: APIClient) -> None:
        user = _user("p336-a3-audit@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        _credential_less(pair["access"]).post(LOGOUT, format="json")

        assert AuditEventLog.objects.filter(
            user_id=user.pk, action="LOGOUT"
        ).exists(), "the audit row now records a sign-out that DID happen"

    def test_the_credential_path_is_unchanged(self, api_client: APIClient) -> None:
        """The regression guard: the body-credential logout keeps its own
        act (blacklist + the same fence row)."""
        user = _user("p336-a3-credential@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        response = api_client.post(
            LOGOUT,
            {"refresh": pair["refresh"]},
            format="json",
            headers={**API_CLIENT_HEADERS, "Authorization": f"Bearer {pair['access']}"},
        )

        assert response.status_code == status.HTTP_200_OK, response.content
        assert SessionRevoke.objects.filter(
            user=user, sid=_sid_of(pair["access"])
        ).exists()

    def test_the_service_seam_refuses_a_sid_less_call(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The seam never writes a fence row it cannot key: no sid, no
        row, False — the view's own total branch rides the auth class."""
        assert auth_service.revoke_lineage(test_user, sid=None) is False
        assert not SessionRevoke.objects.filter(user=test_user).exists()
