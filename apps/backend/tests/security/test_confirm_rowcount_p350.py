"""P350 (the register's MFAA-04): ``confirm_enrollment`` honours the
``_record_success`` rowcount.

The verified defect: the login arm (``mfa_service.py:1132``) and the
step-up arm (``:1242``) both treat a ``False`` from the conditional
anti-replay UPDATE as the typed ``invalid_totp`` refusal (the P146/F-01c
treatment — the same TOTP code verified concurrently, OUR update lost),
but ``confirm_enrollment`` (``:845``) called it bare — a concurrent
writer pinning the same matched counter between the confirm's
locked read and its mutation block would arm the device and mint the
8 recovery codes anyway.

The P146 house pattern (``test_mfa_state_atomicity_p146.py``): a static
source gate on the conditional shape + a deterministic repro, never a
flaky thread test.
"""

from __future__ import annotations

import time
from pathlib import Path
from uuid import uuid4

import pytest
from django.test import TestCase

from apps.core.models import AppUser, TotpDevice, TotpRecoveryCode
from apps.core.services import mfa_service
from common.mfa_crypto import seal

MFA_SERVICE = Path(mfa_service.__file__)
AUTH_FIXTURE_PW = "p350-confirm-fixture-pass"

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(),
        email=email,
        full_name=f"P350 {email}",
        is_active=True,
    )
    user.set_password(AUTH_FIXTURE_PW)
    user.save()
    return user


def _pending_device(user: AppUser) -> tuple[TotpDevice, str]:
    """A PENDING enrollment with its plaintext secret (the begin seam's
    own shape)."""
    import pyotp

    secret = pyotp.random_base32()
    device = TotpDevice.objects.create(user=user, secret=seal(secret))
    return device, secret


def _next_step_code(secret: str) -> str:
    """A code from the NEXT timestep — the P149 anti-replay-safe shape."""
    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return str(pyotp.TOTP(secret).at(next_step))


class TestConfirmRowcountP350(TestCase):
    def test_the_confirm_honours_the_rowcount(self) -> None:
        """The P146 static source gate: the confirm's mutation block
        treats a losing conditional pin as the typed refusal — the
        login arm's own :1132 shape, mirrored at the confirm."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        body = source.split("def confirm_enrollment")[1].split("\ndef ")[0]
        assert "if not _record_success(device, matched):" in body, (
            "confirm_enrollment must honour _record_success's False (the "
            "conditional anti-replay pin losing the race) with the typed "
            "invalid_totp refusal — the login arm's own treatment; the "
            "bare call let a losing confirm arm the device and mint the "
            "8 recovery codes anyway (MFAA-04)"
        )

    def test_the_losing_confirm_refuses_and_nothing_lands(self) -> None:
        """The deterministic repro: a concurrent writer pins the same
        matched counter (the wrapper calls the REAL _record_success —
        the winner's effect — then reports the loss). The confirm must
        refuse typed, arm nothing, mint nothing."""
        from common.exceptions import ValidationError

        user = _user("p350-rowcount@t.sg")
        device, secret = _pending_device(user)
        code = _next_step_code(secret)

        real = mfa_service._record_success

        def concurrent_winner_then_loss(dev: TotpDevice, matched: int) -> bool:
            real(dev, matched)  # the concurrent writer's pin landed first
            return False  # OUR conditional update lost the race

        with pytest.raises(ValidationError) as excinfo, pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                mfa_service, "_record_success", concurrent_winner_then_loss
            )
            mfa_service.confirm_enrollment(user, code, AUTH_FIXTURE_PW)
        assert excinfo.value.code == "invalid_totp", (
            "the losing pin is the typed anti-replay refusal (the login "
            "arm's own word)"
        )

        device.refresh_from_db()
        assert device.confirmed_at is None, "nothing arms on a lost pin"
        assert TotpRecoveryCode.objects.filter(user=user).count() == 0, (
            "no recovery codes mint on a lost pin"
        )
