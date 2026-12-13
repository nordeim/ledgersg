"""P202 / Leg B — the lock-ladder's atomic rung + the REAL cap (report
4's N-4 + report 7's race residue, the P201 forward register's rows).

Two findings, confirmed at source at ``b60430b3``:

* **The race residue** (report 7, Reasoned): ``_record_wrong_code``
  picks the escalation window off a SEPARATE ``values_list`` read
  evaluated inside the ``update()`` args — two concurrent crossings
  can both read the same pre-update ``lock_count`` and pick the same
  rung (a window one rung short; the pre-P146 increment class's own
  mirror). The webauthn twin (``_charge_required_probe``) carries the
  same shape per-row.
* **The copy-only cap** (report 4's N-4): at ``lock_count >=
  DEVICE_LOCK_CAP`` only the MESSAGE changes — the cap copy has
  promised "the device lock no longer self-clears … use a recovery
  code to sign in" since P194, but the lock still self-clears after
  24 h. The promise becomes TRUE enforcement: the TOTP arm's 10th
  lock lands ``DEVICE_LOCK_CAP_WINDOW`` (never self-clears — the
  recovery-code path stays the ONLY exit, the ladder reset it
  already is). The PASSKEY arm KEEPS the 24-hour wait at its cap —
  a passkey-only account carries no recovery codes; hard-locking it
  would brick the account (the asymmetry IS the design).

The fix: the rung pick moves INTO the conditional UPDATE as a
``Case()`` on the row's own pre-update ``lock_count`` (one statement,
atomic per-row — PostgreSQL serialises same-row UPDATEs); the shared
parametrised builder lives beside the constants it reads (the TOTP
arm passes the cap window, the passkey arm the rung-3 wait).

The contract this file pins (the P146 module's own conventions — the
static source gate + the honest serial repro, never a flaky thread
test):

- **The static shape**: both arms' lock UPDATEs carry the in-UPDATE
  ``Case()`` rung pick and NO separate ``lock_count`` read.
- **The rung semantics**: the window derives from the ROW's own
  pre-update ``lock_count`` — 15 min / 60 min / 24 h off the row.
- **The real cap**: the TOTP arm's 10th lock lands the cap window
  (never self-clears); the cap copy names the recovery-code escape
  WITHOUT the minutes (a 100-year window's minutes are nonsense).
- **The ordinary copy**: below the cap the minutes stay.
- **The exits hold**: a successful code and the recovery-code path
  still clear a cap-state lock (the ladder reset).
- **The asymmetry**: the passkey arm's cap rung stays the 24-hour
  wait.
"""

from __future__ import annotations

import time
import uuid
from datetime import timedelta
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

MFA_SERVICE = Path(mfa_service.__file__)
WEBAUTHN_SERVICE = Path(
    __import__("apps.core.services.webauthn_service", fromlist=["x"]).__file__
)

_OLD_PW = "testpassword123"
# the Now()-vs-timezone.now() skew allowance (a DB clock vs an app
# clock — irrelevant at ladder scale, generous at assert scale)
_SLOP = timedelta(minutes=2)


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P202 {email}", is_active=True
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _cross(device: TotpDevice) -> TotpDevice:
    """ONE wrong-code crossing at the threshold (the counter consumes
    on lock — the P101 shape): prime the failed counter, fire the
    accounting, re-read."""
    TotpDevice.objects.filter(pk=device.pk).update(
        failed_attempts=mfa_service.DEVICE_LOCKOUT_THRESHOLD
    )
    mfa_service._record_wrong_code(TotpDevice.objects.get(pk=device.pk))
    return TotpDevice.objects.get(pk=device.pk)


def _row(device: TotpDevice) -> TotpDevice:
    return TotpDevice.objects.get(pk=device.pk)


# ---------------------------------------------------------------------------
# 1. the static shape (RED first — the P146/L-09 source-gate precedent)
# ---------------------------------------------------------------------------


class TestTheAtomicRungShapeP202:
    def test_the_totp_rung_pick_lives_inside_the_update(self) -> None:
        """The race residue's structural closure: the window derives
        from the row's own pre-update ``lock_count`` INSIDE the single
        conditional UPDATE (the shared ``_ladder_window_case`` builder)
        — the separate ``values_list`` read (the two-concurrent-
        crossings race report 7 named) is gone."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _record_wrong_code")[1].split("\ndef ")[0]
        assert "_ladder_window_case(DEVICE_LOCK_CAP_WINDOW)" in body, (
            "the rung pick is the in-UPDATE shared builder — the window "
            "derives from the row's own lock_count (the separate-read "
            "race residue is closed)"
        )
        assert 'values_list("lock_count"' not in body, (
            "the separate lock_count read is GONE from the lock window "
            "computation — one statement, atomic per-row"
        )
        # the P146 shapes stay (the increment + the conditional lock)
        assert 'F("failed_attempts") + 1' in body
        assert 'F("lock_count") + 1' in body

    def test_the_webauthn_twin_mirrors(self) -> None:
        source = WEBAUTHN_SERVICE.read_text(encoding="utf-8")
        body = source.split("def _charge_required_probe")[1].split("\ndef ")[0]
        assert "_ladder_window_case(" in body, (
            "the passkey arm's per-row rung pick is the SAME shared "
            "in-UPDATE builder (the twin's mirror race is closed with it)"
        )
        # the asymmetry is visible in the source: the twin passes the
        # rung-3 WAIT, never the TOTP arm's never-clearing window
        assert "DEVICE_LOCK_CAP_WINDOW" not in body
        assert 'values_list("lock_count"' not in body, (
            "the separate pre-read is GONE from the twin's loop"
        )

    def test_the_cap_window_constant_exists(self) -> None:
        """The cap window is a NAMED constant — never a magic number
        buried in the CASE (the anti-slop doctrine)."""
        window = mfa_service.DEVICE_LOCK_CAP_WINDOW
        assert window >= timedelta(days=50 * 365), (
            "the cap window never self-clears on any operational timescale"
        )


# ---------------------------------------------------------------------------
# 2. the rung semantics (the window derives from the ROW's own value)
# ---------------------------------------------------------------------------


class TestTheRungSemanticsP202:
    def test_the_first_lock_is_fifteen_minutes(self) -> None:
        user = _user("rung-1@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(), lock_count=0
        )
        fresh = _cross(device)
        assert fresh.lock_count == 1, "the first crossing"
        assert fresh.locked_until is not None
        delta = fresh.locked_until - timezone.now()
        assert timedelta(minutes=15) - _SLOP <= delta <= timedelta(minutes=15) + _SLOP

    def test_the_second_rung_is_one_hour(self) -> None:
        user = _user("rung-2@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(), lock_count=1
        )
        fresh = _cross(device)
        assert fresh.lock_count == 2
        delta = fresh.locked_until - timezone.now()
        assert timedelta(minutes=60) - _SLOP <= delta <= timedelta(minutes=60) + _SLOP

    def test_the_third_rung_is_the_twenty_four_hour_cap(self) -> None:
        user = _user("rung-3@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(), lock_count=2
        )
        fresh = _cross(device)
        assert fresh.lock_count == 3
        delta = fresh.locked_until - timezone.now()
        assert timedelta(minutes=1440) - _SLOP <= delta <= timedelta(minutes=1440) + _SLOP

    def test_the_tenth_lock_never_self_clears(self) -> None:
        """THE cap enforcement (N-4's copy becomes true): the 10th lock
        lands the cap window — the recovery-code path stays the ONLY
        exit."""
        user = _user("cap@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(),
            lock_count=mfa_service.DEVICE_LOCK_CAP - 1,
        )
        fresh = _cross(device)
        assert fresh.lock_count == mfa_service.DEVICE_LOCK_CAP
        delta = fresh.locked_until - timezone.now()
        assert delta >= timedelta(days=50 * 365), (
            "the cap window never self-clears (a ~100-year window; the "
            "copy's promise since P194 is now TRUE enforcement)"
        )


# ---------------------------------------------------------------------------
# 3. the copy (the cap names the escape, never the nonsense minutes)
# ---------------------------------------------------------------------------


class TestTheCapCopyP202:
    def _cap_device(self, email: str) -> TotpDevice:
        user = _user(email)
        return TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(),
            lock_count=mfa_service.DEVICE_LOCK_CAP,
            locked_until=timezone.now() + timedelta(days=365 * 100),
        )

    def test_the_cap_copy_names_the_escape_without_minutes(self) -> None:
        device = self._cap_device("copy-cap@p202.test")
        with pytest.raises(ValidationError) as exc:
            mfa_service._gate_locked(device)
        assert exc.value.code == "mfa_locked"
        assert "recovery code" in exc.value.message, (
            "the cap copy names the recovery-code escape (the only exit)"
        )
        assert "minutes remain" not in exc.value.message, (
            "a never-clearing window's minutes are nonsense — the cap "
            "copy drops them"
        )

    def test_below_the_cap_the_minutes_stay(self) -> None:
        user = _user("copy-rung@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(),
            lock_count=3, locked_until=timezone.now() + timedelta(minutes=90),
        )
        with pytest.raises(ValidationError) as exc:
            mfa_service._gate_locked(device)
        assert exc.value.code == "mfa_locked"
        assert "minutes" in exc.value.message, (
            "the ordinary rungs keep the wait copy"
        )


# ---------------------------------------------------------------------------
# 4. the exits hold (the ladder reset survives the cap)
# ---------------------------------------------------------------------------


class TestTheExitsHoldP202:
    def test_a_successful_code_clears_a_cap_state_lock(self) -> None:
        """The NIST consecutive-failure doctrine: a success ends the
        run — the whole ladder, the cap state included."""
        user = _user("exit-success@p202.test")
        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(),
            lock_count=mfa_service.DEVICE_LOCK_CAP,
            locked_until=timezone.now() + timedelta(days=365 * 100),
        )
        assert mfa_service._record_success(device, matched=int(time.time() // 30))
        fresh = _row(device)
        assert fresh.lock_count == 0
        assert fresh.locked_until is None

    def test_the_recovery_code_path_clears_a_cap_state_lock(self) -> None:
        """The cap copy's promised exit: the recovery-code consumption
        resets the whole ladder (the _consume_recovery_code
        precedent) — the ONLY self-service exit from the cap."""
        import hashlib

        code = "p202recoveryexitcode"
        digest = hashlib.sha256(code.encode("ascii")).hexdigest()
        user = _user("exit-recovery@p202.test")
        from apps.core.models import TotpRecoveryCode

        device = TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now(),
            lock_count=mfa_service.DEVICE_LOCK_CAP,
            locked_until=timezone.now() + timedelta(days=365 * 100),
        )
        TotpRecoveryCode.objects.create(device=device, user=user, code_hash=digest)
        assert mfa_service._consume_recovery_code(user, code)
        fresh = (
            TotpDevice.objects.filter(user=user, revoked_at=None).first()
        )
        assert fresh is not None
        assert fresh.lock_count == 0
        assert fresh.locked_until is None


# ---------------------------------------------------------------------------
# 5. the asymmetry (the passkey arm KEEPS the wait at its cap)
# ---------------------------------------------------------------------------


class TestThePasskeyAsymmetryP202:
    def test_the_passkey_cap_rung_stays_the_day_wait(self) -> None:
        """The honest difference: a passkey-only account carries no
        recovery codes — hard-locking it would brick the account. The
        passkey arm's cap rung stays the 24-hour wait (the copy's own
        contract)."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service

        user = _user("passkey-cap@p202.test")
        WebauthnCredential.objects.create(
            user=user,
            credential_id="p202-cap-cred",
            public_key="k",
            sign_count=0,
            lock_count=mfa_service.DEVICE_LOCK_CAP - 1,
            failed_attempts=webauthn_service._PROBE_LOCKOUT_THRESHOLD,
        )
        webauthn_service._charge_required_probe(user)
        fresh = WebauthnCredential.objects.filter(user=user).first()
        assert fresh is not None and fresh.locked_until is not None
        delta = fresh.locked_until - timezone.now()
        assert timedelta(minutes=1440) - _SLOP <= delta <= timedelta(minutes=1440) + _SLOP, (
            "the passkey arm's cap rung stays the 24-hour wait — never "
            "the TOTP arm's never-clearing window"
        )
        assert delta < timedelta(days=50 * 365), (
            "the passkey arm is NEVER hard-locked (no recovery-code exit)"
        )
