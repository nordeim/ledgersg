"""P179 / Leg H (audit report 1's AUD-03, the reachable half — the
device lock blocks the designed recovery-code escape hatch):

``verify_login_code`` ran ``_gate_locked`` BEFORE the recovery-code
fallback, so while the device was locked (5 wrong TOTP codes → 15
minutes) even a VALID recovery code was refused. An attacker who
knows the password can keep the victim out of their own account
indefinitely (5 wrong codes every 15 minutes, inside the per-user
rate limit) — and the recovery codes, the designed escape hatch for
exactly this lock, are blocked by the lock itself. The audit's
recommended remedy (option b): let the NEW-shape (128-bit, 32-hex)
recovery codes through the device lock — that space is unguessable,
so the lock's brute-force protection (which exists for the 6-digit
TOTP space) stays intact while the legitimate holder keeps their
escape hatch. The legacy 10-char codes stay locked out.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from tests.security.test_webauthn_p139 import _OLD_PW, LOGIN

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

DEVICE_LOCKOUT_THRESHOLD = 5


def _recovery_codes(user) -> list[str]:
    """The confirm mint's raw codes (the P145 128-bit shape)."""
    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    import pyotp

    return mfa_service.confirm_enrollment(
        user, pyotp.TOTP(secret).now(), _OLD_PW
    )["recovery_codes"]


def _lock_the_device(user) -> None:
    """Five wrong TOTP codes → the device lock (the P101 shape)."""
    from apps.core.services import mfa_service
    from common.exceptions import ValidationError

    for _ in range(DEVICE_LOCKOUT_THRESHOLD):
        with pytest.raises(ValidationError):
            mfa_service.verify_login_code(user, "000000")


class TestTheRecoveryUnderLockP179:
    def test_a_locked_device_still_honours_a_recovery_code(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """RED at base: the locked device + a valid NEW-shape recovery
        code authenticates (the escape hatch stays reachable under the
        lock — the 32-hex space is unguessable)."""
        codes = _recovery_codes(test_user)
        _lock_the_device(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": codes[0],
            },
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, (
            f"the locked device refused the recovery code: {response.data}"
        )
        assert "access" in response.data.get("tokens", {}), (
            "the escape hatch mints the session"
        )

    def test_the_recovery_code_consumes_under_the_lock(self, api_client, test_user) -> None:
        """The single-use semantics hold under the lock too (the
        conditional consume is the same row)."""
        codes = _recovery_codes(test_user)
        _lock_the_device(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": codes[0],
            },
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        # the code is spent — a second presentation is a wrong code
        response2 = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": codes[0],
            },
            format="json",
        )
        assert response2.status_code == status.HTTP_401_UNAUTHORIZED

    def test_a_wrong_recovery_code_under_the_lock_still_refuses(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The lock's own protection stays: a WRONG code under the lock
        is the typed mfa_locked refusal (the 6-digit TOTP space stays
        guarded; the unguessable 32-hex space is the only bypass)."""
        _recovery_codes(test_user)
        _lock_the_device(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "000000",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "mfa_locked"

    def test_the_step_up_arm_stays_locked(self, api_client, test_user) -> None:
        """The step-up arm keeps the full lock (the audit's own scope:
        the escape hatch is the LOGIN gate's remedy — the step-up
        ceremony stays serialised on the device's lock)."""
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        _recovery_codes(test_user)
        _lock_the_device(test_user)
        with pytest.raises(ValidationError) as err:
            mfa_service.step_up(test_user, "000000", sid="sid-179")
        assert err.value.code == "mfa_locked"
