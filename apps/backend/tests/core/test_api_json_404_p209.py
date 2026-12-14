"""P209/CORE — the JSON 404/500 fallback handlers for /api/ (R9-L1's
production half, the 2026-12-13 audit report 2's Low — the envelope
unification family's named head from the P208 forward register).

The audit's live evidence: ``…/documents/not-a-uuid/`` and unknown
sub-routes return Django's HTML — with DEBUG=False (the production
and testing profiles) the plain HTML 404 page. The app's own API
contract is the typed ``{"error":{code,message,details}}`` envelope
and a JSON API answering HTML breaks every scripted consumer (the
API-first e2e doctrine: the CLI, the e2e bootstrap, the integrations
— none of them can parse a technical HTML page).

The fix (the P209 half): ``handler404`` + ``handler500`` registered
in the ROOT urlconf — both answer the typed JSON envelope for every
``/api/`` path; every non-API path keeps Django's default HTML
behaviour. The DEBUG=True technical page in the z_sandbox dev profile
stays IGNORED per the owner's standing instruction (the R9-H2
dev-profile rider: with DEBUG=True Django short-circuits the handler
and shows the debug page — never touched here).

This suite pins:

1. the unknown ``/api/v1/`` sub-route answers the JSON envelope
   (``code: not_found``; the content type is JSON, never HTML);
2. the malformed-UUID org segment (the ``<uuid:org_id>`` converter
   miss) answers the same envelope;
3. a 404 on a NON-API path keeps Django's default HTML (the
   passthrough control — the web's own routes are the frontend's);
4. the 500 handler answers the envelope for an /api/ path and the
   default HTML elsewhere (the direct-view row — testing boots
   DEBUG_PROPAGATE_EXCEPTIONS=True so the live 500 path cannot be
   driven through the test client honestly; the handler's own shape
   is asserted view-level);
5. the handler registration itself (the ROOT urlconf carries both
   handler names — the registration IS the contract).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from django.test import RequestFactory

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_unknown_api_sub_route_answers_the_json_envelope(
    api_client: APIClient,
) -> None:
    """An /api/ path that resolves nowhere answers the typed envelope,
    never the HTML page (the audit's `…/dashboard/`-class miss)."""
    response = api_client.get("/api/v1/definitely-not-a-route/")

    assert response.status_code == 404, response.status_code
    assert response["Content-Type"].startswith("application/json"), (
        response["Content-Type"]
    )
    body = json.loads(response.content)
    assert body["error"]["code"] == "not_found", body
    assert body["error"]["message"], body
    assert "details" in body["error"], body


def test_malformed_uuid_segment_answers_the_json_envelope(
    api_client: APIClient,
) -> None:
    """The audit's exact malformed-UUID miss: the org segment fails the
    uuid converter and the resolver 404 answers the envelope."""
    response = api_client.get("/api/v1/not-a-uuid/gst/returns/")

    assert response.status_code == 404, response.status_code
    assert response["Content-Type"].startswith("application/json"), (
        response["Content-Type"]
    )
    body = json.loads(response.content)
    assert body["error"]["code"] == "not_found", body


def test_non_api_path_keeps_djangos_default_html_404(
    api_client: APIClient,
) -> None:
    """The passthrough control: a 404 OUTSIDE /api/ keeps Django's
    default HTML behaviour — the JSON envelope is the API contract,
    not the whole host's."""
    response = api_client.get("/definitely-not-an-app-route/")

    assert response.status_code == 404, response.status_code
    assert response["Content-Type"].startswith("text/html"), (
        response["Content-Type"]
    )


def test_the_500_handler_shapes_by_path() -> None:
    """The 500 handler's own shape (view-level — the honest row given
    DEBUG_PROPAGATE_EXCEPTIONS): the /api/ path envelops, the
    non-API path keeps the default server-error view."""
    from config.urls import api_json_500

    factory = RequestFactory()

    api_response = api_json_500(factory.get("/api/v1/whatever/"))
    assert api_response.status_code == 500, api_response.status_code
    assert api_response["Content-Type"].startswith("application/json")
    body = json.loads(api_response.content)
    assert body["error"]["code"] == "internal_error", body

    html_response = api_json_500(factory.get("/some/page/"))
    assert html_response.status_code == 500, html_response.status_code
    assert html_response["Content-Type"].startswith("text/html"), (
        html_response["Content-Type"]
    )


def test_the_root_urlconf_registers_both_handlers() -> None:
    """The registration IS the contract: the ROOT urlconf carries the
    two handler names (a silent unregistration would return the HTML
    default without any test noticing — this row notices)."""
    from django.conf import settings

    import config.urls as root_urlconf

    assert getattr(root_urlconf, "handler404", None) is not None
    assert getattr(root_urlconf, "handler500", None) is not None
    assert settings.DEBUG is False  # the testing profile's own posture


@pytest.mark.parametrize(
    ("path",),
    [
        # NOTE: the bare "/api/v1/" root is a REGISTERED route (the
        # api-root 200) — the family here is the genuinely-unknown
        # sub-routes only
        ("/api/v1/health-typos/",),
        ("/api/v1/auth/unknown-subroute/xyz/",),
    ],
)
def test_every_api_404_family_envelopes(
    api_client: APIClient, path: str
) -> None:
    """The family sweep: every /api/ 404 — the bare namespace, the
    health typo, the deep unknown sub-route — answers the envelope."""
    response = api_client.get(path)

    assert response.status_code == 404, (path, response.status_code)
    assert response["Content-Type"].startswith("application/json"), (
        path,
        response["Content-Type"],
    )
    body = json.loads(response.content)
    assert body["error"]["code"] == "not_found", (path, body)
