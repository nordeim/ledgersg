"""P96 — the actor-hierarchy guards on membership mutations (audit A09).

The audit's hostile-takeover scenario: a user with ``can_manage_users``
(an Admin) can assign the **Owner** role to themselves, or demote/revoke
other Owners — ``membership_service`` receives NO actor at all; the views
gate only on ``CanManageUsers``. The last-Owner guard exists; the
hierarchy does not.

The fix (T3): the membership service functions receive the acting
member and enforce the rank contract — Owner(3) > can_manage_users(2) >
member(1). Only an Owner may assign or revoke the Owner role; nobody
may assign a role above their own rank; nobody may change or revoke a
member who outranks them. The existing last-Owner guard stays.
"""

import uuid
from datetime import datetime

import pytest

from apps.core.models import AppUser, Role, UserOrganisation
from apps.core.services import membership_service
from common.exceptions import ValidationError


def _role(org, name: str, **flags) -> Role:
    """A role with the fixture-Owner shape; flags default to a plain
    member (no capabilities)."""
    base = {
        "can_manage_org": False,
        "can_manage_users": False,
        "can_manage_coa": False,
        "can_create_invoices": False,
        "can_approve_invoices": False,
        "can_void_invoices": False,
        "can_create_journals": False,
        "can_manage_banking": False,
        "can_file_gst": False,
        "can_view_reports": True,
        "can_export_data": False,
        "is_system": False,
    }
    base.update(flags)
    return Role.objects.create(org=org, name=name, description=f"{name} role", **base)


def _admin_role(org) -> Role:
    return _role(org, "Admin", can_manage_users=True)


def _member_and_membership(org, role: Role, email: str):
    # P150/H-01: the standing grandfather stamp — this file's members
    # ride privileged roles at the role-grant seam; the hierarchy
    # doctrine under test is not the enrolment one (the dedicated
    # test_mfa_enrolment_gate_p150.py owns that)
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"User {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
        # P154 (audit 2's M-03): the verified stamp — this file grants
        # filing-capable roles at the role-grant seam; the hierarchy
        # doctrine under test is not the verification one (the dedicated
        # P154 suite owns that doctrine)
        email_verified_at=datetime.now(),
    )
    membership = UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=False,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )
    return user, membership


def _second_factor(user):
    """P139 in-step: the privileged-role grant needs the target's
    confirmed second factor (the approvers/admins doctrine) — enroll
    one through the service seam."""
    import pyotp

    from apps.core.services import mfa_service

    user.set_password("testpassword123")  # the re-auth's known fixture password
    user.save()
    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), "testpassword123")


@pytest.fixture
def owner_bundle(test_organisation, test_user):
    """The org's Owner membership (the fixture wires test_user as the
    Owner with the org-scoped Owner role)."""
    return UserOrganisation.objects.get(user=test_user, org=test_organisation)


class TestRoleHierarchy:
    @pytest.mark.django_db
    def test_admin_cannot_promote_themselves_to_owner(self, test_organisation, owner_bundle):
        admin_role = _admin_role(test_organisation)
        admin_user, admin_membership = _member_and_membership(
            test_organisation, admin_role, "admin@example.com"
        )
        target_role = owner_bundle.role

        with pytest.raises(ValidationError, match="(?i)owner"):
            membership_service.change_member_role(
                org=test_organisation,
                membership=admin_membership,
                new_role_id=target_role.id,
                actor=admin_membership,
            )
        admin_membership.refresh_from_db()
        assert admin_membership.role_id == admin_role.id, "the self-promotion must not land"

    @pytest.mark.django_db
    def test_admin_cannot_invite_an_owner(self, test_organisation, owner_bundle):
        admin_role = _admin_role(test_organisation)
        admin_user, admin_membership = _member_and_membership(
            test_organisation, admin_role, "admin@example.com"
        )
        # the invite path needs the target user to exist (the lookup is
        # by email — a registered email reaches invite_member)
        AppUser.objects.create(
            id=uuid.uuid4(),
            email="victim@example.com",
            full_name="Invitee",
            is_active=True,
        )

        with pytest.raises(ValidationError, match="(?i)owner"):
            membership_service.invite_member(
                org=test_organisation,
                invited_by=admin_user,
                email="victim@example.com",
                role_id=owner_bundle.role.id,
                actor=admin_membership,
            )

    @pytest.mark.django_db
    def test_admin_cannot_change_or_revoke_an_owner(self, test_organisation, owner_bundle):
        admin_role = _admin_role(test_organisation)
        # a second owner exists so the last-Owner guard stays out of the way
        owner2_user, owner2 = _member_and_membership(
            test_organisation, owner_bundle.role, "owner2@example.com"
        )
        admin_user, admin_membership = _member_and_membership(
            test_organisation, admin_role, "admin@example.com"
        )

        with pytest.raises(ValidationError, match="(?i)owner|rank"):
            membership_service.change_member_role(
                org=test_organisation,
                membership=owner2,
                new_role_id=admin_role.id,
                actor=admin_membership,
            )
        with pytest.raises(ValidationError, match="(?i)owner|rank"):
            membership_service.revoke_membership(
                org=test_organisation, membership=owner2, actor=admin_membership
            )

    @pytest.mark.django_db
    def test_owner_may_grant_and_revoke_admin_and_owner(self, test_organisation, owner_bundle):
        admin_role = _admin_role(test_organisation)
        plain = _role(test_organisation, "Member")
        member_user, member_membership = _member_and_membership(
            test_organisation, plain, "member@example.com"
        )
        _second_factor(member_user)  # P139: the privileged grant's target

        # Owner promotes a member to Admin — allowed
        updated = membership_service.change_member_role(
            org=test_organisation,
            membership=member_membership,
            new_role_id=admin_role.id,
            actor=owner_bundle,
        )
        assert updated.role_id == admin_role.id

        # Owner grants Owner to the admin (a second Owner exists after) —
        # allowed
        granted = membership_service.change_member_role(
            org=test_organisation,
            membership=member_membership,
            new_role_id=owner_bundle.role.id,
            actor=owner_bundle,
        )
        assert granted.role_id == owner_bundle.role.id

        # Owner revokes the second Owner — allowed
        membership_service.revoke_membership(
            org=test_organisation, membership=member_membership, actor=owner_bundle
        )
        assert not UserOrganisation.objects.filter(id=member_membership.id).exists()

    @pytest.mark.django_db
    def test_admin_may_manage_at_or_below_their_own_rank(self, test_organisation, owner_bundle):
        admin_role = _admin_role(test_organisation)
        plain = _role(test_organisation, "Member")
        admin_user, admin_membership = _member_and_membership(
            test_organisation, admin_role, "admin@example.com"
        )
        member_user, member_membership = _member_and_membership(
            test_organisation, plain, "member@example.com"
        )
        _second_factor(member_user)  # P139: the privileged grant's target

        updated = membership_service.change_member_role(
            org=test_organisation,
            membership=member_membership,
            new_role_id=admin_role.id,
            actor=admin_membership,
        )
        assert updated.role_id == admin_role.id, (
            "an Admin may promote a Member to Admin (rank 2 -> 2)"
        )

    @pytest.mark.django_db
    def test_admin_cannot_grant_owner_over_the_email_path(self, test_organisation, owner_bundle):
        """The P89 email-invitation dispatch carries the same guard —
        the unregistered-email grant reaches the same roles."""
        from apps.core.services import email_invitation_service

        admin_role = _admin_role(test_organisation)
        admin_user, admin_membership = _member_and_membership(
            test_organisation, admin_role, "admin@example.com"
        )

        with pytest.raises(ValidationError, match="(?i)owner"):
            email_invitation_service.invite_unregistered(
                org=test_organisation,
                invited_by=admin_user,
                email="never-registered@example.com",
                role_id=owner_bundle.role.id,
                actor=admin_membership,
            )

    @pytest.mark.django_db
    def test_the_last_owner_guard_still_holds(self, test_organisation, owner_bundle):
        """The pre-existing last-Owner guard is untouched by the rank
        checks (the Owner demoting the LAST Owner — themselves — still
        raises last_owner)."""
        plain = _role(test_organisation, "Member")
        with pytest.raises(ValidationError, match="(?i)last"):
            membership_service.change_member_role(
                org=test_organisation,
                membership=owner_bundle,
                new_role_id=plain.id,
                actor=owner_bundle,
            )
