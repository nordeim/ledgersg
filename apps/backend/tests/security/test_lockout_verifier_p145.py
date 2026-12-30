"""P145 — the shared LOCKOUT-AWARE password verifier + the two
missing view rate limits (audit 1's M-03).

The 2026-12-09 independent audit (finding M-03, Medium, Verified
by code reading): only ``login_user`` increments the P101
``failed_login_attempts`` counter. Four password-verification
seams verify passwords with NO lockout accounting — an attacker
holding only a short-lived access token (or using the
``webauthn/login/begin`` oracle) can guess passwords without
ever tripping the lock:

- ``webauthn_service.begin_login`` (``authenticate()`` direct);
- ``mfa_service.deactivate`` (``authenticate()`` direct);
- ``webauthn_service.remove_credential`` (``authenticate()``
  direct);
- ``auth_service.change_password`` (``user.check_password``).

And TWO views lack ``@ratelimit`` (the audit named only the
first): ``change_password_view`` AND ``webauthn_remove_view``.

The fix — the audit's own shape: one shared
``verify_password_with_lockout(user, password)`` (the
``login_user`` accounting — the locked pre-check with the
minutes copy, the atomic F() increment on failure, the threshold
lock + the ACCOUNT_LOCKED audit row, the consecutive-window reset
on success) consumed by all four sites, plus the two view-level
decorators with settings knobs:

- ``CHANGE_PASSWORD_RATELIMIT_USER`` (default 5/minute)
- ``WEBAUTHN_REMOVE_RATELIMIT_USER`` (default 5/minute)

both templated in ``.env.example`` (the env-sweep zero-drift
gate).
"""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.conf import settings
from django.utils import timezone

from apps.core.models import AuditEventLog
from apps.core.services import auth_service, mfa_service, webauthn_service
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
_WRONG_PW = "definitely-not-the-password"
AUTH_VIEWS = (
    Path(__file__).resolve().parents[2] / "apps" / "core" / "views" / "auth.py"
)
Ratelimits_FILE = (
    Path(__file__).resolve().parents[2] / "config" / "ratelimits.py"
)


class TestLockoutVerifierP145:
    def test_five_wrong_change_password_calls_lock_the_reauth_lane(self, test_user) -> None:
        """P334/D1 re-aim (report 4's L-02 — this row pinned the DEFECT):
        5 wrong ``change-password`` attempts lock the RE-AUTH LANE (the
        typed ``reauth_locked``), never the account — a stolen session
        must not be able to lock the user out, and no ACCOUNT_LOCKED
        audit row is forged against them. The P101 threshold itself is
        unchanged (the login ceremony's rows below carry it)."""
        from django.core.cache import cache

        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        cache.delete_many(
            [f"reauth:failures:{test_user.pk}", f"reauth:locked:{test_user.pk}"]
        )
        try:
            for _ in range(4):
                with pytest.raises(ValidationError) as excinfo:
                    auth_service.change_password(
                        user=test_user, old_password=_WRONG_PW, new_password="BrandNewP@ssw0rd9"
                    )
                assert getattr(excinfo.value, "code", None) != "reauth_locked"
            test_user.refresh_from_db()
            assert test_user.locked_until is None, "the lane locks AT the threshold"
            with pytest.raises(ValidationError) as excinfo:
                auth_service.change_password(
                    user=test_user, old_password=_WRONG_PW, new_password="BrandNewP@ssw0rd9"
                )
            assert getattr(excinfo.value, "code", None) == "reauth_locked"
            test_user.refresh_from_db()
            assert test_user.locked_until is None, "the account is NOT locked"
            assert test_user.failed_login_attempts == 0
            assert not AuditEventLog.objects.filter(
                user_id=test_user.id, action="ACCOUNT_LOCKED"
            ).exists(), "no ACCOUNT_LOCKED row against the user"
        finally:
            cache.delete_many(
                [f"reauth:failures:{test_user.pk}", f"reauth:locked:{test_user.pk}"]
            )

    def test_wrong_passwords_at_the_webauthn_begin_increment_the_counter(
        self, test_user: AppUser
    ) -> None:
        """A wrong password at the WebAuthn login begin (an
        authenticated-token-free oracle: 200/400 distinguishes the
        password) increments the same P101 counter."""
        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        with pytest.raises(ValidationError):
            webauthn_service.begin_login(
                email=test_user.email, password=_WRONG_PW
            )
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 1, (
            "begin_login's password verdict rides the shared lockout "
            "accounting"
        )

    def test_wrong_passwords_at_the_mfa_deactivate_count_on_the_reauth_lane(
        self, test_user
    ) -> None:
        """P334/D1 re-aim: the token-bearing re-auth seams never write
        the account counter — the lane's cache key counts instead."""
        from django.core.cache import cache

        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        cache.delete(f"reauth:failures:{test_user.pk}")
        try:
            with pytest.raises(ValidationError):
                mfa_service.deactivate(user=test_user, password=_WRONG_PW)
            test_user.refresh_from_db()
            assert test_user.failed_login_attempts == 0, (
                "a re-auth failure must not count against the account"
            )
            assert cache.get(f"reauth:failures:{test_user.pk}") == 1, (
                "the lane's own counter counts it"
            )
        finally:
            cache.delete_many(
                [f"reauth:failures:{test_user.pk}", f"reauth:locked:{test_user.pk}"]
            )

    def test_wrong_passwords_at_the_passkey_removal_count_on_the_reauth_lane(
        self, test_user
    ) -> None:
        """P334/D1 re-aim: as the deactivate row — the account counter
        is the login ceremony's alone."""
        from django.core.cache import cache

        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        cache.delete(f"reauth:failures:{test_user.pk}")
        try:
            with pytest.raises(ValidationError):
                webauthn_service.remove_credential(
                    user=test_user, credential_id="nonexistent", password=_WRONG_PW
                )
            test_user.refresh_from_db()
            assert test_user.failed_login_attempts == 0
            assert cache.get(f"reauth:failures:{test_user.pk}") == 1
        finally:
            cache.delete_many(
                [f"reauth:failures:{test_user.pk}", f"reauth:locked:{test_user.pk}"]
            )

    def test_a_correct_password_resets_the_consecutive_window(self, test_user) -> None:
        """The login_user semantics at the shared seam: a successful
        verification resets the counter (consecutive, not cumulative)."""
        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        for _ in range(2):
            with pytest.raises(ValidationError):
                auth_service.change_password(
                    user=test_user, old_password=_WRONG_PW, new_password="BrandNewP@ssw0rd9"
                )
        auth_service.verify_password_with_lockout(test_user, _OLD_PW)
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0

    def test_the_locked_account_is_refused_before_the_password_check(
        self, test_user: AppUser
    ) -> None:
        """A live lock refuses even the CORRECT password at the shared
        seam (the login_user doctrine: the lock expiry IS the gate)."""
        test_user.set_password(_OLD_PW)
        test_user.locked_until = timezone.now() + timedelta(
            minutes=10
        )
        test_user.save(update_fields=["locked_until"])
        with pytest.raises(ValidationError) as excinfo:
            auth_service.verify_password_with_lockout(test_user, _OLD_PW)
        assert "locked" in str(excinfo.value).lower()


class TestTheTwoNewRateLimits:
    def test_change_password_view_carries_the_ratelimit(self) -> None:
        source = AUTH_VIEWS.read_text(encoding="utf-8")
        assert 'rate="config.ratelimits.change_password_user"' in source, (
            "audit 1's M-03: change_password_view needs @ratelimit"
        )

    def test_webauthn_remove_view_carries_the_ratelimit(self) -> None:
        source = AUTH_VIEWS.read_text(encoding="utf-8")
        assert 'rate="config.ratelimits.webauthn_remove_user"' in source, (
            "the audit's unnamed gap: webauthn_remove_view verifies a "
            "password and needs @ratelimit too"
        )

    def test_the_knobs_ship_in_settings_and_ratelimits(self) -> None:
        """The knobs are plain settings constants (the house pattern —
        LOGIN_RATELIMIT_* et al. are not config()-read either, so no
        .env.example rows; the env sweep stays zero-drift)."""
        assert settings.CHANGE_PASSWORD_RATELIMIT_USER == "5/minute"
        assert settings.WEBAUTHN_REMOVE_RATELIMIT_USER == "5/minute"
        ratelimits_source = Ratelimits_FILE.read_text(encoding="utf-8")
        assert "def change_password_user(" in ratelimits_source
        assert "def webauthn_remove_user(" in ratelimits_source
