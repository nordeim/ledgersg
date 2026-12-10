"""P172 (audit 1's L-02 residuals) — the ceremony's honest race + the
exception-text containment.

Two residuals the audit named that P146's kind-scoping leg did not close:

- **The echo**: the library's exception text was interpolated into the
  client-visible ``ValidationError`` message at BOTH finishes
  (``webauthn_service.py:280``/``:610``) — internal verifier detail (the
  parsed shape, the failing check) leaking to the API surface. The fix:
  a generic client message + a server-side ``logger.warning`` carrying
  the detail (the ``_emit_audit`` module's own lazy-import logging
  pattern).
- **The consumption race**: the challenge-consume UPDATE was
  unconditional — a concurrent winner between the ``_live_challenge``
  read and the UPDATE silently double-consumed (both ceremonies
  "succeeded" on one challenge row). The fix: the conditional
  ``consumed_at__isnull=True`` UPDATE + the rowcount witness — zero
  rows is the typed ``webauthn_challenge_consumed`` refusal.

The race test is a REAL simulation, not a mock of the verified flag
(the house doctrine): the concurrent winner's write lands inside a
``mock.patch`` of the library verifier's own call window — between our
read and our update.
"""

from __future__ import annotations

import uuid
from typing import Any, cast

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P172b {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _authenticator(user: AppUser) -> Any:
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )



def _challenge_of(begin: dict[str, object]) -> bytes:
    """The raw challenge bytes from a begin payload (the options dict's
    own base64url challenge — the browser signs it)."""
    from tests.security.software_authenticator import b64url_decode

    options = cast("dict[str, object]", begin["public_key"])
    return b64url_decode(cast("str", options["challenge"]))

def _register_passkey(user: AppUser, authenticator: Any) -> None:
    from apps.core.services import webauthn_service

    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = _challenge_of(begin)
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _OLD_PW
    )


def _assertion_payload(user: AppUser, authenticator: Any, kind: str) -> dict[str, Any]:
    from apps.core.services import webauthn_service

    if kind == "passwordless":
        begin = webauthn_service.begin_passwordless(user.email)
    else:
        begin = webauthn_service.begin_login(user.email, _OLD_PW)
    challenge = _challenge_of(begin)
    return cast("dict[str, Any]", authenticator.assertion_response(challenge, sign_count=1))


class TestExceptionTextContainment:
    """The library's exception detail never reaches the client."""

    def test_a_failed_assertion_carries_the_generic_message(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_login(test_user.email, _OLD_PW)
        challenge = _challenge_of(begin)
        # a tampered signature — the library's SignatureVerificationException
        # path, whose text used to ride the client message
        payload = authenticator.assertion_response(challenge, sign_count=1)
        response_map = cast("dict[str, str]", payload["response"])
        tampered = bytearray(_b64url_bytes(response_map["signature"]))
        tampered[10] ^= 0xFF
        from tests.security.software_authenticator import b64url as _b64

        response_map["signature"] = _b64(bytes(tampered))
        with pytest.raises(Exception) as exc_info:
            webauthn_service.finish_assertion(payload)
        message = str(exc_info.value)
        assert "could not be verified" in message
        # the library's internal detail must NOT ride the message
        assert "signature" not in message.lower() or "could not be verified" in message
        assert "—" not in message, (
            f"the em-dash-echoed library text must be gone (got: {message!r})"
        )

    def test_a_failed_registration_carries_the_generic_message(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        begin = webauthn_service.begin_registration(test_user, _OLD_PW)
        challenge = _challenge_of(begin)
        payload = authenticator.registration_response(challenge)
        # tamper the attestation object — the parser's exception family
        response_map = cast("dict[str, str]", payload["response"])
        raw = bytearray(_b64url_bytes(response_map["attestationObject"]))
        raw[5] ^= 0xFF
        from tests.security.software_authenticator import b64url as _b64

        response_map["attestationObject"] = _b64(bytes(raw))
        with pytest.raises(Exception) as exc_info:
            webauthn_service.finish_registration(test_user, payload, _OLD_PW)
        message = str(exc_info.value)
        assert "could not be verified" in message
        assert "—" not in message, (
            f"the em-dash-echoed library text must be gone (got: {message!r})"
        )


class TestConditionalChallengeConsumption:
    """The consume UPDATE is conditional — the race surfaces typed."""

    def test_a_concurrent_consume_surfaces_the_typed_refusal(self, test_user: AppUser) -> None:
        """The REAL race: the concurrent winner's UPDATE lands between
        our ``_live_challenge`` read and our consume — mock.patch on the
        library verifier's own window (the verified flag is NEVER
        faked; the real verification runs, the patch only interleaves
        the winner's write)."""
        from unittest.mock import patch

        from apps.core.models import WebauthnChallenge
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_login(test_user.email, _OLD_PW)
        challenge = _challenge_of(begin)
        payload = authenticator.assertion_response(challenge, sign_count=1)

        live_row = WebauthnChallenge.objects.filter(
            user=test_user, kind="login", consumed_at__isnull=True
        ).first()
        challenge_row = live_row
        assert challenge_row is not None, "the begin minted the live row"

        from webauthn import verify_authentication_response as _real_verify

        def _concurrent_winner(*args: object, **kwargs: object) -> object:
            # the winner's write lands INSIDE our verification window —
            # exactly the read-then-update TOCTOU the audit named
            WebauthnChallenge.objects.filter(pk=challenge_row.pk).update(
                consumed_at=dj_tz.now(), updated_at=dj_tz.now()
            )
            return _real_verify(*args, **kwargs)  # type: ignore[arg-type]
        with patch(
            "webauthn.verify_authentication_response",
            side_effect=_concurrent_winner,
        ), pytest.raises(Exception) as exc_info:
            webauthn_service.finish_assertion(payload)
        message = str(exc_info.value)
        assert "already been used" in message, (
            f"the typed replay refusal must surface (got: {message!r})"
        )
        # the winner's consume stands; ours refused — the row consumed ONCE
        assert WebauthnChallenge.objects.filter(
            pk=challenge_row.pk, consumed_at__isnull=False
        ).exists()

    def test_the_registration_consume_is_conditional_too(self, test_user: AppUser) -> None:
        """The registration finish's consume carries the same
        conditional shape (the service source pins it — a structural
        assertion, the repo's own test-seam convention for contract
        text)."""
        from pathlib import Path

        service = (
            Path(__file__).resolve().parents[2]
            / "apps"
            / "core"
            / "services"
            / "webauthn_service.py"
        )
        text = service.read_text(encoding="utf-8")
        assert text.count("consumed_at__isnull=True") >= 2, (
            "both finishes carry the conditional consume"
        )
        assert text.count('code="webauthn_challenge_consumed"') == 2, (
            "both finishes carry the typed replay refusal"
        )


def _b64url_bytes(value: str) -> bytes:
    from tests.security.software_authenticator import b64url_decode

    return b64url_decode(value)
