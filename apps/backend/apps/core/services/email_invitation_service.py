"""P89/CORE — the email-token invitation service.

The P87 invite model's registered boundary (``invite_member`` resolves the
email to an EXISTING user and raises typed ``user_not_found`` otherwise),
closed by the P89 sprint: an unregistered email invited to an organisation
gets a ``core.email_invitation`` capability row — the single-use token
stored as its sha256 hex, a 7-day expiry — and the raw token is delivered
by email ONLY (never returned to the inviter).

The claim contract (the security model): the claimer must present BOTH
- the token (proof the invitation email was received — registration
  carries no email verification, so email-match alone would be claimable
  by a squatter), AND
- an authenticated account whose email matches the invitation's email
  (the identity binding — a leaked/forwarded link cannot be claimed into
  a different account).
The claim creates the ``UserOrganisation`` in the ACCEPTED state (the
token IS the acceptance proof) and carries the P85 membership-cache
invalidation (the grant site, the org-creation precedent).
"""

from __future__ import annotations

import hashlib
import logging
import secrets
from datetime import timedelta
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import connection, transaction
from django.template.loader import render_to_string
from django.utils import timezone

from apps.core.models import (
    AppUser,
    AuditEventLog,
    EmailInvitation,
    UserOrganisation,
)
from apps.core.services.membership_service import (
    _ensure_actor_may_assign_role,
    _load_role,
)
from common.exceptions import (
    DuplicateResource,
    PermissionDenied,
    ResourceNotFound,
    ValidationError,
)
from common.membership_cache import invalidate

if TYPE_CHECKING:
    from uuid import UUID

    from django.db.models import QuerySet

    from apps.core.models import Organisation

logger = logging.getLogger(__name__)

#: the claim link's TTL (the template's "expires on" line)
INVITATION_EXPIRY_DAYS = 7


def _hash_token(token: str) -> str:
    """The at-rest form: sha256 hex of the single-use token."""
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def _load_invitation(invitation_id: UUID | str, org: Organisation) -> EmailInvitation:
    """Fetch an invitation scoped to the org (404 typed on a miss)."""
    try:
        return EmailInvitation.objects.select_related("org", "role").get(id=invitation_id, org=org)
    except EmailInvitation.DoesNotExist as exc:
        raise ResourceNotFound(
            f"Invitation {invitation_id} not found in this organisation"
        ) from exc


def _claim_link(email: str, token: str) -> str:
    """The single-use registration link delivered by email."""
    return f"{settings.INVITATION_WEB_URL}/register?email={email}&token={token}"


def _deliver_invitation_email(
    invitation: EmailInvitation,
    org: Organisation,
    token: str,
    email: str,
) -> None:
    """Deliver the raw token by email ONLY (console backend in dev/test).

    ``email`` is the address as the inviter typed it (the link's prefill);
    ``invitation.email`` is the lowercased claim binding."""
    message_subject = f"You're invited to join {org.name} on LedgerSG"
    body = render_to_string(
        "core/email/invitation_email.txt",
        {
            "inviter_name": "the inviter",
            "org_name": org.name,
            "role_name": invitation.role.name,
            "claim_link": _claim_link(email, token),
            "expires_on": invitation.expires_at.strftime("%d %b %Y"),
            "email": invitation.email,
        },
    )
    # P197: the send rides the generic outbox — the org-scoped transport
    # row (the §17b INSERT policy's own org window; the inviter's route
    # already carries the tenant context).
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

    email_outbox_service.send_via_outbox(
        EmailOutbox.KIND_INVITATION,
        email,
        message_subject,
        body,
        org=org,
    )
    logger.info(
        "email_invitation_delivered: org=%s email=%s invitation=%s",
        org.id,
        invitation.email,
        invitation.id,
    )


def list_outstanding(org: Organisation) -> QuerySet[EmailInvitation]:
    """The org's unclaimed, unrevoked, unexpired email invitations."""
    return (
        EmailInvitation.objects.filter(
            org=org,
            accepted_at__isnull=True,
            revoked_at__isnull=True,
            expires_at__gte=timezone.now(),
        )
        .select_related("role")
        .order_by("-invited_at")
    )


@transaction.atomic
def invite_unregistered(
    org: Organisation,
    invited_by: AppUser,
    email: str,
    role_id: UUID,
    actor: UserOrganisation | None = None,
) -> EmailInvitation:
    """Create an email-token invitation for an UNREGISTERED email.

    Raises:
        ValidationError: the email belongs to an existing user (the
            caller's dispatch contract — registered emails take the P87
            membership path), the role belongs to another org, or the
            actor may not assign that role (P96/A09).
        DuplicateResource: an outstanding invitation exists for the pair.
    """
    if AppUser.objects.filter(email__iexact=email).exists():
        raise ValidationError(
            f"{email} already has an account — invite them as an existing user",
            code="user_already_exists",
        )

    normalised = email.lower()
    if EmailInvitation.objects.filter(
        org=org,
        email=normalised,
        accepted_at__isnull=True,
        revoked_at__isnull=True,
    ).exists():
        raise DuplicateResource(
            f"An invitation for {email} is already outstanding for this organisation",
            code="invitation_already_sent",
        )

    role = _load_role(role_id, org)

    # P96/A09: the dispatch path carries the same actor-hierarchy guard
    # as the membership invite (the email grant reaches the same roles).
    if actor is not None:
        _ensure_actor_may_assign_role(actor, role)

    token = secrets.token_urlsafe(32)
    invitation = EmailInvitation.objects.create(
        org=org,
        email=normalised,
        role=role,
        token_hash=_hash_token(token),
        invited_by=invited_by.id,
        expires_at=timezone.now() + timedelta(days=INVITATION_EXPIRY_DAYS),
    )

    # P96/A13: the email grant lands in the immutable audit log (entity
    # core.email_invitation — the audited row carries org_id).
    # P132/M-02: CRITICAL — the invitation is a privilege grant (the
    # issue whose audit row cannot land does not happen; the atomic
    # block rolls the invite back with it).
    AuditEventLog.emit(
        user_id=invited_by.id,
        action="CREATE",
        entity_schema="core",
        entity_table="email_invitation",
        entity_id=invitation.id,
        new_data={"email": normalised, "role": role.name},
        critical=True,
    )

    # delivery: the raw token exists ONLY in this email — never in any
    # inviter-visible API payload
    _deliver_invitation_email(invitation, org, token, email)

    logger.info(
        "email_invitation_create: org=%s email=%s invited_by=%s role=%s expires=%s",
        org.id,
        normalised,
        invited_by.id,
        role.id,
        invitation.expires_at,
    )
    return invitation


@transaction.atomic
def claim(token: str, user: AppUser) -> UserOrganisation:
    """Claim an email-token invitation (single-use, email-bound).

    The claim requires BOTH the token (email receipt) AND the
    authenticated user's email matching the invitation's email (identity
    binding). The membership is created in the ACCEPTED state.

    Raises:
        ResourceNotFound: no invitation with that token.
        ValidationError: the invitation is revoked or expired.
        DuplicateResource: the invitation is already claimed, or the user
            is already a member of the organisation.
        PermissionDenied: the user's email does not match the invitation.
    """
    try:
        # Bare fetch — NO select_related("org", "role"): this claim runs
        # on the non-org-scoped auth route (org GUC unset), where RLS
        # hides core.organisation/core.role rows, so an INNER JOIN
        # through them eliminates the invitation itself under the
        # ledgersg_app serving role (proven live in the z-dev-sandbox
        # mirror: correct token+hash still 404'd). The GUC is pinned
        # to the invitation's org below, before any joined read/write.
        invitation = EmailInvitation.objects.get(token_hash=_hash_token(token))
    except EmailInvitation.DoesNotExist as exc:
        raise ResourceNotFound(
            "No invitation matches this token", code="invitation_not_found"
        ) from exc

    if invitation.revoked_at is not None:
        raise ValidationError("This invitation was withdrawn", code="invitation_revoked")
    if invitation.expires_at <= timezone.now():
        raise ValidationError("This invitation has expired", code="invitation_expired")
    if invitation.accepted_at is not None:
        raise DuplicateResource(
            "This invitation has already been claimed",
            code="invitation_already_claimed",
        )
    if user.email.lower() != invitation.email:
        raise PermissionDenied(
            "This invitation was sent to a different email address",
            code="email_mismatch",
        )
    # P154 (audit 2's M-03): the email-verification gate — the claim's
    # identity binding no longer rests on an unverified identifier. The
    # token+email dual requirement above is UNCHANGED (the audit's
    # "keep" clause); the unverified claimer is refused with the verify
    # remedy before any membership is created.
    if user.email_verified_at is None:
        raise ValidationError(
            "Verify your email address before accepting an invitation "
            "(POST /auth/verify-email/ then follow the emailed single-use "
            "link), then claim again.",
            code="email_not_verified",
        )

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT set_config('app.current_org_id', %s, true)",
            [str(invitation.org_id)],
        )

    org = invitation.org
    if UserOrganisation.objects.filter(user=user, org=org).exists():
        raise DuplicateResource(
            f"{user.email} is already a member of {org.name}",
            code="already_member",
        )

    membership = UserOrganisation.objects.create(
        user=user,
        org=org,
        role=invitation.role,
        is_default=False,
        invited_by=invitation.invited_by,
        invited_at=invitation.invited_at,
        accepted_at=timezone.now(),
    )

    invitation.accepted_at = membership.accepted_at
    invitation.accepted_by = user.id
    invitation.save(update_fields=["accepted_at", "accepted_by", "updated_at"])

    # the P85 seam at the grant site (the org-creation precedent): the
    # claim is a membership mutation, the cache key dies with it
    invalidate(user.id, org.id)
    # P96/A13: the claim's membership lands in the immutable audit log
    # (the same core.user_organisation shape the invite path emits).
    # P132/M-02: CRITICAL — the claim mints the membership (a privilege
    # grant — the P126 membership doctrine class).
    AuditEventLog.emit(
        user_id=user.id,
        action="CREATE",
        entity_schema="core",
        entity_table="user_organisation",
        entity_id=membership.id,
        new_data={"role": invitation.role.name, "status": "accepted"},
        critical=True,
    )
    logger.info(
        "email_invitation_claim: org=%s user=%s invitation=%s",
        org.id,
        user.id,
        invitation.id,
    )
    return membership


@transaction.atomic
def withdraw(org: Organisation, invitation_id: UUID) -> EmailInvitation:
    """Withdraw an outstanding invitation (the inviter's affordance).

    Raises:
        ResourceNotFound: no such invitation in this org, or it is no
            longer outstanding (claimed or already withdrawn).
    """
    invitation = _load_invitation(invitation_id, org)
    if not invitation.is_outstanding:
        raise ResourceNotFound(f"Invitation {invitation_id} is no longer outstanding")

    invitation.revoked_at = timezone.now()
    invitation.save(update_fields=["revoked_at", "updated_at"])
    logger.info("email_invitation_withdraw: org=%s invitation=%s", org.id, invitation.id)
    return invitation
