"""P335 / Wave B — the cross-site guard's narrow Origin arm (the P334 §3
named residual, BE L-2 / r4 L-03).

The P333 guard refused only the exact ``Sec-Fetch-Site: cross-site``
token, so two shapes passed it:

- a ``same-site`` SIBLING origin — any subdomain of the registrable
  domain (``evil.jesspete.shop`` → ``ledgersg-api.jesspete.shop``),
  exactly the shape in which SameSite cookies ARE sent;
- a browser without Fetch Metadata (no ``Sec-Fetch-Site`` at all —
  Safari before 16.4), where a cross-site form POST carries the cookie.

The arm: when ``Origin`` is present and the browser did not report
``same-origin``, the origin must be the API's own host or CORS-allowed —
otherwise the typed 403 ``cross_site_request_refused`` (the four
cookie-bearing sites; the refusal runs before any serializer, credential
or cookie work). Every legitimate browser caller is covered by
construction: the client calls with ``credentials: "include"``, so its
origin is the API's own host, the CORS allowlist, or the deployment is
allow-all (which never refuses). Non-browser callers send no ``Origin``
and are untouched. The CORS verdict is django-cors-headers' own (the
``conf`` singleton the middleware reads) so the guard and the
middleware can never disagree.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.test import RequestFactory, override_settings

from apps.core.views._same_site import is_cross_site, refuse_cross_site

if TYPE_CHECKING:
    from django.http import HttpRequest

LOGIN = "/api/v1/auth/login/"
REFRESH = "/api/v1/auth/refresh/"
LOGOUT = "/api/v1/auth/logout/"
FINISH = "/api/v1/auth/webauthn/assertion/finish/"

SIBLING = "https://evil.jesspete.shop"  # same registrable domain, foreign subdomain
OWN = "http://testserver"  # the request's own host (the RequestFactory default)
CORS_LISTED = "http://localhost:3000"  # the testing profile's explicit list

# (Sec-Fetch-Site, Origin, refused?) — the arm's truth table
TABLE: list[tuple[str | None, str | None, bool]] = [
    (None, None, False),  # curl / API clients — no browser signal at all
    ("none", None, False),  # a user-initiated navigation
    ("same-origin", SIBLING, False),  # the browser's own verdict is authoritative
    ("same-site", OWN, False),  # the API's own host
    ("same-site", CORS_LISTED, False),  # the CORS allowlist
    # the library compares scheme + netloc EXACTLY; the guard mirrors it
    # (parity over leniency — browsers send lowercase origins only)
    ("same-site", "HTTP://LOCALHOST:3000", True),
    ("cross-site", None, True),  # the P333 refusal, unchanged
    # ── the residual the arm closes ──
    ("same-site", SIBLING, True),  # the sibling subdomain
    ("same-site", "https://EVIL.jesspete.shop", True),  # case-insensitive
    (None, SIBLING, True),  # no Fetch Metadata + a foreign Origin
    ("none", SIBLING, True),  # an unknown/odd verdict never fails open
    ("same-site", "null", True),  # an opaque origin (sandboxed iframe)
    (None, "null", True),
]


class TestThePredicate:
    @pytest.mark.parametrize(("site", "origin", "refused"), TABLE)
    def test_b1_the_truth_table(
        self, site: str | None, origin: str | None, refused: bool
    ) -> None:
        headers: dict[str, Any] = {}
        if site is not None:
            headers["HTTP_SEC_FETCH_SITE"] = site
        if origin is not None:
            headers["HTTP_ORIGIN"] = origin
        request: HttpRequest = RequestFactory().post(LOGIN, **headers)
        assert is_cross_site(request) is refused, (site, origin)
        assert (refuse_cross_site(request) is not None) is refused

    def test_b2_allow_all_never_refuses(self) -> None:
        """The dev/demo posture (``CORS_ALLOW_ALL_ORIGINS``): the arm
        never adds a refusal the CORS middleware would not."""
        with override_settings(CORS_ALLOW_ALL_ORIGINS=True):
            request: HttpRequest = RequestFactory().post(
                LOGIN, HTTP_SEC_FETCH_SITE="same-site", HTTP_ORIGIN=SIBLING
            )
            assert is_cross_site(request) is False

    def test_b3_a_regex_allowlist_counts(self) -> None:
        with override_settings(
            CORS_ALLOWED_ORIGIN_REGEXES=[r"^https://[a-z]+\.jesspete\.shop$"]
        ):
            request: HttpRequest = RequestFactory().post(
                LOGIN, HTTP_SEC_FETCH_SITE="same-site", HTTP_ORIGIN="https://app.jesspete.shop"
            )
            assert is_cross_site(request) is False
            request = RequestFactory().post(
                LOGIN, HTTP_SEC_FETCH_SITE="same-site", HTTP_ORIGIN="https://app.example.org"
            )
            assert is_cross_site(request) is True


@pytest.mark.django_db
class TestTheFourSitesThroughHttp:
    @pytest.mark.parametrize("url", [LOGIN, REFRESH, LOGOUT, FINISH])
    def test_b4_a_sibling_origin_is_refused_on_every_cookie_site(
        self, auth_client: Any, url: str
    ) -> None:
        """Through an AUTHENTICATED client: logout's permission class
        would otherwise refuse an anonymous request before the view body
        (and so before the guard) runs."""
        response = auth_client.post(
            url,
            {"email": "nobody@t.sg", "password": "irrelevant"},
            format="json",
            HTTP_SEC_FETCH_SITE="same-site",
            HTTP_ORIGIN=SIBLING,
        )
        assert response.status_code == 403, getattr(response, "data", None)
        assert response.json()["error"]["code"] == "cross_site_request_refused"
        assert not response.has_header("Set-Cookie"), "the refusal mints nothing"

    def test_b5_without_fetch_metadata_a_foreign_origin_is_refused(
        self, api_client: Any
    ) -> None:
        response = api_client.post(
            LOGIN,
            {"email": "nobody@t.sg", "password": "irrelevant"},
            format="json",
            HTTP_ORIGIN=SIBLING,
        )
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "cross_site_request_refused"

    def test_b6_a_listed_origin_still_reaches_the_credential_check(
        self, api_client: Any
    ) -> None:
        """The dev/e2e pair (web on :3000 → API on :8000 is
        ``same-site`` with ``Origin: http://localhost:3000``): the arm
        must not touch it — the view runs and answers its own 401."""
        response = api_client.post(
            LOGIN,
            {"email": "nobody@t.sg", "password": "irrelevant"},
            format="json",
            HTTP_SEC_FETCH_SITE="same-site",
            HTTP_ORIGIN=CORS_LISTED,
        )
        assert response.status_code == 401, getattr(response, "data", None)
        assert response.json()["error"]["code"] == "invalid_credentials"

    def test_b7_a_non_browser_caller_is_untouched(self, api_client: Any) -> None:
        response = api_client.post(
            LOGIN,
            {"email": "nobody@t.sg", "password": "irrelevant"},
            format="json",
        )
        assert response.status_code == 401
