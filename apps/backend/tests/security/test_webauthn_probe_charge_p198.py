"""
P198 (the M-2 twin's own rows) — the passkey-arm probe charge: the
device-ladder service semantics (the P194 answer mirrored on the
``webauthn_required`` probe).

The standing row (P194's own forward register): "the
``webauthn_required`` login-gate oracle (the M-2 twin on the passkey
arm — registered here, out of that wave's scope)". The P194/M-2 fix
charged the TOTP arm's no-code probe (the device-scoped 5-strike
ladder + the M-3 escalating window); the passkey branch raised the
typed ``webauthn_required`` with NO charge — an unthrottled
password-validity confirmation for a caller holding the password.

The charge's shape (the v1.2.54 mirror, on the v1.2.57 columns):

  * the probe charges the user's WHOLE live credential set (the SET
    is the account's passkey factor — one probe budget regardless of
    the device count; the F() expression + the conditional-UPDATE
    lock — the P146/F-01a concurrency doctrine);
  * the 5th probe locks (``failed_attempts`` consumed, ``lock_count``
    +1, the window keyed on the pre-update ``lock_count`` — the M-3
    ladder 15 min → 1 h → 24 h);
  * the all-locked probe answers the typed ``webauthn_locked``
    (never ``webauthn_required``) — the minutes-carrying copy; at the
    cap rung (``lock_count >= 10``) the copy names the honest WAIT
    remedy (the passkey arm has NO recovery-code hatch — they are the
    TOTP enrolment's own rows; the honest difference from the
    ``mfa_locked`` copy);
  * the finish gates the PRESENTED locked credential (the
    ``verify_login_code`` mirror) — an unlocked SIBLING still
    finishes (the multi-device recovery path the single-device TOTP
    arm never had);
  * a successful assertion resets the user's WHOLE live set's ladder
    (``lock_count`` included — the ``_consume_recovery_code``
    precedent: the legitimate holder is back);
  * the account lockout counter stays UNTOUCHED (the password was
    right — the standing doctrine).
"""

from __future__ import annotations

from datetime import timedelta

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, WebauthnCredential
from apps.core.services import mfa_service, webauthn_service
from apps.core.services.auth_service import login_user
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _enroll_passkey(user: AppUser):
    """The registration through the service seam — returns the bound
    software authenticator (the p139 helper's own shape). P336/A1: the
    second and later enrolments need the ``factor_add`` window on the
    calling lineage (the live-set ladder registers several credentials)
    — the fixture arms it for every enrolment; the first is exempt."""
    from tests.security.software_authenticator import arm_factor_add, b64url_decode

    sid = arm_factor_add(user)
    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, _OLD_PW, sid=sid)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, _OLD_PW, sid=sid)
    return authenticator


def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )


def _probe(user: AppUser) -> None:
    """One no-ceremony password probe: the correct password, no totp
    code — the login ladder's passkey branch (the charge site)."""
    login_user(user.email, _OLD_PW)


def _probe_count(user: AppUser, count: int) -> None:
    for _ in range(count):
        with pytest.raises(ValidationError) as caught:
            _probe(user)
        assert caught.value.code == "webauthn_required", (
            "the unlocked probe answers the standing webauthn_required"
        )


def _rows(user: AppUser) -> list[WebauthnCredential]:
    return list(
        WebauthnCredential.objects.filter(user=user, revoked_at=None).order_by("created_at")
    )


def _expire_locks(user: AppUser) -> None:
    WebauthnCredential.objects.filter(user=user).update(
        locked_until=dj_tz.now() - timedelta(seconds=1)
    )


def _drive_locks(user: AppUser, cycles: int) -> None:
    """Drive `cycles` full lock cycles at the accounting seam (the
    ladder's own unit — the p194 helper's shape on the credential
    set)."""
    for cycle in range(cycles):
        _probe_count(user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        rows = _rows(user)
        assert all(r.locked_until is not None for r in rows), (
            f"cycle {cycle + 1} must lock the whole live set"
        )
        _expire_locks(user)


def _finish_login(user: AppUser, authenticator) -> dict:
    """The full assertion ceremony through the service seam (the
    begin → the assertion → the finish)."""
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_login(user.email, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.assertion_response(challenge, sign_count=1)
    return webauthn_service.finish_assertion(payload)


# ---------------------------------------------------------------------------
# the probe charge (the M-2 twin)
# ---------------------------------------------------------------------------


class TestTheProbeChargeP198:
    def test_the_probe_charges_the_whole_live_set(self, test_user) -> None:
        """ONE no-ceremony probe increments ``failed_attempts`` on
        EVERY live credential — the SET is the factor (one probe
        budget regardless of the device count)."""
        _enroll_passkey(test_user)
        _enroll_passkey(test_user)
        with pytest.raises(ValidationError) as caught:
            _probe(test_user)
        assert caught.value.code == "webauthn_required"
        rows = _rows(test_user)
        assert len(rows) == 2, "the fixture enrolled two passkeys"
        assert all(r.failed_attempts == 1 for r in rows), (
            "every live credential carries the probe charge (the set-wide F())"
        )

    def test_the_fifth_probe_locks_the_set(self, test_user) -> None:
        """The threshold consumes the counter and stamps the window —
        the P194 lock shape (failed_attempts=0 on lock, lock_count+1)."""
        _enroll_passkey(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        rows = _rows(test_user)
        assert all(r.locked_until is not None for r in rows), "the set is locked"
        expected = dj_tz.now() + timedelta(minutes=15)
        for row in rows:
            assert row.lock_count == 1, "the first lock rung"
            assert row.failed_attempts == 0, "the counter consumes on lock"
            assert abs((row.locked_until - expected).total_seconds()) < 30, (
                "the first lock keeps the standing 15-minute window"
            )

    def test_the_all_locked_probe_answers_the_typed_webauthn_locked(self, test_user) -> None:
        """The throttle differential: with NO unlocked live credential
        the probe answers the typed ``webauthn_locked`` carrying the
        minutes — never ``webauthn_required``."""
        _enroll_passkey(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        with pytest.raises(ValidationError) as caught:
            _probe(test_user)
        assert caught.value.code == "webauthn_locked", (
            "the all-locked probe answers the typed webauthn_locked"
        )
        # the minutes are FLOOR-divided — the 15-minute window reads
        # 14 by the time the 6th probe runs (the mfa_locked shape);
        # the copy must carry the minutes, whatever the second's rounding
        import re as _re

        assert _re.search(r"Try again in \d+ minutes", caught.value.message), (
            "the copy carries the minutes"
        )

    def test_the_ladder_escalates(self, test_user) -> None:
        """Lock #2 escalates to 60 minutes; #3 caps at 24 hours — the
        M-3 ladder keyed on the cumulative lock_count."""
        _enroll_passkey(test_user)
        _drive_locks(test_user, 1)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        rows = _rows(test_user)
        expected = dj_tz.now() + timedelta(minutes=60)
        assert all(r.lock_count == 2 for r in rows), "the second lock rung"
        assert all(abs((r.locked_until - expected).total_seconds()) < 30 for r in rows), (
            "the second lock escalates to 60 minutes"
        )
        _expire_locks(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        rows = _rows(test_user)
        expected = dj_tz.now() + timedelta(hours=24)
        assert all(r.lock_count == 3 for r in rows), "the third lock rung"
        assert all(abs((r.locked_until - expected).total_seconds()) < 60 for r in rows), (
            "the third lock caps at 24 hours"
        )

    def test_the_cap_rung_names_the_wait_remedy_never_a_recovery_code(self, test_user) -> None:
        """At ``lock_count >= 10`` the copy names the honest WAIT
        remedy — the passkey arm has NO recovery-code hatch (the
        recovery codes are the TOTP enrolment's own rows; the honest
        difference from the mfa_locked copy)."""
        _enroll_passkey(test_user)
        _drive_locks(test_user, mfa_service.DEVICE_LOCK_CAP)
        # the 11th lock rung — the cap state (the cumulative lock_count
        # carries across the expired windows, the M-3 doctrine)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        with pytest.raises(ValidationError) as caught:
            _probe(test_user)
        assert caught.value.code == "webauthn_locked"
        copy = caught.value.message
        assert "the wait is the remedy" in copy, (
            "the cap rung carries the honest wait copy (the passkey arm's "
            "own signature — never the TOTP arm's recovery-code hatch)"
        )
        assert "use a recovery code" not in copy.lower(), (
            "the passkey arm never OFFERS the recovery-code remedy it does "
            "not have (the honest 'carries no recovery codes' disclosure "
            "is the copy's own anti-hatch statement)"
        )

    def test_the_account_lockout_counter_stays_untouched(self, test_user) -> None:
        """The standing doctrine: the password was RIGHT — the P101
        account ladder never accumulates from the second-factor probe
        (the P194 M-2 + the P197 verified-gate precedent). The 6th
        probe already answers the all-locked webauthn_locked — the
        ACCOUNT row stays untouched at every rung of the factor's own
        ladder."""
        _enroll_passkey(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        with pytest.raises(ValidationError) as caught:
            _probe(test_user)
        assert caught.value.code == "webauthn_locked", (
            "the 6th probe answers the all-locked gate (the factor's own ladder)"
        )
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0, (
            "the account lockout counter stays untouched by the probe charge"
        )
        assert test_user.locked_until is None, "the account itself never locks"


# ---------------------------------------------------------------------------
# the finish gate + the success reset
# ---------------------------------------------------------------------------


class TestTheFinishGateP198:
    def test_the_finish_refuses_a_presented_locked_credential(self, test_user) -> None:
        """The verify_login_code mirror: the finish gates the
        PRESENTED credential — a locked passkey answers the typed
        ``webauthn_locked`` before the proof consumes the challenge."""
        authenticator = _enroll_passkey(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD)
        with pytest.raises(ValidationError) as caught:
            _finish_login(test_user, authenticator)
        assert caught.value.code == "webauthn_locked", (
            "the presented locked credential refuses at the finish"
        )

    def test_an_unlocked_sibling_still_finishes(self, test_user) -> None:
        """The multi-device recovery path: with one locked + one
        unlocked credential the CEREMONY stays available — the probe
        answers webauthn_required (an unlocked credential exists) and
        the unlocked sibling's finish MINTS."""
        _enroll_passkey(test_user)  # the first credential (the locked sibling)
        second = _enroll_passkey(test_user)
        # the mixed state: the first row locked by hand, the sibling
        # live (the fixture seam — the p194 _drive_locks shape)
        row = _rows(test_user)[0]
        WebauthnCredential.objects.filter(pk=row.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=15), lock_count=1
        )
        # the probe still answers the standing webauthn_required
        with pytest.raises(ValidationError) as caught:
            _probe(test_user)
        assert caught.value.code == "webauthn_required", (
            "an unlocked sibling keeps the honest ceremony available"
        )
        # and the unlocked sibling's finish mints
        result = _finish_login(test_user, second)
        assert "tokens" in result, "the unlocked sibling finishes the login"

    def test_the_successful_assertion_resets_the_whole_live_set(self, test_user) -> None:
        """The _consume_recovery_code precedent: the possession proof
        is the legitimate holder's — the WHOLE live set's ladder
        clears (lock_count included; a success ends the run)."""
        _enroll_passkey(test_user)
        second = _enroll_passkey(test_user)
        _probe_count(test_user, mfa_service.DEVICE_LOCKOUT_THRESHOLD - 1)
        rows = _rows(test_user)
        assert all(r.failed_attempts == 4 for r in rows), "the pre-state is charged"
        # the success (the second credential's ceremony)
        _finish_login(test_user, second)
        rows = _rows(test_user)
        for row in rows:
            row.refresh_from_db()
            assert row.failed_attempts == 0, "the success resets the set"
            assert row.locked_until is None, "the success clears the window"
            assert row.lock_count == 0, "the success clears the cumulative rung"
