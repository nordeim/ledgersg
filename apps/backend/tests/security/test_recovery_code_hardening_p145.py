"""P145 — the recovery-code + TOTP-input hardening (audit 1's L-01
+ audit 2's M-01).

The 2026-12-09 independent audits (audit 1's L-01 Verified by
code; audit 2's M-01 Verified):

- the recovery codes carry ~40 bits each (``secrets.token_hex(5)``
  — 10 hex chars), unsalted sha256 at rest;
- the TOTP code is compared with ``==`` (not
  ``hmac.compare_digest``);
- the recovery-code entry has NO normalisation — an uppercase or
  spaced entry always fails (the digest never matches);
- the serializer code fields carry no digit/length validation or
  ``max_length``.

The P145 hardening (code-only, back-compatible):

- new enrolments mint **128-bit** codes (``token_hex(16)`` — 32
  hex chars; the sha256-at-rest + single-use semantics unchanged);
- the TOTP compare rides ``hmac.compare_digest``;
- the recovery input is normalised (trimmed; spaces and dashes
  stripped; case-insensitive — the digest candidates cover the
  raw/upper/lower forms, so codes minted by EITHER the old or the
  new shape consume);
- the pure-TOTP fields (the MFA confirm + step-up serializers)
  gain ``RegexField(r"^\\d{6}$")``; the login field (which also
  carries the recovery fallback) gains a bounded ``max_length``.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from apps.core.models import AppUser, TotpRecoveryCode
from apps.core.serializers.auth import (
    LoginSerializer,
    MFAConfirmSerializer,
    MFAStepUpSerializer,
)
from apps.core.services import mfa_service

pytestmark = pytest.mark.django_db

MFA_SERVICE = (
    Path(__file__).resolve().parents[2]
    / "apps" / "core" / "services" / "mfa_service.py"
)


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: AppUser) -> tuple[str, list[str]]:
    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    code = _totp_for(secret).now()
    recovery_codes = mfa_service.confirm_enrollment(user, code, "testpassword123")["recovery_codes"]
    return secret, recovery_codes


class TestRecoveryCodeHardeningP145:
    def test_new_recovery_codes_are_128_bit(self, test_user) -> None:
        """Audit 2's M-01: the mint moves from 40 bits (10 hex chars)
        to 128 bits (32 hex chars) — the sha256/single-use semantics
        unchanged."""
        _, codes = _enabled_device(test_user)
        assert len(codes) == 8
        for raw in codes:
            assert len(raw) == 32, (
                f"the 128-bit single-use shape (token_hex(16)) — got {len(raw)} chars"
            )
            int(raw, 16), "hex charset"

    def test_mixed_case_and_spaced_entry_consumes_the_row(self, test_user) -> None:
        """Audit 1's L-01: an uppercase, dash- and space-padded entry
        consumes the row — the normalisation (trim, strip spaces and
        dashes, case-insensitive digest candidates)."""
        _, codes = _enabled_device(test_user)
        raw = codes[0]
        padded = f"  {raw[:8]}-{raw[8:16]} {raw[16:].upper()}  "
        consumed = mfa_service._consume_recovery_code(test_user, padded)
        assert consumed is True, (
            "the normalised entry (spaces/dashes stripped, case folded) "
            "consumes the row"
        )
        # single-use: the same row is gone
        assert mfa_service._consume_recovery_code(test_user, raw) is False

    def test_legacy_short_codes_still_consume(self, test_user) -> None:
        """The back-compat pin: codes minted by the pre-P145 shape
        (10-char lowercase hex, sha256 stored) still consume — the
        digest candidates cover the raw form."""
        from apps.core.models import TotpDevice

        _, _codes = _enabled_device(test_user)
        device = TotpDevice.objects.filter(user=test_user, revoked_at=None).first()
        legacy_raw = "a1b2c3d4e5"
        TotpRecoveryCode.objects.create(
            user=test_user,
            device=device,
            code_hash=hashlib.sha256(legacy_raw.encode("ascii")).hexdigest(),
        )
        assert mfa_service._consume_recovery_code(test_user, legacy_raw) is True

    def test_the_totp_compare_rides_compare_digest(self) -> None:
        """The static source pin: the code compare in
        ``_matched_counter`` is the constant-time comparison."""
        source = MFA_SERVICE.read_text(encoding="utf-8")
        assert "hmac.compare_digest(" in source, (
            "audit 1's L-01: the TOTP compare must be constant-time"
        )

    def test_the_pure_totp_fields_reject_non_digit_input(self) -> None:
        """The MFA confirm + step-up fields are the write-only 6-digit
        shape — a RegexField, not an open CharField."""
        assert (
            MFAConfirmSerializer(data={"code": "not-a-code"}).is_valid() is False
        ), "the confirm field rejects non-digit input"
        assert (
            MFAConfirmSerializer(data={"code": "12345"}).is_valid() is False
        ), "the confirm field rejects 5-digit input"
        assert (
            MFAStepUpSerializer(data={"totp_code": "1234567"}).is_valid() is False
        ), "the step-up field rejects 7-digit input"
        assert MFAConfirmSerializer(data={"code": "123456", "password": "x"}).is_valid() is True

    def test_the_login_code_field_is_bounded(self) -> None:
        """The login ``totp_code`` carries BOTH shapes (the 6-digit
        TOTP and the recovery fallback) — the honest bound is a
        max_length, never an open field."""
        field = LoginSerializer().fields["totp_code"]
        assert field.max_length is not None and field.max_length <= 64
        assert (
            LoginSerializer(
                data={"email": "a@b.sg", "password": "x", "totp_code": "x" * 200}
            ).is_valid()
            is False
        ), "a 200-char code payload is refused at the field"
