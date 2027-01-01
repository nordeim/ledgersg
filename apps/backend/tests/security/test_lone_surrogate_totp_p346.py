"""P346 (the 2026-01-02_1 independent report's MFAA-03): a ``totp_code``
carrying a LONE UTF-16 surrogate.

Two layers meet here:

- The HTTP path is already guarded: the login serializer refuses a lone
  surrogate with a typed ``400 validation_error`` ("Surrogate characters are
  not allowed"), so the request never reaches the comparator and never
  counts as a failed verification (validation precedes verification — the
  delegated audit's "HTTP 500" applied to the comparator seam, not the API).
- The comparator seam itself still encoded the attacker-influenced code with
  the STRICT default codec: ``"\\ud800".encode()`` raises
  ``UnicodeEncodeError`` (a lone surrogate has no UTF-8 form). Any future
  caller of ``_matched_counter`` without the serializer's guard would crash
  on it. The encode now uses ``surrogatepass`` — bytes that can never equal
  the ASCII digits — so the P179 never-raise contract holds for every str.

The wire shape matters for the test: DRF's in-process renderer cannot encode
a lone surrogate (``ensure_ascii=False``), so the body is pre-encoded as the
JSON escape a real client sends.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from tests.security.test_webauthn_p139 import _OLD_PW, LOGIN, _enroll_totp

if TYPE_CHECKING:
    from rest_framework.response import Response
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

LONE_SURROGATE_CODE = "\ud80023456"


def _post_lone_surrogate_code(api_client: APIClient, test_user: AppUser) -> Response:
    payload = {"email": test_user.email, "password": _OLD_PW, "totp_code": LONE_SURROGATE_CODE}
    body = json.dumps(payload)
    return api_client.post(LOGIN, data=body, content_type="application/json")


class TestTheLoneSurrogateTotpCodeP346:
    def test_the_comparator_never_raises_on_a_lone_surrogate(self) -> None:
        """The unit seam: the strict-codec encode was the crash site
        (RED at base — ``UnicodeEncodeError``)."""
        from apps.core.services.mfa_service import _matched_counter

        assert _matched_counter("JBSWY3DPEHPK3PXP", LONE_SURROGATE_CODE) is None

    def test_the_comparator_still_matches_the_real_code(self) -> None:
        """The hardening is inert for legitimate input: the live code still
        verifies (the current window's counter is returned)."""
        from apps.core.services import mfa_service

        secret = "JBSWY3DPEHPK3PXP"
        code = mfa_service._totp(secret).now()
        assert mfa_service._matched_counter(secret, code) is not None

    def test_a_lone_surrogate_totp_code_is_a_typed_refusal_not_a_500(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        from django.db import transaction

        with transaction.atomic():
            _enroll_totp(test_user)
        api_client.raise_request_exception = False
        response = _post_lone_surrogate_code(api_client, test_user)
        assert response.status_code < 500, (
            f"the lone-surrogate code crashed the request: {response.status_code}"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "validation_error"
        assert "totp_code" in response.data["error"]["details"]["field_errors"]

    def test_the_lone_surrogate_code_is_refused_before_verification(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """A validation refusal is not a failed verification: the device
        failure counter is untouched (the attempt never reached the
        comparator)."""
        from django.db import transaction

        from apps.core.models import TotpDevice

        with transaction.atomic():
            _enroll_totp(test_user)
        before = TotpDevice.objects.get(user=test_user, revoked_at=None).failed_attempts
        api_client.raise_request_exception = False
        _post_lone_surrogate_code(api_client, test_user)
        after = TotpDevice.objects.get(user=test_user, revoked_at=None).failed_attempts
        assert after == before
