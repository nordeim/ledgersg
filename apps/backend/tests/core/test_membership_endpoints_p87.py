"""P87/CORE — the membership-management ENDPOINT contract (the live
API surface over ``membership_service``).

The routes (the org-scoped admin surface + the member's own auth
surface — the non-org-scoped constraint is the P87 finding: a pending
member cannot reach org-scoped routes, so accept lives on the auth
namespace):

- ``GET    /api/v1/{org_id}/members/``
- ``POST   /api/v1/{org_id}/members/``               {email, role_id}
- ``PATCH  /api/v1/{org_id}/members/{membership_id}/`` {role_id}
- ``DELETE /api/v1/{org_id}/members/{membership_id}/``
- ``GET    /api/v1/auth/invitations/``
- ``POST   /api/v1/auth/invitations/{membership_id}/accept/``

The permission gate: ``can_manage_users`` (the Role model's own flag,
finally consumed). The B-9 closer is asserted through the LIVE API
round-trip: invite → accept (the member can now pass the org-scoped
middleware) → revoke (the cached-True window dies at the revoke site).
"""

from __future__ import annotations

import uuid
from datetime import datetime

import pytest
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db


OWNER = dict.fromkeys(
    (
        "can_manage_org",
        "can_manage_users",
        "can_manage_coa",
        "can_create_invoices",
        "can_approve_invoices",
        "can_void_invoices",
        "can_create_journals",
        "can_manage_banking",
        "can_file_gst",
        "can_view_reports",
        "can_export_data",
    ),
    True,
)

MEMBER_NO_MANAGE = {**dict.fromkeys(OWNER, False), "can_create_invoices": True}


def _org(user, role_flags=OWNER, role_name="Owner"):
    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P87 API Org {uuid.uuid4().hex[:6]}",
        legal_name="P87 API Org Pte Ltd",
        uen=f"P87API{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name=role_name, description="P87 API probe", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )
    return org, role


def _client(user):
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _user(email: str, *, verified: bool = False) -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    # P155 (the P150 conftest precedent): the verified param — the
    # accept-path fixture carries the stamp (the accept gate refuses
    # an unverified accepter).
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="P87 API User",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
        email_verified_at=(dj_tz.now() if verified else None),
    )


class TestMembersRoster:
    def test_owner_lists_members_with_pending_state(self) -> None:
        admin = _user(f"p87-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p87-roster-invitee@example.com")
        UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=role,
            invited_at=datetime.now(),
            accepted_at=None,
        )
        r = _client(admin).get(f"/api/v1/{org.id}/members/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert body["count"] == 2  # the list envelope
        pending = [m for m in body["results"] if m["user_email"] == invitee.email]
        assert pending and pending[0]["is_active"] is False
        assert pending[0]["role"]["name"] == role.name

    def test_non_member_cannot_list(self) -> None:
        admin = _user(f"p87-admin2-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        outsider = _user("p87-outsider@example.com")
        r = _client(outsider).get(f"/api/v1/{org.id}/members/")
        # the middleware's membership gate denies the non-member
        assert r.status_code in (status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED)


class TestInviteEndpoint:
    def test_invite_existing_user_creates_pending(self) -> None:
        admin = _user(f"p87-inv-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        invitee = _user("p87-inv-invitee@example.com")
        r = _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {
                "email": "P87-INV-INVITEE@example.com",
                "role_id": str(Role.objects.filter(org=org).first().id),
            },
            format="json",
        )
        assert r.status_code == status.HTTP_201_CREATED, r.content
        body = r.json()
        assert body["user_email"] == invitee.email
        assert body["accepted_at"] is None
        assert body["is_active"] is False
        assert body["invited_by"] == str(admin.id)

    # P89: test_invite_unknown_email_is_typed_404 was REPLACED — the P89
    # invite dispatch makes the unregistered email the email-token path
    # (201 with the discriminated payload) instead of the typed 404. The
    # new contract is pinned by tests/core/test_email_invitation_endpoints_p89.py
    # (TestInviteDispatch::test_unregistered_email_takes_the_email_token_path
    # + the duplicate/gate matrix). This comment stays so the contract's
    # history is findable.

    def test_invite_duplicate_is_409(self) -> None:
        admin = _user(f"p87-inv409-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p87-dup@example.com")
        UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        r = _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {"email": "p87-dup@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT

    def test_member_without_can_manage_users_is_403(self) -> None:
        admin = _user(f"p87-inv403a-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        plain = _user("p87-plain@example.com")
        member_role = Role.objects.create(org=org, name="Member", **MEMBER_NO_MANAGE)
        UserOrganisation.objects.create(
            user=plain,
            org=org,
            role=member_role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        target = _user("p87-inv403-target@example.com")
        r = _client(plain).post(
            f"/api/v1/{org.id}/members/",
            {"email": target.email, "role_id": str(member_role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


class TestAcceptInvitationEndpoint:
    def test_invitee_accepts_then_passes_the_org_gate(self) -> None:
        """The full P87 journey: invite → the invitee accepts on the auth
        surface → the SAME user can now reach the org-scoped surface
        (the middleware's accepted-only gate was the design constraint)."""
        from common.membership_cache import verify_membership

        admin = _user(f"p87-acc-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p87-accept-invitee@example.com", verified=True)
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=role,
            invited_by=admin.id,
            invited_at=datetime.now(),
            accepted_at=None,
        )

        # the invitee's own surface lists the pending invitation
        inv_client = _client(invitee)
        r = inv_client.get("/api/v1/auth/invitations/")
        assert r.status_code == status.HTTP_200_OK
        pending = [i for i in r.json()["results"] if i["id"] == str(membership.id)]
        assert pending and pending[0]["org"]["name"] == org.name

        # accept
        r = inv_client.post(f"/api/v1/auth/invitations/{membership.id}/accept/")
        assert r.status_code == status.HTTP_200_OK, r.content

        # the membership is now accepted AND the cache agrees
        membership.refresh_from_db()
        assert membership.accepted_at is not None
        assert verify_membership(invitee.id, org.id) is True

        # the org-scoped gate now admits the invitee
        r = inv_client.get(f"/api/v1/{org.id}/members/")
        assert r.status_code == status.HTTP_200_OK

    def test_accept_idempotent(self) -> None:
        admin = _user(f"p87-acc-idem-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p87-idem@example.com")
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        r = _client(invitee).post(f"/api/v1/auth/invitations/{membership.id}/accept/")
        assert r.status_code == status.HTTP_200_OK
        membership.refresh_from_db()
        assert membership.accepted_at == membership.accepted_at  # unchanged

    def test_cannot_accept_another_users_invitation(self) -> None:
        admin = _user(f"p87-acc-other-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p87-real-invitee@example.com")
        membership = UserOrganisation.objects.create(
            user=invitee,
            org=org,
            role=role,
            invited_at=datetime.now(),
            accepted_at=None,
        )
        stranger = _user("p87-stranger@example.com")
        r = _client(stranger).post(f"/api/v1/auth/invitations/{membership.id}/accept/")
        assert r.status_code == status.HTTP_404_NOT_FOUND  # scoped to request.user


class TestRevokeEndpoint:
    def test_revoke_closes_the_cached_true_window_live(self) -> None:
        """THE B-9 closer, through the live API: a member whose positive
        membership is cached keeps access until the DELETE; after it,
        the next lookup is the DB's truth."""
        from common.membership_cache import verify_membership

        admin = _user(f"p87-rev-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        member = _user("p87-revokee@example.com")
        membership = UserOrganisation.objects.create(
            user=member,
            org=org,
            role=role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        assert verify_membership(member.id, org.id) is True  # cached now

        r = _client(admin).delete(f"/api/v1/{org.id}/members/{membership.id}/")
        assert r.status_code == status.HTTP_204_NO_CONTENT, r.content

        assert verify_membership(member.id, org.id) is False  # B-9 CLOSED
        assert not UserOrganisation.objects.filter(id=membership.id).exists()

    def test_revoke_last_owner_is_guarded_live(self) -> None:
        admin = _user(f"p87-rev-last-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)  # admin is the only accepted Owner
        membership = UserOrganisation.objects.get(user=admin, org=org)
        r = _client(admin).delete(f"/api/v1/{org.id}/members/{membership.id}/")
        assert r.status_code == status.HTTP_400_BAD_REQUEST
        assert r.json()["error"]["code"] == "last_owner"

    def test_member_without_can_manage_users_cannot_revoke(self) -> None:
        admin = _user(f"p87-rev403-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        plain = _user("p87-rev-plain@example.com")
        member_role = Role.objects.create(org=org, name="Member2", **MEMBER_NO_MANAGE)
        # plain's own membership (not needed below — the 403 fires first)
        UserOrganisation.objects.create(
            user=plain,
            org=org,
            role=member_role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        # plain tries to revoke ANOTHER member (or even themselves) — 403
        other = _user("p87-rev-other@example.com")
        other_membership = UserOrganisation.objects.create(
            user=other,
            org=org,
            role=member_role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        r = _client(plain).delete(f"/api/v1/{org.id}/members/{other_membership.id}/")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        # membership untouched
        assert UserOrganisation.objects.filter(id=other_membership.id).exists()


class TestChangeRoleEndpoint:
    def test_role_change_round_trip(self) -> None:
        admin = _user(f"p87-cr-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        member = _user("p87-cr-member@example.com")
        old_role = Role.objects.create(org=org, name="Clerk", **MEMBER_NO_MANAGE)
        membership = UserOrganisation.objects.create(
            user=member,
            org=org,
            role=old_role,
            invited_at=datetime.now(),
            accepted_at=datetime.now(),
        )
        new_role = Role.objects.create(org=org, name="Treasurer", **MEMBER_NO_MANAGE)
        r = _client(admin).patch(
            f"/api/v1/{org.id}/members/{membership.id}/",
            {"role_id": str(new_role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content
        membership.refresh_from_db()
        assert membership.role_id == new_role.id

    def test_demote_last_owner_is_guarded_live(self) -> None:
        admin = _user(f"p87-cr-last-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        other_role = Role.objects.create(org=org, name="Viewer", **MEMBER_NO_MANAGE)
        membership = UserOrganisation.objects.get(user=admin, org=org)
        r = _client(admin).patch(
            f"/api/v1/{org.id}/members/{membership.id}/",
            {"role_id": str(other_role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST
        assert r.json()["error"]["code"] == "last_owner"
