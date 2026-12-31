"""P253 — the independent re-validation's REGISTERED hygiene tail
(docs/REMEDIATION_PLAN_2026-12-18_P253.md; report 4's LSG18-L06 pair
+ the sweeper's runtime guard + the stale-comment one-liners).

Module A — L06(a), the TOTP future-window availability fix: a code
accepted from the +1 (future) skew step pinned the monotonic
``last_used_counter`` ABOVE the current window, so the legitimate
holder's CURRENT-window code was refused with the typed
``invalid_totp`` for up to ~30 s. The audit's named remedy: pin to
the matched counter only after the current-window check — landed as
the +1 candidate pinning the CURRENT window's counter (never above
it), so the current-window retry stays valid while the +1 code's own
replay stays refused.

Module B — L06(b), the legacy recovery-code revocation: the mint's
new rows keep the 128-bit sha256-at-rest contract (the audit's own
strength reasoning); the pre-P145 10-char legacy rows cannot be
re-hashed in place, so they get the audit's other named remedy —
force re-mint: a consumed legacy-shaped row revokes the user's OTHER
outstanding legacy rows at the login verify seam, while the consume
itself keeps working (never bricks the holder mid-login).

Module C — the sweeper's runtime UUID guard: the f-string SQL
boundary gains the reports' own named runtime assert beside the P240
typed signature.
"""

from __future__ import annotations

import hashlib
import time
import uuid
from datetime import UTC
from typing import TYPE_CHECKING

import pytest

from apps.core.models import AppUser, TotpRecoveryCode
from apps.core.services import mfa_service

if TYPE_CHECKING:
    from pyotp import TOTP

pytestmark = pytest.mark.django_db


def _totp_for(secret: str) -> TOTP:
    import pyotp

    return pyotp.TOTP(secret)


def _armed_user() -> tuple[AppUser, str, list[str]]:
    """A user with a confirmed device + the journey's raw recovery
    codes (the p136 journey's own shape)."""
    user = AppUser.objects.create(
        email="p253-mfa@ledgersg.example",
        full_name="P253 Mfa Probe",
        is_active=True,
    )
    user.set_password("p253-mfa-probe-pass")
    user.save()
    from django.utils import timezone

    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at"])
    secret = mfa_service.begin_enrollment(user, "p253-mfa-probe-pass")["secret"]
    code = _totp_for(secret).now()
    codes = mfa_service.confirm_enrollment(
        user, code, "p253-mfa-probe-pass"
    )["recovery_codes"]
    return user, secret, codes


def _code_at(secret: str, counter: int) -> str:
    return _totp_for(secret).at(counter * mfa_service.TOTP_STEP)


class TestTheFutureWindowPin:
    """a1-a4 — L06(a): the +1-step acceptance never refuses the
    current window's own code."""

    def _now_counter(self) -> int:
        return int(time.time() // mfa_service.TOTP_STEP)

    def test_a1_future_acceptance_keeps_the_current_window_valid(
        self,
    ) -> None:
        user, secret, _codes = self._armed()
        now_c = self._now_counter()
        # The holder types the +1 code (clock skew ahead); it verifies
        mfa_service.verify_login_code(user, _code_at(secret, now_c + 1))
        # THEN the holder's current-window code (the step they are
        # actually in) must ALSO verify — the L06a availability row.
        # RED on the unfixed tree: refused with invalid_totp for
        # up to ~30 s (the future pin sits above the current window).
        mfa_service.verify_login_code(user, _code_at(secret, now_c))

    def test_a2_the_replayed_future_code_is_still_refused(
        self,
    ) -> None:
        from common.exceptions import ValidationError

        user, secret, _codes = self._armed()
        now_c = self._now_counter()
        future_code = _code_at(secret, now_c + 1)
        mfa_service.verify_login_code(user, future_code)
        # The SAME +1 code replayed inside the same window is a
        # genuine replay — the anti-replay contract must hold
        # (GREEN-by-design control: the pin still records the
        # matched window's own counter).
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.verify_login_code(user, future_code)
        assert excinfo.value.code == "invalid_totp"

    def test_a3_the_monotonic_pin_contract_holds(self) -> None:
        from common.exceptions import ValidationError

        user, secret, _codes = self._armed()
        now_c = self._now_counter()
        # The arming consumed the current step's counter, so the -1
        # (past) skew code sits BELOW the pin — refused by the
        # standing monotonic contract (a past code is never a fresh
        # verification once its window is consumed). The control pins
        # the monotonicity the a1 fix must preserve.
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.verify_login_code(user, _code_at(secret, now_c - 1))
        assert excinfo.value.code == "invalid_totp"

    def test_a4_the_unified_refusal_word_holds(self) -> None:
        from common.exceptions import ValidationError

        user, _u, _c = self._armed()
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.verify_login_code(user, "000000")
        assert excinfo.value.code == "invalid_totp"

    @staticmethod
    def _armed() -> tuple[AppUser, str, list[str]]:
        return _armed_user()


class TestTheLegacyRecoveryRevocation:
    """b1-b4 — L06(b): the legacy 10-char rows consume once and
    revoke their legacy siblings (the force-re-mint); the new 128-bit
    shape keeps the standing semantics."""

    @staticmethod
    def _armed_with_legacy_rows(n: int) -> tuple[AppUser, object, list[str]]:
        user, _, _ = _armed_user()
        device = user.totp_devices.filter(revoked_at=None).first()
        legacy: list[str] = []
        from datetime import datetime as dt_cls

        legacy_created_at = dt_cls(2026, 12, 8, 12, 0, 0, tzinfo=UTC)
        rows = []
        for _i in range(n):
            # the pre-P145 shape: token_hex(5) → 10 hex chars, minted
            # BEFORE the cutover (the production legacy reality)
            raw = uuid.uuid4().hex[:10]
            legacy.append(raw)
            rows.append(
                TotpRecoveryCode(
                    device=device,
                    user=user,
                    code_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
                )
            )
        # auto_now_add overrides the constructor value — the mint-time
        # backdate lands through a targeted UPDATE (the .update()
        # path skips auto_now_add)
        TotpRecoveryCode.objects.bulk_create(rows)
        TotpRecoveryCode.objects.filter(
            pk__in=[r.pk for r in rows]
        ).update(created_at=legacy_created_at)
        return user, device, legacy

    def test_b1_the_legacy_row_still_consumes(self) -> None:
        user, device, legacy = self._armed_with_legacy_rows(2)
        # The consume must keep working — never brick the holder
        # mid-login (the availability contract). The call returning
        # without the typed refusal IS the proof.
        mfa_service.verify_login_code(user, legacy[0])

    def test_b2_the_legacy_consume_revokes_the_legacy_siblings(self) -> None:
        user, device, legacy = self._armed_with_legacy_rows(3)
        mfa_service.verify_login_code(user, legacy[0])
        # The OTHER outstanding legacy rows now carry revoked_at —
        # the audit's force-re-mint remedy (RED on the unfixed tree:
        # the siblings stay live). The journey's own 8 new-shape
        # codes stay live (the b3 row's standing batch semantics).
        live_legacy = TotpRecoveryCode.objects.filter(
            user=user, used_at=None, revoked_at=None,
            created_at__lt=mfa_service._P145_CUTOVER,
        ).count()
        assert live_legacy == 0, (
            "a consumed legacy row must revoke its legacy siblings — "
            "the pre-P145 10-char shape is brute-forceable at rest; "
            "the force-re-mint is the audit's named remedy"
        )

    def test_b3_the_new_shape_consume_keeps_the_siblings_live(self) -> None:
        # The 128-bit shape keeps the standing batch semantics: a
        # consumed new-shape row does NOT revoke its siblings.
        user, _, codes = _armed_user()
        mfa_service.verify_login_code(user, codes[0])
        still_live = TotpRecoveryCode.objects.filter(
            user=user, used_at=None, revoked_at=None
        ).count()
        assert still_live == len(codes) - 1

    def test_b4_the_revocation_is_atomic_with_the_consume(self) -> None:
        user, device, legacy = self._armed_with_legacy_rows(2)
        mfa_service.verify_login_code(user, legacy[0])
        # The consumed row carries used_at; the sibling carries
        # revoked_at — both landed in the SAME consume path (the
        # P184 atomic doctrine: never half-revoked).
        consumed = TotpRecoveryCode.objects.get(
            code_hash=hashlib.sha256(legacy[0].encode("ascii")).hexdigest()
        )
        sibling = TotpRecoveryCode.objects.get(
            code_hash=hashlib.sha256(legacy[1].encode("ascii")).hexdigest()
        )
        assert consumed.used_at is not None
        assert sibling.revoked_at is not None


class TestTheSweeperRuntimeGuard:
    """c1-c2 — the f-string SQL boundary's runtime UUID assert."""

    def test_c1_a_non_uuid_org_id_refuses(self) -> None:
        from apps.core.services import filing_break_glass_service as fbs

        # P336/A8: the guard is an explicit raise (a bare `assert` is stripped
        # under `python -O`); the typed boundary is the TypeError.
        with pytest.raises(TypeError, match="server-side UUID"):
            fbs._expire_stale("not-a-uuid")  # type: ignore[arg-type]

    def test_c2_the_live_uuid_shape_still_sweeps(self) -> None:
        from apps.core.services import filing_break_glass_service as fbs

        # The ORM row's UUID passes the guard and the sweep runs
        # (the guard fires only on the non-UUID shape).
        assert fbs._expire_stale(uuid.uuid4()) == 0
