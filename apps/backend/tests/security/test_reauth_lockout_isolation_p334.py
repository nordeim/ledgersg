"""P334 / Wave D1 — the re-auth lockout lives on the SESSION lane, not
the account (report 4's L-02, standing since P330).

One shared verifier (``verify_password_with_lockout``) backs the login
ceremony AND the seven token-bearing password re-auth seams (MFA
enrol / confirm / deactivate, passkey add ×2 / remove, change-password).
Every wrong re-auth password incremented ``failed_login_attempts`` — so
five wrong passwords in a minute through a STOLEN session locked the
legitimate user out of their own account (a DoS with a 15-minute
lifetime, with the ACCOUNT_LOCKED audit row naming the victim).

The fix: ``reauth=True`` on the token-bearing seams — a wrong password
counts in the cache (5 / 15 min, atomic ``incr``) and the threshold
answers the typed ``reauth_locked``; the account row's counter and lock
are never touched, ``login_user`` with the right password still
succeeds, and no ``ACCOUNT_LOCKED`` row is forged against the user.
The login ceremony (``begin_login``) keeps the account counter.

Measured RED on the P333 tree: after five wrong ``deactivate`` calls
``failed_login_attempts == 5`` and ``locked_until`` was set.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

import pytest
from django.core.cache import cache
from django.utils import timezone

from apps.core.models import AuditEventLog
from apps.core.services import auth_service, mfa_service
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

OLD_PW = "CorrectHorse9!"
WRONG_PW = "wrong-password-1"
NEW_PW = "AnotherNewP@ssw0rd7"


def _clear_reauth(user: AppUser) -> None:
    cache.delete_many(
        [f"reauth:failures:{user.pk}", f"reauth:locked:{user.pk}"]
    )


@pytest.fixture(autouse=True)
def _isolated_reauth_cache(test_user: AppUser) -> Iterator[None]:
    """The testing cache is a SHARED Redis db — clear this user's
    re-auth keys on both sides of every row."""
    _clear_reauth(test_user)
    yield
    _clear_reauth(test_user)


def _armed(test_user: AppUser) -> AppUser:
    test_user.set_password(OLD_PW)
    test_user.save(update_fields=["password"])
    return test_user


class TestTheReauthLockoutIsNotTheAccountLock:
    def test_d1a_five_wrong_reauth_passwords_never_touch_the_account(
        self, test_user: AppUser
    ) -> None:
        """THE row: the threshold is reached on the re-auth lane only."""
        user = _armed(test_user)
        for _ in range(4):
            with pytest.raises(ValidationError) as excinfo:
                mfa_service.deactivate(user=user, password=WRONG_PW)
            assert getattr(excinfo.value, "code", None) != "reauth_locked"
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0, (
            "a wrong RE-AUTH password must not count against the account"
        )
        assert test_user.locked_until is None
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.deactivate(user=user, password=WRONG_PW)
        assert getattr(excinfo.value, "code", None) == "reauth_locked", (
            "the 5th wrong re-auth password answers the typed reauth_locked"
        )
        test_user.refresh_from_db()
        assert test_user.locked_until is None, "the account is NOT locked"
        assert test_user.failed_login_attempts == 0
        assert not AuditEventLog.objects.filter(
            user_id=test_user.id, action="ACCOUNT_LOCKED"
        ).exists(), "no ACCOUNT_LOCKED row is forged against the user"

    def test_d1b_the_reauth_lock_is_live_for_a_correct_password(
        self, test_user: AppUser
    ) -> None:
        """Fail closed on the lane: once the re-auth threshold is
        reached, even the RIGHT password is refused there for the
        window — the attacker's brute force stops."""
        user = _armed(test_user)
        for _ in range(5):
            with pytest.raises(ValidationError):
                mfa_service.deactivate(user=user, password=WRONG_PW)
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.deactivate(user=user, password=OLD_PW)
        assert getattr(excinfo.value, "code", None) == "reauth_locked"

    def test_d1c_the_user_can_still_sign_in_during_a_reauth_lock(
        self, test_user: AppUser
    ) -> None:
        """The victim's remedy: the account lockout never happened, so
        the ordinary login ceremony answers exactly as before."""
        user = _armed(test_user)
        for _ in range(5):
            with pytest.raises(ValidationError):
                mfa_service.deactivate(user=user, password=WRONG_PW)
        tokens = auth_service.login_user(
            email=test_user.email, password=OLD_PW
        )
        assert tokens, "login with the correct password must succeed"

    def test_d1d_change_password_rides_the_same_lane(
        self, test_user: AppUser
    ) -> None:
        user = _armed(test_user)
        for _ in range(5):
            with pytest.raises(ValidationError):
                auth_service.change_password(
                    user=user, old_password=WRONG_PW, new_password=NEW_PW
                )
        test_user.refresh_from_db()
        assert test_user.locked_until is None
        with pytest.raises(ValidationError) as excinfo:
            auth_service.change_password(
                user=user, old_password=WRONG_PW, new_password=NEW_PW
            )
        assert getattr(excinfo.value, "code", None) == "reauth_locked"

    def test_d1e_a_correct_reauth_resets_the_lane_counter(
        self, test_user: AppUser
    ) -> None:
        """The counter is consecutive: two failures, a success, then
        four more failures stay under the threshold."""
        user = _armed(test_user)
        for _ in range(2):
            with pytest.raises(ValidationError):
                mfa_service.deactivate(user=user, password=WRONG_PW)
        # a correct re-auth succeeds (the deactivate needs an enrolled
        # device — use change_password as the succeeding re-auth here)
        auth_service.change_password(
            user=user, old_password=OLD_PW, new_password=NEW_PW
        )
        test_user.refresh_from_db()
        test_user.set_password(OLD_PW)
        test_user.save(update_fields=["password"])
        for _ in range(4):
            with pytest.raises(ValidationError) as excinfo:
                mfa_service.deactivate(user=user, password=WRONG_PW)
            assert getattr(excinfo.value, "code", None) != "reauth_locked"
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.deactivate(user=user, password=WRONG_PW)
        assert getattr(excinfo.value, "code", None) == "reauth_locked"

    def test_d1f_a_locked_account_is_still_refused_at_a_reauth_seam(
        self, test_user: AppUser
    ) -> None:
        """Fail closed: the ACCOUNT lock (the login lane's) is honoured
        at every seam with the canonical ``account_locked`` copy."""
        user = _armed(test_user)
        type(user).objects.filter(pk=user.pk).update(
            locked_until=timezone.now() + timedelta(minutes=10),
            failed_login_attempts=5,
        )
        # the verifier reads the object it is handed (the request's
        # request.user) — refresh so the row's lock is visible
        test_user.refresh_from_db()
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.deactivate(user=test_user, password=OLD_PW)
        assert getattr(excinfo.value, "code", None) == "account_locked"


class TestTheLoginCeremonyKeepsTheAccountCounter:
    def test_d1g_login_failures_still_count_on_the_account(
        self, test_user: AppUser
    ) -> None:
        user = _armed(test_user)
        from common.exceptions import ValidationError  # noqa: PLC0415

        with pytest.raises(ValidationError):
            auth_service.login_user(email=user.email, password=WRONG_PW)
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 1, (
            "the LOGIN ceremony keeps the P101 account counter"
        )
