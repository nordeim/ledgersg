"""P336 / A9 — the passkey LOGIN audit row carries the request context
(the 2026-12-31_1 report's AUD-01, MEDIUM/partial; re-validated at
source this wave).

The defect: the password lane's LOGIN row (``views/auth.py``'s
``_emit_auth_audit``) carried ip / user-agent / path; the passkey
lane's row (``webauthn_service._emit_audit(user, "LOGIN")``) carried
none — the same security event, half the evidence. The service seam
takes an optional ``request_context``; the assertion-finish view
supplies it from ``request.META``; the service-level callers (the
test corpus, the CLI) are unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.core.models import AppUser, AuditEventLog
from apps.core.services import webauthn_service

if TYPE_CHECKING:
    from rest_framework.test import APIClient
from tests.security.software_authenticator import (
    SoftwareAuthenticator,
)
from tests.security.software_authenticator import (
    _b64url_decode as b64url_decode,
)

pytestmark = pytest.mark.django_db

_PW = "testpassword123"
LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"


def _challenge_of(begin: dict[str, object]) -> bytes:
    options = begin["public_key"]
    assert isinstance(options, dict)
    return b64url_decode(str(options["challenge"]))


def _enrolled(user: AppUser) -> SoftwareAuthenticator:
    authenticator = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _PW)
    webauthn_service.finish_registration(
        user, authenticator.registration_response(_challenge_of(begin)), _PW
    )
    return authenticator


def _login_row(user: AppUser) -> AuditEventLog:
    row = AuditEventLog.objects.filter(user_id=user.pk, action="LOGIN").latest("created_at")
    assert row.new_data is not None
    return row


class TestThePasskeyLoginRowCarriesTheRequestContext:
    def test_through_the_view(self, api_client: APIClient, test_user: AppUser) -> None:
        authenticator = _enrolled(test_user)
        begin = api_client.post(
            LOGIN_BEGIN, {"email": test_user.email, "password": _PW}, format="json"
        )
        assert begin.status_code == status.HTTP_200_OK
        api_client.post(
            ASSERTION_FINISH,
            authenticator.assertion_response(_challenge_of(dict(begin.data)), sign_count=1),
            format="json",
            HTTP_USER_AGENT="p336-passkey-agent/1.0",
        )
        row = _login_row(test_user)
        assert row.request_path == ASSERTION_FINISH
        assert row.user_agent == "p336-passkey-agent/1.0"
        assert row.ip_address, "the REMOTE_ADDR the password lane records"

    def test_the_service_seam_takes_the_context(self, test_user: AppUser) -> None:
        authenticator = _enrolled(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        webauthn_service.finish_assertion(
            authenticator.assertion_response(_challenge_of(begin), sign_count=1),
            request_context={
                "ip_address": "203.0.113.9",
                "user_agent": "cli/1.0",
                "request_path": "/cli/login",
            },
        )
        row = _login_row(test_user)
        assert row.ip_address == "203.0.113.9"
        assert row.user_agent == "cli/1.0"
        assert row.request_path == "/cli/login"

    def test_without_the_context_the_row_still_lands(self, test_user: AppUser) -> None:
        """The service-level shape is unchanged — the row is never lost
        for want of a request."""
        authenticator = _enrolled(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        webauthn_service.finish_assertion(
            authenticator.assertion_response(_challenge_of(begin), sign_count=1)
        )
        row = _login_row(test_user)
        assert row.ip_address is None and row.request_path is None
