"""P146 / Leg B — the MFA-lifecycle session revoke (audit report _3's
F-03, the deferred audit 1's M-06a).

The finding (confirmed at source): ``_blacklist_all_user_tokens`` exists
(``auth_service.py:538``) and is used by exactly two sites —
``change_password`` (``:485``) and ``confirm_password_reset`` (``:797``)
— but NO MFA lifecycle event calls it. An attacker holding a refresh
token when the user arms MFA keeps rotating sessions indefinitely; the
arming never evicts them.

The P146 doctrine (the change_password precedent): a security-sensitive
lifecycle event = logout-everywhere. All four events — the TOTP confirm
(arming), the TOTP deactivate (disarming), the passkey registration
(arming a new credential), the passkey removal (disarming) — blacklist
every outstanding refresh token for the user. The acting session's
ACCESS token survives its own 15-minute TTL (the same posture as
change_password); the refresh rotation is what dies.
"""

from pathlib import Path
from uuid import uuid4

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import mfa_service

AUTH_SERVICE = Path("apps/core/services/auth_service.py")
MFA_SERVICE = Path("apps/core/services/mfa_service.py")
WEBAUTHN_SERVICE = Path("apps/core/services/webauthn_service.py")

RP_ID = "localhost"
ORIGIN = "http://localhost:3000"
PW = "p146-revoke-fixture-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P146 {email}", is_active=True
    )
    user.set_password(PW)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled(user: AppUser) -> tuple[str, list[str]]:
    secret = mfa_service.begin_enrollment(user, PW)["secret"]
    recovery_codes = mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)[
        "recovery_codes"
    ]
    return secret, recovery_codes


def _open_window(user: AppUser, secret: str, sid: str = "sid-p146") -> None:
    """P190 in-step: the deactivate seam is step-up-gated (AUD-08) —
    the disarm rows open the window first (a next-step code)."""
    import time as _time

    next_step = (int(_time.time() // 30) + 1) * 30
    mfa_service.step_up(
        user, _totp_for(secret).at(next_step), sid=sid, scope="mfa_deactivate"
    )


def _minted_refresh(user: AppUser):
    """An outstanding refresh token standing in for the attacker's
    stolen session."""
    from rest_framework_simplejwt.tokens import RefreshToken

    return RefreshToken.for_user(user)


def _blacklisted_count(token) -> int:
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

    return BlacklistedToken.objects.filter(token__jti=token["jti"]).count()


def _register_passkey(user: AppUser, authed_client: APIClient):
    """The p142 registration helper's shape (the real ceremony through
    the API seam); the bound software authenticator returns for the
    P194 removal rows' step-up ceremony."""
    from tests.security.software_authenticator import SoftwareAuthenticator, b64url_decode

    begin = authed_client.post(
        "/api/v1/auth/webauthn/register/begin/", {"password": PW}, format="json"
    )
    assert begin.status_code == status.HTTP_200_OK, begin.data
    challenge = b64url_decode(begin.data["public_key"]["challenge"])
    authenticator = SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )
    payload = authenticator.registration_response(challenge)
    finish = authed_client.post(
        "/api/v1/auth/webauthn/register/finish/",
        {**payload, "password": PW},
        format="json",
    )
    assert finish.status_code == status.HTTP_200_OK, finish.data
    return authenticator


def _open_passkey_window(user: AppUser, authenticator, sid: str = "sid-p146") -> None:
    """P194 in-step (audit 2's M-08): the passkey removal is
    step-up-gated — the factor holder re-proves the live passkey
    (the webauthn step-up ceremony, the disarm's own parity) before
    the strip."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_step_up(user)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    assertion = authenticator.assertion_response(challenge, sign_count=1)
    webauthn_service.finish_assertion(assertion, sid=sid, scope="passkey_removal")


@pytest.mark.django_db
class TestTotpLifecycleRevokeP146:
    def test_confirm_enrollment_blacklists_the_sessions(self) -> None:
        """Arming TOTP revokes every outstanding refresh token (the
        stolen-session eviction — the attacker's rotation dies with the
        arming)."""
        user = _user("p146-confirm-revoke@t.sg")
        refresh = _minted_refresh(user)
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        assert _blacklisted_count(refresh) == 0, "the pre-arming baseline"
        mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
        assert _blacklisted_count(refresh) == 1, (
            "confirm_enrollment must blacklist every outstanding refresh "
            "token (audit report _3's F-03: the arming never evicted a "
            "stolen session)"
        )

    def test_deactivate_blacklists_the_sessions(self) -> None:
        """Disarming TOTP revokes too (the symmetric hygiene: a factor
        change is a security event on both directions)."""
        user = _user("p146-deactivate-revoke@t.sg")
        secret, _codes = _enabled(user)
        _open_window(user, secret)
        refresh = _minted_refresh(user)
        assert _blacklisted_count(refresh) == 0
        mfa_service.deactivate(user, PW, sid="sid-p146")
        assert _blacklisted_count(refresh) == 1, (
            "deactivate must blacklist the outstanding refresh tokens"
        )

    def test_the_acting_access_token_survives_its_ttl(self) -> None:
        """The doctrine pin: the revoke kills the REFRESH rotation, not
        the acting session's live access token (the change_password
        posture — the 15-minute access TTL rides out)."""
        from rest_framework_simplejwt.tokens import AccessToken

        user = _user("p146-ttl@t.sg")
        access = str(AccessToken.for_user(user))
        _enabled(user)  # arms + blacklists
        AccessToken(access).verify()  # still verifiable — no raise


@pytest.mark.django_db
class TestWebauthnLifecycleRevokeP146:
    def test_passkey_registration_blacklists_the_sessions(self, api_client) -> None:
        """Planting a passkey (the F-02 sharp edge's sibling) revokes
        the stolen sessions too — the registration is an arming."""
        user = _user("p146-passkey-revoke@t.sg")
        refresh = _minted_refresh(user)
        api_client.force_authenticate(user=user)
        _register_passkey(user, api_client)
        assert _blacklisted_count(refresh) == 1, (
            "finish_registration must blacklist the outstanding refresh "
            "tokens (the passkey arming)"
        )

    def test_passkey_removal_blacklists_the_sessions(self, api_client) -> None:
        """Removing a passkey revokes (the disarm symmetry) — the
        P194 step-up ceremony opens the window first (audit 2's
        M-08: the removal is gated like the disarm)."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service

        user = _user("p146-passkey-remove-revoke@t.sg")
        api_client.force_authenticate(user=user)
        authenticator = _register_passkey(user, api_client)
        refresh = _minted_refresh(user)
        assert _blacklisted_count(refresh) == 0
        _open_passkey_window(user, authenticator)
        credential = WebauthnCredential.objects.filter(user=user).first()
        webauthn_service.remove_credential(
            user, str(credential.credential_id), PW, sid="sid-p146"
        )
        assert _blacklisted_count(refresh) == 1, (
            "remove_credential must blacklist the outstanding refresh tokens"
        )


class TestLifecycleRevokeSourceP146:
    """The static source gate (the L-09 precedent): the public seam
    exists and all four lifecycle events call it — structurally, not
    by convention."""

    def test_the_public_seam_exists(self) -> None:
        source = AUTH_SERVICE.read_text(encoding="utf-8")
        assert "def blacklist_all_user_tokens(" in source, (
            "the public seam (the MFA lifecycle's session revoke) — the "
            "private helper is the implementation detail"
        )

    def test_all_four_lifecycle_events_call_it(self) -> None:
        mfa = MFA_SERVICE.read_text(encoding="utf-8")
        confirm_body = mfa.split("def confirm_enrollment")[1].split("\ndef ")[0]
        deactivate_body = mfa.split("def deactivate")[1].split("\ndef ")[0]
        assert "blacklist_all_user_tokens" in confirm_body, (
            "confirm_enrollment (the TOTP arming) calls the revoke"
        )
        assert "blacklist_all_user_tokens" in deactivate_body, (
            "deactivate (the TOTP disarm) calls the revoke"
        )
        webauthn = WEBAUTHN_SERVICE.read_text(encoding="utf-8")
        register_body = webauthn.split("def finish_registration")[1].split("\ndef ")[0]
        remove_body = webauthn.split("def remove_credential")[1].split("\ndef ")[0]
        assert "blacklist_all_user_tokens" in register_body, (
            "finish_registration (the passkey arming) calls the revoke"
        )
        assert "blacklist_all_user_tokens" in remove_body, (
            "remove_credential (the passkey disarm) calls the revoke"
        )
