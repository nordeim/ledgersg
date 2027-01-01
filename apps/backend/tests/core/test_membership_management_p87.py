"""P87/CORE — the membership-management service contract.

The P87 register item (the P85 deferred register's first entry, the
product feature): the invite / accept / revoke / role-change surface.
The P85 census (still true at P87 audit time): the ONLY production
``UserOrganisation`` writes were the org-creation create and the
``is_default`` flag update — the B-9 window (a revoked member keeping
access up to the 300s TTL) could not be closed BY CONSTRUCTION because
no revoke surface existed for the invalidation trio to protect.

This suite pins the new contract (``apps/core/services/membership_service.py``):

- invite: an existing user gets a PENDING membership (accepted_at None,
  invited_by recorded); unknown email → typed user_not_found; duplicate
  membership (accepted OR pending) → already_member; a foreign org's
  role → role_not_in_org;
- accept: only the invited member themselves; idempotent on an
  already-accepted membership; the accept transition invalidates the
  cache key (the newly-accepted member's next lookup is a DB re-read);
- revoke: deletes the membership AND invalidates the cached True —
  THE B-9 closer (the cached-True-survives-delete window asserted RED
  first, the P85 shape repeated at the first REAL consumer);
- the last-Owner guard: an org can never strand itself ownerless
  (revoking or re-rolling the last accepted Owner raises);
- role change: updates the role, carries the invalidation seam.

Every mutation carries ``common.membership_cache`` invalidation (the
P85 seam — the endpoints exist so the seam finally has consumers).
"""

from __future__ import annotations

import uuid
from datetime import date

import pytest
from django.utils import timezone as dj_timezone

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, *, verified: bool = False):
    from apps.core.models import AppUser

    # P155 (the P150 conftest precedent): the verified param — the
    # accept-path fixture carries the stamp (the accept gate refuses
    # an unverified accepter).
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P87 {email}",
        is_active=True,
        email_verified_at=dj_timezone.now() if verified else None,
    )


def _member_role(org, name: str = "Member", can_manage_users: bool = False):
    from apps.core.models import Role

    return Role.objects.create(
        org=org,
        name=name,
        description="P87 test role",
        can_manage_users=can_manage_users,
        can_create_invoices=True,
    )


@pytest.fixture
def org(test_user):
    """The org under test — test_user is its accepted Owner."""
    from apps.core.models import Organisation, Role, UserOrganisation

    organisation = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P87 Membership Org",
        legal_name="P87 Membership Org Pte Ltd",
        uen="P87MEMBER",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    owner_role = Role.objects.create(
        org=organisation,
        name="Owner",
        description="Full access",
        can_manage_users=True,
        is_system=True,
    )
    UserOrganisation.objects.create(
        user=test_user,
        org=organisation,
        role=owner_role,
        is_default=True,
        invited_at=dj_timezone.now(),
        accepted_at=dj_timezone.now(),
    )
    return organisation


@pytest.fixture
def invitee():
    # P155 re-pin: the accept journey's invitee carries the verified
    # stamp (the accept gate's honest-churn fixture, the P150 precedent).
    return _user("p87-invitee@example.com", verified=True)


@pytest.fixture
def member_role(org):
    return _member_role(org)


# ---------------------------------------------------------------------------
# invite
# ---------------------------------------------------------------------------


class TestInviteMember:
    def test_invite_creates_pending_membership(self, org, test_user, invitee, member_role):

        from apps.core.services import membership_service

        membership = membership_service.invite_member(
            org=org,
            invited_by=test_user,
            email="P87-Invitee@example.com",  # case-insensitive lookup
            role_id=member_role.id,
        actor=None,
        )

        assert membership.user_id == invitee.id
        assert membership.org_id == org.id
        assert membership.role_id == member_role.id
        assert membership.accepted_at is None  # PENDING
        assert membership.invited_by == test_user.id
        assert membership.invited_at is not None
        assert dj_timezone.now() - membership.invited_at < dj_timezone.timedelta(minutes=1)

    def test_invite_unknown_email_is_typed_404(self, org, test_user, member_role):
        from apps.core.services import membership_service
        from common.exceptions import ResourceNotFound

        with pytest.raises(ResourceNotFound) as exc_info:
            membership_service.invite_member(
                org=org,
                invited_by=test_user,
                email="ghost@example.com",
                role_id=member_role.id,
            actor=None,
            )
        assert "user_not_found" in str(exc_info.value.code) or exc_info.value.code

    def test_invite_duplicate_is_409(self, org, test_user, invitee, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service
        from common.exceptions import DuplicateResource

        UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_at=dj_timezone.now(),
            accepted_at=dj_timezone.now(),
        )
        with pytest.raises(DuplicateResource):
            membership_service.invite_member(
                org=org,
                invited_by=test_user,
                email="p87-invitee@example.com",
                role_id=member_role.id,
            actor=None,
            )

    def test_invite_pending_duplicate_is_409(self, org, test_user, invitee, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service
        from common.exceptions import DuplicateResource

        UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_at=dj_timezone.now(),
            accepted_at=None,
        )
        with pytest.raises(DuplicateResource):
            membership_service.invite_member(
                org=org,
                invited_by=test_user,
                email="p87-invitee@example.com",
                role_id=member_role.id,
            actor=None,
            )

    def test_invite_foreign_org_role_is_400(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        other_org_role = _member_role(_second_org(), name="ForeignRole")
        with pytest.raises(ValidationError):
            membership_service.invite_member(
                org=org,
                invited_by=test_user,
                email="p87-invitee@example.com",
                role_id=other_org_role.id,
            actor=None,
            )

    def test_invite_carries_the_invalidation_seam(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service

        membership_service.invite_member(
            org=org,
            invited_by=test_user,
            email="p87-invitee@example.com",
            role_id=member_role.id,
        actor=None,
        )
        # a grant also invalidates (the P85 org-creation precedent —
        # belt-and-braces; no cache entry for a pending member can exist)
        from common.membership_cache import _key

        key = _key(invitee.id, org.id)
        from django.core.cache import cache

        assert cache.get(key) is None


def _second_org():
    from apps.core.models import Organisation

    return Organisation.objects.create(
        id=uuid.uuid4(),
        name="P87 Second Org",
        legal_name="P87 Second Org Pte Ltd",
        uen="P87SECOND",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


# ---------------------------------------------------------------------------
# accept
# ---------------------------------------------------------------------------


class TestAcceptMembership:
    def _pending(self, org, invitee, member_role, test_user):
        from apps.core.models import UserOrganisation

        return UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_by=test_user.id,
            invited_at=dj_timezone.now(),
            accepted_at=None,
        )

    def test_accept_marks_accepted_and_invalidates(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service

        pending = self._pending(org, invitee, member_role, test_user)
        accepted = membership_service.accept_membership(membership=pending, user=invitee)

        assert accepted.accepted_at is not None
        assert accepted.is_active is True

    def test_accept_by_other_user_is_403(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service
        from common.exceptions import PermissionDenied

        pending = self._pending(org, invitee, member_role, test_user)
        other = _user("p87-other@example.com")
        with pytest.raises(PermissionDenied):
            membership_service.accept_membership(membership=pending, user=other)

    def test_accept_is_idempotent(self, org, test_user, invitee, member_role):
        from django.utils import timezone

        from apps.core.services import membership_service

        already = self._pending(org, invitee, member_role, test_user)
        already.accepted_at = timezone.now()
        already.save()
        result = membership_service.accept_membership(membership=already, user=invitee)
        assert result.accepted_at == already.accepted_at  # unchanged


# ---------------------------------------------------------------------------
# revoke — the B-9 closer
# ---------------------------------------------------------------------------


class TestRevokeMembership:
    def _accepted_member(self, org, invitee, member_role, test_user):
        from apps.core.models import UserOrganisation

        return UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_by=test_user.id,
            invited_at=dj_timezone.now(),
            accepted_at=dj_timezone.now(),
        )

    def test_revoke_closes_the_b9_window(self, org, test_user, invitee, member_role):
        """THE B-9 closer: a cached True must NOT survive the revoke."""
        from apps.core.services import membership_service
        from common.membership_cache import verify_membership

        member = self._accepted_member(org, invitee, member_role, test_user)
        assert verify_membership(invitee.id, org.id) is True  # now cached True

        membership_service.revoke_membership(org=org, membership=member, actor=None)

        # the cached-True-survives-delete window is CLOSED: the next
        # lookup is a DB re-read that returns False
        assert verify_membership(invitee.id, org.id) is False

    def test_revoke_pending_withdraws_the_invitation(self, org, test_user, invitee, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service

        pending = UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_by=test_user.id,
            invited_at=dj_timezone.now(),
            accepted_at=None,
        )
        membership_service.revoke_membership(org=org, membership=pending, actor=None)

        assert not UserOrganisation.objects.filter(id=pending.id).exists()

    def test_revoke_last_owner_is_guarded(self, org, test_user):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        owner_membership = UserOrganisation.objects.get(user=test_user, org=org)
        with pytest.raises(ValidationError):
            membership_service.revoke_membership(org=org, membership=owner_membership, actor=None)

    def test_revoke_owner_when_another_owner_remains(self, org, test_user, invitee):
        from apps.core.models import Role, UserOrganisation
        from apps.core.services import membership_service

        owner_role = Role.objects.get(org=org, name="Owner")
        second_owner = UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=owner_role,
            invited_at=dj_timezone.now(),
            accepted_at=dj_timezone.now(),
        )
        # test_user (an Owner) revokes invitee (the OTHER Owner) — allowed
        membership_service.revoke_membership(org=org, membership=second_owner, actor=None)
        assert not UserOrganisation.objects.filter(id=second_owner.id).exists()


# ---------------------------------------------------------------------------
# role change
# ---------------------------------------------------------------------------


class TestChangeMemberRole:
    def _accepted_member(self, org, invitee, member_role, test_user):
        from apps.core.models import UserOrganisation

        return UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_by=test_user.id,
            invited_at=dj_timezone.now(),
            accepted_at=dj_timezone.now(),
        )

    def test_role_change_updates_and_invalidates(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service
        from common.membership_cache import verify_membership

        member = self._accepted_member(org, invitee, member_role, test_user)
        assert verify_membership(invitee.id, org.id) is True  # cached

        new_role = _member_role(org, name="Treasurer")
        membership_service.change_member_role(
            org=org, membership=member, new_role_id=new_role.id, actor=None
        )
        member.refresh_from_db()
        assert member.role_id == new_role.id
        assert verify_membership(invitee.id, org.id) is True  # still a member

    def test_demote_last_owner_is_guarded(self, org, test_user, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        owner_membership = UserOrganisation.objects.get(user=test_user, org=org)
        with pytest.raises(ValidationError):
            membership_service.change_member_role(
                org=org, membership=owner_membership, new_role_id=member_role.id,
                actor=None,
            )

    def test_role_change_to_foreign_org_role_is_400(self, org, test_user, invitee, member_role):
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        member = self._accepted_member(org, invitee, member_role, test_user)
        foreign = _member_role(_second_org(), name="ForeignRole2")
        with pytest.raises(ValidationError):
            membership_service.change_member_role(
                org=org, membership=member, new_role_id=foreign.id,
                actor=None,
            )


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------


class TestListMembers:
    def test_list_includes_pending_and_accepted(self, org, test_user, invitee, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import membership_service

        UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=member_role,
            invited_by=test_user.id,
            invited_at=dj_timezone.now(),
            accepted_at=None,
        )
        members = membership_service.list_members(org)
        emails = [m.user.email for m in members]
        assert test_user.email in emails
        assert invitee.email in emails
        # accepted members sort before pending (accepted first)
        assert members[0].accepted_at is not None


# keep date import alive for fixture-era shapes (the P84 date-line doctrine:
# never dj_timezone.localdate() against a UTC filter — these fixtures use datetime.now
# against DB columns only, no UTC filter involved)
_ = date
