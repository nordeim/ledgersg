"""P336 / A1 — the passkey lane's TOTP precedence + the ``factor_add``
step-up scope (the 2026-12-31_1 report's MFA-01, HIGH; re-validated at
source this wave).

The defect: ``webauthn_service`` held exactly ONE ``require_step_up`` call
(``passkey_removal``). ``begin_registration(user, password)`` verified the
password and minted; the three passkey LOGIN entry points minted a session
for ANY user holding a live credential — so a TOTP-enrolled user's passkey
never prompted for TOTP, and an attacker holding the password plus one
access token could enrol a passkey and sign in without the second factor.

The contract pinned here:
- a confirmed-TOTP user is REFUSED on the passkey login paths with the
  typed ``mfa_required`` (the password+TOTP lane) — at ``begin_login``
  (the password is proven, so no oracle) and at ``finish_assertion``'s
  login arm (the passwordless BEGIN stays state-blind — the P194/M-05
  enumeration doctrine: the refusal fires after the proof identifies the
  caller);
- registering a passkey needs a ``factor_add`` step-up window for a
  factor-holding actor (the password re-auth alone no longer suffices);
  a factor-less actor's enrolment is untouched (the opt-in contract).
"""

from __future__ import annotations

import time

import pyotp
import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, TotpDevice, WebauthnCredential
from apps.core.services import mfa_service, webauthn_service
from common.exceptions import MfaStepUpRequired, ValidationError
from common.mfa_crypto import seal
from tests.security.software_authenticator import (
    SoftwareAuthenticator,
)
from tests.security.software_authenticator import (
    _b64url_decode as b64url_decode,
)

RP_ID = "localhost"
ORIGIN = "http://localhost:3000"

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _totp_for(secret: str) -> pyotp.TOTP:
    return pyotp.TOTP(secret)


def _fresh_code(secret: str) -> str:
    """A code from the NEXT timestep — the P149 anti-replay-safe shape."""
    next_step = (int(time.time() // 30) + 1) * 30
    return str(_totp_for(secret).at(next_step))


def _challenge_of(begin: dict[str, object]) -> bytes:
    """The WebAuthn ceremony's challenge bytes off the options JSON."""
    options = begin["public_key"]
    assert isinstance(options, dict)
    return b64url_decode(str(options["challenge"]))


def _confirmed_totp(user: AppUser) -> str:
    """A CONFIRMED TOTP device for ``user`` (the Fernet envelope, the
    activation stamp) — returns the plaintext secret for code minting."""
    secret = pyotp.random_base32()
    TotpDevice.objects.create(
        user=user, secret=seal(secret), confirmed_at=dj_tz.now()
    )
    return secret


def _authenticator(user: AppUser) -> SoftwareAuthenticator:
    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _registered_passkey(user: AppUser) -> SoftwareAuthenticator:
    """A factor-LESS user's passkey (the pre-change registration shape —
    no step-up applies to a factor-less actor)."""
    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, _PW)
    challenge = _challenge_of(begin)
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _PW
    )
    assert WebauthnCredential.objects.filter(user=user, revoked_at=None).count() == 1
    return authenticator


class TestThePasskeyLoginHonoursTotpPrecedence:
    def test_begin_login_refuses_a_confirmed_totp_user(
        self, test_user: AppUser
    ) -> None:
        _registered_passkey(test_user)
        _confirmed_totp(test_user)
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_login(test_user.email, _PW)
        assert excinfo.value.code == "mfa_required", (
            "a confirmed-TOTP user's passkey login must route through the "
            "password+TOTP lane — the passkey never skips the second factor"
        )

    def test_passwordless_begin_stays_state_blind_for_a_totp_user(
        self, test_user: AppUser
    ) -> None:
        """The P194/M-05 enumeration doctrine holds: the unauthenticated
        BEGIN answers the same shape whether or not the user holds TOTP."""
        _registered_passkey(test_user)
        _confirmed_totp(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        assert "public_key" in begin, "the begin must not leak the TOTP state"

    def test_passwordless_finish_refuses_a_confirmed_totp_user(
        self, test_user: AppUser
    ) -> None:
        authenticator = _registered_passkey(test_user)
        _confirmed_totp(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        payload = authenticator.assertion_response(challenge, sign_count=1)
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.finish_assertion(payload)
        assert excinfo.value.code == "mfa_required"

    def test_a_factorless_passkey_user_still_signs_in(self, test_user: AppUser) -> None:
        """The opt-in contract: no TOTP device → the passkey lane is the
        user's second factor and passwordless sign-in keeps working."""
        authenticator = _registered_passkey(test_user)
        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        result = webauthn_service.finish_assertion(
            authenticator.assertion_response(challenge, sign_count=1)
        )
        tokens = result["tokens"]
        assert isinstance(tokens, dict) and tokens["access"]


class TestRegisteringAPasskeyNeedsAFactorAddStepUp:
    def test_a_factor_holding_actor_is_refused_without_the_window(
        self, test_user: AppUser
    ) -> None:
        from apps.core.services.auth_service import generate_tokens
        _confirmed_totp(test_user)
        tokens = generate_tokens(test_user)
        sid = _sid_of(tokens["access"])
        with pytest.raises(MfaStepUpRequired) as excinfo:
            webauthn_service.begin_registration(test_user, _PW, sid=sid)
        assert excinfo.value.details["scope"] == "factor_add", (
            "adding a factor is its own scope — a stale window for another "
            "scope must not open it"
        )

    def test_the_finish_re_checks_the_window(self, test_user: AppUser) -> None:
        from apps.core.services.auth_service import generate_tokens
        secret = _confirmed_totp(test_user)
        tokens = generate_tokens(test_user)
        sid = _sid_of(tokens["access"])
        # a window armed for ANOTHER scope does not open the registration
        mfa_service.step_up(test_user, _fresh_code(secret), sid=sid)
        AppUser.objects.filter(pk=test_user.pk).update(mfa_step_up_scope="filing")
        with pytest.raises(MfaStepUpRequired):
            webauthn_service.begin_registration(test_user, _PW, sid=sid)

    def test_the_fresh_factor_add_window_opens_the_registration(
        self, test_user: AppUser
    ) -> None:
        from apps.core.services.auth_service import generate_tokens

        secret = _confirmed_totp(test_user)
        tokens = generate_tokens(test_user)
        sid = _sid_of(tokens["access"])
        mfa_service.step_up(test_user, _fresh_code(secret), sid=sid)
        # the step-up seam stamps the scope it was armed for; a factor_add
        # window is armed by the same seam with the scope named
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now(), mfa_step_up_sid=sid, mfa_step_up_scope="factor_add"
        )
        begin = webauthn_service.begin_registration(test_user, _PW, sid=sid)
        assert "public_key" in begin

    def test_a_factor_less_actor_registers_without_any_window(
        self, test_user: AppUser
    ) -> None:
        begin = webauthn_service.begin_registration(test_user, _PW, sid="any-session")
        assert "public_key" in begin, "the opt-in contract — no factor, no step-up"

    def test_factor_add_is_a_registered_stamped_scope(self) -> None:
        assert "factor_add" in mfa_service.STEP_UP_SCOPES
        assert "factor_add" in mfa_service.STEP_UP_STAMPED_SCOPES, (
            "adding a factor demands a window stamped for ITSELF (the P202 "
            "crown-jewel rule)"
        )


class TestTheFactorAddScopeIsTheEnrolmentRemedyItself:
    """The A1 blast-radius find: ``require_step_up`` runs the P150
    privileged-enrolment gate for a factor-LESS actor — whose remedy
    ("enable two-factor") IS the enrolment route. Gating the enrolment
    on itself deadlocked every privileged factor-less actor past (or
    without) the 14-day window out of the passkey — the p230 c1/c2 and
    p157 passkey-member fixtures went RED on the first GREEN run. The
    scope's semantics live in the central seam: a factor-HOLDING actor
    needs the window, the factor-less actor is the enrolment itself."""

    def test_a_privileged_factorless_actor_still_registers_a_passkey(self) -> None:
        from apps.core.models import Organisation, Role, UserOrganisation

        user = AppUser.objects.create(
            email="p336-deadlock@ledgersg.sg",
            full_name="P336 Deadlock",
            is_active=True,
            email_verified_at=dj_tz.now(),
        )
        user.set_password(_PW)
        user.save()
        org = Organisation.objects.create(
            name="P336 Deadlock Org",
            legal_name="P336 Deadlock Org Pte Ltd",
            uen="T336DEADLOCK",
            entity_type="PRIVATE_LIMITED",
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        role = Role.objects.create(org=org, name="Owner", can_manage_org=True)
        UserOrganisation.objects.create(
            user=user, org=org, role=role, is_default=True, accepted_at=dj_tz.now()
        )
        # no mfa_enrolment_deadline: the P150 gate refuses every OTHER
        # gated seam for this actor — the enrolment route must stay open
        authenticator = _authenticator(user)
        begin = webauthn_service.begin_registration(user, _PW)
        challenge = _challenge_of(begin)
        webauthn_service.finish_registration(
            user, authenticator.registration_response(challenge), _PW
        )
        assert WebauthnCredential.objects.filter(user=user, revoked_at=None).count() == 1


class TestAddingTotpToAPasskeyHolderNeedsTheWindow:
    """The symmetric half of MFA-01: the TOTP enrolment pair verified
    the PASSWORD only (P147's re-auth) — a stolen access token plus the
    password on a passkey-only account would add a TOTP device, and
    the precedence rule above then hands the caller that account's
    login lane (the passkey login refuses a confirmed-TOTP user)."""

    def test_the_begin_is_refused_without_the_window(self, test_user: AppUser) -> None:
        _registered_passkey(test_user)
        with pytest.raises(MfaStepUpRequired) as excinfo:
            mfa_service.begin_enrollment(test_user, _PW, sid="sid-p336")
        assert excinfo.value.details["scope"] == "factor_add"
        assert excinfo.value.details["factor"] == "webauthn", (
            "the refusal discloses the passkey ceremony — the factor the "
            "actor holds"
        )

    def test_a_sid_less_caller_is_refused(self, test_user: AppUser) -> None:
        """The P149/Leg B doctrine: an unbindable window is refused."""
        _registered_passkey(test_user)
        with pytest.raises(MfaStepUpRequired):
            mfa_service.begin_enrollment(test_user, _PW)

    def test_the_confirm_re_checks_the_window(self, test_user: AppUser) -> None:
        authenticator = _registered_passkey(test_user)
        sid = "sid-p336"
        _open_passkey_factor_add(test_user, authenticator, sid)
        payload = mfa_service.begin_enrollment(test_user, _PW, sid=sid)
        # the window lapses between the two legs
        AppUser.objects.filter(pk=test_user.pk).update(mfa_step_up_at=None)
        with pytest.raises(MfaStepUpRequired):
            mfa_service.confirm_enrollment(
                test_user, _fresh_code(payload["secret"]), _PW, sid=sid
            )

    def test_the_passkey_ceremony_opens_the_window(self, test_user: AppUser) -> None:
        """The remedy is reachable with the factor the actor holds: the
        passkey step-up ceremony stamps a ``factor_add`` window, the
        enrolment proceeds, and the confirm honours the same window."""
        authenticator = _registered_passkey(test_user)
        sid = "sid-p336"
        _open_passkey_factor_add(test_user, authenticator, sid)
        payload = mfa_service.begin_enrollment(test_user, _PW, sid=sid)
        assert payload["secret"]
        confirmed = mfa_service.confirm_enrollment(
            test_user, _fresh_code(payload["secret"]), _PW, sid=sid
        )
        assert len(confirmed["recovery_codes"]) == 8


def _open_passkey_factor_add(
    user: AppUser, authenticator: SoftwareAuthenticator, sid: str
) -> None:
    """The passkey step-up ceremony through the service seam, stamped
    for ``factor_add`` on ``sid`` (the web client's StepUpPrompt lane)."""
    begin = webauthn_service.begin_step_up(user)
    challenge = _challenge_of(begin)
    webauthn_service.finish_assertion(
        authenticator.assertion_response(challenge, sign_count=1),
        sid=sid,
        scope="factor_add",
    )


def _sid_of(access_token: str) -> str:
    import base64
    import json

    payload = access_token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    claims: object = json.loads(base64.urlsafe_b64decode(payload))
    assert isinstance(claims, dict)
    return str(claims["sid"])
