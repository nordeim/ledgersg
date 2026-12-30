"""P334 / Waves D2 + D3 — the MFA lifecycle's two rung-free gaps
(report 4's L-06 members, standing since P330).

D2 — the pending-enrolment TTL. ``begin_enrollment`` creates a pending
``TotpDevice`` row and ``confirm_enrollment`` accepted ANY live
unconfirmed row with no age bound — an abandoned enrolment reported
``pending: True`` forever (and the P150 enrolment-gate remedy kept
pointing at it). Measured RED on the P333 tree: a device created 11
minutes earlier still confirmed and minted codes. Fix: a pending row
older than ``ENROLMENT_PENDING_MINUTES`` (10) is revoked on confirm
with the typed ``enrolment_expired`` — the caller starts again.

D3 — ``recovery_codes_remaining``. ``status()`` returned two booleans;
a user who burned codes had no way to see how many were left (the
one-time reveal shows the full set once). Fix: the additive count of
unused, unrevoked codes on the live device (0 when none).
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import TotpDevice, TotpRecoveryCode
from apps.core.services import mfa_service
from common.exceptions import ValidationError
from tests.security.test_mfa_totp_p136 import _totp_for

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

PASSWORD = "testpassword123"


def _pending(user: AppUser) -> str:
    return mfa_service.begin_enrollment(user, PASSWORD)["secret"]


def _age_pending(user: AppUser, *, minutes: int) -> None:
    TotpDevice.objects.filter(user=user, revoked_at=None, confirmed_at=None).update(
        created_at=timezone.now() - timedelta(minutes=minutes)
    )


class TestThePendingEnrolmentExpires:
    def test_d2a_a_pending_enrolment_older_than_the_window_is_revoked(
        self, test_user: AppUser
    ) -> None:
        """THE row: 11 minutes old → the typed ``enrolment_expired``,
        the row revoked, no codes minted, still not enabled."""
        secret = _pending(test_user)
        _age_pending(test_user, minutes=11)
        code = _totp_for(secret).now()
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.confirm_enrollment(test_user, code, PASSWORD)
        assert getattr(excinfo.value, "code", None) == "enrolment_expired"
        test_user.refresh_from_db()
        assert not TotpDevice.objects.filter(
            user=test_user, revoked_at=None
        ).exists(), "the stale pending row is revoked"
        assert not TotpRecoveryCode.objects.filter(user=test_user).exists()
        assert mfa_service.status(test_user) == {
            "enabled": False,
            "pending": False,
            "recovery_codes_remaining": 0,
        }

    def test_d2b_a_fresh_pending_enrolment_still_confirms(
        self, test_user: AppUser
    ) -> None:
        """The positive control: inside the window the journey is
        byte-identical (codes minted, enabled)."""
        secret = _pending(test_user)
        _age_pending(test_user, minutes=9)
        code = _totp_for(secret).now()
        out = mfa_service.confirm_enrollment(test_user, code, PASSWORD)
        assert len(out["recovery_codes"]) == 8
        assert mfa_service.status(test_user)["enabled"] is True

    def test_d2c_the_stale_pending_row_no_longer_reports_pending(
        self, test_user: AppUser
    ) -> None:
        """The status surface is honest on its own — a stale pending
        row reads ``pending: False`` BEFORE any confirm attempt (the
        enrolment-gate remedy can start afresh), and still after the
        refusal."""
        secret = _pending(test_user)
        _age_pending(test_user, minutes=11)
        assert mfa_service.status(test_user)["pending"] is False
        with pytest.raises(ValidationError):
            mfa_service.confirm_enrollment(test_user, _totp_for(secret).now(), PASSWORD)
        assert mfa_service.status(test_user)["pending"] is False


class TestRecoveryCodesRemaining:
    def test_d3a_an_enabled_user_sees_the_full_count(
        self, test_user: AppUser
    ) -> None:
        secret = _pending(test_user)
        mfa_service.confirm_enrollment(
            test_user, _totp_for(secret).now(), PASSWORD
        )
        assert mfa_service.status(test_user)["recovery_codes_remaining"] == 8

    def test_d3b_a_burned_code_decrements_the_count(
        self, test_user: AppUser
    ) -> None:
        secret = _pending(test_user)
        codes = mfa_service.confirm_enrollment(
            test_user, _totp_for(secret).now(), PASSWORD
        )["recovery_codes"]
        # consume one through the login-ceremony lane (the P136 contract)
        mfa_service.verify_login_code(test_user, codes[0])
        assert mfa_service.status(test_user)["recovery_codes_remaining"] == 7

    def test_d3c_a_user_without_mfa_reads_zero(self, test_user: AppUser) -> None:
        status = mfa_service.status(test_user)
        assert status == {
            "enabled": False,
            "pending": False,
            "recovery_codes_remaining": 0,
        }
