"""P88/CORE — the roles list endpoint (the missing API seam the
members UI needs: the invite form + the role-change dropdown).

The route (org-scoped, read):

- ``GET /api/v1/{org_id}/roles/`` — the org's own roles + the system
  roles (``org_id IS NULL``), in the P21/BE-M6 ``{results, count}``
  envelope.

The contract asserted here:

- a member (any role — roster visibility is not admin-gated, the same
  posture as the members roster) gets the merged set
- the unauthenticated caller is rejected
- a non-member is denied by the org-scoped middleware gate
- no other-org role leaks into the response
- the RoleSerializer shape holds (id, name, the permission flags)
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone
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


def _org(user: AppUser, role_flags: dict = OWNER, role_name: str = "Owner"):
    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P88 Roles Org {uuid.uuid4().hex[:6]}",
        legal_name="P88 Roles Org Pte Ltd",
        uen=f"P88RLS{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name=role_name, description="P88 roles probe", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return org, role


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _user(email: str) -> AppUser:
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="P88 Roles User",
        is_active=True,
    )


class TestRolesList:
    def test_member_gets_system_and_org_roles(self) -> None:
        """The merged set: the org's own roles + the system roles, in the
        list envelope, via the RoleSerializer shape."""
        admin = _user(f"p88-roles-{uuid.uuid4().hex[:8]}@example.com")
        org, owner_role = _org(admin)
        # a system role (org IS NULL) — the kind invite_member accepts
        system_role = Role.objects.create(org=None, name="P88 System Viewer", **MEMBER_NO_MANAGE)
        # a second org-scoped role of THIS org
        clerk = Role.objects.create(org=org, name="P88 Clerk", **MEMBER_NO_MANAGE)
        # another org's role — must NOT leak
        other_admin = _user(f"p88-other-{uuid.uuid4().hex[:8]}@example.com")
        other_org, other_role = _org(other_admin, role_name="OtherOwner")

        r = _client(admin).get(f"/api/v1/{org.id}/roles/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert set(body.keys()) == {"results", "count"}
        names = [row["name"] for row in body["results"]]
        assert body["count"] == len(body["results"])
        assert owner_role.name in names  # this org's own
        assert clerk.name in names  # this org's own
        assert system_role.name in names  # the system role
        assert other_role.name not in names  # no cross-org leakage

        # the RoleSerializer shape (the same serializer the roster rows carry)
        row = next(x for x in body["results"] if x["name"] == system_role.name)
        assert set(row.keys()) == {
            "id",
            "name",
            "description",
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
            "can_view_contact_pii",
            "is_system",
            "created_at",
            "updated_at",
        }
        assert row["can_manage_users"] is False
        # P102/M-03: the PDPA masking flag rides the roster's serializer
        # shape (the e2e pdpa spec's Viewer probe reads it live) — the
        # fixture role keeps the model default (unmasked); the system
        # seed's FALSE is pinned by the P102 schema-shape contract.
        assert row["can_view_contact_pii"] is True
        assert row["id"] == str(system_role.id)

    def test_viewer_member_can_list(self) -> None:
        """Roster visibility is not admin-gated: a member whose role has
        can_manage_users=False still reads the roles (the dropdown data)."""
        admin = _user(f"p88-viewer-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        viewer = _user("p88-viewer-member@example.com")
        viewer_role = Role.objects.create(org=org, name="P88 Viewer", **MEMBER_NO_MANAGE)
        UserOrganisation.objects.create(
            user=viewer,
            org=org,
            role=viewer_role,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )
        r = _client(viewer).get(f"/api/v1/{org.id}/roles/")
        assert r.status_code == status.HTTP_200_OK

    def test_unauthenticated_rejected(self) -> None:
        admin = _user(f"p88-unauth-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        r = APIClient().get(f"/api/v1/{org.id}/roles/")
        assert r.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
        )

    def test_non_member_cannot_list(self) -> None:
        """The org-scoped middleware gate denies the non-member."""
        admin = _user(f"p88-nonmember-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        outsider = _user("p88-roles-outsider@example.com")
        r = _client(outsider).get(f"/api/v1/{org.id}/roles/")
        assert r.status_code in (
            status.HTTP_403_FORBIDDEN,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_pending_member_cannot_list(self) -> None:
        """A PENDING member cannot reach org-scoped routes (the P87
        design constraint — the middleware's accepted-only gate)."""
        admin = _user(f"p88-pending-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        pending = _user("p88-roles-pending@example.com")
        UserOrganisation.objects.create(
            user=pending,
            org=org,
            role=role,
            invited_at=timezone.now(),
            accepted_at=None,
        )
        r = _client(pending).get(f"/api/v1/{org.id}/roles/")
        assert r.status_code in (
            status.HTTP_403_FORBIDDEN,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_system_roles_only_when_org_has_none_extra(self) -> None:
        """An org whose only role is the seeded Owner still sees the
        system roles merged in (the dropdown always has choices)."""
        admin = _user(f"p88-min-{uuid.uuid4().hex[:8]}@example.com")
        org, owner_role = _org(admin)
        Role.objects.create(org=None, name="P88 Only System", **MEMBER_NO_MANAGE)
        r = _client(admin).get(f"/api/v1/{org.id}/roles/")
        assert r.status_code == status.HTTP_200_OK
        names = [row["name"] for row in r.json()["results"]]
        assert owner_role.name in names
        assert "P88 Only System" in names
