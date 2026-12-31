"""P336 / A8 — the operator unlock's audit attribution + the break-glass
sweeper's runtime guard (the 2026-12-31_1 report's MFA-08, LOW).

Two defects at source:
- ``mfa_unlock_totp_device`` wrote its ``MFA_DEVICE_OPERATOR_UNLOCK``
  audit row with ``user_id`` = the TARGET account — the operator who
  ran the command was unrecorded, so the trail read as if the locked
  user had unlocked themselves.
- ``filing_break_glass_service._expire_stale`` guarded an f-string SQL
  interpolation with a bare ``assert`` — stripped under ``python -O``.

The contract: ``--as-user`` names the operating account; the row's
subject stays the unlocked account (the schema's own law —
``audit.append_event`` refuses an auth-shape row whose ``entity_id``
differs from ``user_id``, proven by the first GREEN run) and
``new_data`` records the operator explicitly (``actor``,
``actor_user_id``, ``actor_email``). Without ``--as-user`` the legacy
shape holds, marked ``actor: "unattributed"`` — never a silent
implication that the target acted. The sweeper's guard is a
``TypeError`` that survives ``-O``.
"""

from __future__ import annotations

from datetime import timedelta

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, AuditEventLog, TotpDevice
from apps.core.services import filing_break_glass_service
from common.mfa_crypto import seal

pytestmark = pytest.mark.django_db


def _locked_user(email: str) -> AppUser:
    user = AppUser.objects.create(
        email=email, full_name=f"P336 {email}", is_active=True, email_verified_at=dj_tz.now()
    )
    TotpDevice.objects.create(
        user=user,
        secret=seal("JBSWY3DPEHPK3PXP"),
        confirmed_at=dj_tz.now(),
        locked_until=dj_tz.now() + timedelta(minutes=15),
        lock_count=3,
        failed_attempts=5,
    )
    return user


def _operator(email: str) -> AppUser:
    return AppUser.objects.create(
        email=email, full_name=f"P336 op {email}", is_active=True, email_verified_at=dj_tz.now()
    )


class TestTheOperatorUnlockNamesItsActor:
    def test_as_user_puts_the_operator_on_the_row(self) -> None:
        target = _locked_user("p336-a8-target@ledgersg.sg")
        operator = _operator("p336-a8-operator@ledgersg.sg")

        call_command(
            "mfa_unlock_totp_device",
            "--user", target.email,
            "--commit",
            "--as-user", operator.email,
        )

        row = AuditEventLog.objects.get(action="MFA_DEVICE_OPERATOR_UNLOCK")
        assert row.new_data is not None
        # the schema's law: the auth-shape row's subject IS the unlocked
        # account (append_event refuses entity_id != user_id) — the
        # OPERATOR is recorded explicitly beside it
        assert row.user_id == target.id and row.entity_id == target.id
        assert row.new_data["actor"] == "operator"
        assert row.new_data["actor_user_id"] == str(operator.id)
        assert row.new_data["actor_email"] == operator.email
        target.refresh_from_db()
        device = TotpDevice.objects.get(user=target)
        assert device.locked_until is None and device.lock_count == 0

    def test_without_as_user_the_row_is_marked_unattributed(self) -> None:
        target = _locked_user("p336-a8-legacy@ledgersg.sg")

        call_command("mfa_unlock_totp_device", "--user", target.email, "--commit")

        row = AuditEventLog.objects.get(action="MFA_DEVICE_OPERATOR_UNLOCK")
        assert row.new_data is not None
        assert row.user_id == target.id, "the legacy shape holds"
        assert row.new_data["actor"] == "unattributed", (
            "the trail never implies the locked account unlocked itself"
        )

    def test_an_unknown_operator_is_refused_before_any_write(self) -> None:
        target = _locked_user("p336-a8-unknown@ledgersg.sg")

        with pytest.raises(CommandError):
            call_command(
                "mfa_unlock_totp_device",
                "--user", target.email,
                "--commit",
                "--as-user", "nobody-p336@ledgersg.sg",
            )

        assert not AuditEventLog.objects.filter(action="MFA_DEVICE_OPERATOR_UNLOCK").exists()
        assert TotpDevice.objects.get(user=target).locked_until is not None


class TestTheBreakGlassSweepersGuardSurvivesOptimisation:
    def test_a_non_uuid_org_id_is_a_type_error(self) -> None:
        with pytest.raises(TypeError):
            filing_break_glass_service._expire_stale("not-a-uuid")  # type: ignore[arg-type]
