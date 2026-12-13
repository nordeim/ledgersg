"""
P194 (report 2's M-09) — the guarded WebAuthn pre-check.

The audit's finding: BEFORE the verifier's own try/except, the
user-controlled ``authenticatorData`` is base64url-decoded and indexed
at byte 32 — invalid base64 raises ``binascii.Error`` and short decoded
data raises ``IndexError``, both ESCAPING the typed error handling as
a 500 (an availability edge + error noise for a caller holding a valid
credential/challenge context).

The fix's shape (the audit's own recommendation): all parsing joins
the guarded verification path — the decode errors AND any decoded
length below the structure minimum (37 bytes: 32-byte rpIdHash + 1
flags byte + 4-byte counter) answer the SAME typed
``webauthn_verification_failed`` the library's own failure path
answers; oversized payloads (> 64 KB decoded) answer the same refusal
(the cheap cap before the library's parser runs).
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser
from apps.core.services import webauthn_service

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P194 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197 in-step: the webauthn finish gate
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _registered(user: AppUser):
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    authenticator = SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _OLD_PW
    )
    return authenticator, b64url_decode


def _valid_payload(user, authenticator, b64url_decode) -> dict:
    begin = webauthn_service.begin_passwordless(user.email)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    return authenticator.assertion_response(challenge, sign_count=1)


def _b64(raw: bytes) -> str:
    """The base64url encoder (the software authenticator's own shape)."""
    import base64

    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


# ---------------------------------------------------------------------------
# the malformed authenticatorData matrix (the audit's own payload list)
# ---------------------------------------------------------------------------


class TestTheMalformedAuthenticatorDataMatrixP194:
    @pytest.mark.parametrize(
        ("label", "adata_b64"),
        [
            ("invalid-base64", "!!!not-base64!!!"),
            ("non-ascii", "éééééééééééééééé"),
            ("empty", ""),
            ("one-byte", _b64(b"\x01")),
            ("short-32-bytes", _b64(b"\x33" * 32)),
            ("the-36-byte-boundary", _b64(b"\x33" * 36)),
            ("oversized-70kb", _b64(b"\x00" * 70_000)),
        ],
    )
    def test_the_malformed_payload_answers_the_typed_refusal(
        self, label, adata_b64
    ):
        """Every malformed shape answers the typed 400
        ``webauthn_verification_failed`` — never an unhandled 500 (the
        audit's own payload matrix: invalid base64, non-ASCII, empty,
        1-byte, 32-byte, the 36-byte boundary, oversized)."""
        from common.exceptions import ValidationError

        user = _user(f"p194-malformed-{label}-{uuid.uuid4().hex[:6]}@t.sg")
        authenticator, b64url_decode = _registered(user)
        payload = _valid_payload(user, authenticator, b64url_decode)
        payload["response"]["authenticatorData"] = adata_b64

        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "webauthn_verification_failed", (
            f"the {label} payload must answer the typed refusal — the "
            f"pre-check's parsing may never escape as a 500"
        )

    def test_the_valid_payload_still_mints(self) -> None:
        """The control row: the guard never disturbs the standing
        ceremony (a well-formed authenticatorData completes)."""
        user = _user("p194-malformed-valid@t.sg")
        authenticator, b64url_decode = _registered(user)
        payload = _valid_payload(user, authenticator, b64url_decode)

        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result
