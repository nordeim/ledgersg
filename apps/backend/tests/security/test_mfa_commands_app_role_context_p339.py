"""P339/C2 — the MFA management commands under the RUNTIME role (the
2026-12-31_1 report's MFA-03, validated at source).

``core.totp_device`` carries RLS (enabled AND forced) with the SELECT
policy ``core.current_user_id() = user_id`` and the UPDATE policy
``current_org_id() IS NULL AND current_user_id() = user_id``. The two
operator commands — ``mfa_reseal_devices`` (the key-rotation completion
step) and ``mfa_unlock_totp_device`` — queried the table with NO tenant
context, so their tests (which run as the superuser) never saw what the
runtime role sees: under ``ledgersg_app`` the reseal reports
``live devices: 0`` and exits 0 — an operator could then unset
``MFA_ENCRYPTION_KEY_PREVIOUS`` and leave every TOTP secret
undecryptable until the next boot gate; the unlock reports "no live
device" for a cap-locked account.

The fix: both commands run their reads AND writes under a per-user
context (``common.tenant_context.user_context`` — ``app.current_user_id``
ONLY; the UPDATE policy also demands ``app.current_org_id`` be NULL, so
the org-scoped ``tenant_context`` cannot serve). These rows exercise the
commands through a real app-role session (``SET LOCAL ROLE
ledgersg_app`` — the P244/P285 two-role idiom) and would fail on the
P338 tree.
"""

from __future__ import annotations

import io
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from django.core.management import call_command
from django.db import connection, transaction

from common.tenant_context import user_context

if TYPE_CHECKING:
    from apps.core.models import AppUser, TotpDevice

pytestmark = pytest.mark.django_db


def _live_device(test_user: AppUser, *, locked: bool = False) -> TotpDevice:
    from django.utils import timezone as dj_tz

    from apps.core.models import TotpDevice

    device, _ = TotpDevice.objects.get_or_create(
        user=test_user,
        defaults={"confirmed_at": dj_tz.now()},
    )
    if locked:
        TotpDevice.objects.filter(pk=device.pk).update(
            locked_until=dj_tz.now() + timedelta(days=36500),
            lock_count=10,
            failed_attempts=0,
        )
    return TotpDevice.objects.get(pk=device.pk)


def _as_app_role(command: str, *args: str, **options: str | bool) -> str:
    """Run a management command inside a REAL ``ledgersg_app`` session.

    ``SET LOCAL ROLE`` inside the test's transaction makes the ORM
    connection's ``current_user`` the runtime role — RLS applies exactly
    as it does in production (the superuser bypass is gone for the
    block's duration); ``RESET ROLE`` restores the suite's own role
    before the assertions read the row back.
    """
    out = io.StringIO()
    with transaction.atomic():
        with connection.cursor() as cur:
            cur.execute("SET LOCAL ROLE ledgersg_app")
        try:
            call_command(command, *args, stdout=out, **options)
        finally:
            with connection.cursor() as cur:
                cur.execute("RESET ROLE")
    return out.getvalue()


class TestTheResealUnderTheRuntimeRole:
    def test_c2a_the_live_device_is_discovered(self, test_user: AppUser) -> None:
        """The headline defect: the discovery must SEE the runtime role's
        RLS-hidden rows (RED on P338: ``live devices: 0``)."""
        _live_device(test_user)
        out = _as_app_role("mfa_reseal_devices")
        assert "live devices: 1" in out, out

    def test_c2b_a_dry_run_touches_nothing(
        self, test_user: AppUser, settings: object
    ) -> None:
        device = _live_device(test_user)
        before = device.secret
        out = _as_app_role("mfa_reseal_devices")
        assert "DRY-RUN" in out
        device.refresh_from_db()
        assert device.secret == before

    def test_c2c_the_superuser_shell_still_sees_the_same_count(
        self, test_user: AppUser
    ) -> None:
        """Default parity: the dev shell (the owner role, RLS bypassed)
        answers the identical discovery — the context is a no-op there."""
        _live_device(test_user)
        out = io.StringIO()
        call_command("mfa_reseal_devices", stdout=out)
        assert "live devices: 1" in out.getvalue()


class TestTheUnlockUnderTheRuntimeRole:
    def test_c2d_the_cap_locked_device_is_found(
        self, test_user: AppUser
    ) -> None:
        """RED on P338: ``no live device … nothing to unlock``."""
        _live_device(test_user, locked=True)
        out = _as_app_role("mfa_unlock_totp_device", user=test_user.email)
        assert "no live device" not in out, out
        assert "would unlock" in out, out

    def test_c2e_the_commit_lands_under_the_runtime_role(
        self, test_user: AppUser
    ) -> None:
        """The write itself: the ladder reset reaches the row through
        the UPDATE policy (``current_org_id`` NULL + the user match)."""
        device = _live_device(test_user, locked=True)
        _as_app_role(
            "mfa_unlock_totp_device", user=test_user.email, commit=True
        )
        device.refresh_from_db()
        assert device.locked_until is None
        assert device.lock_count == 0

    def test_c2f_the_unknown_user_report_is_unchanged(
        self, test_user: AppUser
    ) -> None:
        with pytest.raises(Exception, match="no user with email"):
            _as_app_role("mfa_unlock_totp_device", user="nobody@example.sg")


class TestTheContextSeam:
    def test_c2g_user_context_sets_only_the_user_guc(self) -> None:
        """``app.current_user_id`` is set for the block and cleared after;
        ``app.current_org_id`` is NEVER set by this seam (the UPDATE
        policy's NULL requirement)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT current_setting('app.current_user_id', true), "
                "current_setting('app.current_org_id', true)"
            )
            before_user, before_org = cur.fetchone()
        assert before_user in (None, "")
        with user_context("11111111-1111-1111-1111-111111111111"), connection.cursor() as cur:
            cur.execute(
                "SELECT current_setting('app.current_user_id', true), "
                "current_setting('app.current_org_id', true)"
            )
            inside_user, inside_org = cur.fetchone()
        assert inside_user == "11111111-1111-1111-1111-111111111111"
        assert inside_org in (None, "")
        with connection.cursor() as cur:
            cur.execute("SELECT current_setting('app.current_user_id', true)")
            assert cur.fetchone()[0] in (None, "")
