"""P349 (the register's MFAA-06): a deactivated user's sessions die at
the refresh rotation and the passkey login finish.

The verified mechanics (this wave's audit): ``AppUser.is_active`` is an
operator-level flag (no product surface writes it); the password login
refuses it (``auth_service.py:234``); the passkey BEGIN refuses it
(``webauthn_service.py:739``) — but the passkey FINISH (the 120s
challenge window) and the refresh ROTATION never re-check it, and the
six epoch-firing security-lifecycle events do not include deactivation,
so an operator's ``is_active=False`` left live sessions rotating
indefinitely (as long as the client kept refreshing within the TTL).

The P349 contract (the forced-reset arm's own shape —
``auth_service.py:666``'s precedent in the same function):
- the rotation REFUSES a deactivated user's refresh token, blacklists
  the presented token, and answers the typed refusal;
- the passkey login/passwordless finish REFUSES a deactivated user
  before the mint (the begin's own refusal copy — the assertion proof
  identified the caller, so no enumeration concern);
- the step-up arm is NOT gated (the P197 verified-email doctrine: its
  callers hold an authenticated session bounded by the ≤15-min access
  TTL — ``webauthn_service.py``'s own comment states the reasoning);
- an ACTIVE user's rotation and finish are untouched (the inertness).
"""

from __future__ import annotations

import pytest

from apps.core.models import AppUser
from apps.core.services import webauthn_service
from apps.core.services.auth_service import generate_tokens, refresh_access_token
from common.exceptions import ValidationError
from tests.security.software_authenticator import SoftwareAuthenticator
from tests.security.software_authenticator import (
    _b64url_decode as b64url_decode,
)

RP_ID = "localhost"
ORIGIN = "http://localhost:3000"

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _challenge_of(begin: dict[str, object]) -> bytes:
    options = begin["public_key"]
    assert isinstance(options, dict)
    return b64url_decode(str(options["challenge"]))


def _registered_passkey(user: AppUser) -> SoftwareAuthenticator:
    authenticator = SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _PW)
    challenge = _challenge_of(begin)
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _PW
    )
    return authenticator


def _deactivate(user: AppUser) -> None:
    """The operator-level kill switch (the flag no product flow writes)."""
    AppUser.objects.filter(pk=user.pk).update(is_active=False)


class TestInactiveUserSessionsP349:
    def test_the_rotation_refuses_and_blacklists_a_deactivated_user(
        self, test_user: AppUser
    ) -> None:
        tokens = generate_tokens(test_user)
        _deactivate(test_user)

        with pytest.raises(ValidationError) as excinfo:
            refresh_access_token(tokens["refresh"])
        assert excinfo.value.code == "account_inactive", (
            "the rotation must refuse a deactivated user's refresh token "
            "(the forced-reset arm's own shape — revoke rather than rotate)"
        )

        # the presented token is BLACKLISTED (the re-presentation answers
        # the revocation text, never a second refusal cycle)
        with pytest.raises(ValidationError) as replay:
            refresh_access_token(tokens["refresh"])
        assert "revoked" in str(replay.value).lower(), (
            "the refusal must have blacklisted the presented token"
        )

    def test_the_passkey_login_finish_refuses_a_deactivated_user(
        self, test_user: AppUser
    ) -> None:
        authenticator = _registered_passkey(test_user)
        begin = webauthn_service.begin_login(test_user.email, _PW)
        challenge = _challenge_of(begin)
        _deactivate(test_user)

        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.finish_assertion(
                authenticator.assertion_response(challenge, sign_count=1)
            )
        assert excinfo.value.code == "account_inactive", (
            "the finish must re-check is_active before the mint — the "
            "begin's refusal covered only the 120s challenge window's start"
        )

    def test_the_step_up_finish_is_not_gated(
        self, test_user: AppUser
    ) -> None:
        """The P197 doctrine: the step-up arm's callers hold an
        authenticated session bounded by the ≤15-min access TTL; the
        operator's deactivation kills the lineage at its next refresh
        (the rotation's own new guard)."""
        authenticator = _registered_passkey(test_user)
        tokens = generate_tokens(test_user)
        import base64
        import json

        payload = tokens["access"].split(".")[1]
        payload += "=" * (-len(payload) % 4)
        sid = str(json.loads(base64.urlsafe_b64decode(payload))["sid"])

        begin = webauthn_service.begin_step_up(test_user)
        challenge = _challenge_of(begin)
        _deactivate(test_user)

        result: dict[str, object] = webauthn_service.finish_assertion(
            authenticator.assertion_response(challenge, sign_count=1),
            sid=sid,
        )
        assert "step_up_expires_at" in result, (
            "the step-up arm stays ungated (the P197 access-TTL bound)"
        )

    def test_an_active_user_rotates_and_signs_in_untouched(
        self, test_user: AppUser
    ) -> None:
        tokens = generate_tokens(test_user)
        rotated = refresh_access_token(tokens["refresh"])
        assert rotated["access"], "an active user's rotation is untouched"

        authenticator = _registered_passkey(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        result: dict[str, object] = webauthn_service.finish_assertion(
            authenticator.assertion_response(challenge, sign_count=1)
        )
        minted: object = result["tokens"]
        assert isinstance(minted, dict) and minted["access"], (
            "an active user's passkey login is untouched"
        )
