"""P87/CORE — the membership-management views (invite / accept / revoke /
role-change — the P85 deferred register's first item, the product feature).

Routes (the org-scoped admin surface + the member's own auth surface):

- ``GET  /api/v1/{org_id}/members/``        — the roster (incl. pending)
- ``POST /api/v1/{org_id}/members/``        — invite {email, role_id}
- ``PATCH /api/v1/{org_id}/members/{id}/``  — change role {role_id}
- ``DELETE /api/v1/{org_id}/members/{id}/`` — revoke / withdraw invite
- ``GET /api/v1/auth/invitations/``          — MY pending invitations
- ``POST /api/v1/auth/invitations/{id}/accept/`` — the member accepts

The accept surface lives on the NON-org-scoped auth namespace by the
verified P87 constraint: org-scoped routes require ACCEPTED membership
(the middleware's verify_membership gate), so a pending member can
never reach an org-scoped URL.

Every mutation goes through ``apps.core.services.membership_service``
(service-layer supremacy) which carries the P85 invalidation seam — the
B-9 window closes at the revoke site.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.core.permissions import CanManageUsers, IsOrgMember
from apps.core.serializers import (
    ChangeMemberRoleSerializer,
    InviteMemberSerializer,
    MembershipSerializer,
    RoleSerializer,
)
from apps.core.services import membership_service
from common.views import wrap_response

if TYPE_CHECKING:
    from rest_framework.request import Request


class MemberListCreateView(APIView):
    """GET: the org's membership roster. POST: invite a member."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """The roster (accepted first, then pending, by email)."""

        org = Organisation.objects.get(id=org_id)
        memberships = membership_service.list_members(org)
        serializer = MembershipSerializer(memberships, many=True)
        # P21/BE-M6: the list-envelope unification — every list surface
        # speaks {results, count}
        return Response({"results": serializer.data, "count": len(serializer.data)})

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Invite an existing user (typed errors: user_not_found /
        already_member / role_not_in_org)."""
        if not CanManageUsers().has_permission(request, self):  # type: ignore[no-untyped-call]
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        payload = InviteMemberSerializer(data=request.data)
        payload.is_valid(raise_exception=True)


        inviter = request.user if isinstance(request.user, AppUser) else None
        if inviter is None:  # pragma: no cover — IsAuthenticated upstream
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        org = Organisation.objects.get(id=org_id)
        membership = membership_service.invite_member(
            org=org,
            invited_by=inviter,
            email=payload.validated_data["email"],
            role_id=payload.validated_data["role_id"],
        )
        return Response(
            MembershipSerializer(membership).data, status=status.HTTP_201_CREATED
        )


class MemberDetailView(APIView):
    """PATCH: change a member's role. DELETE: revoke / withdraw an invite."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def patch(self, request: Request, org_id: str, membership_id: str) -> Response:
        if not CanManageUsers().has_permission(request, self):  # type: ignore[no-untyped-call]
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        payload = ChangeMemberRoleSerializer(data=request.data)
        payload.is_valid(raise_exception=True)


        org = Organisation.objects.get(id=org_id)
        membership = membership_service._load_membership(membership_id, org)
        updated = membership_service.change_member_role(
            org=org,
            membership=membership,
            new_role_id=payload.validated_data["role_id"],
        )
        return Response(MembershipSerializer(updated).data)

    @wrap_response
    def delete(self, request: Request, org_id: str, membership_id: str) -> Response:
        if not CanManageUsers().has_permission(request, self):  # type: ignore[no-untyped-call]
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )


        org = Organisation.objects.get(id=org_id)
        membership = membership_service._load_membership(membership_id, org)
        membership_service.revoke_membership(org=org, membership=membership)
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_invitations_view(request: Request) -> Response:
    """MY pending invitations (accepted_at IS NULL, mine only).

    GET /api/v1/auth/invitations/
    """
    user = request.user if isinstance(request.user, AppUser) else None
    if user is None:  # pragma: no cover — IsAuthenticated guarantees a real user
        return Response(status=status.HTTP_401_UNAUTHORIZED)
    memberships = (
        UserOrganisation.objects.filter(user=user, accepted_at__isnull=True)
        .select_related("org", "role")
        .order_by("-invited_at")
    )
    data = [
        {
            "id": str(membership.id),
            "org": {
                "id": str(membership.org.id),
                "name": membership.org.name,
                "legal_name": membership.org.legal_name,
            },
            "role": {"id": str(membership.role.id), "name": membership.role.name},
            "invited_at": membership.invited_at,
            "invited_by": membership.invited_by,
        }
        for membership in memberships
    ]
    # P21/BE-M6: the list-envelope unification — {results, count}
    return Response({"results": data, "count": len(data)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def accept_invitation_view(request: Request, membership_id: str) -> Response:
    """The invited member accepts their own invitation.

    POST /api/v1/auth/invitations/{membership_id}/accept/
    (idempotent: an already-accepted membership returns 200 as-is)
    """
    user = request.user if isinstance(request.user, AppUser) else None
    if user is None:  # pragma: no cover — IsAuthenticated guarantees a real user
        return Response(status=status.HTTP_401_UNAUTHORIZED)
    try:
        membership = UserOrganisation.objects.select_related("org", "role").get(
            id=membership_id, user=user
        )
    except UserOrganisation.DoesNotExist:
        return Response(
            {
                "error": {
                    "code": "not_found",
                    "message": "No such invitation for this user.",
                }
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    membership = membership_service.accept_membership(
        membership=membership, user=user
    )
    return Response(
        {
            "message": "Invitation accepted",
            "membership": {
                "id": str(membership.id),
                "org": {
                    "id": str(membership.org.id),
                    "name": membership.org.name,
                },
                "role": {
                    "id": str(membership.role.id),
                    "name": membership.role.name,
                },
                "accepted_at": membership.accepted_at,
            },
        }
    )


class RoleListView(APIView):
    """P88/CORE — the roles list (the invite form + the role-change
    dropdown's data source; the members UI's missing API seam).

    GET /api/v1/{org_id}/roles/ — the org's own roles + the system roles
    (``org_id IS NULL``), read-only for every ACCEPTED member (the roster
    posture: visibility is not admin-gated — the management gating stays
    on the mutations). The scoping mirrors the P87 service's own role
    guard: ``org=org OR org__isnull=True``.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        from django.db.models import Q

        roles = Role.objects.filter(
            Q(org_id__isnull=True) | Q(org_id=org_id)
        ).order_by("name")
        serializer = RoleSerializer(roles, many=True)
        # P21/BE-M6: the list-envelope unification — {results, count}
        return Response(
            {"results": serializer.data, "count": len(serializer.data)}
        )
