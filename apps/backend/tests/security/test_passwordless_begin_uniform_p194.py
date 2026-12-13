"""
P194 (report 2's M-04) — the passwordless begin answers
account-state-blind; the finish enforces after the proof.

The audit's live finding (Verified for the locked state): a random
unknown email received HTTP 200 with decoy options, but a locked
account received HTTP 401 ``account_locked`` at the SAME begin — the
stated no-enumeration property did not hold for locked or
breach-flagged accounts (``_reset_gate`` similarly answers a distinct
``password_reset_required`` before any possession proof).

The fix's shape (the audit's own recommendation):

  * ``begin_passwordless`` is STATE-BLIND: an unknown email, an
    inactive account, a passkey-less email, a LOCKED account and a
    FLAGGED account all answer by the same rule a valid email answers
    (a live passkey → the real challenge + allow-list; otherwise the
    synthesized decoy) — the begin's 200 shape leaks no account state;
  * the lockout + forced-reset gates fire at the ASSERTION FINISH,
    after the caller is identified by a VALID passkey proof (the
    P146/F-09 pair, re-placed AFTER ``verify_authentication_response``:
    a garbage signature answers the uniform ``webauthn_verification_failed``
    for every account state — no differential for the proof-less
    prober; only a valid proof sees the typed account gates).
"""

from __future__ import annotations

import uuid
from datetime import timedelta

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser
from apps.core.services import webauthn_service

pytestmark = pytest.mark.django_db

PASSWORDLESS_BEGIN = "/api/v1/auth/webauthn/passwordless/begin/"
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


def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _registered(user: AppUser):
    """Register a live passkey through the service seam; returns the
    bound software authenticator + the decode helper."""
    from tests.security.software_authenticator import b64url_decode

    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _OLD_PW
    )
    return authenticator, b64url_decode


def _begin(email: str):
    """The begin through the PUBLIC endpoint — the unauthenticated
    caller the enumeration prober is."""
    from rest_framework.test import APIClient

    return APIClient().post(
        PASSWORDLESS_BEGIN, {"email": email}, format="json"
    )


# ---------------------------------------------------------------------------
# 1. the begin's state-blindness (the audit's own six-state matrix)
# ---------------------------------------------------------------------------


class TestTheBeginAnswersStateBlindP194:
    def test_a_locked_account_with_a_passkey_gets_the_real_options(self) -> None:
        """A locked account answers the SAME 200 options shape a valid
        account answers — the typed 401 at the begin was the state
        leak."""
        user = _user("p194-locked-begin@t.sg")
        _registered(user)
        AppUser.objects.filter(pk=user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9),
            failed_login_attempts=3,
        )

        response = _begin(user.email)
        assert response.status_code == 200, (
            "the passwordless begin must be state-blind — the lock "
            "enforces at the finish, after the proof"
        )
        assert "public_key" in response.data, (
            "the locked account's begin answers the real options shape "
            "(identical to a valid account — no state differential)"
        )

    def test_a_flagged_account_with_a_passkey_gets_the_real_options(self) -> None:
        user = _user("p194-flagged-begin@t.sg")
        _registered(user)
        AppUser.objects.filter(pk=user.pk).update(
            password_reset_required_at=dj_tz.now()
        )

        response = _begin(user.email)
        assert response.status_code == 200, (
            "the forced-reset flag enforces at the finish — the begin "
            "answers the real options shape"
        )
        assert "public_key" in response.data

    def test_the_unknown_email_keeps_the_synthesized_decoy(self) -> None:
        """The standing no-enumeration tier (pinned — the fix must not
        break it): an unknown email answers the synthesized 200."""
        response = _begin(f"stranger-{uuid.uuid4().hex[:8]}@example.com")
        assert response.status_code == 200
        assert "public_key" in response.data

    def test_the_inactive_account_keeps_the_synthesized_decoy(self) -> None:
        user = _user("p194-inactive-begin@t.sg")
        _registered(user)
        AppUser.objects.filter(pk=user.pk).update(is_active=False)

        response = _begin(user.email)
        assert response.status_code == 200
        assert "public_key" in response.data

    def test_the_passkeyless_account_keeps_the_synthesized_decoy(self) -> None:
        user = _user("p194-passkeyless-begin@t.sg")

        response = _begin(user.email)
        assert response.status_code == 200
        assert "public_key" in response.data


# ---------------------------------------------------------------------------
# 2. the finish's enforcement (after a VALID proof — the audit's own
#    placement; the garbage-signature rows prove the finish has no
#    state differential either)
# ---------------------------------------------------------------------------


class TestTheFinishEnforcesAfterTheProofP194:
    def test_a_valid_proof_on_a_locked_account_refuses_account_locked(self) -> None:
        """The P146/F-09 contract re-pinned under the new placement: a
        challenge minted before the lock never finishes into a session
        mint — the gate fires after the proof, before the mint."""
        from common.exceptions import ValidationError

        user = _user("p194-finish-lock@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)

        AppUser.objects.filter(pk=user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9),
            failed_login_attempts=3,
        )
        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "account_locked"

    def test_a_valid_proof_on_a_flagged_account_refuses_the_flag(self) -> None:
        from common.exceptions import ValidationError

        user = _user("p194-finish-flag@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)

        AppUser.objects.filter(pk=user.pk).update(
            password_reset_required_at=dj_tz.now()
        )
        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "password_reset_required"

    def test_a_garbage_signature_on_a_locked_account_answers_verification_failed(
        self,
    ) -> None:
        """The finish's own state-blindness: a proof-less prober with a
        minted challenge answers the uniform webauthn_verification_failed
        for a locked account — the account state is disclosed only to a
        valid proof (the audit's own placement)."""
        from common.exceptions import ValidationError

        user = _user("p194-finish-garbage@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)

        # a well-formed payload whose signature is garbage: the real
        # authenticator's signature with corrupted leading bytes (the
        # seal never matches — the same registered credential, bad proof)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        payload["response"]["signature"] = (
            "AAAA" + payload["response"]["signature"][4:]
        )

        AppUser.objects.filter(pk=user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9),
            failed_login_attempts=3,
        )
        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "webauthn_verification_failed", (
            "a garbage signature answers the uniform verification "
            "refusal for EVERY account state — the finish's gates fire "
            "after the proof"
        )

    def test_a_valid_proof_on_an_unlocked_account_still_mints(self) -> None:
        """The control row: the gates' new placement never disturbs the
        standing mint (the P142 flow re-pinned)."""
        user = _user("p194-finish-valid@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)

        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result
