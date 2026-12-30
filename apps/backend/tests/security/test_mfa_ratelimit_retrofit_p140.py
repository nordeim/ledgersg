"""P140 — the P136 MFA-trio ratelimit retrofit (the register's row 2:
posture parity for status/confirm/deactivate).

The P137 step-up view's own knob docstring (config/ratelimits.py:127–137)
carried the retrofit as a registered row: "posture parity with the P136
trio is a registered-forward row — their brute-force surface is already
covered by the device-scoped 5x/15-min lockout". The parity is the
POSTURE doctrine of the auth namespace — every login-shaped POST rides
a settings-driven budget (the login pair, the register, the refresh, the
password-reset pair, the verify-email pair, the PDPA pair, the webauthn
pair, the step-up view); the P136 trio (the enrollment begin, the
confirm, the deactivate) were the last three POSTs in the namespace with
no budget at all.

The one REAL gap the retrofit closes: the deactivate's password
re-auth calls ``authenticate()`` directly — which bypasses the P101
account-lockout gate entirely (``login_user`` alone writes the
``failed_login_attempts`` / ``locked_until`` state, auth_service.py:
97–122). A stolen access token can drive unlimited password attempts
through the deactivate surface; the knob is that surface's own gate.
The confirm's code brute-force is already covered by the device-scoped
5×/15-min lockout (the knob is defense in depth); the begin's
pending-row churn is bounded to one live row (the knob is the flood
guard).

The contract this file pins (RED first, then GREEN):

- **The knobs**: the four settings literals exist (the base profile's
  production defaults) + the development profile raises them for the
  local e2e budget (the mfa spec enrolls/confirms/deactivates per run).
- **The callables**: config/ratelimits.py carries the four dotted-path
  callables returning the settings values (the P4 mechanism — the
  decorator's rate is resolved per request, settings-driven).
- **The decorators**: the three views carry the decorators. The
  ``mfa_view`` pair is **method-scoped** (``method="POST"`` — the
  django-ratelimit API's own parameter) because the view is shared
  GET+POST: the status GET stays unlimited like every other
  authenticated GET in the tree (the P139 webauthn-list precedent).
- **The doctrine**: the deactivate's ``authenticate()`` call does not
  touch the account-lockout state — the wrong-password attempt leaves
  ``failed_login_attempts`` untouched (the reason the knob is the
  surface's real gate, not redundancy).
"""

from __future__ import annotations

import re
import uuid
from pathlib import Path

import pytest
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"

VIEWS_FILE = Path(__file__).resolve().parents[2] / "apps" / "core" / "views" / "auth.py"
Ratelimits_FILE = (
    Path(__file__).resolve().parents[2] / "config" / "ratelimits.py"
)
DEVELOPMENT_FILE = (
    Path(__file__).resolve().parents[2] / "config" / "settings" / "development.py"
)


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P140 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _api(user: AppUser) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=user)
    return client


# ---------------------------------------------------------------------------
# 1. the knobs + the callables + the decorators (the wiring pins)
# ---------------------------------------------------------------------------


class TestTheRetrofitWiring:
    def test_the_four_knobs_exist_in_base(self) -> None:
        """The base profile's four production defaults (the P4 knob
        doctrine — the limits are settings literals, never decorator
        hardcoded literals)."""
        from django.conf import settings as django_settings

        knobs = (
            "MFA_ENROLL_RATELIMIT_IP",
            "MFA_ENROLL_RATELIMIT_USER",
            "MFA_CONFIRM_RATELIMIT_USER",
            "MFA_DEACTIVATE_RATELIMIT_USER",
        )
        for knob in knobs:
            value = getattr(django_settings, knob, None)
            assert value, f"the {knob} setting must exist and be non-empty"
            assert re.match(r"^\d+/(minute|hour|second|day)$", value), (
                f"the {knob} value must be a django-ratelimit rate "
                f"expression, got {value!r}"
            )

    def test_the_dotted_path_callables_exist(self) -> None:
        """config.ratelimits.py carries the four callables the
        decorators resolve at request time (the P4 mechanism)."""
        from config import ratelimits

        for name, knob in (
            ("mfa_enroll_ip", "MFA_ENROLL_RATELIMIT_IP"),
            ("mfa_enroll_user", "MFA_ENROLL_RATELIMIT_USER"),
            ("mfa_confirm_user", "MFA_CONFIRM_RATELIMIT_USER"),
            ("mfa_deactivate_user", "MFA_DEACTIVATE_RATELIMIT_USER"),
        ):
            fn = getattr(ratelimits, name, None)
            assert fn is not None, f"config.ratelimits.{name} must exist"
            from django.conf import settings as django_settings

            assert fn("g", None) == getattr(  # type: ignore[arg-type]
                django_settings, knob
            )

    def test_the_three_views_carry_the_decorators(self) -> None:
        """The trio's view file carries the four dotted paths (the
        static wiring pin — the P137 precedent: the testing profile
        disables ratelimits, so the gate is the wiring assertion)."""
        text = VIEWS_FILE.read_text(encoding="utf-8")
        for path in (
            "config.ratelimits.mfa_enroll_ip",
            "config.ratelimits.mfa_enroll_user",
            "config.ratelimits.mfa_confirm_user",
            "config.ratelimits.mfa_deactivate_user",
        ):
            assert path in text, f"the auth views must carry {path}"

    def test_the_enroll_decorators_are_method_scoped(self) -> None:
        """The mfa_view is a shared GET+POST view — the enroll budget
        must be POST-scoped so the status GET stays unlimited (the
        P139 webauthn-list GET precedent: no authenticated read in the
        tree carries a budget)."""
        text = VIEWS_FILE.read_text(encoding="utf-8")
        mfa_view = re.search(
            r'@api_view\(\["GET", "POST"\]\).*?def mfa_view\(',
            text,
            re.S,
        )
        assert mfa_view, "the mfa_view decorator block must be found"
        block = mfa_view.group(0)
        assert "config.ratelimits.mfa_enroll_ip" in block, (
            "the enroll pair must decorate the mfa_view itself"
        )
        assert 'method="POST"' in block, (
            "the enroll decorators must be method-scoped — the shared "
            "view's status GET must stay unlimited"
        )

    def test_the_development_profile_raises_the_budgets(self) -> None:
        """The development profile raises the four knobs for the local
        e2e budget (the mfa spec drives the trio per run — the same
        raise doctrine as the login pair and the webauthn pair)."""
        text = DEVELOPMENT_FILE.read_text(encoding="utf-8")
        for knob in (
            "MFA_ENROLL_RATELIMIT_IP",
            "MFA_ENROLL_RATELIMIT_USER",
            "MFA_CONFIRM_RATELIMIT_USER",
            "MFA_DEACTIVATE_RATELIMIT_USER",
        ):
            assert re.search(rf"^{knob}\s*=", text, re.M), (
                f"the development profile must set {knob} (the e2e raise)"
            )

    def test_the_testing_profile_stays_disabled(self) -> None:
        """RATELIMIT_ENABLE stays False in the testing profile — the
        suite self-limits (the standing doctrine; the retrofit never
        weakens it)."""
        from django.conf import settings as django_settings

        assert getattr(django_settings, "RATELIMIT_ENABLE", True) is False


# ---------------------------------------------------------------------------
# 2. the doctrine — the deactivate bypass (the retrofit's WHY)
# ---------------------------------------------------------------------------


class TestTheDeactivateBypass:
    def test_a_wrong_password_deactivate_increments_the_lockout_counter(
        self,
    ) -> None:
        """P145 doctrine update (audit 1's M-03): the deactivate's
        password verdict now rides the shared lockout-aware verifier
        (``verify_password_with_lockout``) — a wrong-password deactivate
        INCREMENTS ``failed_login_attempts`` exactly like the login
        path. The pre-P145 bypass (``authenticate()`` direct, never
        touching the lockout state) was the audit's own finding; the
        per-user knob stays as the view-level flood guard.

        P334/D1 re-aim (report 4's L-02): the deactivate is a
        token-bearing re-auth seam — its wrong password counts on the
        per-user RE-AUTH LANE (five lock the lane for 15 minutes with
        the typed ``reauth_locked``; the P145 lane rows pin that), never
        on the account's login counter, so a stolen session cannot lock
        the real user out of LOGIN. The bypass stays closed."""
        user = _user("p140-bypass@t.sg")
        client = _api(user)

        user.refresh_from_db()
        before = user.failed_login_attempts
        cache.delete(f"reauth:failures:{user.pk}")

        resp = client.post(
            "/api/v1/auth/mfa/deactivate/",
            {"password": "definitely-wrong-password-1"},
            format="json",
        )
        # the typed refusal (invalid_credentials — the password verdict
        # happens FIRST inside deactivate(), before the device check)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

        user.refresh_from_db()
        assert user.failed_login_attempts == before, (
            "the account counter is the LOGIN counter (P334/D1)"
        )
        assert cache.get(f"reauth:failures:{user.pk}") == 1, (
            "the deactivate path rides the shared lockout accounting — "
            "the P145 verifier increments on a wrong password (on the "
            "re-auth lane)"
        )
        assert user.locked_until is None

    def test_a_wrong_password_on_the_login_path_does_touch_the_lockout(
        self,
    ) -> None:
        """The contrast pin: the login path DOES write the lockout
        state (five failures lock the account) — the two surfaces are
        genuinely different gates, which is the retrofit's premise."""
        from apps.core.services import auth_service
        from common.exceptions import ValidationError as TypedValidationError

        email = "p140-loginpath@t.sg"
        user = _user(email)
        for _ in range(5):
            with pytest.raises(TypedValidationError):
                auth_service.login_user(email, "definitely-wrong-password-1")

        user.refresh_from_db()
        assert user.failed_login_attempts >= 5
        assert user.locked_until is not None, (
            "five login failures lock the account (the P101 gate)"
        )

    def test_the_trio_still_functions_through_the_views(self) -> None:
        """The retrofit is posture-only — the trio's contract is
        unchanged (the begin answers the secret + URI; the status
        answers the pending state) — the zero-regression pin."""
        user = _user("p140-contract@t.sg")
        client = _api(user)

        resp = client.post("/api/v1/auth/mfa/", {"password": "testpassword123"}, format="json")
        assert resp.status_code == status.HTTP_200_OK
        assert "secret" in resp.json()
        assert resp.json()["provisioning_uri"].startswith("otpauth://")

        resp = client.get("/api/v1/auth/mfa/")
        assert resp.status_code == status.HTTP_200_OK
        # P334/D3 re-aim (report 4's L-06b): ``status()`` also carries
        # ``recovery_codes_remaining`` — 0 for a pending, unconfirmed
        # enrolment (no codes minted yet). The exact-shape pin stays an
        # exact-shape pin: the contract is three keys now.
        assert resp.json() == {
            "enabled": False,
            "pending": True,
            "recovery_codes_remaining": 0,
        }
