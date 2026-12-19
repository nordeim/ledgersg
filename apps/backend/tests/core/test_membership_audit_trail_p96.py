"""P96 — the membership audit trail (audit A13's privileged-change half).

Every membership mutation ends in ``logger.info(...)`` only — who became
Owner, who was revoked, whose role changed is ABSENT from the immutable
log. The audit's fix: "audit-log every change".

The fix (T4): each membership mutation (invite / accept / revoke /
role change) emits an ``AuditEventLog.emit(...)`` row through the
SECURITY DEFINER writer — entity ``core.user_organisation``, the
existing verb vocabulary (CREATE / UPDATE / DELETE), old/new role
payloads. The schema's emission whitelist gains
``('core', 'user_organisation')`` (the membership row carries org_id —
the org derivation is sound), v1.2.7.
"""

import uuid

import pytest
from django.utils import timezone

from apps.core.models import AuditEventLog, Role, UserOrganisation
from apps.core.services import membership_service
from tests.conftest import create_test_contact  # noqa: F401 — fixture chain


@pytest.fixture
def owner_bundle(test_organisation, test_user):
    return UserOrganisation.objects.get(user=test_user, org=test_organisation)


def _member_role(org) -> Role:
    return Role.objects.create(
        org=org,
        name="Member",
        description="plain member",
        can_view_reports=True,
        is_system=False,
    )


def _invitee(email="invitee@example.com", *, verified=False):
    from apps.core.models import AppUser

    # P155 (the P150 conftest precedent): the accept-path fixture carries
    # the verified stamp — the accept gate refuses an unverified accepter.
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="Invitee",
        is_active=True,
        email_verified_at=timezone.now() if verified else None,
    )


class TestMembershipAuditTrail:
    @pytest.mark.django_db
    def test_invite_emits_a_create_event(self, test_organisation, owner_bundle, test_user):
        role = _member_role(test_organisation)
        _invitee("invitee@example.com")  # the invite path needs the user
        before = AuditEventLog.objects.count()
        membership = membership_service.invite_member(
            org=test_organisation,
            invited_by=test_user,
            email="invitee@example.com",
            role_id=role.id,
            actor=owner_bundle,
        )
        assert AuditEventLog.objects.count() == before + 2, (  # P126: the app emit + the trigger
            "the invite must land in the immutable audit log (A13)"
        )
        row = AuditEventLog.objects.order_by("-id").first()
        assert row.action == "CREATE"
        assert row.entity_schema == "core"
        assert row.entity_table == "user_organisation"
        assert str(row.entity_id) == str(membership.id)
        assert row.user_id == test_user.id, "the ACTOR is the audited user"

    @pytest.mark.django_db
    def test_role_change_emits_old_and_new_role(self, test_organisation, owner_bundle, test_user):

        member_role = _member_role(test_organisation)
        admin_role = Role.objects.create(
            org=test_organisation,
            name="Admin",
            description="admin",
            can_manage_users=True,
            can_view_reports=True,
            is_system=False,
        )
        invitee = _invitee()
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=test_organisation,
            role=member_role,
            is_default=False,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )

        # P139 in-step: the privileged-role grant needs the target's
        # confirmed second factor (the approvers/admins doctrine)
        import pyotp

        from apps.core.services import mfa_service

        invitee.set_password("testpassword123")  # the re-auth's fixture password
        invitee.save()
        secret = mfa_service.begin_enrollment(invitee, "testpassword123")["secret"]
        mfa_service.confirm_enrollment(
            invitee, pyotp.TOTP(secret).now(), "testpassword123"
        )

        before = AuditEventLog.objects.count()
        membership_service.change_member_role(
            org=test_organisation,
            membership=membership,
            new_role_id=admin_role.id,
            actor=owner_bundle,
        )
        assert AuditEventLog.objects.count() == before + 2  # P126: the app emit + the trigger row
        row = AuditEventLog.objects.order_by("-id").first()
        assert row.action == "UPDATE"
        assert row.entity_table == "user_organisation"
        assert str(row.entity_id) == str(membership.id)
        # the old/new payloads carry the roles (the privileged change's
        # evidence)
        assert row.old_data and "Member" in str(row.old_data)
        assert row.new_data and "Admin" in str(row.new_data)

    @pytest.mark.django_db
    def test_revoke_emits_a_delete_event(self, test_organisation, owner_bundle, test_user):
        member_role = _member_role(test_organisation)
        invitee = _invitee("gone@example.com")
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=test_organisation,
            role=member_role,
            is_default=False,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )

        before = AuditEventLog.objects.count()
        membership_service.revoke_membership(
            org=test_organisation, membership=membership, actor=owner_bundle
        )
        assert AuditEventLog.objects.count() == before + 2  # P126: the app emit + the trigger row
        row = AuditEventLog.objects.order_by("-id").first()
        assert row.action == "DELETE"
        assert str(row.entity_id) == str(membership.id)
        assert row.org_id == test_organisation.id, (
            "the revoked membership's org must be derived (the row is "
            "gone — the emission precedes the delete inside the atomic block)"
        )

    @pytest.mark.django_db
    def test_email_invitation_grant_emits_a_create_event(
        self, test_organisation, owner_bundle, test_user
    ):
        from apps.core.services import email_invitation_service

        before = AuditEventLog.objects.count()
        invitation = email_invitation_service.invite_unregistered(
            org=test_organisation,
            invited_by=test_user,
            email="brand-new@example.com",
            role_id=_member_role(test_organisation).id,
            actor=owner_bundle,
        )
        # P126: the app emit + the app_user trigger row;
        # P133: + the email_invitation trigger row
        # P197: + the email_outbox transport rows' evidence (the queue
        # CREATE + the sent STAMP — the invitation email's durable
        # delivery lifecycle)
        assert AuditEventLog.objects.count() == before + 5
        # P197: the invitation's OWN row (the outbox transport rows land
        # after it — the last row is the outbox's stamp UPDATE)
        row = (
            AuditEventLog.objects.filter(entity_table="email_invitation")
            .order_by("-id")
            .first()
        )
        assert row.action == "CREATE"
        assert row.entity_schema == "core"
        assert row.entity_table == "email_invitation"
        assert str(row.entity_id) == str(invitation.id)
        assert row.org_id == test_organisation.id

    @pytest.mark.django_db
    def test_accept_emits_an_update_event(self, test_organisation, owner_bundle, test_user):
        member_role = _member_role(test_organisation)
        invitee = _invitee("accepter@example.com", verified=True)
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=test_organisation,
            role=member_role,
            is_default=False,
            invited_at=timezone.now(),
            accepted_at=None,
        )

        before = AuditEventLog.objects.count()
        membership_service.accept_membership(membership, invitee)
        assert AuditEventLog.objects.count() == before + 2  # P126: the app emit + the trigger row
        row = AuditEventLog.objects.order_by("-id").first()
        assert row.action == "UPDATE"
        assert str(row.entity_id) == str(membership.id)
