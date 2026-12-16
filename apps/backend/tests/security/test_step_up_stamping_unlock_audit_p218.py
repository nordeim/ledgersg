"""
P218 (reports 4 + 1's L01 twins; report 4's L03) — the step-up
scope-stamping completion + the operator-unlock audit atomicity.

The audits' findings (both "Verified at source"):

* LSG-L01 — ``STEP_UP_STAMPED_SCOPES`` holds only {filing, role_grants};
  the other ten registered scopes accept ANY fresh same-session window
  (one ordinary ceremony opens the disarm / passkey removal / org
  deactivation / GST payment within the TTL — the cross-walk the reports
  demonstrate). Fix: stamp the FULL registry (the audit's own "at
  minimum" list widened to the house doctrine's whole-registry form —
  a half-stamped registry leaves the same class open between the lesser
  scopes).
* LSG-L03 — the operator-unlock's device reset + audit row are not
  atomic and the emit is fail-open (a real unlock can commit without
  its audit row). Fix: one transaction + the critical (fail-closed)
  emit — the P126 contract the membership mutations already ride.

The gate rows:

1. the stamping matrix — a window stamped for X satisfies X and
   REFUSES every other scope; a NULL-scope (unstamped) window refuses
   every scope (the P202 doctrine extended to the whole registry).
2. the registry-equality pin — ``STEP_UP_STAMPED_SCOPES ==
   STEP_UP_SCOPES`` (a future scope joins BOTH frozensets or the gate
   fails; drift can never silently ungat a seam).
3. the unlock-atomicity family — the unlock + the audit row land
   together; an audit-writer failure rolls the UNLOCK back; the emit
   carries ``critical=True``; the dry-run default stays dry.
"""

from __future__ import annotations

import pytest

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
_SID = "sid-p218-session"


# ---------------------------------------------------------------------------
# the helpers
# ---------------------------------------------------------------------------


def _enabled_device(user: AppUser) -> str:
    """The full enrollment + activation through the service seam."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    import pyotp

    code = pyotp.TOTP(secret).now()
    mfa_service.confirm_enrollment(user, code, _OLD_PW)["recovery_codes"]
    return secret


def _totp_code(secret: str) -> str:
    """A code from the NEXT timestep (the anti-replay counter makes the
    current step's code single-use; the enrollment consumed it)."""
    import time

    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return pyotp.TOTP(secret).at(next_step)


def _stamp_scope(user: AppUser, scope: str | None, sid: str = _SID) -> None:
    """The pre-change migration shape: a direct row write of the
    lineage pair + the scope (the P202 test convention's own helper)."""
    from django.utils import timezone as dj_tz

    AppUser.objects.filter(pk=user.pk).update(
        mfa_step_up_at=dj_tz.now(),
        mfa_step_up_sid=sid,
        **({"mfa_step_up_scope": scope} if scope is not None else {}),
    )


def _demands_window(user: AppUser, scope: str) -> bool:
    """The gate probe: True when the seam demands a fresh window."""
    try:
        mfa_service.require_step_up(user.id, scope=scope, sid=_SID)
        return False
    except MfaStepUpRequired:
        return True


# the ten sensitive scopes the reports name + the two already stamped —
# the full registry (the 'session' ceremony scope is not a gate)
_ALL_SCOPES = (
    "filing",
    "gst_amend",
    "gst_payment",
    "payments",
    "exports",
    "role_grants",
    "mfa_deactivate",
    "passkey_removal",
    "org_deactivation",
    "gst_registration",
    "gst_settings",
    "bank_details",
)


# ---------------------------------------------------------------------------
# 1. the registry-equality pin (the drift gate)
# ---------------------------------------------------------------------------


class TestTheRegistryEqualityPinP218:
    def test_every_registered_scope_is_stamped(self) -> None:
        """L01's own fix pin: the stamped set == the registry (a future
        scope joins BOTH frozensets or this row fails — drift can never
        silently ungat a seam)."""
        assert mfa_service.STEP_UP_STAMPED_SCOPES == mfa_service.STEP_UP_SCOPES, (
            "the stamped set must equal the whole registry — the "
            f"unstamped remainder: "
            f"{sorted(mfa_service.STEP_UP_SCOPES - mfa_service.STEP_UP_STAMPED_SCOPES)}"
        )


# ---------------------------------------------------------------------------
# 2. the stamping matrix (the cross-scope refusal family)
# ---------------------------------------------------------------------------


class TestTheScopeStampingMatrixP218:
    def test_a_window_covers_only_its_own_scope(self, test_user: AppUser) -> None:
        """The matrix: a window stamped for X satisfies X and refuses
        EVERY other scope (RED on the P217 tree for the ten unstamped:
        they accept any fresh window today)."""
        _enabled_device(test_user)
        for stamped in _ALL_SCOPES:
            _stamp_scope(test_user, stamped)
            # its own scope passes
            assert not _demands_window(test_user, stamped), (
                f"a window stamped for {stamped!r} must satisfy "
                f"{stamped!r}"
            )
            # every other scope refuses
            for other in _ALL_SCOPES:
                if other == stamped:
                    continue
                assert _demands_window(test_user, other), (
                    f"a window stamped for {stamped!r} must REFUSE "
                    f"{other!r} (the cross-scope walk the audits "
                    f"demonstrate — LSG-L01)"
                )

    def test_an_unstamped_window_covers_nothing(self, test_user: AppUser) -> None:
        """The NULL-scope row (a pre-change window, a ceremony without
        the param) refuses every scope — the P202 doctrine extended to
        the whole registry (an unstamped window is no window)."""
        _enabled_device(test_user)
        _stamp_scope(test_user, None)
        for scope in _ALL_SCOPES:
            assert _demands_window(test_user, scope), (
                f"a NULL-scope window must refuse {scope!r}"
            )

    def test_a_foreign_sid_never_passes(self, test_user: AppUser) -> None:
        """The lineage bound holds under the full stamp: a window
        stamped in ANOTHER session never satisfies any scope."""
        _enabled_device(test_user)
        _stamp_scope(test_user, "filing", sid="sid-foreign-p218")
        for scope in _ALL_SCOPES:
            assert _demands_window(test_user, scope), (
                f"a foreign-sid window must refuse {scope!r}"
            )


# ---------------------------------------------------------------------------
# 3. the real ceremony stamps its requested scope
# ---------------------------------------------------------------------------


class TestTheCeremonyStampsTheRequestedScopeP218:
    def test_step_up_records_the_scope_column(self, test_user: AppUser) -> None:
        """The real ``step_up`` seam writes the requested scope on the
        user row (the ceremony-side half of the contract: every
        production call site passes its own scope)."""
        secret = _enabled_device(test_user)
        mfa_service.step_up(
            test_user, _totp_code(secret), sid=_SID, scope="gst_payment"
        )
        test_user.refresh_from_db()
        assert test_user.mfa_step_up_scope == "gst_payment"
        assert not _demands_window(test_user, "gst_payment")
        assert _demands_window(test_user, "filing")


# ---------------------------------------------------------------------------
# 4. the operator-unlock audit atomicity (LSG-L03)
# ---------------------------------------------------------------------------


def _locked_device(user: AppUser) -> TotpDevice:
    """A device row in the locked state (the unlock command's subject)."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    device = TotpDevice.objects.filter(user=user).first()
    assert device is not None, "the unlock subject needs an enrolled device"
    TotpDevice.objects.filter(pk=device.pk).update(
        locked_until=dj_tz.now() + timedelta(minutes=30),
        lock_count=5,
        failed_attempts=5,
    )
    device.refresh_from_db()
    return device


def _run_unlock(user: AppUser, commit: bool = True) -> None:
    """Invoke the management command the way the operator does."""
    from django.core.management import call_command

    call_command(
        "mfa_unlock_totp_device",
        user=user.email,
        **({"commit": True} if commit else {}),
    )


class TestTheOperatorUnlockAuditAtomicityP218:
    def test_unlock_and_audit_row_land_together(self, test_user: AppUser) -> None:
        """The happy path: the unlock + the audit row both land (the
        operator unlock IS the auditable event)."""
        from apps.core.models import AuditEventLog

        _enabled_device(test_user)
        device = _locked_device(test_user)
        _run_unlock(test_user, commit=True)
        device.refresh_from_db()
        assert device.locked_until is None
        assert device.lock_count == 0
        assert (
            AuditEventLog.objects.filter(
                new_data__contains={"surface": "management_command:mfa_unlock_totp_device"}
            ).count()
            == 1
        )

    def test_an_audit_failure_rolls_the_unlock_back(self, test_user: AppUser) -> None:
        """LSG-L03's own row: an audit-writer failure rolls the UNLOCK
        back (the device stays locked — the emit is critical + the
        block is atomic; a real unlock cannot commit without its audit
        row)."""
        from unittest.mock import patch

        from apps.core.models import AuditEventLog

        _enabled_device(test_user)
        device = _locked_device(test_user)
        with (
            patch.object(
                AuditEventLog,
                "emit",
                side_effect=RuntimeError("the audit writer is down (the p218 probe)"),
            ),
            pytest.raises(RuntimeError),
        ):
            _run_unlock(test_user, commit=True)
        device.refresh_from_db()
        assert device.locked_until is not None, (
            "the unlock must roll back when its audit row cannot land"
        )
        assert device.lock_count == 5

    def test_the_emit_call_is_critical(self) -> None:
        """The source-level pin: the command's emit carries
        ``critical=True`` (the P126 contract the membership mutations
        ride — the unlock joins them)."""
        import inspect

        source = inspect.getsource(
            __import__(
                "apps.core.management.commands.mfa_unlock_totp_device",
                fromlist=["x"],
            )
        )
        assert "critical=True" in source, (
            "the unlock's audit emission must ride the critical "
            "(fail-closed) path — LSG-L03"
        )

    def test_the_dry_run_default_stays_dry(self, test_user: AppUser) -> None:
        """The standing contract (the command's own dry-run default): no
        ``--commit``, no unlock, no audit row."""
        from apps.core.models import AuditEventLog

        _enabled_device(test_user)
        device = _locked_device(test_user)
        _run_unlock(test_user, commit=False)
        device.refresh_from_db()
        assert device.locked_until is not None
        assert (
            AuditEventLog.objects.filter(
                new_data__contains={"surface": "management_command:mfa_unlock_totp_device"}
            ).count()
            == 0
        )
