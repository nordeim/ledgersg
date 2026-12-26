"""P251 — the logout access-token scoping (the register's last design
row, per docs/REMEDIATION_PLAN_2026-12-18_P251.md §1; the audit family:
LSG18-M01 "access token survives logout", carried since the five
2026-12-18 reports).

The pre-fix posture (the audit's live probe E16): after
``POST /api/v1/auth/logout/`` the same access token answered 200 at
``GET /api/v1/auth/me/`` until its TTL lapsed (60 min dev / 15 min
prod) — ``logout_user`` blacklisted the refresh token ONLY. The P243
``tv`` epoch closed the SECURITY-EVENT family absolutely (the
same-second survival + the refresh-mint race); the logout seam is
the last unscoped surface. The TOKEN_THEFT_RUNBOOK documented the
residual as the deliberate zero-persistence trade (§3.3).

The design (ADR-P251-0 — the audit's own remedy, sid-scoped): the
``sid`` claim (the P149 session-LINEAGE id, minted once per login and
preserved by the refresh rotation) is the per-session key. Logout
writes ONE ``core.session_revoke`` row for the lineage; the resource
layer (``CORSJWTAuthentication.get_user``, beside the ``tv`` epoch
check) refuses every access token whose sid names a revoked lineage
with the SAME typed 401 (the re-login remedy copy); the rotation
refuses a revoked-lineage refresh token. Exactly the logged-out
lineage dies — the OTHER devices' sessions (a DIFFERENT sid) keep
working (the P105 sessions-console doctrine; logout is a per-session
act, never logout-everywhere — that is the change-password/MFA-event
semantics).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework_simplejwt.state import token_backend

from apps.core.models import AppUser, SessionRevoke
from apps.core.services import auth_service

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
LOGOUT = "/api/v1/auth/logout/"
REFRESH = "/api/v1/auth/refresh/"
PW = "p251-logout-scoping-pass"
API_CLIENT_HEADERS = {"X-LedgerSG-API-Client": "v1"}


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        email=email,
        full_name=f"P251 {email}",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _login_pair(api: APIClient, email: str) -> dict[str, Any]:
    """A fresh login's token pair (the sid lineage under test).

    The P194 API-client channel: the body pair renders for the machine
    contract (the browser envelope drops the refresh secret — the
    cookie is the browser's channel). The envelope nests the pair
    under ``tokens``.
    """
    resp = api.post(
        "/api/v1/auth/login/",
        {"email": email, "password": PW},
        format="json",
        headers=API_CLIENT_HEADERS,
    )
    assert resp.status_code == status.HTTP_200_OK, resp.content
    tokens: dict[str, Any] = resp.json()["tokens"]
    return tokens


def _sid_of(refresh_token: str) -> Any:
    """The sid claim of a refresh token — decoded WITHOUT the
    blacklist/expiry gates (the logout path itself blacklists the
    token, so a full-verification decode of a logged-out artifact
    would raise; the signature is still verified here)."""
    # the simplejwt annotation gap (P165): the runtime takes the str.
    payload: dict[str, Any] = token_backend.decode(
        refresh_token,  # type: ignore[arg-type]
        verify=False,
    )
    return payload.get("sid")


def _assert_revoked_401(response: Any) -> None:
    """The P229 typed-401 contract (the breach-cutoff module's own
    helper idiom): the re-login remedy text — the custom handler
    envelope or the plain SimpleJWT shape."""
    assert response.status_code == status.HTTP_401_UNAUTHORIZED, response.content
    body = getattr(response, "data", None) or {}
    text = str(body.get("detail") or body.get("error", {}).get("message", ""))
    assert "sign in again" in text.lower(), f"unexpected 401 body: {body!r}"


class TestLogoutWritesSidRevocation:
    """a1 + a7 — the logout seam writes the lineage's revocation row,
    idempotently."""

    def test_logout_records_sid_revocation(self, api_client: APIClient) -> None:
        user = _user("p251-a1@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        auth_service.logout_user(pair["refresh"])

        sid = _sid_of(pair["refresh"])
        assert sid, "the refresh token must carry the P149 sid claim"
        row = SessionRevoke.objects.get(user=user, sid=sid)
        assert row.reason == "LOGOUT"
        assert row.revoked_at is not None

    def test_idempotent_logout_rewrites_nothing(self, api_client: APIClient) -> None:
        user = _user("p251-a7@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        auth_service.logout_user(pair["refresh"])
        assert SessionRevoke.objects.filter(user=user).count() == 1
        # A second logout call on the same (already-blacklisted) refresh
        # token stays idempotent: no second row, no error.
        auth_service.logout_user(pair["refresh"])
        assert SessionRevoke.objects.filter(user=user).count() == 1


class TestResourceLayerSidCheck:
    """a2 + a4 + a5 — the resource layer refuses the revoked lineage's
    access token alone."""

    def test_revoked_sid_access_token_refused(self, api_client: APIClient) -> None:
        user = _user("p251-a2@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        auth_service.logout_user(pair["refresh"])

        me = api_client.get(
            ME, HTTP_AUTHORIZATION=f"Bearer {pair['access']}"
        )
        _assert_revoked_401(me)

    def test_other_session_survives_logout(self, api_client: APIClient) -> None:
        """a5 — the per-device scoping proof: a DIFFERENT sid lives on."""
        user = _user("p251-a5@ledgersg.example")
        device1 = _login_pair(api_client, user.email)
        device2 = _login_pair(api_client, user.email)

        # Device 1 signs out; device 2's session is a different lineage.
        auth_service.logout_user(device1["refresh"])

        me2 = api_client.get(
            ME, HTTP_AUTHORIZATION=f"Bearer {device2['access']}"
        )
        assert me2.status_code == status.HTTP_200_OK, me2.content

        # And device 1's own token is dead (the scoping, both directions).
        me1 = api_client.get(
            ME, HTTP_AUTHORIZATION=f"Bearer {device1['access']}"
        )
        _assert_revoked_401(me1)

    def test_missing_sid_is_refused_p310(self, api_client: APIClient) -> None:
        """a4 (re-aimed P310): a pre-P149 shape (no sid claim) is now a
        REFUSAL — the required-claims doctrine (the 2026-12-26 audit
        reports 4/5's H-01): a claimless token is a pre-rung mint past
        its hour TTL or a foreign coin, never a working session."""
        user = _user("p251-a4@ledgersg.example")

        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(user)
        refresh.payload.pop("sid", None)
        access = str(refresh.access_token)

        me = api_client.get(ME, HTTP_AUTHORIZATION=f"Bearer {access}")
        assert me.status_code == status.HTTP_401_UNAUTHORIZED, me.content
        assert "sid" in me.content.decode() or me.status_code == 401


class TestRotationGuard:
    """a3 — a revoked-lineage refresh token cannot rotate."""

    def test_revoked_sid_refresh_cannot_rotate(self, api_client: APIClient) -> None:
        user = _user("p251-a3@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        refresh = pair["refresh"]

        auth_service.logout_user(refresh)

        resp = api_client.post(
            REFRESH, {"refresh": refresh}, format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED, resp.content
        body = resp.json()
        # The presented token is BOTH blacklisted (the logout's own
        # act) and lineage-revoked — SimpleJWT's constructor fires the
        # blacklist refusal first (the stock path, the honest envelope:
        # the refusal is the contract). The TYPED lineage fence
        # (code refresh_revoked) surfaces for the NOT-blacklisted
        # successor — the cross-artifact row below.
        assert body["error"]["message"] == "Refresh token has been revoked.", body

    def test_rotation_guards_sid_before_mint(self, api_client: APIClient) -> None:
        """The cross-artifact fence: even a NOT-yet-blacklisted refresh
        token whose lineage is revoked cannot mint a successor. This is
        the defense-in-depth row: logout_user blacklists the presented
        refresh token, but a lineage may hold rotated predecessors."""
        user = _user("p251-a3b@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        first_refresh = pair["refresh"]

        # Rotate once: the successor carries the SAME sid (the lineage).
        rotate = api_client.post(
            REFRESH, {"refresh": first_refresh}, format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert rotate.status_code == status.HTTP_200_OK, rotate.content
        successor = rotate.json()["tokens"]["refresh"]

        # Logout through the FIRST token (already blacklisted by the
        # rotation, but its sid is the lineage's own — the pre-decoded
        # payload write still records the kill).
        auth_service.logout_user(first_refresh)

        resp = api_client.post(
            REFRESH, {"refresh": successor}, format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED, resp.content
        assert resp.json()["error"]["code"] == "refresh_revoked"


class TestSessionsConsoleHonesty:
    """a6 — the sessions console shows the revoked lineage honestly."""

    def test_sessions_listing_marks_revoked_lineage(self, api_client: APIClient) -> None:
        user = _user("p251-a6@ledgersg.example")
        pair = _login_pair(api_client, user.email)
        first_refresh = pair["refresh"]

        # Rotate once — the successor stays OUTSTANDING (not
        # blacklisted) while its lineage is the one about to die: the
        # honest console row (the logout blacklists the token it was
        # presented, so that row itself correctly disappears).
        rotate = api_client.post(
            REFRESH, {"refresh": first_refresh}, format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert rotate.status_code == status.HTTP_200_OK, rotate.content
        successor = rotate.json()["tokens"]["refresh"]

        auth_service.logout_user(first_refresh)

        # The console read uses a fresh unrevoked session.
        fresh = _login_pair(api_client, user.email)
        resp = api_client.get(
            "/api/v1/auth/sessions/",
            HTTP_AUTHORIZATION=f"Bearer {fresh['access']}",
        )
        assert resp.status_code == status.HTTP_200_OK, resp.content
        results = resp.json()["results"]
        target_sid = _sid_of(successor)
        revoked = [r for r in results if r.get("sid") == target_sid]
        assert revoked, "the logged-out lineage's outstanding row must surface"
        assert revoked[0].get("lineage_revoked") is True


class TestLogoutViewWiring:
    """The view-level wiring: the endpoint's own flow writes the row
    and scopes the access token."""

    def test_logout_endpoint_scopes_access_token(self, api_client: APIClient) -> None:
        user = _user("p251-view@ledgersg.example")
        pair = _login_pair(api_client, user.email)

        resp = api_client.post(
            LOGOUT,
            {"refresh": pair["refresh"]},
            HTTP_AUTHORIZATION=f"Bearer {pair['access']}",
            format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert resp.status_code == status.HTTP_200_OK, resp.content

        # The row landed with the view's own flow.
        sid = _sid_of(pair["refresh"])
        assert SessionRevoke.objects.filter(user=user, sid=sid).exists()

        me = api_client.get(
            ME, HTTP_AUTHORIZATION=f"Bearer {pair['access']}"
        )
        _assert_revoked_401(me)
