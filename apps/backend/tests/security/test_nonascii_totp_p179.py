"""P179 / Leg D (audit report 1's AUD-07 — the HTTP 500 on a non-ASCII
``totp_code``, the audit's executed R3 repro, re-confirmed by code read
at ``mfa_service._matched_counter``):

``hmac.compare_digest(a_str, b_str)`` raises ``TypeError`` when either
argument carries non-ASCII characters — the login serializer accepts
any string ≤64 chars, so a correct password + ``totp_code="é23456"``
on an MFA account crashed the request into a 500 (the
ATOMIC_REQUESTS rollback also skipped the device failure-counter
accounting for that attempt).

The fix: the comparison runs on the ENCODED bytes —
``compare_digest(a.encode(), b.encode())`` never raises for str→bytes
inputs; the non-ASCII code simply never matches (the typed
``invalid_totp`` path).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from tests.security.test_webauthn_p139 import _OLD_PW, LOGIN, _enroll_totp

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


class TestTheNonAsciiTotpCodeP179:
    def test_a_non_ascii_totp_code_is_a_typed_refusal_not_a_500(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """R3 (the audit's executed repro, RED at base): the non-ASCII
        code answers a 4xx typed refusal (the generic wrong-code
        surface), never a server error."""
        from django.db import transaction

        with transaction.atomic():
            _enroll_totp(test_user)
        api_client.raise_request_exception = False
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "é23456",
            },
            format="json",
        )
        assert response.status_code < 500, (
            f"the non-ASCII code crashed the request: {response.status_code}"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "invalid_totp", (
            "the non-ASCII code rides the generic wrong-code surface "
            f"(got: {response.data['error']['code']})"
        )

    def test_the_non_ascii_code_still_counts_as_a_wrong_attempt(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The accounting half the 500 used to skip: the non-ASCII
        attempt increments the device failure counter exactly like any
        other wrong code."""
        from django.db import transaction

        from apps.core.models import TotpDevice

        with transaction.atomic():
            _enroll_totp(test_user)
        before = TotpDevice.objects.get(
            user=test_user, revoked_at=None
        ).failed_attempts
        api_client.raise_request_exception = False
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "é23456",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        after = TotpDevice.objects.get(user=test_user, revoked_at=None).failed_attempts
        assert after == before + 1, (
            "the non-ASCII attempt skipped the device failure accounting"
        )
