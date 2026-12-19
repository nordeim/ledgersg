"""P119 — the members-view defensive branch (audit 1, L-03).

The two production ``assert actor_user is not None`` statements
(``apps/core/views/members.py`` PATCH/DELETE, Bandit B101) vanish under
``python -O``; the narrowed defensive branch (``request.user`` not an
``AppUser`` despite ``IsAuthenticated``) would then fall into a 500 (the
``get(user=None)`` TypeError), not a clean denial. The fix: the explicit
403 envelope — the view's own ``permission_denied`` shape — instead of
the assert.
"""

import uuid
from types import SimpleNamespace

import pytest
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

OWNER = dict.fromkeys(
    (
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


def _org_and_membership():
    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P119 Branch Org {uuid.uuid4().hex[:6]}",
        legal_name="P119 Branch Org Pte Ltd",
        uen=f"P119BR{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name="Owner", description="P119 branch probe", **OWNER)
    member = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p119-branch-{uuid.uuid4().hex[:8]}@example.com",
        full_name="P119 Branch User",
        is_active=True,
    )
    membership = UserOrganisation.objects.create(
        user=member,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return org, role, membership


def _fake_non_appuser_request(path, method, data=None):
    """An authenticated request whose user is NOT an AppUser — the
    defensive branch's exact input (DRF's IsAuthenticated accepts any
    authenticated user object; the isinstance narrow is the branch)."""
    factory = APIRequestFactory()
    if method == "patch":
        request = factory.patch(path, data or {}, format="json")
    else:
        request = factory.delete(path)
    request.user = SimpleNamespace(is_authenticated=True)
    return request


class TestMembersDefensiveBranchP119:
    @pytest.mark.django_db
    def test_patch_non_appuser_answers_403_not_a_crash(self) -> None:
        from apps.core.views.members import MemberDetailView

        org, role, membership = _org_and_membership()
        request = _fake_non_appuser_request(
            f"/api/v1/{org.id}/members/{membership.id}/", "patch", {"role_id": str(role.id)}
        )
        view = MemberDetailView()
        response = view.patch(request, org_id=str(org.id), membership_id=str(membership.id))
        assert response.status_code == 403, (
            "the defensive branch must answer the typed 403 envelope — "
            "never an AssertionError (vanishes under python -O) or a 500"
        )
        assert response.data["error"]["code"] == "permission_denied"

    @pytest.mark.django_db
    def test_delete_non_appuser_answers_403_not_a_crash(self) -> None:
        from unittest.mock import patch

        from apps.core.views.members import MemberDetailView

        org, _role, membership = _org_and_membership()
        request = _fake_non_appuser_request(
            f"/api/v1/{org.id}/members/{membership.id}/", "delete"
        )
        view = MemberDetailView()
        # bypass the DELETE method's own CanManageUsers gate — the
        # defensive branch under test sits below it
        with patch(
            "apps.core.views.members.CanManageUsers.has_permission", return_value=True
        ):
            response = view.delete(request, org_id=str(org.id), membership_id=str(membership.id))
        assert response.status_code == 403
        assert response.data["error"]["code"] == "permission_denied"

    def test_no_production_assert_remains_in_the_members_view(self) -> None:
        """Bandit B101's own contract: no ``assert`` ships in the view
        (the two L-03 sites are the whole register)."""
        from pathlib import Path

        text = (
            Path(__file__).resolve().parents[2]
            / "apps"
            / "core"
            / "views"
            / "members.py"
        ).read_text()
        production = [
            line
            for line in text.splitlines()
            if line.strip().startswith("assert ")
            and "noqa" not in line
        ]
        assert not production, f"production asserts remain: {production}"
