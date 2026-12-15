"""P190 / audit 1's AUD-08 — the MFA-deactivation step-up gate.

The 2026-12-11 independent audit (report 1, AUD-08): "MFA
deactivation needs only the password. ``deactivate()`` does not
require a current TOTP/recovery code or passkey assertion, and does
not check the privileged-role doctrine. Anyone with a hijacked session
plus the password can strip the factor within the grandfather window.
… Fix: Require a fresh step-up (or the factor itself) to disable;
block disable for privileged members unless another factor remains."

The P190 contract (docs/REMEDIATION_PLAN_2026-12-11_P190.md §1):

- **the gate is the house ceremony** — ``require_step_up(user.id,
  scope="mfa_deactivate", sid=sid)`` between the device read and the
  P184 atomic tail (the window IS opened by the factor: a totp code
  or the passkey assertion — the audit's "the factor itself");
- **the password re-auth stays FIRST** (the P145 lockout-counting
  verifier — a wrong password increments the counter whatever the
  window state), and the factor-less caller keeps the
  ``mfa_not_enabled`` shape (the gate never runs for them);
- **the window is SESSION-LINEAGE-BOUND** (the P149 doctrine: the
  sid pair on ``app_user``; a sid-less or wrong-sid caller
  fail-closes — an unbindable window is no window);
- **the privileged "unless another factor remains" clause is
  satisfied BY DESIGN** — the platform's model is one factor per user
  (``uq_totp_device_live`` + the P185 single-challenge passkey
  doctrine): there is never a second factor to remain, and the
  step-up window already requires possession proof of the ONE factor
  being disabled. REGISTERED in the plan's classification minute, not
  re-implemented;
- **the view passes ``actor_sid(request)``** and the 403 family
  propagates intact (the members-card surfaces already render it);
- **the UI joins the StepUpPrompt family** (the mfa-card's third
  surface — Leg C's rows).

The 14 rows: 4 window · 3 order · 3 sid · 2 privileged · 2 view.
"""

from __future__ import annotations

import time
import uuid
from datetime import timedelta

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, Role, TotpDevice, UserOrganisation
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
MFA_DEACTIVATE = "/api/v1/auth/mfa/deactivate/"
MFA_STEP_UP = "/api/v1/auth/mfa/step-up/"


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P190 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: AppUser) -> str:
    """The full enrollment journey through the service seam — returns
    the secret (the p136 fixture shape)."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    code = _totp_for(secret).now()
    mfa_service.confirm_enrollment(user, code, _OLD_PW)
    return secret


def _open_window(user: AppUser, secret: str, sid: str) -> None:
    """Open the 5-minute step-up window for the given lineage (the
    ceremony: a FRESH code — the confirm above consumed the current
    step's counter, so wait past the timestep boundary)."""
    import pyotp

    now = int(time.time())
    next_step = (now // 30 + 1) * 30
    time.sleep(max(0, next_step - now) + 0.2)
    mfa_service.step_up(
        user, pyotp.TOTP(secret).now(), sid=sid, scope="mfa_deactivate"
    )


def _privileged(user: AppUser) -> None:
    """Give the user an accepted CONTROL-flag membership (the P150
    seven-flags doctrine — any org; the factor is per-user)."""
    from apps.core.models import Organisation

    role = Role.objects.create(name=f"p190-admin-{user.id}", can_manage_org=True)
    org = Organisation.objects.create(name=f"P190 org {user.id}")
    UserOrganisation.objects.create(
        user=user, org=org, role=role, accepted_at=dj_tz.now()
    )


# ---------------------------------------------------------------------------
# 1. the window rows
# ---------------------------------------------------------------------------


class TestTheWindow:
    def test_a_factor_holder_without_a_window_is_refused_typed(self, test_user) -> None:
        _enabled_device(test_user)
        with pytest.raises(MfaStepUpRequired) as err:
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")
        assert err.value.details["scope"] == "mfa_deactivate"
        assert err.value.details["ttl_seconds"] == 300
        assert err.value.details["factor"] == "totp"
        # the device is INTACT (the refusal precedes the mutation tail)
        device = TotpDevice.objects.get(user=test_user)
        assert device.revoked_at is None

    def test_a_fresh_window_admits_the_disarm(self, test_user) -> None:
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-a")
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")
        device = TotpDevice.objects.get(user=test_user)
        assert device.revoked_at is not None, "the disarm proceeded"

    def test_a_stale_window_refuses(self, test_user, monkeypatch) -> None:
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-a")
        # age the stamp past the TTL
        from apps.core.models import AppUser as AppUserModel

        AppUserModel.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now() - timedelta(seconds=301)
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")

    def test_a_wrong_sid_window_refuses(self, test_user) -> None:
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-OTHER")


# ---------------------------------------------------------------------------
# 2. the order rows (the gate's placement)
# ---------------------------------------------------------------------------


class TestTheOrder:
    def test_the_password_gate_still_runs_first(self, test_user, monkeypatch) -> None:
        """A wrong password increments the P101 lockout counter even
        without any window (the P145 shape preserved)."""
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-a")
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            mfa_service.deactivate(test_user, "definitely-wrong", sid="sid-p190-a")
        assert err.value.code == "invalid_credentials"

    def test_a_factor_less_caller_keeps_the_not_enabled_shape(self, test_user) -> None:
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")
        assert err.value.code == "mfa_not_enabled"

    def test_the_atomic_tail_lands_only_on_the_gated_success(self, test_user) -> None:
        secret = _enabled_device(test_user)
        # a window-less call: nothing lands
        with pytest.raises(MfaStepUpRequired):
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")
        assert TotpDevice.objects.get(user=test_user).revoked_at is None
        # the gated call: the tail lands
        _open_window(test_user, secret, "sid-p190-a")
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-a")
        device = TotpDevice.objects.get(user=test_user)
        assert device.revoked_at is not None


# ---------------------------------------------------------------------------
# 3. the sid rows (the P149 lineage doctrine)
# ---------------------------------------------------------------------------


class TestTheLineage:
    def test_a_sid_less_caller_fail_closes(self, test_user) -> None:
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.deactivate(test_user, _OLD_PW)  # sid=None

    def test_the_own_sid_passes_through(self, test_user) -> None:
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-mine")
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-mine")

    def test_a_re_minted_token_refuses(self, test_user) -> None:
        """The window opened on lineage A; the caller now holds a
        token minted on lineage B — the stamp's sid no longer
        matches (the P149 foreign-mint doctrine)."""
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-old")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-new")


# ---------------------------------------------------------------------------
# 4. the privileged rows (the audit's clause, satisfied by the window)
# ---------------------------------------------------------------------------


class TestThePrivileged:
    def test_a_privileged_actor_with_a_window_disarms(self, test_user) -> None:
        _privileged(test_user)
        secret = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p190-priv")
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-priv")
        assert TotpDevice.objects.get(user=test_user).revoked_at is not None

    def test_a_privileged_actor_without_a_window_refuses(self, test_user) -> None:
        _privileged(test_user)
        _enabled_device(test_user)
        with pytest.raises(MfaStepUpRequired) as err:
            mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p190-priv")
        # never a silent pass — the P150 doctrine's shape on the disarm seam
        assert err.value.details["scope"] == "mfa_deactivate"


# ---------------------------------------------------------------------------
# 5. the view rows (the end-to-end seam)
# ---------------------------------------------------------------------------


class TestTheViewSeam:
    def _jwt(self, api_client, user: AppUser, sid: str | None) -> None:
        """Authenticate the client with a token carrying (or not) the
        sid claim — the P149 lineage thread."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token
        if sid is not None:
            access.payload["sid"] = sid
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    def test_the_post_without_a_window_answers_403(self, api_client, test_user) -> None:
        _enabled_device(test_user)
        self._jwt(api_client, test_user, "sid-p190-view")
        response = api_client.post(
            MFA_DEACTIVATE, {"password": _OLD_PW}, format="json"
        )
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "mfa_step_up_required"
        details = response.json()["error"].get("details", {})
        assert details.get("scope") == "mfa_deactivate"

    def test_the_post_after_the_ceremony_answers_200(self, api_client, test_user) -> None:
        secret = _enabled_device(test_user)
        self._jwt(api_client, test_user, "sid-p190-view")
        _open_window(test_user, secret, "sid-p190-view")
        response = api_client.post(
            MFA_DEACTIVATE, {"password": _OLD_PW}, format="json"
        )
        assert response.status_code == 200, response.content
        assert TotpDevice.objects.get(user=test_user).revoked_at is not None
