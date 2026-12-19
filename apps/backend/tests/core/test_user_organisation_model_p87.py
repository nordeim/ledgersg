"""P87/CORE — the UserOrganisation.is_active property contract.

The P87 fresh-session audit finding (Verified live): the property
carried a DOUBLED ``@property`` decorator — any instance access raised
``TypeError: 'property' object is not callable``. Zero production
consumers existed (the P69 dead-contract sweep's blind spot: the
property form), so it sat as a latent crash trap directly on this
sprint's target surface — the new MembershipSerializer consumes it.

This test pins the working contract: an accepted membership reports
active; a pending (invited, not accepted) membership reports inactive.
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db


def _user(email: str):
    from apps.core.models import AppUser

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="P87 Property User",
        is_active=True,
    )


def _membership(accepted: bool):
    from apps.core.models import Organisation, Role, UserOrganisation

    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P87 Property Org",
        legal_name="P87 Property Org Pte Ltd",
        uen="P87PROPERTY",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        description="Full access",
        can_manage_users=True,
    )
    return UserOrganisation.objects.create(
        user=_user(f"p87-{uuid.uuid4().hex[:8]}@example.com"),
        org=org,
        role=role,
        invited_at=timezone.now(),
        accepted_at=timezone.now() if accepted else None,
    )


class TestMembershipIsActiveProperty:
    """The property must be readable and truthful (P87/F-14)."""

    def test_accepted_membership_is_active(self) -> None:
        # RED at P87 audit time: the doubled @property raised TypeError
        membership = _membership(accepted=True)
        assert membership.is_active is True

    def test_pending_membership_is_not_active(self) -> None:
        membership = _membership(accepted=False)
        assert membership.is_active is False

    def test_property_reads_on_unsaved_instance(self) -> None:
        # the latent-trap shape: any consumer touching the property on
        # an unsaved instance (serializers prefetch shapes) must not crash
        from apps.core.models import UserOrganisation

        unsaved = UserOrganisation()
        assert unsaved.is_active is False  # accepted_at None on a bare instance
