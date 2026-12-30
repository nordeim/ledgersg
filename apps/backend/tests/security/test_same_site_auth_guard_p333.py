"""P333 / C2 — the cross-site request guard on the cookie-bearing auth
endpoints.

The registered finding: the refresh token is an HttpOnly SameSite=Lax
cookie scoped to ``/api/v1/auth/``; DRF ``@api_view`` views are
CSRF-exempt and no ``SessionAuthentication`` is configured, so nothing
read the browser-reported ``Sec-Fetch-Site`` header. A cross-site HTML
form POST to the login endpoint planted the ATTACKER's session cookie in
a victim's browser (login CSRF); refresh and logout are the same class.

The guard (``apps/core/views/_same_site.py``): a request whose
``Sec-Fetch-Site`` is ``cross-site`` (case-insensitive) answers the
typed 403 ``cross_site_request_refused`` before the view body runs — no
cookie is set, no token is minted, no rotation happens. An absent header
(curl, API clients, the Django test client) and ``same-origin`` /
``same-site`` / ``none`` behave exactly as before.

Scope note: ``register`` mints no cookie (P196) and is therefore outside
the guard — pinned below as the no-cookie fact, not as a status pin.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

import pytest
from django.test import RequestFactory

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
REGISTER = "/api/v1/auth/register/"
REFRESH = "/api/v1/auth/refresh/"
LOGOUT = "/api/v1/auth/logout/"
REFRESH_COOKIE = "refresh_token"

CODE = "cross_site_request_refused"
PASSWORD = "testpassword123"

# the browser-reported values the guard refuses (case-insensitive;
# surrounding whitespace is HTTP optional whitespace, never signal)
REFUSED = ["cross-site", "Cross-Site", "CROSS-SITE", " cross-site "]
# the values that must behave exactly as before (None = header absent)
ALLOWED: list[str | None] = ["same-origin", "same-site", "none", None]


def _headers(site: str | None) -> dict[str, Any]:
    return {} if site is None else {"HTTP_SEC_FETCH_SITE": site}


def _post(
    client: APIClient, url: str, data: dict[str, str], site: str | None
) -> HttpResponse:
    return client.post(url, data, format="json", **_headers(site))


def _body(response: HttpResponse) -> Any:
    """The parsed JSON body (the DRF test response's ``.json()``)."""
    return cast("Any", response).json()


def _sets_no_cookie(response: HttpResponse) -> bool:
    return not response.cookies and not response.has_header("Set-Cookie")


def _expires_cookie(response: HttpResponse, name: str) -> bool:
    """The response carries an expiry morsel for ``name`` (the
    test_refresh_cookie idiom: max-age 0 or an emptied value)."""
    if name not in response.cookies:
        return False
    morsel = response.cookies[name]
    return morsel["max-age"] in ("0", 0) or morsel["value"] == ""


def _login_payload(user: AppUser, password: str = PASSWORD) -> dict[str, str]:
    return {"email": user.email, "password": password}


def _assert_refused(response: HttpResponse) -> None:
    assert response.status_code == 403, response.content[:300]
    body = _body(response)
    assert body["error"]["code"] == CODE, body
    message = body["error"]["message"]
    assert isinstance(message, str) and message, body
    assert _sets_no_cookie(response), (
        "a refused cross-site request must carry no Set-Cookie at all"
    )


def _sign_in(client: APIClient, user: AppUser) -> HttpResponse:
    response = _post(client, LOGIN, _login_payload(user), None)
    assert response.status_code == 200, response.content[:300]
    return response


class TestTheGuardHelperP333:
    """The helper itself (RequestFactory — no middleware, no DB)."""

    @pytest.mark.parametrize("value", REFUSED)
    def test_c2a_a_cross_site_header_is_refused_typed(self, value: str) -> None:
        from apps.core.views._same_site import refuse_cross_site

        request: HttpRequest = RequestFactory().post(LOGIN, HTTP_SEC_FETCH_SITE=value)
        refusal = refuse_cross_site(request)
        assert refusal is not None, "the cross-site shape must be refused"
        assert refusal.status_code == 403
        assert refusal.data["error"]["code"] == CODE
        assert isinstance(refusal.data["error"]["message"], str)

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2b_every_other_shape_passes_through(self, value: str | None) -> None:
        from apps.core.views._same_site import refuse_cross_site

        request: HttpRequest = RequestFactory().post(LOGIN, **_headers(value))
        assert refuse_cross_site(request) is None

    def test_c2c_only_the_browser_reported_header_is_read(self) -> None:
        """A look-alike header never triggers the guard: the signal is
        ``Sec-Fetch-Site`` (META ``HTTP_SEC_FETCH_SITE``), nothing else."""
        from apps.core.views._same_site import refuse_cross_site

        factory = RequestFactory()
        assert refuse_cross_site(factory.post(LOGIN, HTTP_SEC_FETCH_MODE="cross-site")) is None
        assert refuse_cross_site(factory.post(LOGIN, HTTP_X_SEC_FETCH_SITE="cross-site")) is None


class TestTheCrossSiteRefusalP333:
    """Each guarded endpoint: the cross-site shape answers the typed 403
    and plants nothing."""

    @pytest.mark.parametrize("value", REFUSED)
    def test_c2d_login_is_refused_and_mints_nothing(
        self, api_client: APIClient, test_user: AppUser, value: str
    ) -> None:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

        response = _post(api_client, LOGIN, _login_payload(test_user), value)
        _assert_refused(response)
        # the refusal precedes the ceremony: no refresh token row was minted
        assert not OutstandingToken.objects.filter(user=test_user).exists()

    def test_c2e_the_form_posted_attack_shape_is_refused(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The registered attack verbatim: a cross-site HTML form POST
        (form-encoded body, no JSON, no custom header) with the
        attacker's credentials."""
        from urllib.parse import urlencode

        response = api_client.post(
            LOGIN,
            urlencode(_login_payload(test_user)),
            content_type="application/x-www-form-urlencoded",
            HTTP_SEC_FETCH_SITE="cross-site",
        )
        _assert_refused(response)

    @pytest.mark.parametrize("value", REFUSED)
    def test_c2f_refresh_is_refused_and_the_live_cookie_survives(
        self, api_client: APIClient, test_user: AppUser, value: str
    ) -> None:
        """A victim already holding a session cookie: the cross-site POST
        is refused before the cookie is read — the live token is neither
        rotated nor blacklisted (a same-site refresh still works)."""
        _sign_in(api_client, test_user)
        assert REFRESH_COOKIE in api_client.cookies

        _assert_refused(_post(api_client, REFRESH, {}, value))

        again = _post(api_client, REFRESH, {}, "same-site")
        assert again.status_code == 200, again.content[:300]

    def test_c2g_refresh_is_refused_on_the_api_client_channel_too(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The guard is the view's first statement — channel-blind: the
        explicit API-client body channel is refused under a cross-site
        header exactly like the cookie channel."""
        from tests.conftest import mint_refresh

        api_client.credentials(HTTP_X_LEDGERSG_API_CLIENT="v1")
        response = api_client.post(
            REFRESH,
            {"refresh": str(mint_refresh(test_user))},
            format="json",
            HTTP_SEC_FETCH_SITE="cross-site",
        )
        _assert_refused(response)

    @pytest.mark.parametrize("value", REFUSED)
    def test_c2h_logout_is_refused(
        self, api_client: APIClient, test_user: AppUser, value: str
    ) -> None:
        api_client.force_authenticate(user=test_user)
        _assert_refused(_post(api_client, LOGOUT, {}, value))

    @pytest.mark.parametrize("value", REFUSED)
    def test_c2i_an_invalid_body_never_pre_empts_the_refusal(
        self, api_client: APIClient, value: str
    ) -> None:
        """The guard runs before validation: a cross-site POST with an
        unusable body answers the 403, never the serializer's 400."""
        _assert_refused(_post(api_client, LOGIN, {"email": "not-an-email"}, value))


class TestTheAllowedPathsAreUnchangedP333:
    """same-origin / same-site / none / absent: byte-for-byte the
    pre-P333 behaviour on every guarded endpoint."""

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2j_login_success_still_sets_the_cookie(
        self, api_client: APIClient, test_user: AppUser, value: str | None
    ) -> None:
        response = _post(api_client, LOGIN, _login_payload(test_user), value)
        assert response.status_code == 200, response.content[:300]
        assert _body(response)["tokens"]["access"]
        assert REFRESH_COOKIE in response.cookies
        assert bool(response.cookies[REFRESH_COOKIE]["httponly"]) is True

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2k_login_wrong_password_still_answers_401(
        self, api_client: APIClient, test_user: AppUser, value: str | None
    ) -> None:
        response = _post(api_client, LOGIN, _login_payload(test_user, "wrong-password"), value)
        assert response.status_code == 401
        assert _body(response)["error"]["code"] == "invalid_credentials"
        assert _sets_no_cookie(response)

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2l_refresh_200_still_rotates_the_cookie(
        self, api_client: APIClient, test_user: AppUser, value: str | None
    ) -> None:
        _sign_in(api_client, test_user)
        before = api_client.cookies[REFRESH_COOKIE].value

        response = _post(api_client, REFRESH, {}, value)

        assert response.status_code == 200, response.content[:300]
        assert _body(response)["tokens"]["access"]
        assert REFRESH_COOKIE in response.cookies
        assert response.cookies[REFRESH_COOKIE].value != before, "the rotation still lands"

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2m_refresh_without_a_token_still_answers_400(
        self, api_client: APIClient, value: str | None
    ) -> None:
        response = _post(api_client, REFRESH, {}, value)
        assert response.status_code == 400
        assert _body(response)["error"]["code"] == "missing_token"
        assert _sets_no_cookie(response)

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2n_refresh_with_a_dead_cookie_still_answers_401_and_expires_it(
        self, api_client: APIClient, value: str | None
    ) -> None:
        response = api_client.post(
            REFRESH,
            {},
            format="json",
            HTTP_COOKIE=f"{REFRESH_COOKIE}=not-a-token",
            **_headers(value),
        )
        assert response.status_code == 401
        assert _body(response)["error"]["code"]
        # the dead evidence is still expired (the P4/E-1 refinement)
        assert _expires_cookie(response, REFRESH_COOKIE)

    @pytest.mark.parametrize("value", ALLOWED)
    def test_c2o_logout_still_answers_200(
        self, api_client: APIClient, test_user: AppUser, value: str | None
    ) -> None:
        api_client.force_authenticate(user=test_user)
        response = _post(api_client, LOGOUT, {}, value)
        assert response.status_code == 200, response.content[:300]
        assert _body(response)["message"] == "Logged out successfully"
        assert _expires_cookie(response, REFRESH_COOKIE), "the cookie is still expired"


class TestRegisterIsOutsideTheGuardP333:
    def test_c2p_register_mints_no_cookie_under_any_site(
        self, api_client: APIClient
    ) -> None:
        """The scope fact: the calm register (P196) never sets a session
        cookie — the login-CSRF class needs a cookie to plant, so the
        register stays outside the guard's list."""
        for site in ("cross-site", "same-origin"):
            response = api_client.post(
                REGISTER,
                {
                    "email": f"p333-register-{site}@ledgersg.sg",
                    "password": "wqj2cFp8mZtR4aKy",
                    "full_name": "P333 Register",
                },
                format="json",
                HTTP_SEC_FETCH_SITE=site,
            )
            assert response.status_code == 201, response.content[:300]
            assert _sets_no_cookie(response), site
