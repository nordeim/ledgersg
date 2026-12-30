"""P334 / Wave C1 — the cross-site guard on the FOURTH cookie-minting
site (the P333 C2 follow-through).

``_token_envelope`` names four mint sites — register, login, refresh
and the WebAuthn assertion finish — and P333 guarded login, refresh
and logout (register mints no cookie). The WebAuthn login finish
(``POST /api/v1/auth/webauthn/assertion/finish/`` with a ``login``
challenge) sets the session cookies at ``auth.py``'s ``cookie_setter``
call, so it is the same login-CSRF class. Measured RED on the P333
tree: a cross-site POST to the route reached the serializer (400 on
an empty body) — the guard was never consulted.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.security.test_same_site_auth_guard_p333 import (
    ALLOWED,
    REFUSED,
    _assert_refused,
    _headers,
)

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

FINISH = "/api/v1/auth/webauthn/assertion/finish/"


def _finish(client: APIClient, site: str | None) -> HttpResponse:
    """An EMPTY browser payload — the refusal must pre-empt validation
    (the P333 c2i doctrine), so the body never matters."""
    return client.post(FINISH, {}, format="json", **_headers(site))


class TestTheWebauthnFinishIsGuarded:
    @pytest.mark.parametrize("site", REFUSED)
    def test_c1a_a_cross_site_finish_is_refused_and_mints_nothing(
        self, api_client: APIClient, site: str
    ) -> None:
        response = _finish(api_client, site)
        _assert_refused(response)

    @pytest.mark.parametrize("site", ALLOWED)
    def test_c1b_every_other_shape_reaches_validation_unchanged(
        self, api_client: APIClient, site: str | None
    ) -> None:
        """The positive control: without the cross-site signal the
        request proceeds exactly as before — an empty payload answers
        the serializer's 400, never the guard's 403."""
        response = _finish(api_client, site)
        assert response.status_code == 400, response.content[:300]
        assert "cross_site_request_refused" not in response.content.decode()

    def test_c1c_the_guard_is_the_views_first_statement(self) -> None:
        """The source pin: ``refuse_cross_site`` is consulted before the
        serializer — the P333 placement contract extended to this view.
        Read from the module FILE (two decorator layers sit between the
        name and the inner function; a source slice is the honest form)."""
        import pathlib

        import apps.core.views.auth as auth_module

        source = pathlib.Path(auth_module.__file__).read_text(encoding="utf-8")
        start = source.index("def webauthn_assertion_finish_view(")
        body = source[start : start + 4000]
        guard_at = body.find("refuse_cross_site(request)")
        serializer_at = body.find("WebauthnBrowserPayloadSerializer(")
        assert guard_at > 0, "the finish view must call refuse_cross_site"
        assert serializer_at > guard_at, (
            "the guard must run BEFORE the payload is read"
        )

    def test_c1d_a_cross_site_request_via_request_factory_is_refused(
        self,
    ) -> None:
        from django.test import RequestFactory

        from apps.core.views._same_site import refuse_cross_site

        request: HttpRequest = RequestFactory().post(
            FINISH, HTTP_SEC_FETCH_SITE="cross-site"
        )
        refusal = refuse_cross_site(request)
        assert refusal is not None and refusal.status_code == 403
