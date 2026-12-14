"""P209/SECURITY — the lock-cap operator unlock (R9-L2, the 2026-12-13
audit report 2's Low — the P208 forward register's standing row).

The audit's finding: the 10th wrong-code lock writes the 100-year
``DEVICE_LOCK_CAP_WINDOW`` (P194/M-3, made real at P202) and "no
support unlock path is documented" — an owner who lost the recovery
codes is locked out of the factor forever (the ladder's only exits
are a recovery code or a successful login; a cap-locked device
permits neither).

The fix is the audit's own named shape ("add an operator unlock"):
the NEW management command ``mfa_unlock_totp_device`` — the
``mfa_reseal_devices`` precedent's own contract:

- dry-run by default — ``--commit`` is the explicit write flag;
- ``--user <email-or-uuid>`` targets ONE account's live device row;
- the unlock clears ``locked_until`` / ``lock_count`` /
  ``failed_attempts`` (the ladder FULLY reset — the next wrong code
  starts at rung #1);
- the audit row lands through ``AuditEventLog.emit`` (action
  ``MFA_DEVICE_OPERATOR_UNLOCK`` — the operator unlock IS the
  auditable event);
- zero secret logging (counts + the user email only);
- the honest outcomes: no live device, a revoked device, an unknown
  user — each reported, never a silent exit;
- NO HTTP unlock surface (an attacker-reachable unlock endpoint is
  the opposite of the lock's purpose — the operator shell is the
  recovery channel the audit itself names).

This suite pins:

1. the dry-run default (a cap-locked device reports ``would unlock``
   and the row is UNTOUCHED);
2. ``--commit`` clears the lock triple;
3. the audit row lands with the action + the operator surface;
4. the unknown-user report (a nonzero exit — the typo'd email never
   silently no-ops);
5. the no-live-device honest report (a user with no confirmed
   device);
6. the revoked-device row is never resurrected (the honest
   no-live-device report names it; the row is untouched);
7. the post-unlock lock gate passes (the device answers a fresh
   verification again — the unlock is the RECOVERY, not just the
   reset).
"""

from __future__ import annotations

import io
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from django.core.management import call_command

if TYPE_CHECKING:
    from apps.core.models import AppUser, TotpDevice

pytestmark = pytest.mark.django_db


def _cap_locked_device(user: AppUser) -> TotpDevice:
    """A device row at the cap rung: locked_until 100 years out,
    lock_count 10 — the audit's exact posture."""
    from django.utils import timezone as dj_tz

    from apps.core.models import TotpDevice

    device, _ = TotpDevice.objects.get_or_create(
        user=user,
        defaults={"confirmed_at": dj_tz.now()},
    )
    TotpDevice.objects.filter(pk=device.pk).update(
        locked_until=dj_tz.now() + timedelta(days=365 * 100),
        lock_count=10,
        failed_attempts=0,
    )
    return TotpDevice.objects.get(pk=device.pk)


def test_dry_run_reports_and_touches_nothing(test_user: AppUser) -> None:
    device = _cap_locked_device(test_user)

    buf = io.StringIO()
    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        stdout=buf,
    )
    out = buf.getvalue()
    assert "would unlock" in out, out
    assert "DRY-RUN" in out, out

    device.refresh_from_db()
    assert device.locked_until is not None, "the dry run must not write"
    assert device.lock_count == 10, device.lock_count


def test_commit_clears_the_lock_triple(test_user: AppUser) -> None:
    device = _cap_locked_device(test_user)

    buf = io.StringIO()
    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        commit=True,
        stdout=buf,
    )
    out = buf.getvalue()
    assert "unlocked" in out, out
    assert "DRY-RUN" not in out, out

    device.refresh_from_db()
    assert device.locked_until is None, device.locked_until
    assert device.lock_count == 0, device.lock_count
    assert device.failed_attempts == 0, device.failed_attempts


def test_commit_lands_the_audit_row(test_user: AppUser) -> None:
    from apps.core.models import AuditEventLog

    _cap_locked_device(test_user)

    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        commit=True,
        stdout=io.StringIO(),
    )

    after = (
        AuditEventLog.objects.filter(action="MFA_DEVICE_OPERATOR_UNLOCK")
        .order_by("-id")
        .first()
    )
    assert after is not None, "the audit row must land"
    assert str(after.user_id) == str(test_user.id), after.user_id
    assert (after.new_data or {}).get("email") == test_user.email, (
        after.new_data
    )


def test_unknown_user_reports_and_exits_nonzero() -> None:
    from django.core.management.base import CommandError

    with pytest.raises(CommandError):
        call_command(
            "mfa_unlock_totp_device",
            user="nobody-p209@example.com",
            stdout=io.StringIO(),
        )


def test_no_live_device_reports_honestly(test_user: AppUser) -> None:
    buf = io.StringIO()
    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        stdout=buf,
    )
    out = buf.getvalue()
    assert "no live" in out, out


def test_revoked_device_reports_honestly_and_touches_nothing(
    test_user: AppUser,
) -> None:
    """A revoked row is never resurrected: the honest no-live-device
    report (exit 0 — nothing to unlock IS a valid state) names the
    revoked row, and the revoked row is untouched."""
    from django.utils import timezone as dj_tz

    from apps.core.models import TotpDevice

    device = _cap_locked_device(test_user)
    TotpDevice.objects.filter(pk=device.pk).update(
        revoked_at=dj_tz.now(),
    )

    buf = io.StringIO()
    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        commit=True,
        stdout=buf,
    )
    out = buf.getvalue()
    assert "no live device" in out, out
    assert "revoked" in out, out

    device.refresh_from_db()
    assert device.locked_until is not None, "the revoked row is untouched"
    assert device.revoked_at is not None, device.revoked_at


def test_post_unlock_the_gate_passes(test_user: AppUser) -> None:
    """The unlock is the RECOVERY: the lock gate no longer refuses a
    fresh verification (a cap-locked row raises the typed refusal; the
    unlocked row passes the gate — the audit's own availability
    trade-off closed)."""
    from apps.core.services import mfa_service

    device = _cap_locked_device(test_user)

    # the cap posture: the gate REFUSES (the control leg of this row)
    with pytest.raises(Exception) as locked_refusal:
        mfa_service._gate_locked(device)  # noqa: SLF001 — the gate's own module
    assert "locked" in str(locked_refusal.value).lower()

    call_command(
        "mfa_unlock_totp_device",
        user=test_user.email,
        commit=True,
        stdout=io.StringIO(),
    )

    device.refresh_from_db()
    # the unlocked posture: the gate passes — the call itself IS the
    # assertion (a locked row raises the typed refusal right here; a
    # clean return is the pass leg — the gate returns None by design)
    mfa_service._gate_locked(device)  # noqa: SLF001 — the gate's own module
