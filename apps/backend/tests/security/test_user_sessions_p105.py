"""P105/C — the user-session read surface (the "where am I signed in" console).

The P104 report's forward register item: the token-blacklist
infrastructure is complete (the simplejwt token_blacklist app, schema
§15b; ``auth_service.revoke_all_sessions`` blacklists every
outstanding refresh token on a credential change) but is a
bulk-writer's tool — no per-session listing, no single-session revoke.
A user who wants to see WHERE they are logged in (and sign out a
stale device) cannot. The account-security batch (P101/A14) landed
reset/verify/lockout; this seam is the remainder (audit report 1's
A14 register; audit report 2's R-07 stolen-refresh posture).

The contract this file pins (RED first, then GREEN):

- **The service seam** (``auth_service``):
  ``list_sessions(user, current_jti)`` — the user's OWN outstanding
  refresh tokens (jti, created_at, expires_at, is_current against the
  caller's live refresh cookie), only the NOT-yet-blacklisted rows
  (the active sessions);
  ``revoke_session(user, jti)`` — blacklist the ONE outstanding token;
  the typed ``session_not_found`` when the jti is not the user's own
  row (a forged jti can only name one of the user's own sessions —
  the revoke is user-scoped by construction);
  the typed ``current_session_refused`` when the jti IS the caller's
  live refresh cookie (the logout endpoint owns that flow — revoking
  the current session through this surface would leave a dead cookie
  plus a still-valid access token in the caller's browser).
- **The API surface**: ``GET /api/v1/auth/sessions/`` +
  ``DELETE /api/v1/auth/sessions/{jti}/`` (IsAuthenticated,
  non-org-scoped — the auth-namespace precedent; the surface reads
  the caller's own refresh cookie on ``/api/v1/auth/`` paths, so the
  current marker derives from the cookie the browser already sends).
- **The honesty**: no new audit words — the token lifecycle is not an
  org event; the LOGIN/LOGOUT emissions remain the auth trail.
"""

from __future__ import annotations

import uuid

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

SESSIONS_URL = "/api/v1/auth/sessions/"


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz  # P197 in-step: the refresh gate

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P105 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197 in-step: the refresh gate
    )

    user.set_password("testpassword123")
    user.save()
    return user


def _client(user: AppUser, refresh: str | None = None) -> APIClient:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _token_pair(user: AppUser):
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    return refresh, str(refresh)


# ---------------------------------------------------------------------------
# the service seam
# ---------------------------------------------------------------------------


class TestSessionService:
    def test_list_sessions_returns_the_users_own_active_rows(self) -> None:
        from apps.core.services.auth_service import list_sessions

        user = _user("sess_a@example.com")
        other = _user("sess_b@example.com")
        r1, _ = _token_pair(user)
        r2, _ = _token_pair(user)  # a second session
        _token_pair(other)  # someone else's session — never in the list

        sessions = list_sessions(user, current_jti=r1["jti"])

        assert len(sessions) == 2  # the other user's token is absent
        jtis = {s["jti"] for s in sessions}
        assert jtis == {r1["jti"], r2["jti"]}
        currents = [s for s in sessions if s["is_current"]]
        assert len(currents) == 1
        assert currents[0]["jti"] == r1["jti"]
        for s in sessions:
            assert s["created_at"] is not None
            assert s["expires_at"] is not None

    def test_blacklisted_rows_leave_the_list(self) -> None:
        from apps.core.services.auth_service import list_sessions, revoke_session

        user = _user("sess_c@example.com")
        r1, _ = _token_pair(user)
        r2, _ = _token_pair(user)

        revoke_session(user, r2["jti"])

        sessions = list_sessions(user, current_jti=r1["jti"])
        jtis = [s["jti"] for s in sessions]
        assert r2["jti"] not in jtis
        assert r1["jti"] in jtis  # still active

    def test_revoke_session_blacklists_exactly_one(self) -> None:
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
            OutstandingToken,
        )

        from apps.core.services.auth_service import revoke_session

        user = _user("sess_d@example.com")
        r1, _ = _token_pair(user)
        r2, _ = _token_pair(user)

        revoked = revoke_session(user, r1["jti"])

        assert revoked["jti"] == r1["jti"]
        outstanding = {o.jti for o in OutstandingToken.objects.filter(user=user)}
        blacklisted = {b.token.jti for b in BlacklistedToken.objects.filter(token__user=user)}
        assert blacklisted == {r1["jti"]}
        assert r2["jti"] in outstanding  # the other session untouched

    def test_revoke_session_is_user_scoped(self) -> None:
        from apps.core.services.auth_service import revoke_session

        user = _user("sess_e@example.com")
        other = _user("sess_f@example.com")
        r_other, _ = _token_pair(other)

        with pytest.raises(Exception) as excinfo:
            revoke_session(user, r_other["jti"])

        assert excinfo.value.code == "session_not_found"

    def test_revoke_session_refuses_the_current_session(self) -> None:
        from apps.core.services.auth_service import revoke_session

        user = _user("sess_g@example.com")
        r_live, _ = _token_pair(user)

        with pytest.raises(Exception) as excinfo:
            revoke_session(user, r_live["jti"], current_jti=r_live["jti"])

        assert excinfo.value.code == "current_session_refused"

    def test_revoke_session_is_idempotent_calm(self) -> None:
        from apps.core.services.auth_service import revoke_session

        user = _user("sess_h@example.com")
        r1, _ = _token_pair(user)

        first = revoke_session(user, r1["jti"])
        second = revoke_session(user, r1["jti"])

        assert first["jti"] == r1["jti"]
        assert second["jti"] == r1["jti"]  # the calm re-revoke, no error


# ---------------------------------------------------------------------------
# the API surface
# ---------------------------------------------------------------------------


class TestSessionsEndpoint:
    def test_get_lists_the_callers_sessions_with_the_current_marker(self) -> None:
        user = _user("sess_api_a@example.com")
        r_live, t_live = _token_pair(user)
        _token_pair(user)

        client = _client(user, r_live)
        client.cookies["refresh_token"] = t_live  # the browser's own cookie

        response = client.get(SESSIONS_URL)

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 2
        current_rows = [s for s in body["results"] if s["is_current"]]
        assert len(current_rows) == 1
        assert current_rows[0]["jti"] == r_live["jti"]

    def test_get_without_the_cookie_marks_no_current(self) -> None:
        user = _user("sess_api_b@example.com")
        r_live, _ = _token_pair(user)

        response = _client(user, r_live).get(SESSIONS_URL)

        assert response.status_code == status.HTTP_200_OK
        assert all(not s["is_current"] for s in response.json()["results"])

    def test_delete_revokes_one_session(self) -> None:
        user = _user("sess_api_c@example.com")
        r_live, t_live = _token_pair(user)
        r_other, _ = _token_pair(user)

        client = _client(user, r_live)
        client.cookies["refresh_token"] = t_live

        response = client.delete(f"{SESSIONS_URL}{r_other['jti']}/")

        assert response.status_code == status.HTTP_200_OK
        remaining = client.get(SESSIONS_URL).json()
        jtis = [s["jti"] for s in remaining["results"]]
        assert r_other["jti"] not in jtis
        assert r_live["jti"] in jtis

    def test_delete_refuses_the_current_session(self) -> None:
        user = _user("sess_api_d@example.com")
        r_live, t_live = _token_pair(user)

        client = _client(user, r_live)
        client.cookies["refresh_token"] = t_live

        response = client.delete(f"{SESSIONS_URL}{r_live['jti']}/")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["error"]["code"] == "current_session_refused"

    def test_delete_a_foreign_jti_is_the_calm_404(self) -> None:
        user = _user("sess_api_e@example.com")
        other = _user("sess_api_f@example.com")
        r_other, _ = _token_pair(other)
        r_live, _ = _token_pair(user)

        response = _client(user, r_live).delete(f"{SESSIONS_URL}{r_other['jti']}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["error"]["code"] == "session_not_found"

    def test_unauthenticated_access_is_refused(self) -> None:
        client = APIClient()

        response = client.get(SESSIONS_URL)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# the rotation-tracking contract (the sprint's second live find, RED first)
# ---------------------------------------------------------------------------


class TestRotationTracking:
    """Every rotated refresh token must land in the outstanding list.

    The P105-C surface exposed a latent gap: ``refresh_access_token``'s
    rotation minted a BARE ``RefreshToken()`` — untracked until the lazy
    blacklist — so (a) the sessions surface could not see the live
    rotated token (the is_current marker could never match), and (b)
    ``revoke_all_sessions`` (the password-change bulk revoke, H-05)
    iterates the outstanding list and MISSED an active rotated token
    entirely: a rotated session survived a credential change. The
    simplejwt canonical rotation registers the successor with
    ``outstand()``; the project's custom seam now does the same.
    """

    def test_the_rotated_successor_lands_in_the_outstanding_list(self) -> None:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

        from apps.core.services.auth_service import refresh_access_token

        user = _user("sess_rot_a@example.com")
        r1, _ = _token_pair(user)

        rotated = refresh_access_token(str(r1))

        jti = None
        import base64
        import json

        payload = rotated["refresh"].split(".")[1]
        payload += "=" * (-len(payload) % 4)
        jti = json.loads(base64.urlsafe_b64decode(payload))["jti"]
        assert OutstandingToken.objects.filter(jti=jti, user=user).exists(), (
            "the rotated successor must be tracked from the moment it is minted"
        )

    def test_the_rotated_successor_survives_in_list_sessions(self) -> None:
        from apps.core.services.auth_service import list_sessions, refresh_access_token

        user = _user("sess_rot_b@example.com")
        r1, _ = _token_pair(user)

        rotated = refresh_access_token(str(r1))
        r2 = _refresh_from_str(rotated["refresh"])

        sessions = list_sessions(user, current_jti=r2["jti"])
        jtis = [s["jti"] for s in sessions]
        assert r2["jti"] in jtis
        assert r1["jti"] not in jtis  # the predecessor is blacklisted
        assert [s for s in sessions if s["is_current"]][0]["jti"] == r2["jti"]

    def test_revoke_all_sessions_covers_the_rotated_token(self) -> None:
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services.auth_service import _blacklist_all_user_tokens, refresh_access_token

        user = _user("sess_rot_c@example.com")
        r1, _ = _token_pair(user)
        rotated = refresh_access_token(str(r1))
        r2 = RefreshToken(rotated["refresh"])

        revoked = _blacklist_all_user_tokens(user)

        assert revoked >= 1
        # the rotated successor is blacklisted (the H-05 promise holds for
        # the live rotated session, not just the login-minted rows)
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

        assert BlacklistedToken.objects.filter(token__jti=r2["jti"]).exists()


def _refresh_from_str(raw: str):
    from rest_framework_simplejwt.tokens import RefreshToken

    return RefreshToken(raw)
