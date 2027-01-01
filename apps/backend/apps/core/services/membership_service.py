"""P87/CORE — the membership-management service (the invite/accept/
revoke/role-change surface — the P85 deferred register's first item).

The P87 context: the P85 seam (``common.membership_cache``'s
invalidation trio) has had ZERO real consumers since P85 — the only
production ``UserOrganisation`` writes were the org-creation create and
the ``is_default`` flag update, so the B-9 window (a revoked member
keeping access up to the 300s TTL) could not be closed by construction:
no revoke surface existed. This module is that surface. Every mutation
carries the invalidation seam — the B-9 window closes at the revoke
site itself.

The invite model (documented): grant an EXISTING user access — the
lookup is by email and raises typed ``user_not_found`` for unknown
addresses. Email-token invitations for unregistered users (delivery,
tokens, expiry) are a registered future product feature, not this
sprint's surface.

The design constraint (verified live, P87): org-scoped routes require
ACCEPTED membership — the middleware delegates to
``verify_membership`` (``accepted_at__isnull=False``), so the ACCEPT
endpoint must live on the non-org-scoped auth surface, never under
``api/v1/{org_id}/`` (a pending member cannot reach an org-scoped URL).

Guards (each pinned by the P87 test batch):
- an org can never strand itself ownerless: revoking or re-rolling the
  LAST accepted Owner raises ``last_owner``;
- only the invited member may accept their own invitation;
- a role must belong to the org (or be a system role) — a foreign
  org's role is rejected;
- a duplicate membership (accepted OR pending) is a 409.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from django.db import connection, transaction
from django.utils import timezone

from apps.core.models import (
    AppUser,
    AuditEventLog,
    Organisation,
    Role,
    UserOrganisation,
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

logger = logging.getLogger(__name__)


def _load_membership(membership_id: UUID | str, org: Organisation) -> UserOrganisation:
    """Fetch a membership scoped to the org (404 typed on a miss).

    ``membership_id`` is a URL kwarg (str) from the views or a UUID
    from service callers; the DB lookup adapts both."""
    try:
        return UserOrganisation.objects.select_related("user", "role", "org").get(
            id=membership_id, org=org
        )
    except UserOrganisation.DoesNotExist as exc:
        raise ResourceNotFound(
            f"Membership {membership_id} not found in this organisation"
        ) from exc


def _load_role(role_id: UUID, org: Organisation) -> Role:
    """Fetch a role valid for THIS org (the org's own, or a system role)."""
    try:
        role = Role.objects.get(id=role_id)
    except Role.DoesNotExist as exc:
        raise ResourceNotFound(f"Role {role_id} not found") from exc
    if role.org_id != org.id and role.org_id is not None:
        raise ValidationError("Role does not belong to this organisation", code="role_not_in_org")
    return role


def _is_owner_role(role: Role | None) -> bool:
    """The Owner shape the last-Owner guard defends: the org-scoped
    system Owner role created at org creation (name Owner with
    can_manage_users)."""
    return role is not None and role.name == "Owner" and bool(role.can_manage_users)


def _other_accepted_owners_exist(org: Organisation, excluding_membership: UserOrganisation) -> bool:
    owner_ids = Role.objects.filter(
        # the org's own Owner role OR a system Owner role (org NULL)
        org=org,
        name="Owner",
        can_manage_users=True,
    ).values_list("id", flat=True)
    return (
        UserOrganisation.objects.filter(
            org=org,
            role_id__in=list(owner_ids),
            accepted_at__isnull=False,
        )
        .exclude(id=excluding_membership.id)
        .exists()
    )


def _role_rank(role: Role | None) -> int:
    """P96/A09 — the privilege ladder for the actor-hierarchy guards.

    Owner (the org's Owner role shape) = 3; any role carrying
    ``can_manage_users`` (the Admin shape) = 2; everything else = 1.
    Derived from the seeded role shapes — no schema column needed.
    """
    if _is_owner_role(role):
        return 3
    if role is not None and role.can_manage_users:
        return 2
    return 1


def _ensure_actor_may_assign_role(actor: UserOrganisation, role: Role) -> None:
    """P96/A09 — only an Owner touches the Owner role, and nobody
    assigns a role above their own rank (the audit's hostile-takeover
    scenario: an Admin self-promoting to Owner)."""
    if _is_owner_role(role) and not _is_owner_role(actor.role):
        raise ValidationError(
            "Only an Owner may assign or revoke the Owner role.",
            code="role_hierarchy",
        )
    if _role_rank(role) > _role_rank(actor.role):
        raise ValidationError(
            "You may only assign roles at or below your own "
            f"({actor.role.name if actor.role else 'member'}).",
            code="role_hierarchy",
        )


def _ensure_actor_may_act_on(actor: UserOrganisation, target: UserOrganisation) -> None:
    """P96/A09 — nobody changes or revokes a member who outranks them."""
    if _role_rank(target.role) > _role_rank(actor.role):
        raise ValidationError(
            "You may not change or revoke a member who outranks you "
            f"({target.role.name if target.role else 'member'}).",
            code="role_hierarchy",
        )


def _emit_membership_audit(
    *,
    action: str,
    user_id: UUID | None,
    membership: UserOrganisation,
    old_data: dict[str, Any] | None = None,
    new_data: dict[str, Any] | None = None,
) -> None:
    """P96/A13 — the membership audit trail: every privileged membership
    mutation lands in the immutable log through the SECURITY DEFINER
    writer (entity core.user_organisation — the audited row itself
    carries org_id, the v1.2.7 emission-whitelist entry).

    P126 (audit 1's M-03): the emission is CRITICAL — a membership
    mutation that cannot be audited does not happen (the caller's
    transaction rolls back with the failed emission; the mutation and
    its audit row are atomic)."""
    AuditEventLog.emit(
        user_id=user_id,
        action=action,
        entity_schema="core",
        entity_table="user_organisation",
        entity_id=membership.id,
        old_data=old_data,
        new_data=new_data,
        critical=True,
    )


def list_members(org: Organisation) -> QuerySet[UserOrganisation]:
    """The org's membership roster (accepted first, then pending, by email)."""
    return (
        UserOrganisation.objects.filter(org=org)
        .select_related("user", "role")
        .order_by("accepted_at", "user__email")  # NULLS LAST default in PG ASC
    )


@transaction.atomic
def invite_member(
    org: Organisation,
    invited_by: AppUser,
    email: str,
    role_id: UUID,
    *,
    actor: UserOrganisation | None,
    actor_sid: str | None = None,
) -> UserOrganisation:
    """Create a PENDING membership (accepted_at NULL) for an existing user.

    P343: ``actor`` is KEYWORD-ONLY and REQUIRED on all three member
    seams — omitting it is a ``TypeError``, never a silent skip of the
    step-up gate and the P96 hierarchy guard (the P342-registered
    shim). An explicit ``actor=None`` keeps the system-action shape.

    Raises:
        ResourceNotFound: no user with that email (typed ``user_not_found``).
        DuplicateResource: a membership (accepted OR pending) exists.
        ValidationError: the role belongs to another org; or the actor
            may not assign that role (P96/A09 — only an Owner assigns
            the Owner role; nobody assigns above their own rank).
    """
    # P340 (audit auth review MFA-02): the role-grants step-up gate —
    # the SAME contract ``change_member_role`` rides (a membership IS
    # a grant). A factor-holding actor needs the fresh session-bound
    # window; a factor-less actor is untouched (the opt-in tier).
    if actor is not None:
        from apps.core.services import mfa_service

        mfa_service.require_step_up(actor.user_id, scope="role_grants", sid=actor_sid)
    try:
        user = AppUser.objects.get(email__iexact=email)
    except AppUser.DoesNotExist as exc:
        raise ResourceNotFound(f"No user with email {email}", code="user_not_found") from exc

    if UserOrganisation.objects.filter(user=user, org=org).exists():
        raise DuplicateResource(f"{email} is already a member of this organisation")

    role = _load_role(role_id, org)

    # P96/A09: the actor-hierarchy guard — the pre-P96 shape received no
    # actor at all, so an Admin could grant the Owner role (the audit's
    # hostile-takeover scenario).
    if actor is not None:
        _ensure_actor_may_assign_role(actor, role)

    membership = UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=False,
        invited_by=invited_by.id,
        invited_at=timezone.now(),
        accepted_at=None,
    )

    # the P85 seam at every membership mutation (the org-creation
    # precedent: a grant also invalidates — belt-and-braces; a pending
    # member's key cannot hold a cached True, but the convention keeps
    # every mutation on one seam).
    invalidate(user.id, org.id)
    # P96/A13: the privileged grant lands in the immutable audit log.
    _emit_membership_audit(
        action="CREATE",
        user_id=invited_by.id,
        membership=membership,
        new_data={
            "role": role.name,
            "role_id": str(role.id),
            "email": user.email,
            "status": "pending",
        },
    )
    logger.info(
        "membership_invite: org=%s user=%s invited_by=%s role=%s",
        org.id,
        user.id,
        invited_by.id,
        role.id,
    )
    return membership


@transaction.atomic
def accept_membership(membership: UserOrganisation, user: AppUser) -> UserOrganisation:
    """The invited member accepts their own invitation (idempotent).

    P155 (the register's item 8 — the P154 claim gate's reasoning loop
    closed at the last unverified-identity binding seam): the invitation
    was addressed to an EMAIL; an account that controls neither the
    mailbox nor a verified stamp must not accept a membership meant for
    the email's real owner. The P89 claim path at least demands the
    emailed token; this path demanded nothing but the account — the
    accept write is now gated on ``email_verified_at`` (the claim
    gate's exact copy class: the refusal is non-destructive, the
    remedy rides the message).

    Raises:
        PermissionDenied: the acting user is not the invited member.
        ValidationError: code ``email_not_verified`` — a PENDING
            membership's accepter has no verified email; the
            membership stays pending until the verify step.
    """
    if membership.user_id != user.id:
        raise PermissionDenied("Only the invited member can accept this invitation")

    if membership.accepted_at is None:
        if user.email_verified_at is None:
            raise ValidationError(
                "Verify your email address before accepting this invitation "
                "(POST /auth/verify-email/ re-sends the single-use link, then "
                "follow it), then accept again. The invitation stays open "
                "until then.",
                code="email_not_verified",
            )
        # Pin the tenant GUC to the membership's org before the write:
        # the accept runs on the non-org-scoped auth route (org GUC
        # unset), where the user_organisation UPDATE policy
        # (org_id = current_org_id()) hides the row — the save affected
        # 0 rows and 500'd under the ledgersg_app serving role (proven
        # live in the z-dev-sandbox mirror; same class as the P170
        # email-invitation claim fix). Transaction-local: reverts at
        # commit with the surrounding atomic block.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                [str(membership.org_id)],
            )
        membership.accepted_at = timezone.now()
        membership.save(update_fields=["accepted_at", "updated_at"])
        # the accept transition: a negative was never cached (positive-only
        # caching), but the seam carries this mutation like every other.
        invalidate(user.id, membership.org_id)
        # P96/A13: the acceptance lands in the immutable audit log (the
        # member is the actor of their own accept).
        _emit_membership_audit(
            action="UPDATE",
            user_id=user.id,
            membership=membership,
            new_data={"status": "accepted"},
        )
        logger.info("membership_accept: org=%s user=%s", membership.org_id, user.id)
    return membership


@transaction.atomic
def revoke_membership(
    org: Organisation,
    membership: UserOrganisation,
    *,
    actor: UserOrganisation | None,
    actor_sid: str | None = None,
) -> None:
    """Revoke a membership (or withdraw a pending invitation).

    THE B-9 closer: the cached True dies at the revoke site — the next
    lookup is a DB re-read that returns False.

    Raises:
        ValidationError: revoking the LAST accepted Owner (the org would
            strand itself ownerless); or the actor may not touch this
            member (P96/A09 — nobody revokes a member who outranks
            them; only an Owner revokes an Owner).
        ResourceNotFound: the membership does not belong to this org.
    """
    # P340 (audit auth review MFA-02): the role-grants step-up gate —
    # the SAME contract ``change_member_role`` rides (a membership IS
    # a grant). A factor-holding actor needs the fresh session-bound
    # window; a factor-less actor is untouched (the opt-in tier).
    if actor is not None:
        from apps.core.services import mfa_service

        mfa_service.require_step_up(actor.user_id, scope="role_grants", sid=actor_sid)
    membership = _load_membership(membership.id, org)

    # P96/A09: the actor-hierarchy guard.
    if actor is not None:
        _ensure_actor_may_act_on(actor, membership)

    if (
        membership.accepted_at is not None
        and _is_owner_role(membership.role)
        and not _other_accepted_owners_exist(org, membership)
    ):
        raise ValidationError("Cannot revoke the last owner of the organisation", code="last_owner")

    # P96/A13: the revoke emission precedes the delete INSIDE this atomic
    # block — the org derivation reads the still-live row, and a failed
    # delete rolls the emission back with everything else (the SECURITY
    # DEFINER INSERT joins the caller's transaction).
    _emit_membership_audit(
        action="DELETE",
        user_id=actor.user_id if actor is not None else None,
        membership=membership,
        old_data={
            "role": membership.role.name if membership.role else None,
            "status": "accepted" if membership.accepted_at else "pending",
        },
    )
    membership.delete()
    invalidate(membership.user_id, org.id)  # the B-9 window closes HERE
    logger.info("membership_revoke: org=%s user=%s", org.id, membership.user_id)


@transaction.atomic
def change_member_role(
    org: Organisation,
    membership: UserOrganisation,
    new_role_id: UUID,
    *,
    actor: UserOrganisation | None,
    actor_sid: str | None = None,
) -> UserOrganisation:
    """Change a member's role (carries the invalidation seam).

    Raises:
        ValidationError: moving the LAST accepted Owner off the Owner
            role; the new role belongs to another org; or the actor may
            not make this change (P96/A09 — only an Owner assigns the
            Owner role, nobody assigns above their own rank, nobody
            changes a member who outranks them).
        ResourceNotFound: membership/role not found.
    """
    membership = _load_membership(membership.id, org)
    role = _load_role(new_role_id, org)

    # P137/H-02 (the second leg): the role-grants step-up gate — the
    # audit's "role grants" seam: an MFA-enabled actor changing a
    # member's role needs the fresh re-verification window before the
    # mutation (the hierarchy guards keep their own precedence below).
    # The non-MFA actor is untouched — the opt-in contract.
    if actor is not None:
        from apps.core.services import mfa_service

        mfa_service.require_step_up(actor.user_id, scope="role_grants", sid=actor_sid)

    # P96/A09: the actor-hierarchy guards (both directions — the target
    # outranking the actor, and the new role outranking the actor).
    if actor is not None:
        _ensure_actor_may_act_on(actor, membership)
        _ensure_actor_may_assign_role(actor, role)

    if (
        membership.accepted_at is not None
        and _is_owner_role(membership.role)
        and not _is_owner_role(role)
        and not _other_accepted_owners_exist(org, membership)
    ):
        raise ValidationError("Cannot change the last owner's role", code="last_owner")

    # P139/H-02 (the third leg): the mandatory-privileged-role
    # enforcement — the TARGET gate: a member escalated into the
    # privileged class (the seven control flags) must ALREADY carry a
    # confirmed second factor (a TOTP device or a passkey — the
    # audit's "WebAuthn for approvers/admins" doctrine). The
    # invitation bootstrap is deliberately grandfathered (a
    # brand-new user cannot have a second factor yet; the escalation
    # seam is where the doctrine bites).
    from apps.core.models import TotpDevice, WebauthnCredential

    if role.is_privileged:
        has_second_factor = TotpDevice.objects.filter(
            user_id=membership.user_id, revoked_at=None, confirmed_at__isnull=False
        ).exists() or WebauthnCredential.objects.filter(
            user_id=membership.user_id, revoked_at=None
        ).exists()
        if not has_second_factor:
            raise ValidationError(
                "The member must enable two-factor authentication "
                "(an authenticator app or a passkey) before being granted the "
                f"'{role.name}' role — the approvers/admins doctrine.",
                code="privileged_mfa_required",
            )

    # P157 (audit 1's M-12): the per-org MFA policy's grant-seam gate —
    # granting a knob-listed role in a knob-on org to a factor-less
    # member refuses with the P139 privileged_mfa_required copy class:
    # the member enrolls FIRST (they can still log in — they hold no
    # listed role yet), THEN receives the grant. No deadlock. The
    # privileged class above keeps its own harder gate.
    from apps.core.services import org_policy_service

    org_policy_service.grant_refusal_if_listed_and_factorless(
        org, role, membership.user_id
    )

    # P154 (audit 2's M-03, the second half): the GST-filing role grant
    # is gated on the TARGET's verified email — the statutory filing
    # surface must not rest on an unverified identifier (the claim
    # gate's own doctrine, applied at the grant seam). Non-filing
    # grants are untouched: only can_file_gst carries the statutory
    # filing duty (the scope pin — the Accountant tier stays open).
    if role.can_file_gst and membership.user.email_verified_at is None:
        raise ValidationError(
            "The member must verify their email address before being "
            "granted the filing-capable "
            f"'{role.name}' role (they can request the verification link "
            "via POST /auth/verify-email/).",
            code="email_not_verified",
        )

    old_role_name = membership.role.name if membership.role else None
    membership.role = role
    membership.save(update_fields=["role_id", "updated_at"])
    invalidate(membership.user_id, org.id)
    # P96/A13: the privileged role change lands in the immutable audit
    # log with BOTH roles (the evidence of what was granted).
    _emit_membership_audit(
        action="UPDATE",
        user_id=actor.user_id if actor is not None else None,
        membership=membership,
        old_data={"role": old_role_name},
        new_data={"role": role.name},
    )
    logger.info(
        "membership_role_change: org=%s user=%s role=%s",
        org.id,
        membership.user_id,
        role.id,
    )
    return membership
