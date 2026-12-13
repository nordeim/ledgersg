"""P146 / Leg A — the MFA-state atomicity sweep (audit report _3's F-01,
the deferred audit 1's M-02 + the fresh find N-1).

The five non-atomic seams in the MFA state machine (all confirmed at
source at ``da2b8ac3``):

* ``_record_wrong_code`` — read-modify-write on ``failed_attempts``: two
  concurrent wrong codes both read the same counter and one increment
  is LOST (the effective 5-strike lockout inflates).
* ``_consume_recovery_code`` — check-then-set on ``used_at``: two
  concurrent logins presenting the same single-use code both pass the
  ``used_at=None`` filter and both consume (single-use broken).
* ``_record_success`` — the anti-replay pin is an instance save: two
  concurrent requests presenting the SAME TOTP code both read
  ``last_used_counter`` before either writes, both pass, both verify
  (the replay guarantee documented at the module head is only serially
  effective).
* ``confirm_enrollment`` — check-then-set on ``confirmed_at``: two
  concurrent confirms with the same code both mint 8 recovery codes.
* ``step_up`` — three separate clobberable writes.

The P145 precedent for pinning exactly this class (audit 1's L-09 — the
reset-token conditional consume in ``test_reset_token_consume_p145.py``):
a static source gate on the conditional-UPDATE shape + the honest
SERIAL repro of the race (two STALE instances standing in for the two
concurrent readers), never a flaky thread test.
"""

from pathlib import Path
from uuid import uuid4

import pytest

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service

MFA_SERVICE = Path(mfa_service.__file__)
AUTH_FIXTURE_PW = "p146-atomic-fixture-pass"


# ---------------------------------------------------------------------------
# helpers (the P136 house shape)
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(),
        email=email,
        full_name=f"P146 {email}",
        is_active=True,
    )
    user.set_password(AUTH_FIXTURE_PW)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled(user: AppUser) -> tuple[str, list[str]]:
    """The full service journey — returns (secret, recovery_codes)."""
    secret = mfa_service.begin_enrollment(user, AUTH_FIXTURE_PW)["secret"]
    code = _totp_for(secret).now()
    recovery_codes = mfa_service.confirm_enrollment(user, code, AUTH_FIXTURE_PW)["recovery_codes"]
    return secret, recovery_codes


def _next_step_code(secret: str) -> str:
    """A code from the NEXT timestep (deterministic under the anti-replay
    counter — the enrollment ceremony already consumed this step)."""
    import time

    next_step = (int(time.time() // 30) + 1) * 30
    return _totp_for(secret).at(next_step)


# ---------------------------------------------------------------------------
# 1. the wrong-code accounting — the F() increment (no lost counts)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestWrongCodeAtomicityP146:
    def test_two_stale_instances_both_account(self) -> None:
        """The lost-increment repro: two STALE instances of the same row
        (exactly what two concurrent readers hold) each record a wrong
        code — BOTH increments must land in the database. The pre-P146
        read-modify-write loses one (both instances compute 0+1=1 and
        the second write clobbers the first)."""
        user = _user("p146-wrongcode@t.sg")
        secret, _codes = _enabled(user)
        device = TotpDevice.objects.filter(user=user, revoked_at=None).get()
        d1 = TotpDevice.objects.get(pk=device.pk)
        d2 = TotpDevice.objects.get(pk=device.pk)
        mfa_service._record_wrong_code(d1)
        mfa_service._record_wrong_code(d2)
        fresh = TotpDevice.objects.get(pk=device.pk)
        assert fresh.failed_attempts == 2, (
            "two concurrent wrong codes must BOTH account (the F() "
            "increment) — the read-modify-write loses one (the lockout "
            "threshold inflates: audit report _3's F-01a)"
        )

    def test_the_counter_is_the_f_expression_shape(self) -> None:
        """The static source gate (the L-09 precedent): the wrong-code
        accounting is the conditional UPDATE — F() for the increment,
        the filter for the lock — never an instance save."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _record_wrong_code")[1].split("\ndef ")[0]
        assert 'F("failed_attempts") + 1' in body, (
            "the increment is the F() expression (the lost-update class)"
        )
        assert ".update(" in body and "failed_attempts=0" in body, (
            "the lock is the conditional UPDATE (the threshold filter), "
            "never a plain row.save()"
        )
        assert "device.save(" not in body, (
            "the instance save is gone from the wrong-code path"
        )

    def test_the_lock_at_threshold_still_fires(self) -> None:
        """The zero-regression pin: the threshold lock (the counter
        consumes on lock — the P101 reset-on-lock shape) is unchanged."""
        user = _user("p146-lock@t.sg")
        secret, _codes = _enabled(user)
        device = TotpDevice.objects.filter(user=user, revoked_at=None).get()
        TotpDevice.objects.filter(pk=device.pk).update(failed_attempts=4)
        mfa_service._record_wrong_code(TotpDevice.objects.get(pk=device.pk))
        fresh = TotpDevice.objects.get(pk=device.pk)
        assert fresh.locked_until is not None, "the 5th attempt locks"
        assert fresh.failed_attempts == 0, "the counter consumes on lock"


# ---------------------------------------------------------------------------
# 2. the recovery-code consume — the conditional single-use proof
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestRecoveryConsumeAtomicityP146:
    def test_the_consume_is_the_rowcount_shape(self) -> None:
        """The static source gate: the consume is the conditional
        UPDATE checked by rowcount (the L-09 shape) — the
        check-then-set window is closed structurally."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _consume_recovery_code")[1].split("\ndef ")[0]
        assert "used_at=None" in body and ".update(" in body, (
            "the consume is conditional on used_at IS NULL (the two-"
            "concurrent-logins-one-code race)"
        )
        assert "consumed == 1" in body, (
            "the rowcount is the single-use proof"
        )
        assert "row.save(" not in body, (
            "the instance save is gone from the consume path"
        )

    def test_one_code_verifies_one_login(self) -> None:
        """The behavioral pin: the recovery-code fallback through the
        login seam — one code, one verify, the second refused."""
        from common.exceptions import ValidationError

        user = _user("p146-recovery@t.sg")
        secret, codes = _enabled(user)
        mfa_service.verify_login_code(user, codes[0])
        with pytest.raises(ValidationError, match="[Ii]nvalid"):
            mfa_service.verify_login_code(user, codes[0])


# ---------------------------------------------------------------------------
# 3. the anti-replay pin — the conditional success write
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestAntiReplayPinP146:
    def test_two_stale_successes_one_lands(self) -> None:
        """The replay repro: two STALE instances (the concurrent
        readers) each record success for the SAME matched counter — the
        second write must LOSE (the conditional pin). The pre-P146
        instance save lets both land."""
        user = _user("p146-replay@t.sg")
        secret, _codes = _enabled(user)
        device = TotpDevice.objects.filter(user=user, revoked_at=None).get()
        matched = device.last_used_counter + 5  # a fresh later counter
        d1 = TotpDevice.objects.get(pk=device.pk)
        d2 = TotpDevice.objects.get(pk=device.pk)
        first = mfa_service._record_success(d1, matched)
        second = mfa_service._record_success(d2, matched)  # the stale reader
        assert first is True, "the first write lands"
        assert second is False, (
            "the second stale-instance write must lose — the conditional "
            "last_used_counter__lt pin is the anti-replay proof (audit "
            "report _3's F-01c: one TOTP code verified twice "
            "concurrently)"
        )

    def test_the_success_is_the_conditional_shape(self) -> None:
        """The static source gate: the success write is the conditional
        UPDATE with the anti-replay predicate in the WHERE clause."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _record_success")[1].split("\ndef ")[0]
        assert "last_used_counter__lt=matched" in body, (
            "the anti-replay predicate moves INTO the UPDATE's WHERE "
            "clause (the two-same-code race)"
        )
        assert ".update(" in body, "the conditional UPDATE shape"
        assert "device.save(" not in body, (
            "the instance save is gone from the success path"
        )

    def test_the_same_code_twice_is_refused(self) -> None:
        """The zero-regression pin through the login seam: the same
        TOTP code verifies once; the replay is refused with the typed
        invalid_totp."""
        from common.exceptions import ValidationError

        user = _user("p146-replay2@t.sg")
        secret, _codes = _enabled(user)
        code = _next_step_code(secret)
        mfa_service.verify_login_code(user, code)
        with pytest.raises(ValidationError, match="[Ii]nvalid"):
            mfa_service.verify_login_code(user, code)


# ---------------------------------------------------------------------------
# 4. the confirm mint — the locked section (the double-mint guard)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestConfirmAtomicityP146:
    def test_the_confirm_takes_the_row_lock(self) -> None:
        """The static source gate: the confirm's device read is
        select_for_update inside transaction.atomic() — the two-
        concurrent-confirms-one-mint window (16 recovery codes + two
        MFA_ENABLED audits) is closed structurally."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def confirm_enrollment")[1].split("\ndef ")[0]
        assert "select_for_update" in body, (
            "the confirm reads the device row FOR UPDATE (the "
            "check-then-set on confirmed_at is closed) — the file_return "
            "house pattern: the ambient request transaction holds the lock"
        )

    def test_the_double_confirm_is_refused(self) -> None:
        """The behavioral pin: the second confirm raises the typed
        mfa_already_enabled (the serial half of the contract)."""
        from common.exceptions import ValidationError

        user = _user("p146-confirm@t.sg")
        secret, _codes = _enabled(user)
        with pytest.raises(ValidationError, match="[Aa]lready"):
            mfa_service.confirm_enrollment(user, _next_step_code(secret), AUTH_FIXTURE_PW)
        from apps.core.models import TotpRecoveryCode

        assert TotpRecoveryCode.objects.filter(user=user).count() == 8, (
            "exactly one mint (8 codes) even after a re-confirm attempt"
        )


# ---------------------------------------------------------------------------
# 5. the step-up writes — the locked section
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestHelperOwnsTheLockP146:
    def test_the_confirmed_device_helper_takes_the_row_lock(self) -> None:
        """The delegation target: `_confirmed_device` owns the
        select_for_update (verify_login_code + step_up ride it)."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _confirmed_device")[1].split("\ndef ")[0]
        assert "select_for_update" in body, (
            "the helper takes the row FOR UPDATE (the P146 locked-section "
            "shape — one owner, two callers)"
        )


class TestStepUpAtomicityP146:
    def test_the_step_up_takes_the_row_lock(self) -> None:
        """The static source gate: the step-up's three writes (the
        wrong-code/success accounting + the step-up stamp) are one
        locked section."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def step_up")[1].split("\ndef ")[0]
        assert "_confirmed_device(user)" in body, (
            "the step-up reads the device row through the lock-owning "
            "helper (the three clobberable writes serialise on the "
            "row lock — the file_return house pattern, the helper's "
            "select_for_update)"
        )
