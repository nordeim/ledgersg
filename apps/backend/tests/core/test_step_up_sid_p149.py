"""P149 / Leg B — the sid-bound step-up window (audit 1's M-06b / audit
report _3's F-12, twice forward-registered).

The finding (confirmed at source at ``77adac29``): the step-up window
is USER-WIDE — ``app_user.mfa_step_up_at`` is written by both factor
paths and read by ``require_step_up`` which also reads the P137
device-row stamp ("whichever is fresher"). Any session's step-up opens
the 5-minute window for EVERY session of that user, and the
device-row stamp is the same cross-session vector (it cannot be
token-bound — no column). Four seams consume the gate: filing, the
banking payments, the audit export, the role grants.

The fix (the registered design, made concrete this sprint): a ``sid``
claim — the session-LINEAGE id — minted once per login (single site:
``generate_tokens``), preserved by the refresh rotation (the successor
copy beside the org claims), inherited by every access token
(SimpleJWT copies all claims but ``no_copy_claims`` — verified at the
library source). The window binds to it: the stamp + a new
``mfa_step_up_sid`` column must BOTH match the caller. The
device-row stamp RETIRES from the gate (kept as the diagnostic write);
a sid-less token (a pre-change lineage) always refuses — fail-closed:
an unbindable window is no window, the re-login is the remedy.
"""

import re
import time
import uuid
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


def _user(email: str) -> AppUser:
    # P197 in-step (the verified-email gates): VERIFIED by default — the
    # P150 grandfather posture (the refresh gate refuses the unverified).
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P149 {email}", is_active=True,
        email_verified_at=dj_tz.now(),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: AppUser) -> str:
    """The full enrollment + activation through the service seam —
    returns the secret."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    code = _totp_for(secret).now()
    mfa_service.confirm_enrollment(user, code, _OLD_PW)["recovery_codes"]
    return secret


def _fresh_step_code(secret: str) -> str:
    """A code from the NEXT timestep (deterministic under the shared
    anti-replay counter)."""
    next_step = (int(time.time() // 30) + 1) * 30
    return _totp_for(secret).at(next_step)


class TestTheSidBoundWindowP149:
    def test_another_session_cannot_ride_the_window(self) -> None:
        """THE fix: session A steps up; session B (a different sid) is
        refused at the seam — the window is session-lineage-bound, not
        user-wide."""
        user = _user("a@p149.test")
        secret = _enabled_device(user)
        mfa_service.step_up(user, _fresh_step_code(secret), sid="sid-session-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-b")

    def test_the_stepping_session_passes_within_the_ttl(self) -> None:
        user = _user("b@p149.test")
        secret = _enabled_device(user)
        # P202 in-step: the filing scope is STAMPED now — the crown
        # jewel demands a window opened for itself (the R5-I2 triple).
        mfa_service.step_up(
            user,
            _fresh_step_code(secret),
            sid="sid-session-a",
            scope="filing",
        )
        # the same sid passes silently within the window
        mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_the_device_row_stamp_retires_from_the_gate(self) -> None:
        """A fresh device-row stamp alone NEVER opens the window — it
        cannot be token-bound (no sid column on the device row); it
        stays a diagnostic write only."""
        user = _user("c@p149.test")
        _enabled_device(user)
        TotpDevice.objects.filter(user=user).update(
            last_step_up_at=timezone.now()
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_the_sidless_token_fails_closed(self) -> None:
        """A token WITHOUT the sid claim (a pre-change lineage, a
        foreign mint) can never open the window — an unbindable step-up
        is no step-up; the re-login is the remedy."""
        user = _user("d@p149.test")
        secret = _enabled_device(user)
        mfa_service.step_up(user, _fresh_step_code(secret), sid="sid-session-a")
        # the stamp is fresh and user-wide — but the caller has no sid
        AppUser.objects.filter(pk=user.pk).update(mfa_step_up_at=timezone.now())
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid=None)


class TestTheSidClaimP149:
    def test_every_login_mints_a_fresh_sid(self) -> None:
        """The single mint site: generate_tokens stamps the sid on the
        refresh token (and SimpleJWT's access_token copy carries it to
        every access token of the lineage)."""
        from apps.core.services.auth_service import generate_tokens

        user = _user("e@p149.test")
        tokens = generate_tokens(user)
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken(tokens["refresh"])
        assert "sid" in refresh.payload, "the refresh carries the sid"
        from rest_framework_simplejwt.tokens import AccessToken

        access = AccessToken(tokens["access"])
        assert "sid" in access.payload, "the access inherits the sid"

    def test_the_rotation_preserves_the_sid(self) -> None:
        """The window must SURVIVE a mid-session refresh (the rotation
        mints a new jti — the sid is the lineage, not the token)."""
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services.auth_service import generate_tokens, refresh_access_token

        user = _user("f@p149.test")
        tokens = generate_tokens(user)
        old_sid = RefreshToken(tokens["refresh"]).payload["sid"]
        rotated = refresh_access_token(tokens["refresh"])
        new_sid = RefreshToken(rotated["refresh"]).payload.get("sid")
        assert new_sid == old_sid, "the successor refresh carries the lineage sid"

    def test_two_logins_mint_two_lineages(self) -> None:
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services.auth_service import generate_tokens

        user = _user("g@p149.test")
        first = RefreshToken(generate_tokens(user)["refresh"]).payload["sid"]
        second = RefreshToken(generate_tokens(user)["refresh"]).payload["sid"]
        assert first != second, "each login is its own lineage"


class TestTheSidSourceGatesP149:
    """The plumbing pins: the mint, the rotation copy, the four seams,
    the model column."""

    def test_the_mint_and_rotation_carry_the_sid(self) -> None:
        auth = (Path("apps/core/services/auth_service.py")).read_text(encoding="utf-8")
        assert 'refresh["sid"]' in auth, "the mint stamps the sid"
        assert 'new_refresh["sid"]' in auth, "the rotation copies the sid"

    def test_the_gate_binds_the_sid_and_retires_the_device_stamp(self) -> None:
        svc = (Path("apps/core/services/mfa_service.py")).read_text(encoding="utf-8")
        body = re.search(
            r"def require_step_up.*?(?=\ndef |\Z)", svc, re.S
        ).group(0)
        assert "mfa_step_up_sid" in body, "the gate reads the sid column"
        assert "last_step_up_at" not in body, (
            "the device-row stamp retired from the gate"
        )

    def test_the_four_seams_thread_the_sid(self) -> None:
        seams = [
            "apps/gst/services/return_service.py",
            "apps/banking/services/payment_service.py",
            "apps/core/services/membership_service.py",
            "apps/core/views/audit_log.py",
        ]
        for path in seams:
            s = (Path(path)).read_text(encoding="utf-8")
            call = re.search(
                r"require_step_up\([^)]*\)", s
            )
            assert call and "sid" in call.group(0), (
                f"{path}: the seam threads the sid"
            )

    def test_the_model_carries_the_sid_column(self) -> None:
        model = (Path("apps/core/models/app_user.py")).read_text(encoding="utf-8")
        assert "mfa_step_up_sid" in model, "the model column"

    def test_the_webauthn_step_up_writes_the_sid(self) -> None:
        svc = (Path("apps/core/services/webauthn_service.py")).read_text(encoding="utf-8")
        assert "mfa_step_up_sid" in svc, "the passkey step-up writes the sid too"
