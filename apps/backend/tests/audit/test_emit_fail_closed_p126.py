"""P126 — the fail-closed audit emission (audit 1's M-03, the emit leg).

The 2026-12-07 independent audit (report 1, M-03): "Where emission
is app-level, failures are logged and swallowed … For
security-relevant emissions (role changes, filing), fail closed or
enqueue and retry with an alert."

The P126 contract:

- ``AuditEventLog.emit`` gains ``critical: bool = False``. The
  DEFAULT keeps the loud-swallow contract (an observability row must
  never break the operation it observes — the auth/PDPA/breach/
  Peppol emissions stay fail-open);
- ``critical=True`` re-raises after logging at ERROR: the caller's
  transaction rolls back, so the privileged mutation and its audit
  row are ATOMIC — a role change that cannot be audited does not
  happen;
- the membership audit helper passes ``critical=True`` for every
  privileged membership mutation (invite / accept / role change /
  removal — the audit's "role changes"); filing needs no app-level
  emission (it is trigger-covered on gst.return, one of the 8
  original triggers).
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import mock

import pytest
from django.utils import timezone

from apps.core.models import AuditEventLog, Role, UserOrganisation
from apps.core.services import membership_service

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _always_raise(*_a, **_kw) -> None:
    raise RuntimeError("append_event down (P126 test)")


class TestTheEmitContract:
    def test_default_emission_still_swallows(self, test_organisation) -> None:
        """The fail-open default is UNCHANGED: an observability
        emission failure is logged and swallowed — the audited
        operation itself must not break."""
        with mock.patch(
            "apps.core.models.audit_event_log.connection.cursor",
            side_effect=RuntimeError("append_event down"),
        ):
            result = AuditEventLog.emit(
                user_id=None,
                action="LOGIN",
                entity_schema="core",
                entity_table="app_user",
                entity_id=None,
            )
        assert result is None  # swallowed, never raised

    def test_critical_emission_fails_closed(self, test_organisation) -> None:
        """RED for the leg: a critical emission re-raises — the
        security-relevant audit row is not silently lost."""
        with mock.patch(
            "apps.core.models.audit_event_log.connection.cursor",
            side_effect=RuntimeError("append_event down"),
        ), pytest.raises(RuntimeError, match="append_event down"):
            AuditEventLog.emit(
                user_id=None,
                action="ROLE_CHANGE",
                entity_schema="core",
                entity_table="user_organisation",
                entity_id=None,
                critical=True,
            )

    def test_critical_emission_succeeds_normally_when_the_writer_is_up(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The critical path is free when nothing fails — the row
        lands and the id returns (no behavior change on the happy
        path)."""
        membership = UserOrganisation.objects.filter(
            org=test_organisation, user=test_user
        ).first()
        row_id = AuditEventLog.emit(
            user_id=test_user.id,
            action="UPDATE",  # the vocabulary word the helper uses
            entity_schema="core",
            entity_table="user_organisation",
            entity_id=membership.id,
            critical=True,
        )
        assert row_id is not None
        assert AuditEventLog.objects.filter(id=row_id).exists()


class TestTheMembershipAtomicRollback:
    def test_role_change_rolls_back_when_the_audit_row_cannot_land(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """RED for the leg: the audit's own remedy — a role change
        whose audit row cannot land does NOT happen (the mutation and
        its audit row are atomic). The real emit's critical re-raise
        is pinned above; this test pins the chain the audit cares
        about: the helper requests the fail-closed emission, does not
        swallow it, and the service's transaction rolls the role
        change back with it."""
        import uuid as _uuid

        from apps.core.models import AppUser

        uid = _uuid.uuid4()
        member = AppUser.objects.create(
            id=uid, email=f"p126t_{uid.hex[:8]}@example.com",
            full_name="P126 Target", is_active=True,
        )
        viewer = Role.objects.create(
            org=test_organisation, name=f"p126-viewer-{uid.hex[:6]}",
        )
        admin = Role.objects.create(
            org=test_organisation, name=f"p126-admin-{uid.hex[:6]}",
            can_manage_users=True,
        )
        membership = UserOrganisation.objects.create(
            org=test_organisation, user=member, role=viewer,
            accepted_at=timezone.now(),
        )
        # P139 in-step: the privileged-role grant needs the target's
        # confirmed second factor (enrolled BEFORE the writer goes down
        # — the enrollment's own audit row rides the healthy writer)
        import pyotp

        from apps.core.services import mfa_service

        member.set_password("testpassword123")  # the re-auth's fixture password
        member.save()
        secret = mfa_service.begin_enrollment(member, "testpassword123")["secret"]
        mfa_service.confirm_enrollment(
            member, pyotp.TOTP(secret).now(), "testpassword123"
        )

        with mock.patch.object(
            AuditEventLog,
            "emit",
            side_effect=RuntimeError("append_event down (P126 test)"),
        ) as emit_mock, pytest.raises(RuntimeError, match="append_event down"):
            membership_service.change_member_role(
                org=test_organisation,
                membership=membership,
                new_role_id=admin.id,
            actor=None,
            )

        # the emission was requested FAIL-CLOSED (the M-03 contract)
        assert emit_mock.call_args.kwargs.get("critical") is True
        # ...and the role change rolled back with its audit row
        membership.refresh_from_db()
        assert membership.role_id == viewer.id, (
            "the role change must roll back with its audit row — a "
            "role change that cannot be audited does not happen"
        )

    def test_role_change_lands_when_the_writer_is_up(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The happy path is unchanged: the role change lands, its
        audit row lands (critical does not mean fragile)."""
        import uuid as _uuid

        from apps.core.models import AppUser

        uid = _uuid.uuid4()
        member = AppUser.objects.create(
            id=uid, email=f"p126o_{uid.hex[:8]}@example.com",
            full_name="P126 OK", is_active=True,
        )
        viewer = Role.objects.create(
            org=test_organisation, name=f"p126-v-{uid.hex[:6]}",
        )
        membership = UserOrganisation.objects.create(
            org=test_organisation, user=member, role=viewer,
            accepted_at=timezone.now(),
        )
        admin = Role.objects.create(
            org=test_organisation, name=f"p126-a-{uid.hex[:6]}", can_manage_users=True,
        )
        # P139 in-step: the privileged-role grant needs the target's
        # confirmed second factor (the approvers/admins doctrine)
        import pyotp

        from apps.core.services import mfa_service

        member.set_password("testpassword123")  # the re-auth's fixture password
        member.save()
        secret = mfa_service.begin_enrollment(member, "testpassword123")["secret"]
        mfa_service.confirm_enrollment(
            member, pyotp.TOTP(secret).now(), "testpassword123"
        )
        changed = membership_service.change_member_role(
            org=test_organisation,
            membership=membership,
            new_role_id=admin.id,
        actor=None,
        )
        assert changed.role_id == admin.id
        assert AuditEventLog.objects.filter(
            entity_table="user_organisation", entity_id=membership.id
        ).exists()
