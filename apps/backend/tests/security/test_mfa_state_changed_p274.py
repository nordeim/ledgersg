"""P274 — the MFA login gate fails CLOSED when the confirmed device
vanishes mid-flight (the four reports' convergent finding:
R2-LSG26-M02 / R5-R16-M04 / R6-LSG27-M02 / R8-AUD-M03).

**The finding (validated at source):** ``verify_login_code``
(mfa_service.py:904-910) answered a vanished confirmed device with
``return`` — a password-verified login racing a concurrent factor
deactivation completed SINGLE-FACTOR. The login gate
(auth_service.py:278-293) reads the confirmed device FIRST and calls
the verify only when one existed, so a ``None`` inside the verify is
ALWAYS the mid-flight change — the typed ``mfa_state_changed``
refusal (fail closed, a fresh login required) is the honest answer.
"""

from __future__ import annotations

from typing import Any

import pytest

from apps.core.models import TotpDevice
from apps.core.services import mfa_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _armed(test_user: Any) -> str:
    secret = mfa_service.begin_enrollment(test_user, _OLD_PW)["secret"]
    import pyotp

    code = pyotp.TOTP(secret).now()
    mfa_service.confirm_enrollment(test_user, code, _OLD_PW)
    return secret


class TestMidFlightStateChangeP274:
    def test_a_a_vanished_device_refuses_the_login(
        self, test_user: Any
    ) -> None:
        """The gate saw a confirmed device; the device vanished before
        the verify — the login is REFUSED with the typed
        ``mfa_state_changed`` (never a single-factor success)."""
        _armed(test_user)
        # the mid-flight deactivation: the confirmed device disappears
        TotpDevice.objects.filter(user=test_user).delete()
        with pytest.raises(ValidationError) as exc:
            mfa_service.verify_login_code(test_user, "123456")
        assert exc.value.code == "mfa_state_changed", (
            "P274 RED: a vanished confirmed device must fail CLOSED "
            f"(got {exc.value.code if hasattr(exc.value, 'code') else exc.value})"
        )

    def test_b_a_revoked_device_refuses_the_login(
        self, test_user: Any
    ) -> None:
        """The same race in its revoke shape (the device row survives
        but is revoked — the confirmed-device read answers None)."""
        _armed(test_user)
        from django.utils import timezone as dj_tz

        TotpDevice.objects.filter(user=test_user).update(revoked_at=dj_tz.now())
        with pytest.raises(ValidationError) as exc:
            mfa_service.verify_login_code(test_user, "123456")
        assert exc.value.code == "mfa_state_changed"

    def test_c_a_live_device_still_verifies_normally(
        self, test_user: Any
    ) -> None:
        """The control: a confirmed device with a FRESH code still
        verifies (the normal path is unchanged — the next timestep,
        since the enrolment's own confirm consumed the current one)."""
        import time

        import pyotp

        secret = _armed(test_user)
        next_step = (int(time.time() // 30) + 1) * 30
        mfa_service.verify_login_code(test_user, pyotp.TOTP(secret).at(next_step))

    def test_d_the_refusal_names_the_fresh_login(self, test_user: Any) -> None:
        """The message carries the operator's own instruction (start
        the login again) — never a bare 500."""
        _armed(test_user)
        TotpDevice.objects.filter(user=test_user).delete()
        with pytest.raises(ValidationError) as exc:
            mfa_service.verify_login_code(test_user, "123456")
        message = str(exc.value).lower()
        assert (
            "sign in again" in message
            or "login again" in message
            or "fresh" in message
        )
