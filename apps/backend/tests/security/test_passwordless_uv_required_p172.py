"""P172 (audit 1's M-01) — the passwordless passkey demands user verification.

Audit 1's M-01 (the finding the P161 register's mis-sweep never closed —
it was conflated with audit 2's M-01 entropy row): passkey possession was
the SOLE factor on the passwordless login path. ``user_verification`` was
never set on the assertion options and ``require_user_verification`` was
never passed at the finish — a stolen, unlocked device minted a session
with no PIN/biometric challenge.

The P172 contract (the audit's own recommendation, scoped to the
passwordless kind):

- **The begin**: the passwordless options carry
  ``userVerification: "required"`` — the browser prompts for UV at the
  ceremony.
- **The finish**: the assertion WITHOUT the UV flag is refused with the
  typed ``webauthn_verification_failed`` code and a message that names the
  user-verification requirement.
- **The other arms stay honest**: the login kind (the password is the
  knowledge factor — UV stays optional, maximally-compatible) and the
  step-up kind (the session is already authenticated) do NOT demand UV.
- **The happy path**: the suite's software authenticator has always set
  the UV bit — the passwordless finish with UV present mints the pair
  exactly as before.
"""

from __future__ import annotations

import uuid
from typing import Any, cast

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P172 {email}",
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


class TestPasswordlessUserVerification:
    """The M-01 closure: UV is REQUIRED on the passwordless kind."""

    def test_the_passwordless_begin_options_demand_uv(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_passwordless(test_user.email)
        options = cast("dict[str, object]", begin["public_key"])
        assert options["userVerification"] == "required", (
            "the passwordless ceremony must tell the browser to demand "
            "PIN/biometric (audit 1's M-01)"
        )

    def test_the_login_and_step_up_begins_stay_uv_optional(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        login = webauthn_service.begin_login(test_user.email, _OLD_PW)
        login_options = cast("dict[str, object]", login["public_key"])
        assert login_options.get("userVerification") != "required", (
            "the login kind keeps the password as the knowledge factor — "
            "UV optional is the maximally-compatible doctrine"
        )
        step_up = webauthn_service.begin_step_up(test_user)
        step_up_options = cast("dict[str, object]", step_up["public_key"])
        assert step_up_options.get("userVerification") != "required", (
            "the step-up kind runs on an already-authenticated session"
        )

    def test_a_uv_less_passwordless_assertion_is_refused(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        payload = authenticator.assertion_response(
            challenge, sign_count=1, user_verified=False
        )
        with pytest.raises(Exception) as exc_info:
            webauthn_service.finish_assertion(payload)
        detail = str(exc_info.value)
        assert "user verification" in detail.lower() or "uv" in detail.lower(), (
            f"the refusal must name the UV requirement (got: {detail!r})"
        )

    def test_a_uv_less_login_assertion_still_passes(self, test_user: AppUser) -> None:
        """The conditional's other arm: the login kind never demanded UV
        (the password at the begin is the knowledge factor) — an
        authenticator that skipped UV must still complete the login."""
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_login(test_user.email, _OLD_PW)
        challenge = _challenge_of(begin)
        payload = authenticator.assertion_response(
            challenge, sign_count=1, user_verified=False
        )
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result, "the login kind completes without UV"

    def test_the_happy_passwordless_finish_with_uv_mints_the_pair(self, test_user: AppUser) -> None:
        from apps.core.services import webauthn_service

        authenticator = _authenticator(test_user)
        _register_passkey(test_user, authenticator)

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        payload = authenticator.assertion_response(challenge, sign_count=1)
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result
        tokens = cast("dict[str, str]", result["tokens"])
        assert tokens["access"]
