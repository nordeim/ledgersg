"""P254 — the recovery-code pepper re-key (the REGISTERED hardening
half of report 4's LSG18-L06b; docs/REMEDIATION_PLAN_2026-12-18_P254.md).

Module A — the peppered digest seam: with ``MFA_RECOVERY_PEPPER`` set,
the mint writes HMAC-SHA-256 digests under the server pepper (the
audit's named remedy — a leaked ``code_hash`` column alone cannot be
brute-forced offline); the consume probes BOTH forms (the peppered
HMAC first, the plain sha256 as the legacy read) so pre-pepper rows
keep consuming through the migration window (the E097/E098 rotation
precedent). With no pepper the mint keeps the plain sha256 (the
dev/testing postures and every pre-existing test row byte-identical).

Module B — the production boot gate ``ledgersg.E100`` (the E098
mirror, the seventh registered check): a deployment holding
recovery-code rows with no pepper fails the production boot; a
too-weak pepper fails it too; no rows + no pepper is clean (MFA
unused — the platform runs). The dev/testing profiles keep the
documented throwaway defaults (the z_sandbox family stays IGNORED).
"""

from __future__ import annotations

import hashlib
import hmac as hmac_mod
import uuid
from datetime import UTC
from typing import TYPE_CHECKING

import pytest

from apps.core.models import AppUser, TotpRecoveryCode
from apps.core.services import mfa_service

if TYPE_CHECKING:
    from types import ModuleType

    from pyotp import TOTP

pytestmark = pytest.mark.django_db

_STRONG_PEPPER = "p254-pepper-" + "x" * 48  # > 32 chars — the gate's floor


def _totp_for(secret: str) -> TOTP:
    import pyotp

    return pyotp.TOTP(secret)


def _armed_user() -> tuple[AppUser, str, list[str]]:
    """A user with a confirmed device + the journey's raw recovery
    codes (the p136 journey's own shape)."""
    from django.utils import timezone

    user = AppUser.objects.create(
        email="p254-pepper@ledgersg.example",
        full_name="P254 Pepper Probe",
        is_active=True,
    )
    user.set_password("p254-pepper-probe-pass")
    user.save()
    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at"])
    secret = mfa_service.begin_enrollment(user, "p254-pepper-probe-pass")["secret"]
    code = _totp_for(secret).now()
    codes = mfa_service.confirm_enrollment(
        user, code, "p254-pepper-probe-pass"
    )["recovery_codes"]
    return user, secret, codes


def _peppered_digest(raw: str) -> str:
    """The audit's named digest: HMAC-SHA-256 under the server
    pepper (the test's own oracle — the service must agree)."""
    return hmac_mod.new(
        _STRONG_PEPPER.encode(), raw.encode("ascii"), hashlib.sha256
    ).hexdigest()


class TestThePepperedMint:
    """a1-a5 — the digest seam under the pepper."""

    def test_a1_the_mint_writes_the_peppered_hmac(self) -> None:
        from django.test import override_settings

        with override_settings(MFA_RECOVERY_PEPPER=_STRONG_PEPPER):
            user, _, codes = _armed_user()
        stored = set(
            TotpRecoveryCode.objects.filter(user=user)
            .values_list("code_hash", flat=True)
        )
        expected = {_peppered_digest(c) for c in codes}
        assert stored == expected, (
            "with the pepper set the mint must store the HMAC-SHA-256 "
            "under the server pepper — the audit's named remedy (an "
            "unsalted sha256 leaks to offline brute force with the "
            "database alone)"
        )

    def test_a2_the_peppered_row_consumes_at_login(self) -> None:
        from django.test import override_settings

        with override_settings(MFA_RECOVERY_PEPPER=_STRONG_PEPPER):
            user, _, codes = _armed_user()
            # the round-trip: the holder's code consumes through the
            # REAL login verify seam (never a direct row poke)
            mfa_service.verify_login_code(user, codes[0])
        consumed = TotpRecoveryCode.objects.filter(
            user=user, used_at__isnull=False
        ).count()
        assert consumed == 1

    def test_a3_a_pre_pepper_row_still_consumes(self) -> None:
        from django.test import override_settings

        # the migration window's availability row: a row minted
        # BEFORE the pepper (the plain sha256 shape) keeps consuming
        # while the pepper is set — the E097/E098 dual-read precedent
        user, _, codes = _armed_user()
        plain_raw = codes[1]
        peppered_hash = _peppered_digest(plain_raw)
        plain_hash = hashlib.sha256(plain_raw.encode("ascii")).hexdigest()
        # re-mint ONE row into the pre-pepper (plain sha256) shape —
        # the row the migration window must keep consuming
        TotpRecoveryCode.objects.filter(
            user=user, code_hash=peppered_hash
        ).update(code_hash=plain_hash)
        with override_settings(MFA_RECOVERY_PEPPER=_STRONG_PEPPER):
            mfa_service.verify_login_code(user, plain_raw)
        consumed = TotpRecoveryCode.objects.filter(
            user=user, used_at__isnull=False
        ).count()
        assert consumed == 1, (
            "the dual-read window: a pre-pepper row must keep "
            "consuming while the pepper is set (never brick the "
            "holder mid-login — the P253 availability doctrine)"
        )

    def test_a4_no_pepper_keeps_the_plain_sha256(self) -> None:
        from django.test import override_settings

        with override_settings(MFA_RECOVERY_PEPPER=""):
            user, _, codes = _armed_user()
        stored = set(
            TotpRecoveryCode.objects.filter(user=user)
            .values_list("code_hash", flat=True)
        )
        expected = {
            hashlib.sha256(c.encode("ascii")).hexdigest() for c in codes
        }
        assert stored == expected, (
            "the back-compat row: with no pepper the mint keeps the "
            "standing plain sha256 (the dev/testing postures and "
            "every pre-existing test row byte-identical)"
        )

    def test_a5_the_p253_force_re_mint_still_fires(self) -> None:
        from datetime import datetime as dt_cls

        from django.test import override_settings

        # the interplay row: the P253 legacy revocation (the
        # mint-time probe) is digest-form-agnostic — a LEGACY
        # consume still revokes the legacy siblings with the
        # pepper set
        user, _, _ = _armed_user()
        device = user.totp_devices.filter(revoked_at=None).first()
        legacy_created_at = dt_cls(2026, 12, 8, 12, 0, 0, tzinfo=UTC)
        raws = [uuid.uuid4().hex[:10] for _ in range(3)]
        rows = [
            TotpRecoveryCode(
                device=device,
                user=user,
                code_hash=hashlib.sha256(r.encode("ascii")).hexdigest(),
            )
            for r in raws
        ]
        TotpRecoveryCode.objects.bulk_create(rows)
        TotpRecoveryCode.objects.filter(
            pk__in=[r.pk for r in rows]
        ).update(created_at=legacy_created_at)
        with override_settings(MFA_RECOVERY_PEPPER=_STRONG_PEPPER):
            mfa_service.verify_login_code(user, raws[0])
        live_legacy = TotpRecoveryCode.objects.filter(
            user=user,
            used_at=None,
            revoked_at=None,
            created_at__lt=mfa_service._P145_CUTOVER,
        ).count()
        assert live_legacy == 0, (
            "the P253 force-re-mint must hold under the pepper — the "
            "legacy revocation rides the MINT TIME, not the digest form"
        )


class TestTheE100ProductionGate:
    """b1-b5 — the production boot gate (the E098 mirror)."""

    def _production(self, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
        """The p136 _import_production shape — the module typed."""
        import sys

        strong_key = "a" * 64
        for mod in list(sys.modules):
            if mod.startswith("config.settings"):
                del sys.modules[mod]
        monkeypatch.setenv("SECRET_KEY", strong_key)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
        import config.settings.production as _mod  # noqa: F401

        return _mod

    def test_b1_the_check_exists_and_is_registered(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from django.core.checks.registry import registry

        production = self._production(monkeypatch)
        assert production is not None
        check = getattr(production, "check_mfa_recovery_pepper", None)
        assert check is not None, (
            "production.py must define check_mfa_recovery_pepper "
            "(the P254 recovery-digest boot guard)"
        )
        assert check in set(registry.registered_checks)

    def test_b2_a_weak_pepper_fails_the_boot(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        production = self._production(monkeypatch)
        assert production is not None
        errors = production.check_mfa_recovery_pepper(
            app_configs=None,
            _pepper="short",
            _rows=[("a" * 64,)],
        )
        assert errors and errors[0].id == "ledgersg.E100"
        assert "weak" in errors[0].msg.lower()

    def test_b3_rows_with_no_pepper_fail_the_boot(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        production = self._production(monkeypatch)
        assert production is not None
        errors = production.check_mfa_recovery_pepper(
            app_configs=None, _pepper="", _rows=[("a" * 64,)]
        )
        assert errors and errors[0].id == "ledgersg.E100"

    def test_b4_no_rows_and_no_pepper_is_clean(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        production = self._production(monkeypatch)
        assert production is not None
        errors = production.check_mfa_recovery_pepper(
            app_configs=None, _pepper="", _rows=[]
        )
        assert errors == []

    def test_b5_a_strong_pepper_with_rows_is_clean(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        production = self._production(monkeypatch)
        assert production is not None
        errors = production.check_mfa_recovery_pepper(
            app_configs=None, _pepper=_STRONG_PEPPER, _rows=[("a" * 64,)]
        )
        assert errors == []
