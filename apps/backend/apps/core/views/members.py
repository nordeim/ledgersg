"""P87/CORE — the membership-management views (invite / accept / revoke /
role-change — the P85 deferred register's first item, the product feature).

Routes (the org-scoped admin surface + the member's own auth surface):

- ``GET  /api/v1/{org_id}/members/``        - the roster (incl. pending
  memberships + the org's outstanding EMAIL invitations - the envelope's
  ``pending_invitations`` array, P89)
- ``POST /api/v1/{org_id}/members/``        - the DISPATCH (P89): an
  existing user's email invites the P87 membership path; an unregistered
  email creates the email-token invitation ({email, role_id})
- ``PATCH /api/v1/{org_id}/members/{id}/``  - change role {role_id}
- ``DELETE /api/v1/{org_id}/members/{id}/`` - revoke / withdraw invite
- ``DELETE /api/v1/{org_id}/members/invitations/{id}/`` - withdraw an
  EMAIL invitation (P89, can_manage_users-gated)
- ``GET  /api/v1/auth/invitations/``        - MY pending invitations
- ``POST /api/v1/auth/invitations/{id}/accept/`` - the member accepts
- ``POST /api/v1/auth/email-invitations/claim/`` - the email-token claim
  (P89: {token} - the token from the delivered email, bound to the
  authenticated user's email)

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

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.core.permissions import CanManageUsers, IsOrgMember
from apps.core.serializers import (
    ChangeMemberRoleSerializer,
    ClaimEmailInvitationSerializer,
    EmailInvitationSerializer,
    InviteMemberSerializer,
    MembershipSerializer,
    RoleSerializer,
)
from apps.core.services import auth_service, email_invitation_service, membership_service
from common.exceptions import ValidationError
from common.views import wrap_response

if TYPE_CHECKING:
    from uuid import UUID

if TYPE_CHECKING:
    from rest_framework.request import Request


class MemberListCreateView(APIView):
    """GET: the org's membership roster. POST: invite a member."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """The roster (accepted first, then pending, by email) + the org's
        outstanding EMAIL invitations (the P89 envelope array)."""

        org = Organisation.objects.get(id=org_id)
        memberships = membership_service.list_members(org)
        serializer = MembershipSerializer(memberships, many=True)
        outstanding = email_invitation_service.list_outstanding(org)
        invitations = EmailInvitationSerializer(outstanding, many=True)
        # P21/BE-M6: the list-envelope unification — every list surface
        # speaks {results, count}; P89 adds pending_invitations (the
        # org's outstanding email-token invitations — a separate array,
        # count stays the membership count)
        return Response(
            {
                "results": serializer.data,
                "count": len(serializer.data),
                "pending_invitations": invitations.data,
            }
        )

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """The DISPATCH (P89): an existing user's email invites the P87
        membership path; an unregistered email creates the email-token
        invitation (the token delivered by email only). Typed errors:
        already_member / invitation_already_sent / role_not_in_org."""
        if not CanManageUsers().has_permission(request, self):
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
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
        email = payload.validated_data["email"]

        # P96/A09: the actor's own membership carries the rank the
        # service-layer hierarchy guards read.
        actor = UserOrganisation.objects.select_related("role").get(user=inviter, org=org)

        # the P89 dispatch: a registered email takes the P87 membership
        # path; an unregistered email takes the email-token path
        if AppUser.objects.filter(email__iexact=email).exists():
            from apps.core.services import mfa_service as _mfa

            membership = membership_service.invite_member(
                org=org,
                invited_by=inviter,
                email=email,
                role_id=payload.validated_data["role_id"],
                actor=actor,
                actor_sid=_mfa.actor_sid(request),
            )
            return Response(
                MembershipSerializer(membership).data,
                status=status.HTTP_201_CREATED,
            )

        invitation = email_invitation_service.invite_unregistered(
            org=org,
            invited_by=inviter,
            email=email,
            role_id=payload.validated_data["role_id"],
            actor=actor,
        )
        return Response(
            {
                "kind": "email_invitation",
                "email": invitation.email,
                "role": RoleSerializer(invitation.role).data,
                "invited_by": invitation.invited_by,
                "invited_at": invitation.invited_at,
                "expires_at": invitation.expires_at,
            },
            status=status.HTTP_201_CREATED,
        )


class MemberDetailView(APIView):
    """PATCH: change a member's role. DELETE: revoke / withdraw an invite."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def patch(self, request: Request, org_id: str, membership_id: str) -> Response:
        if not CanManageUsers().has_permission(request, self):
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        payload = ChangeMemberRoleSerializer(data=request.data)
        payload.is_valid(raise_exception=True)

        org = Organisation.objects.get(id=org_id)
        membership = membership_service._load_membership(membership_id, org)
        # P96/A09: the actor's membership for the hierarchy guards
        # (narrowed: request.user is AppUser under IsAuthenticated).
        actor_user = request.user if isinstance(request.user, AppUser) else None
        # P119 (audit L-03): the production assert vanished under
        # python -O and the branch fell into a 500 — the explicit 403
        # envelope (the view's own permission-denied shape) fails closed
        # in every optimisation mode.
        if actor_user is None:
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        actor = UserOrganisation.objects.select_related("role").get(user=actor_user, org=org)
        from apps.core.services import mfa_service as _mfa

        updated = membership_service.change_member_role(
            org=org,
            membership=membership,
            new_role_id=payload.validated_data["role_id"],
            actor=actor,
            # P149/Leg B: the step-up window is session-lineage-bound
            actor_sid=_mfa.actor_sid(request),
        )
        return Response(MembershipSerializer(updated).data)

    @wrap_response
    def delete(self, request: Request, org_id: str, membership_id: str) -> Response:
        if not CanManageUsers().has_permission(request, self):
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        org = Organisation.objects.get(id=org_id)
        membership = membership_service._load_membership(membership_id, org)
        # P96/A09: the actor's membership for the hierarchy guards
        # (narrowed: request.user is AppUser under IsAuthenticated).
        actor_user = request.user if isinstance(request.user, AppUser) else None
        # P119 (audit L-03): the production assert vanished under
        # python -O and the branch fell into a 500 — the explicit 403
        # envelope (the view's own permission-denied shape) fails closed
        # in every optimisation mode.
        if actor_user is None:
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        actor = UserOrganisation.objects.select_related("role").get(user=actor_user, org=org)
        from apps.core.services import mfa_service as _mfa

        membership_service.revoke_membership(
            org=org, membership=membership, actor=actor, actor_sid=_mfa.actor_sid(request)
        )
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
                    "details": {},
                }
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    membership = membership_service.accept_membership(membership=membership, user=user)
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

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        from django.db.models import Q

        roles = Role.objects.filter(Q(org_id__isnull=True) | Q(org_id=org_id)).order_by("name")
        serializer = RoleSerializer(roles, many=True)
        # P21/BE-M6: the list-envelope unification — {results, count}
        return Response({"results": serializer.data, "count": len(serializer.data)})


class EmailInvitationWithdrawView(APIView):
    """P89/CORE — withdraw an outstanding email-token invitation.

    DELETE /api/v1/{org_id}/members/invitations/{invitation_id}/

    The inviter's affordance (the P88 Members card's Withdraw button for
    emailed rows): ``revoked_at`` is set — the (org, email) pair is freed
    for a fresh invite, and the delivered token can no longer be claimed.
    ``can_manage_users``-gated (the same gate as every members mutation);
    a claimed or already-withdrawn invitation is a typed 404 (there is no
    outstanding invitation by that id anymore).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def delete(self, request: Request, org_id: UUID, invitation_id: UUID) -> Response:
        if not CanManageUsers().has_permission(request, self):
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        org = Organisation.objects.get(id=org_id)
        email_invitation_service.withdraw(org=org, invitation_id=invitation_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def claim_email_invitation_view(request: Request) -> Response:
    """The recipient claims their email-token invitation.

    POST /api/v1/auth/email-invitations/claim/  {"token": "..."}

    P89 — the auth-namespace surface (the P87 accept-surface constraint:
    the claimer has no accepted membership yet, so an org-scoped URL is
    unreachable). The claim requires BOTH the token (proof the email was
    received — the raw token is delivered by email only) AND the
    authenticated user's email matching the invitation's email (the
    identity binding). The membership is created in the ACCEPTED state
    through the service seam (the P85 invalidation carried at the grant
    site).
    """
    user = request.user if isinstance(request.user, AppUser) else None
    if user is None:  # pragma: no cover — IsAuthenticated guarantees a real user
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    payload = ClaimEmailInvitationSerializer(data=request.data)
    payload.is_valid(raise_exception=True)

    membership = email_invitation_service.claim(token=payload.validated_data["token"], user=user)
    return Response(
        {
            "message": "Invitation accepted — welcome to the organisation",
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


class MemberUnlockView(APIView):
    """P104/A — the admin unlock console's API surface.

    POST /api/v1/{org_id}/members/{membership_id}/unlock/

    The P101 lockout's operator recourse: clears the target member's
    lockout state (a LIVE or EXPIRED lock clears either way —
    idempotent-calm) and resets the failure counter, emitting the
    ``ACCOUNT_UNLOCKED`` audit row. ``can_manage_users``-gated (the
    roster's own gate); the actor cannot unlock THEMSELVES (the typed
    ``self_unlock_refused`` — the lockout is the credential-stuffing
    defense; a self-unlock through an authenticated session is a lower
    bar than the login gate by design).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str, membership_id: str) -> Response:
        if not CanManageUsers().has_permission(request, self):
            return Response(
                {
                    "error": {
                        "code": "permission_denied",
                        "message": "You do not have permission to manage members.",
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        caller = request.user
        if not isinstance(caller, AppUser):
            raise ValidationError("Authentication required.", code="not_authenticated")
        result = auth_service.unlock_member_account(org_id, membership_id, caller)
        return Response(result)
