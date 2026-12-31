"""
P194 (report 2's H-05) — the header-gated refresh-body split.

The audit's live finding: register, login and refresh return ``tokens``
containing BOTH access and refresh in the JSON body while also setting
the HttpOnly cookie — the browser receives the reusable refresh
credential in JavaScript at issuance and every rotation, bypassing the
principal benefit of HttpOnly (same-origin XSS exfiltrates a
long-lived credential).

The split (the design minuted in P193 §1, executed here):

  * the BROWSER envelope (no API-client header) carries ``access`` +
    ``access_expires`` ONLY — the ``refresh`` key never renders in a
    browser-shaped response (the audit's own contract-test ask);
  * the API-CLIENT envelope (``X-LedgerSG-API-Client: v1``) keeps the
    full ``{access, refresh, access_expires}`` body — the CLI/API
    contract the guide documents;
  * the cookie channel serves BOTH (the browser's P4/E-1 channel);
  * the body-refresh INPUT channel moves with it: the refresh and
    logout views honour the body ``refresh`` field ONLY with the same
    header — a browser is the cookie channel by contract.

The four mint sites (register, login, refresh, the webauthn login
finish) share the one helper; every row below measures the split.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz
from rest_framework import status

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db
COOKIE_NAME = "refresh_token"
API_CLIENT_HEADER = "HTTP_X_LEDGERSG_API_CLIENT"
LOGIN_URL = "/api/v1/auth/login/"
REGISTER_URL = "/api/v1/auth/register/"
REFRESH_URL = "/api/v1/auth/refresh/"
LOGOUT_URL = "/api/v1/auth/logout/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _login(api_client, test_user, *, api_client_header: bool = False):
    """Login through the public endpoint; the header flags the
    API-client channel (the machine contract)."""
    kwargs = {}
    if api_client_header:
        kwargs[API_CLIENT_HEADER] = "v1"
    return api_client.post(
        LOGIN_URL,
        {"email": test_user.email, "password": _OLD_PW},
        format="json",
        **kwargs,
    )


def _assert_browser_envelope(tokens: dict) -> None:
    """The browser contract: access + expiry metadata, NO refresh key."""
    assert "access" in tokens, "the browser envelope keeps the access token"
    assert "access_expires" in tokens, (
        "the browser envelope keeps the non-secret expiry metadata"
    )
    assert "refresh" not in tokens, (
        "P194/H-05: the refresh secret must NEVER render in a "
        "browser-shaped response body — the cookie is the channel"
    )


def _assert_api_client_envelope(tokens: dict) -> None:
    """The API-client contract: the full trio renders in the body."""
    assert "access" in tokens and "refresh" in tokens and "access_expires" in tokens, (
        "the explicit API-client header keeps the full body pair — "
        "the CLI/script contract the guide documents"
    )


# ---------------------------------------------------------------------------
# 1. the mint surfaces — login
# ---------------------------------------------------------------------------


class TestLoginEnvelopeSplitP194:
    def test_browser_login_omits_the_refresh_key(self, api_client, test_user) -> None:
        """The audit's own contract row: no ``refresh`` key reaches the
        browser bundle's responses."""
        response = _login(api_client, test_user)
        assert response.status_code == status.HTTP_200_OK, response.data
        _assert_browser_envelope(response.data["tokens"])
        assert COOKIE_NAME in response.cookies, (
            "the browser channel keeps the HttpOnly cookie (P4/E-1)"
        )

    def test_api_client_login_keeps_the_full_body(self, api_client, test_user) -> None:
        response = _login(api_client, test_user, api_client_header=True)
        assert response.status_code == status.HTTP_200_OK, response.data
        _assert_api_client_envelope(response.data["tokens"])


# ---------------------------------------------------------------------------
# 2. the mint surfaces — register (P196 in-step re-aim: the register
#    mint-site RETIRED — the calm, enumeration-blind register carries
#    no tokens in either channel; the login ceremony owns the envelope)
# ---------------------------------------------------------------------------


class TestRegisterEnvelopeSplitP194:
    def test_browser_register_mints_nothing(self, api_client) -> None:
        """P196 (audit 1's L-1): the register seam is enumeration-blind —
        the SAME calm body for a fresh address (the account is created)
        and a taken one (nothing happens); the browser channel carries
        no token pair and no cookie (the pre-P196 browser envelope was
        itself an oracle — it answered only for a fresh address)."""
        response = api_client.post(
            REGISTER_URL,
            {
                "email": "p194-browser-reg@ledgersg.sg",
                "password": "wqj2cFp8mZtR4aKy",
                "full_name": "P194 Browser Reg",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert set(response.data.keys()) == {"message"}, response.data
        assert COOKIE_NAME not in response.cookies, (
            "the register never mints the session cookie"
        )

    def test_api_client_register_mints_nothing_either(self, api_client) -> None:
        """P196: the explicit API-client channel answers the SAME calm
        body — the header selects nothing at register (no envelope
        exists to select); the ceremony's own curl flow is register →
        login."""
        response = api_client.post(
            REGISTER_URL,
            {
                "email": "p194-api-reg@ledgersg.sg",
                "password": "wqj2cFp8mZtR4aKy",
                "full_name": "P194 API Reg",
            },
            format="json",
            **{API_CLIENT_HEADER: "v1"},
        )
        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert set(response.data.keys()) == {"message"}, response.data
        assert "tokens" not in response.data


# ---------------------------------------------------------------------------
# 3. the mint surfaces — refresh (the rotation output AND the input split)
# ---------------------------------------------------------------------------


class TestRefreshEnvelopeSplitP194:
    def test_browser_refresh_via_cookie_rotates_the_cookie_only(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The production browser path: the cookie is the credential;
        the rotated successor lands in the NEW cookie, never the body."""
        login_response = _login(api_client, test_user, api_client_header=True)
        cookie_value = login_response.cookies[COOKIE_NAME].value

        api_client.cookies[COOKIE_NAME] = cookie_value
        response = api_client.post(REFRESH_URL, {}, format="json")

        assert response.status_code == status.HTTP_200_OK, response.data
        _assert_browser_envelope(response.data["tokens"])
        assert COOKIE_NAME in response.cookies, "the rotation sets the successor cookie"

    def test_api_client_refresh_via_body_keeps_the_full_envelope(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        login_response = _login(api_client, test_user, api_client_header=True)
        body_refresh = login_response.data["tokens"]["refresh"]

        response = api_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json",
            **{API_CLIENT_HEADER: "v1"},
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        _assert_api_client_envelope(response.data["tokens"])

    def test_body_refresh_without_the_header_is_ignored(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The input channel moves with the envelope: a header-less
        caller presenting a BODY refresh falls back to the cookie; with
        no cookie it answers the standing missing-token 400 — a body
        refresh from a browser-shaped caller is not a channel."""
        from rest_framework.test import APIClient

        login_response = _login(api_client, test_user, api_client_header=True)
        body_refresh = login_response.data["tokens"]["refresh"]

        # a FRESH client: no cookie carried over (the login response's
        # cookie never reaches this caller) — the body field is its only
        # presentation, and without the header it is not a channel
        fresh_client = APIClient()
        response = fresh_client.post(
            REFRESH_URL, {"refresh": body_refresh}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            "the header-less body refresh must be ignored — the cookie "
            "is the only browser channel (the standing missing-token "
            "shape)"
        )
        assert response.data["error"]["code"] == "missing_token"


# ---------------------------------------------------------------------------
# 4. the logout input split
# ---------------------------------------------------------------------------


class TestLogoutInputSplitP194:
    def _authed_client(self, access_token: str):
        """The logout view's own gate: an authenticated caller, no
        cookies carried (the body field is the ONLY presentation —
        the isolation the input split needs)."""
        from rest_framework.test import APIClient

        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        return client

    def test_body_logout_without_the_header_does_not_blacklist(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        from apps.core.services import auth_service

        login_response = _login(api_client, test_user, api_client_header=True)
        body_refresh = login_response.data["tokens"]["refresh"]
        access = login_response.data["tokens"]["access"]
        # P336/A3: the caller's own lineage IS revoked by a credential-less
        # logout (the access token's sid — the act that row pins), so the
        # body-presented token must stand for a DIFFERENT lineage to keep
        # proving the P194 doctrine (the body field is not a channel)
        other_login = _login(api_client, test_user, api_client_header=True)
        other_refresh = other_login.data["tokens"]["refresh"]
        client = self._authed_client(access)

        response = client.post(
            LOGOUT_URL, {"refresh": other_refresh}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        # the body field was NOT a channel — the presented token still
        # rotates (its lineage was never named by the caller's session)
        tokens = auth_service.refresh_access_token(other_refresh)
        assert "access" in tokens, (
            "the header-less body logout must NOT have blacklisted the "
            "token — the cookie is the only browser channel"
        )
        # ...while the CALLER's own lineage is dead (the truthful logout)
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            auth_service.refresh_access_token(body_refresh)
        assert err.value.code == "refresh_revoked"

    def test_body_logout_with_the_header_blacklists(self, api_client, test_user) -> None:
        login_response = _login(api_client, test_user, api_client_header=True)
        body_refresh = login_response.data["tokens"]["refresh"]
        client = self._authed_client(login_response.data["tokens"]["access"])

        response = client.post(
            LOGOUT_URL, {"refresh": body_refresh}, format="json",
            **{API_CLIENT_HEADER: "v1"},
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        from apps.core.services import auth_service
        from common.exceptions import ValidationError as LedgerValidationError

        with pytest.raises(LedgerValidationError, match="revoked"):
            auth_service.refresh_access_token(body_refresh)


# ---------------------------------------------------------------------------
# 5. the mint surfaces — the webauthn login finish (the fourth site)
# ---------------------------------------------------------------------------


def _enrolled_user_with_authenticator():
    """A user with a live passkey + the bound software authenticator
    (the P139 helper's own shape — the registration via the service)."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p194-webauthn-{uuid.uuid4().hex[:8]}@example.com",
        full_name="P194 WebAuthn",
        is_active=True,
        # P197 in-step (the verified-email gates): the session-mint
        # finish refuses unverified accounts — the P150 grandfather.
        email_verified_at=dj_tz.now(),
    )
    user.set_password(_OLD_PW)
    user.save()

    authenticator = SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _OLD_PW
    )
    return user, authenticator


def _login_assertion_payload(user, authenticator) -> dict:
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_login(user.email, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    return authenticator.assertion_response(challenge, sign_count=1)


class TestWebauthnLoginEnvelopeSplitP194:
    def test_browser_webauthn_login_finish_omits_the_refresh_key(self, api_client) -> None:
        user, authenticator = _enrolled_user_with_authenticator()
        payload = _login_assertion_payload(user, authenticator)

        response = api_client.post(ASSERTION_FINISH, payload, format="json")
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "tokens" in response.data, "the login branch mints the session"
        _assert_browser_envelope(response.data["tokens"])
        assert COOKIE_NAME in response.cookies

    def test_api_client_webauthn_login_finish_keeps_the_full_body(
        self, api_client: APIClient
    ) -> None:
        user, authenticator = _enrolled_user_with_authenticator()
        payload = _login_assertion_payload(user, authenticator)

        response = api_client.post(
            ASSERTION_FINISH, payload, format="json",
            **{API_CLIENT_HEADER: "v1"},
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "tokens" in response.data
        _assert_api_client_envelope(response.data["tokens"])
