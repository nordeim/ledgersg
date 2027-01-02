"""P350 (the register's MFAA-01): the serving postures refuse an
un-peppered recovery-code mint at RUNTIME.

The verified defect: ``_recovery_digest`` mints the plain sha256 when
``MFA_RECOVERY_PEPPER`` is empty, and the E100 boot gate refuses only
*rows-present + no-pepper* at the NEXT ``check --database`` — so the
FIRST mint in an un-peppered serving deployment was the window (no
rows → a clean boot → un-peppered rows handed to the user → the next
boot refuses; the auditor: "an un-peppered recovery-code mint is
accepted at runtime; only the next boot gate refuses it").

The P350 contract — a PROFILE-POSTURE refusal, never a dev one:
- ``MFA_RECOVERY_PEPPER_REQUIRED`` is a settings literal: ``False`` in
  base (the documented dev/testing throwaway posture — the z-sandbox
  mirror's own empty default, per the P254 record's "no mirror knob
  change"), ``True`` in production + service (never env-driven —
  turning the protection off is not an operator choice);
- with REQUIRED and no pepper, BOTH mint sites (the confirm's arming
  mint and the regeneration mint) refuse TYPED before anything lands;
- the dev posture (REQUIRED=False, no pepper) keeps minting the plain
  rows byte-identical; the peppered serving posture mints normally.
"""

from __future__ import annotations

import time
from uuid import uuid4

import pytest
from django.test import TestCase, override_settings

from apps.core.models import AppUser, TotpDevice, TotpRecoveryCode
from apps.core.services import mfa_service
from common.mfa_crypto import seal

AUTH_FIXTURE_PW = "p350-pepper-fixture-pass"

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


def _enabled_device(user: AppUser) -> tuple[TotpDevice, str]:
    """A CONFIRMED device (the regeneration path's precondition)."""
    import pyotp
    from django.utils import timezone

    secret = pyotp.random_base32()
    device = TotpDevice.objects.create(
        user=user, secret=seal(secret), confirmed_at=timezone.now()
    )
    return device, secret


def _next_step_code(secret: str) -> str:
    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return str(pyotp.TOTP(secret).at(next_step))


class TestRecoveryMintPepperGateP350(TestCase):
    def test_the_confirm_refuses_un_peppered_in_the_serving_posture(
        self,
    ) -> None:
        """REQUIRED + no pepper: the arming mint refuses TYPED before
        anything lands — no codes, no confirm stamp (the E100 window's
        runtime half closed)."""
        from common.exceptions import ValidationError

        user = _user("p350-pepper-confirm@t.sg")
        device, secret = _pending(user)

        with override_settings(
            MFA_RECOVERY_PEPPER="", MFA_RECOVERY_PEPPER_REQUIRED=True
        ), pytest.raises(ValidationError) as excinfo:
            mfa_service.confirm_enrollment(
                user, _next_step_code(secret), AUTH_FIXTURE_PW
            )
        assert excinfo.value.code == "mfa_recovery_pepper_required", (
            "the un-peppered serving-posture mint is the typed "
            "configuration refusal (MFAA-01's runtime half)"
        )
        device.refresh_from_db()
        assert device.confirmed_at is None, "nothing arms on the refusal"
        assert TotpRecoveryCode.objects.filter(user=user).count() == 0, (
            "no un-peppered rows land (the E100 next-boot window never opens)"
        )

    def test_the_regeneration_refuses_un_peppered_in_the_serving_posture(
        self,
    ) -> None:
        from common.exceptions import ValidationError

        user = _user("p350-pepper-regen@t.sg")
        _enabled_device(user)
        # the step-up window for the recovery_codes scope (the
        # regeneration's precondition — no password arg, keyword-only sid)
        from django.utils import timezone

        AppUser.objects.filter(pk=user.pk).update(
            mfa_step_up_at=timezone.now(),
            mfa_step_up_sid="p350-test-sid",
            mfa_step_up_scope="recovery_codes",
        )

        with override_settings(
            MFA_RECOVERY_PEPPER="", MFA_RECOVERY_PEPPER_REQUIRED=True
        ), pytest.raises(ValidationError) as excinfo:
            mfa_service.regenerate_recovery_codes(user, sid="p350-test-sid")
        assert excinfo.value.code == "mfa_recovery_pepper_required"
        assert TotpRecoveryCode.objects.filter(user=user).count() == 0

    def test_the_dev_posture_still_mints_plain(self) -> None:
        """REQUIRED=False + no pepper: the documented dev/testing
        throwaway posture — byte-identical plain rows (the z-sandbox
        mirror's own empty default; the P254 record's no-mirror-change)."""
        user = _user("p350-pepper-dev@t.sg")
        _pending(user)
        with override_settings(
            MFA_RECOVERY_PEPPER="", MFA_RECOVERY_PEPPER_REQUIRED=False
        ):
            codes = mfa_service.confirm_enrollment(
                user, *_confirm_args(user)
            )["recovery_codes"]
        assert len(codes) == 8
        import hashlib

        minted = TotpRecoveryCode.objects.filter(user=user, revoked_at=None)
        assert minted.count() == 8
        # the honest form check (a SET compare — the UUID pk's
        # order_by("id") is NOT the insertion order): every minted
        # digest equals the plain sha256 of some raw code, and every
        # raw code's plain digest is present (the dev posture's
        # contract — byte-identical with the pre-P350 mint)
        expected = {hashlib.sha256(c.encode("ascii")).hexdigest() for c in codes}
        assert {row.code_hash for row in minted} == expected, (
            "the un-peppered dev mint keeps the plain shape"
        )

    def test_the_peppered_serving_posture_mints_normally(self) -> None:
        user = _user("p350-pepper-ok@t.sg")
        _pending(user)
        with override_settings(
            MFA_RECOVERY_PEPPER="x" * 40, MFA_RECOVERY_PEPPER_REQUIRED=True
        ):
            codes = mfa_service.confirm_enrollment(
                user, *_confirm_args(user)
            )["recovery_codes"]
        assert len(codes) == 8
        assert TotpRecoveryCode.objects.filter(user=user).count() == 8


def _pending(user: AppUser) -> tuple[TotpDevice, str]:
    import pyotp

    secret = pyotp.random_base32()
    device = TotpDevice.objects.create(user=user, secret=seal(secret))
    return device, secret


def _confirm_args(user: AppUser) -> tuple[str, str]:  # noqa: F811 — the module tail's shared helper
    """The pending device's (code, password) — the confirm's own args."""
    device = TotpDevice.objects.get(user=user, revoked_at=None)
    from common.mfa_crypto import unseal

    return _next_step_code(unseal(device.secret)), AUTH_FIXTURE_PW
