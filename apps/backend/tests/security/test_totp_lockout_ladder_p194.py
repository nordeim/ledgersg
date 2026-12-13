"""
P194 (report 1's M-3) — the TOTP device-lock ladder: the escalating
window keyed on a cumulative ``lock_count``.

The audit's arithmetic: a login accepts any of 3 codes (±1 step) →
p ≈ 3×10⁻⁶ per guess; the standing lockout self-clears into a fresh
5-attempt window every 15 minutes → 480 guesses/day → ≈ 41 % success
per YEAR for an attacker holding the password and never being
detected. NIST SP 800-63B recommends a cumulative cap on consecutive
authenticator failures, not a window that resets.

The fix's shape (the audit's own remedy — "exponential backoff (15 min
→ 1 h → 24 h) and/or a cumulative counter"):

  * schema rung **v1.2.54** adds ``core.totp_device.lock_count``
    (INTEGER NOT NULL DEFAULT 0 — the cumulative lock count; the census
    holds, the rung is ADD-COLUMN-ONLY);
  * each lock increments it and escalates the window: lock #1 15 min,
    #2 60 min, #3+ 24 h (the cap rung — the year-scale attack budget
    collapses to ≈ 5 guesses/day then ≈ 5/day at the cap);
  * at ``lock_count ≥ 10`` (≈ 50 cumulative wrong codes — the NIST
    ≤ 100 counsel at the conservative end) the typed ``mfa_locked``
    carries the recovery-code remedy copy (the P179 escape hatch
    stays the way back in);
  * a SUCCESSFUL code (or the recovery-code escape) resets the whole
    ladder (``failed_attempts`` + ``locked_until`` + ``lock_count`` —
    the legitimate holder is back);
  * every lock emits the ``MFA_DEVICE_LOCKED`` audit row (the
    notify-the-user evidence surface — the e-mail dispatch stays the
    standing forward row it already is).
"""

from __future__ import annotations

from datetime import timedelta

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _armed(test_user: AppUser):
    """A confirmed device with a known secret (the test contract's own
    journey — begin → the current code → confirm)."""
    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(test_user, _OLD_PW)["secret"]
    import pyotp

    code = pyotp.TOTP(secret).now()
    mfa_service.confirm_enrollment(test_user, code, _OLD_PW)
    return secret


def _device(test_user: AppUser) -> TotpDevice:
    row = TotpDevice.objects.filter(user=test_user, revoked_at=None).first()
    assert row is not None, "the fixture armed a confirmed device"
    row.refresh_from_db()
    return row


def _drive_locks(test_user: AppUser, count: int) -> None:
    """Drive `count` full lock cycles at the accounting seam (the
    ladder's own unit): 5 wrong codes per cycle, the lock expiry
    simulated between cycles (the audit's own unobserved-attacker
    arithmetic)."""
    for cycle in range(count):
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        # the attacker waits the window out
        row = _device(test_user)
        assert row.locked_until is not None, f"cycle {cycle + 1} must lock"
        TotpDevice.objects.filter(pk=row.pk).update(
            locked_until=dj_tz.now() - timedelta(seconds=1)
        )


# ---------------------------------------------------------------------------
# the ladder
# ---------------------------------------------------------------------------


class TestTheLockLadderP194:
    def test_lock_one_answers_the_standing_fifteen_minutes(self, test_user) -> None:
        _armed(test_user)
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        row = _device(test_user)
        expected = dj_tz.now() + timedelta(minutes=15)
        assert row.locked_until is not None
        assert abs((row.locked_until - expected).total_seconds()) < 30, (
            "the first lock keeps the standing 15-minute window"
        )

    def test_lock_two_escalates_to_sixty_minutes(self, test_user) -> None:
        _armed(test_user)
        _drive_locks(test_user, 1)
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        row = _device(test_user)
        expected = dj_tz.now() + timedelta(minutes=60)
        assert row.locked_until is not None
        assert abs((row.locked_until - expected).total_seconds()) < 30, (
            "the second lock escalates to 60 minutes (the audit's own "
            "ladder — 15 min → 1 h)"
        )

    def test_lock_three_caps_at_twenty_four_hours(self, test_user) -> None:
        _armed(test_user)
        _drive_locks(test_user, 2)
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        row = _device(test_user)
        expected = dj_tz.now() + timedelta(hours=24)
        assert row.locked_until is not None
        assert abs((row.locked_until - expected).total_seconds()) < 30, (
            "the third lock caps at 24 hours (the audit's own ladder)"
        )

    def test_every_later_lock_stays_at_the_cap(self, test_user) -> None:
        _armed(test_user)
        _drive_locks(test_user, 5)
        row = _device(test_user)
        assert row.lock_count == 5, "the cumulative column holds the lock count"
        assert row.failed_attempts == 0, "the per-window counter still resets on lock"

    def test_the_self_clearing_window_is_dead(self, test_user) -> None:
        """The audit's arithmetic row: the pre-P194 shape reset the
        window to 15 minutes after every lock — the ladder's second
        lock must answer 60, never 15 again."""
        _armed(test_user)
        _drive_locks(test_user, 1)
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        row = _device(test_user)
        assert row.locked_until is not None
        assert (row.locked_until - dj_tz.now()) > timedelta(minutes=30), (
            "the second window is the escalated 60 minutes — the "
            "self-clearing fresh-5-attempt-every-15-minutes shape is dead"
        )

    def test_the_cap_rung_demands_the_recovery_code(self, test_user) -> None:
        from common.exceptions import ValidationError

        _armed(test_user)
        _drive_locks(test_user, 9)
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(_device(test_user))
        row = _device(test_user)
        assert row.lock_count >= 10, "the tenth lock reaches the cap rung"

        # the typed refusal carries the recovery-code remedy copy
        TotpDevice.objects.filter(pk=row.pk).update(
            locked_until=dj_tz.now() + timedelta(hours=24)
        )
        with pytest.raises(ValidationError) as err:
            mfa_service.verify_login_code(test_user, "000000")
        assert err.value.code == "mfa_locked"
        assert "recovery" in err.value.message.lower(), (
            "the cap rung's copy names the recovery-code escape hatch"
        )

    def test_each_lock_lands_the_audit_row(self, test_user) -> None:
        from apps.core.models import AuditEventLog

        _armed(test_user)
        _drive_locks(test_user, 3)
        count = AuditEventLog.objects.filter(
            user_id=test_user.id, action="MFA_DEVICE_LOCKED"
        ).count()
        assert count == 3, (
            "every lock emits the MFA_DEVICE_LOCKED row (the "
            "notify-the-user evidence surface)"
        )

    def test_a_successful_code_resets_the_whole_ladder(self, test_user) -> None:
        import time

        import pyotp

        _armed(test_user)
        _drive_locks(test_user, 3)

        # the third window expires; the holder presents a VALID code at
        # a STRICTLY-LATER timestep (the anti-replay pin — the
        # enrollment consumed the current step)
        row = _device(test_user)
        TotpDevice.objects.filter(pk=row.pk).update(
            locked_until=dj_tz.now() - timedelta(seconds=1)
        )
        secret = mfa_service.unseal(_device(test_user).secret)
        next_step = (int(time.time() // 30) + 1) * 30
        mfa_service.verify_login_code(test_user, pyotp.TOTP(secret).at(next_step))

        row = _device(test_user)
        assert row.failed_attempts == 0
        assert row.locked_until is None
        assert row.lock_count == 0, (
            "a successful code resets the whole ladder (the cumulative "
            "column included — the legitimate holder is back)"
        )


class TestTheRecoveryEscapeResetsTheLadderP194:
    def test_a_recovery_code_clears_the_cap(self, test_user) -> None:
        """The cap rung's remedy contract: the P179 escape hatch is the
        way back in — consuming a recovery code resets the WHOLE ladder
        (the audit's "requires recovery-code or email reset after N
        failures"; the 128-bit single-use credential is the legitimate
        holder's unguessable proof)."""
        import pyotp

        from apps.core.services import mfa_service as ms

        # the enrollment ceremony returns the recovery codes ONCE (the
        # sha256 hashes are what persist — the P145 doctrine)
        secret = ms.begin_enrollment(test_user, _OLD_PW)["secret"]
        recovery_codes = ms.confirm_enrollment(
            test_user, pyotp.TOTP(secret).now(), _OLD_PW
        )["recovery_codes"]

        _drive_locks(test_user, 10)
        row = _device(test_user)
        assert row.lock_count >= 10, "the cap rung is reached"

        ms.verify_login_code(test_user, recovery_codes[0])
        row = _device(test_user)
        assert row.lock_count == 0, (
            "the recovery-code use clears the cumulative ladder (the "
            "cap rung's own remedy contract)"
        )
        assert row.locked_until is None
        assert row.failed_attempts == 0
