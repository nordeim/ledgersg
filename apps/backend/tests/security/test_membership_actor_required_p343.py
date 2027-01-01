"""
P343 — the membership services' actor seam must be explicit.

The P342 audit registered the Low row: ``invite_member`` /
``revoke_membership`` / ``change_member_role`` all defaulted
``actor=None``, and a caller that simply OMITTED the keyword silently
skipped BOTH guards — the P340 ``role_grants`` step-up gate AND the
P96/A09 hierarchy guard (an Admin could grant the Owner role; nobody
checks rank). The view always passes the actor, so no live path was
affected — but a future non-view caller (a management command, a
script) would fall through the default with no error and no trace.

The hardening: ``actor`` is KEYWORD-ONLY and REQUIRED on all three.
Omission is now a loud ``TypeError`` at the call site; an explicit
``actor=None`` remains the modeled system-action shape (fixture
setup, a future operator sweep) — a deliberate, greppable choice.

The P340 rows (the typed 403 for a factor-holding window-less actor,
the pass with the window, the hierarchy refusals) already pin the
gate behaviour itself; these rows pin the SEAM.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import AppUser, Organisation
from apps.core.services import membership_service
from apps.core.services.organisation_service import create_organisation

if TYPE_CHECKING:
    import uuid

pytestmark = pytest.mark.django_db


def _org_and_users(email_domain: str) -> tuple[Organisation, AppUser, AppUser]:
    suffix = AppUser.objects.count()
    owner = AppUser.objects.create_user(
        email=f"p343-owner-{suffix}@{email_domain}",
        password="testpassword123",
        full_name="P343 Owner",
        email_verified_at=timezone.now(),
    )
    org = create_organisation(
        user=owner,
        name=f"P343 Actor Seam {suffix}",
        uen=f"2026{60000 + suffix}D",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
    )
    invitee = AppUser.objects.create_user(
        email=f"p343-invitee-{suffix}@{email_domain}",
        password="testpassword123",
        full_name="P343 Invitee",
        email_verified_at=timezone.now(),
    )
    return org, owner, invitee


def _member_role_id(org: Organisation) -> uuid.UUID:
    """A plain Member role — the least-privilege grant a fixture makes
    (the org seed creates only the Owner role; the suite's own fixtures
    mint the rest, exactly like p87's ``_member_role``)."""
    from apps.core.models import Role

    role, _ = Role.objects.get_or_create(
        org=org,
        name="P343 Member",
        defaults={"description": "the P343 fixture role", "can_view_reports": True},
    )
    return role.id


def test_inviting_without_an_actor_is_a_typeerror() -> None:
    org, owner, invitee = _org_and_users("example.sg")
    with pytest.raises(TypeError, match="actor"):
        membership_service.invite_member(
            org=org,
            invited_by=owner,
            email=invitee.email,
            role_id=_member_role_id(org),
        )  # type: ignore[call-arg]  # the deliberate omission — the row's own subject


def test_revoking_without_an_actor_is_a_typeerror() -> None:
    org, owner, _invitee = _org_and_users("example.sg")
    membership = membership_service.invite_member(
        org=org,
        invited_by=owner,
        email=_org_and_users("alt.sg")[2].email,
        role_id=_member_role_id(org),
        actor=None,
    )
    with pytest.raises(TypeError, match="actor"):
        membership_service.revoke_membership(org=org, membership=membership)  # type: ignore[call-arg]


def test_changing_a_role_without_an_actor_is_a_typeerror() -> None:
    org, owner, _invitee = _org_and_users("example.sg")
    membership = membership_service.invite_member(
        org=org,
        invited_by=owner,
        email=_org_and_users("alt.sg")[2].email,
        role_id=_member_role_id(org),
        actor=None,
    )
    with pytest.raises(TypeError, match="actor"):
        membership_service.change_member_role(
            org=org, membership=membership, new_role_id=_member_role_id(org)
        )  # type: ignore[call-arg]  # the deliberate omission — the row's own subject


def test_the_actor_argument_is_keyword_only() -> None:
    """Even a caller that knows the arity cannot slip the actor in
    positionally — the seam stays greppable at every call site."""
    org, owner, invitee = _org_and_users("example.sg")
    from apps.core.models import UserOrganisation

    actor = UserOrganisation.objects.get(org=org, user=owner)
    with pytest.raises(TypeError, match="positional"):
        membership_service.invite_member(  # type: ignore[misc]
            org, owner, invitee.email, _member_role_id(org), actor
        )


def test_an_explicit_none_actor_keeps_the_system_action_shape() -> None:
    """The control: ``actor=None`` spelled out is the modeled
    system-action shape (fixture setup; a future operator sweep) and
    keeps working — the P96/P340 rows pin what it skips."""
    org, owner, invitee = _org_and_users("example.sg")
    membership = membership_service.invite_member(
        org=org,
        invited_by=owner,
        email=invitee.email,
        role_id=_member_role_id(org),
        actor=None,
    )
    assert membership.accepted_at is None
