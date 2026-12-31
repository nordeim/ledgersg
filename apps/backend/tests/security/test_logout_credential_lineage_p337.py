"""P337 / L4 — the CREDENTIAL branch of logout fences the caller's OWN
lineage too (the P336 review's L4, verified live by that review).

The defect: ``POST /api/v1/auth/logout/`` with a refresh credential
fenced the CREDENTIAL's lineage only (``logout_user`` — the P251 row for
the refresh token's ``sid``). The access token's own lineage was left
standing whenever the two differed — the shared-browser shape (one
HttpOnly refresh cookie across two logins: the cookie carries lineage A's
refresh while the tab holds lineage B's access token). The response still
read ``{"message": "Logged out successfully"}`` and B's access token kept
answering until its TTL, B's refresh kept rotating. P336/A3 closed the
same gap for the credential-LESS branch only.

The contract pinned here: a credential whose lineage differs from the
caller's leaves BOTH fenced — the credential's (the ``logout_user`` act,
unchanged) and the caller's own (the P336/A3 ``revoke_lineage`` write, the
same call shape). A same-lineage logout stays the one-row act it always
was (the ``(user, sid)`` unique key — exactly one fence row).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, SessionRevoke

if TYPE_CHECKING:
    from rest_framework.response import Response

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
LOGOUT = "/api/v1/auth/logout/"
PW = "p337-logout-credential-lineage-pass"
API_CLIENT_HEADERS = {"X-LedgerSG-API-Client": "v1"}


def _user(email: str) -> AppUser:
    from django.utils import timezone

    user = AppUser.objects.create(
        email=email,
        full_name=f"P337 {email}",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _login_pair(api: APIClient, email: str) -> dict[str, Any]:
    """A real login through the password lane — the pair carries the
    lineage the fence row must be keyed on."""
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


def _bearer(access: str) -> APIClient:
    """A FRESH client holding ONLY the bearer header (no cookie jar — the
    credential rides the body, the API-client channel)."""
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return client


def _logout(access: str, refresh: str) -> Response:
    return _bearer(access).post(
        LOGOUT, {"refresh": refresh}, format="json", headers=API_CLIENT_HEADERS
    )


class TestACredentialOfAnotherLineageLeavesBothFenced:
    def test_the_callers_own_access_token_is_refused_after_the_logout(
        self, api_client: APIClient
    ) -> None:
        user = _user("p337-l4-cross@ledgersg.example")
        lineage_a = _login_pair(api_client, user.email)
        lineage_b = _login_pair(api_client, user.email)
        sid_a, sid_b = _sid_of(lineage_a["access"]), _sid_of(lineage_b["access"])
        assert sid_a != sid_b, "two logins mint two lineages (the shared-browser shape)"

        response = _logout(lineage_b["access"], lineage_a["refresh"])

        assert response.status_code == status.HTTP_200_OK, response.content
        fenced = set(SessionRevoke.objects.filter(user=user).values_list("sid", flat=True))
        assert fenced == {sid_a, sid_b}, (
            "BOTH lineages are fenced — the credential's AND the caller's own"
        )
        # the caller's own access token: dead at the resource layer (the
        # authentication class's typed 401 — the P336/A3 sibling test's pin)
        after = _bearer(lineage_b["access"]).get(ME)
        assert after.status_code == status.HTTP_401_UNAUTHORIZED, after.content
        assert "sign in again" in str(after.data).lower()
        # the credential's lineage: dead as before (the P251 act, unchanged)
        credential_after = _bearer(lineage_a["access"]).get(ME)
        assert credential_after.status_code == status.HTTP_401_UNAUTHORIZED

    def test_the_callers_own_refresh_token_cannot_rotate_either(
        self, api_client: APIClient
    ) -> None:
        """The cross-artifact fence: the caller's lineage is dead at the
        rotation too — no successor is minted for a lineage the logout
        just claimed to end."""
        user = _user("p337-l4-rotate@ledgersg.example")
        lineage_a = _login_pair(api_client, user.email)
        lineage_b = _login_pair(api_client, user.email)

        assert _logout(lineage_b["access"], lineage_a["refresh"]).status_code == status.HTTP_200_OK

        rotated = APIClient().post(
            "/api/v1/auth/refresh/",
            {"refresh": lineage_b["refresh"]},
            format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert rotated.status_code == status.HTTP_401_UNAUTHORIZED, rotated.content
        assert rotated.json()["error"]["code"] == "refresh_revoked"


class TestASameLineageLogoutStaysOneRow:
    def test_exactly_one_fence_row_for_the_callers_lineage(
        self, api_client: APIClient
    ) -> None:
        """The regression guard: the matched pair writes the ONE P251 row
        it always wrote (the (user, sid) unique key is the idempotency —
        never a second row, never a duplicated act)."""
        user = _user("p337-l4-same@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        sid = _sid_of(pair["access"])
        assert sid == _sid_of(pair["refresh"]), "one login, one lineage across the pair"

        response = _logout(pair["access"], pair["refresh"])

        assert response.status_code == status.HTTP_200_OK, response.content
        rows = list(SessionRevoke.objects.filter(user=user))
        assert len(rows) == 1, "exactly one fence row for a same-lineage logout"
        assert rows[0].sid == sid
        assert rows[0].reason == "LOGOUT"
        assert _bearer(pair["access"]).get(ME).status_code == status.HTTP_401_UNAUTHORIZED

    def test_the_logout_audit_row_lands_once(self, api_client: APIClient) -> None:
        from apps.core.models import AuditEventLog

        user = _user("p337-l4-audit@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        assert _logout(pair["access"], pair["refresh"]).status_code == status.HTTP_200_OK

        assert AuditEventLog.objects.filter(user_id=user.pk, action="LOGOUT").count() == 1
