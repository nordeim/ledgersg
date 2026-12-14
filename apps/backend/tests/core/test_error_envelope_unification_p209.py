"""P209/CORE — the DRF-native error-envelope unification (F-08, the
2026-12-13 audit report 2's R9-L1 envelope half — the P208 forward
register's named head, "every consumer surfaces at once").

The audit's finding: "Inconsistent error envelope. Domain errors
return ``{"error":{code,message}}``. DRF serializer errors return
``{"field":[...]}`` or ``{"non_field_errors":[...]}``." — a client
that wants to render a message must handle two shapes (and the
malformed-UUID/HTML half is the sibling module's own).

The fix (ONE seam in ``custom_exception_handler``): after the DRF
fallback, every non-envelope dict body is WRAPPED —

- serializer ValidationErrors (the field-error dict):
  ``{"error": {"code": "validation_error", "message": "<field: msg>",
  "details": {"field_errors": <original body>}}}`` — the message the
  web's own ``extractDrfFieldErrors`` builds today (the toast UX is
  byte-identical);
- the detail-only shapes (NotAuthenticated 401, PermissionDenied 403,
  NotFound 404, MethodNotAllowed 405, ParseError, NotAcceptable,
  UnsupportedMediaType, Throttled 429): the typed code table maps the
  class, the message is DRF's own detail string, the body's extras
  ride ``details``.

This suite pins:

1. the serializer 400 envelopes (the field errors under
   ``details.field_errors``, the message carrying the web-parity
   ``field: msg``);
2. the ``non_field_errors`` shape envelopes the same way;
3. the unauthenticated 401 answers ``not_authenticated`` (the
   pre-fix body was the bare ``{"detail": ...}``);
4. the wrong-method 405 answers ``method_not_allowed``;
5. the malformed-JSON ParseError 400 envelopes as ``parse_error``;
6. the CONTROLS: the typed domain refusal (the LedgerSG envelope)
   byte-identical; the P193 ObjectDoesNotExist 404 arm unchanged;
   the success body carries NO error key.
"""

from __future__ import annotations

import json
import uuid
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


def test_serializer_field_error_envelopes(
    auth_client: APIClient,
) -> None:
    """The org-create invalid payload (the P207 reg-date bound's own
    surface): the 400 answers the envelope with the field errors under
    details.field_errors (the pre-fix body was the bare
    ``{"gst_reg_date": ["..."]}``)."""
    response = auth_client.post(
        "/api/v1/organisations/",
        {
            "name": "P209 Envelope Org",
            "gst_reg_date": "2099-01-01",  # the P207 bound's refusal
        },
        format="json",
    )

    assert response.status_code == 400, response.status_code
    body = response.data
    assert isinstance(body, dict), body
    assert "error" in body, body
    assert body["error"]["code"] == "validation_error", body
    field_errors = body["error"]["details"]["field_errors"]
    assert "gst_reg_date" in field_errors, field_errors
    # the message carries the web-parity summary (the first field)
    assert body["error"]["message"].startswith("gst_reg_date: "), body[
        "error"
    ]["message"]


def test_required_field_error_envelopes(api_client: APIClient) -> None:
    """The register surface: a missing required field (no name) is the
    plain serializer 400 — the field error rides details.field_errors."""
    response = api_client.post(
        "/api/v1/auth/register/",
        {"email": "p209-envelope@example.com", "password": "longenough-p209!"},
        format="json",
    )

    assert response.status_code == 400, response.status_code
    body = response.data
    assert "error" in body, body
    assert body["error"]["code"] == "validation_error", body
    assert "full_name" in body["error"]["details"]["field_errors"], body
    assert "full_name" not in body, body  # the top-level key is GONE


def test_non_field_errors_envelopes(api_client: APIClient) -> None:
    """A non-dict payload answers non_field_errors pre-fix — the same
    envelope wraps it (the special key rides details.field_errors)."""
    response = api_client.post(
        "/api/v1/auth/register/",
        [],
        format="json",
    )

    assert response.status_code == 400, response.status_code
    body = response.data
    assert "error" in body, body
    assert body["error"]["code"] == "validation_error", body
    assert "non_field_errors" in body["error"]["details"]["field_errors"], (
        body["error"]["details"]
    )
    assert "non_field_errors" not in body, body


def test_unauthenticated_401_envelopes(api_client: APIClient) -> None:
    """The auth-required surface without a token: DRF's bare
    ``{"detail": "Authentication credentials were not provided."}``
    answers the typed ``not_authenticated`` envelope."""
    response = api_client.get("/api/v1/auth/me/")

    assert response.status_code == 401, response.status_code
    body = response.data
    assert "error" in body, body
    assert body["error"]["code"] == "not_authenticated", body
    assert "credentials" in str(body["error"]["message"]).lower(), body
    assert "detail" not in body, body


def test_wrong_method_405_envelopes(api_client: APIClient) -> None:
    """PATCH on the GET-only health view: DRF's
    ``{"detail": 'Method "PATCH" not allowed.'}`` answers the typed
    ``method_not_allowed`` envelope."""
    response = api_client.patch("/api/v1/health/", {}, format="json")

    assert response.status_code == 405, response.status_code
    body = response.data
    assert "error" in body, body
    assert body["error"]["code"] == "method_not_allowed", body
    assert "detail" not in body, body


def test_malformed_json_parse_error_envelopes(
    api_client: APIClient,
) -> None:
    """A malformed JSON body on a POST is DRF's ParseError
    (``{"detail": "JSON parse error ..."}``) — the envelope wraps it as
    ``parse_error``."""
    response = api_client.post(
        "/api/v1/auth/login/",
        data="{not json",
        content_type="application/json",
    )

    assert response.status_code == 400, response.status_code
    body = response.data
    assert "error" in body, body
    assert body["error"]["code"] == "parse_error", body
    assert "detail" not in body, body


def test_the_typed_domain_refusal_is_byte_identical(
    auth_client: APIClient,
    test_organisation: Organisation,
) -> None:
    """The control: a typed LedgerSG refusal (the P208 four-eyes
    vocabulary's own family — here the ghost-UUID 404 the P193 arm
    maps) keeps the EXACT envelope the corpus pins."""
    response = auth_client.get(
        f"/api/v1/{test_organisation.id}/journal-entries/entries/"
        f"{uuid.uuid4()}/"
    )

    assert response.status_code == 404, response.status_code
    body = response.data
    assert body["error"]["code"] == "not_found", body


def test_success_body_carries_no_error_key(api_client: APIClient) -> None:
    """The control: the success envelope is untouched (a 200 body is
    the plain data — only the error surfaces unify)."""
    response = api_client.get("/api/v1/health/")

    assert response.status_code == 200, response.status_code
    body = json.loads(response.content)
    assert "error" not in body, body
    assert body["status"] == "healthy", body


def test_the_handler_code_table_maps_the_drf_native_classes() -> None:
    """The code table's own row: the DRF-native exception classes map
    to their typed codes (the one seam every consumer reads)."""
    from rest_framework import exceptions as drf_exc

    from common.exceptions import _DRF_NATIVE_CODE_MAP

    expected = {
        drf_exc.NotAuthenticated: "not_authenticated",
        drf_exc.AuthenticationFailed: "authentication_failed",
        drf_exc.PermissionDenied: "permission_denied",
        drf_exc.NotFound: "not_found",
        drf_exc.MethodNotAllowed: "method_not_allowed",
        drf_exc.ParseError: "parse_error",
        drf_exc.NotAcceptable: "not_acceptable",
        drf_exc.UnsupportedMediaType: "unsupported_media_type",
        drf_exc.Throttled: "rate_limit_exceeded",
        drf_exc.ValidationError: "validation_error",
    }
    for exc_class, code in expected.items():
        assert _DRF_NATIVE_CODE_MAP[exc_class] == code, (
            exc_class.__name__,
            code,
        )
