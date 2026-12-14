"""P210/X-6 — the contact DELETE verb contract (the external API
authorization audit's finding 6, validated live by its sweep).

The audit: "Verb-contract nit: contact DELETE returns 200
soft-deactivate while member revoke/org deactivate return 204."

The repo's own doctrine is the P106 row (quoted in the guide): "the
org deactivate DELETE returns a BODYLESS 204 [previously a JSON body
with 204 — RFC 9110 §9.3.5]". The member revoke returns 204 likewise.
The contact DELETE carried a 200 + {message, contact} body — the last
DELETE surface off the verb contract. The web consumer is safe for the
alignment (measured: ``useDeactivateContact`` DISCARDS the response —
onSuccess only invalidates the query cache).

This suite pins:

1. the manager DELETE answers 204 with an EMPTY body;
2. the soft-deactivation itself still lands (the DB assert — the row
   is deactivated behind the bodyless verb);
3. the Viewer DELETE still answers the typed 403 (the P14/M-5
   read-only gate — unchanged, the control).
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from tests.conftest import create_test_contact

pytestmark = pytest.mark.django_db

VIEWER = {
    "can_manage_org": False,
    "can_manage_users": False,
    "can_manage_coa": False,
    "can_create_invoices": False,
    "can_approve_invoices": False,
    "can_void_invoices": False,
    "can_create_journals": False,
    "can_manage_banking": False,
    "can_file_gst": False,
    "can_view_reports": True,
    "can_export_data": False,
}

MANAGER = {**VIEWER, "can_create_invoices": True}


def _org_with_role(role_flags: dict[str, bool]) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p210cd_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P210 Contact Probe",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P210 Contact Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )
    role = Role.objects.create(org=org, name="Custom", description="p210 probe", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user, org


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


class TestContactDelete204P210:
    def test_manager_delete_answers_bodyless_204(self) -> None:
        """Row 1 — the verb joins the P106 doctrine: 204 + NO body
        (pre-P210: 200 + {message, contact})."""
        user, org = _org_with_role(MANAGER)
        contact = create_test_contact(org, is_customer=True)
        client = _client(user)
        r = client.delete(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/")
        assert r.status_code == status.HTTP_204_NO_CONTENT, (
            f"the contact DELETE must ride the bodyless 204 (got {r.status_code})"
        )
        assert not r.content, "the 204 carries no body (RFC 9110 §9.3.5)"

    def test_the_soft_deactivation_still_lands(self) -> None:
        """Row 2 — the behaviour behind the verb is unchanged: the row
        is soft-deactivated (the deactivated stamp on the persisted
        row)."""
        user, org = _org_with_role(MANAGER)
        contact = create_test_contact(org, is_customer=True)
        client = _client(user)
        r = client.delete(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/")
        assert r.status_code == status.HTTP_204_NO_CONTENT
        contact.refresh_from_db()
        assert contact.is_active is False

    def test_viewer_delete_still_refused(self) -> None:
        """Row 3 — the P14/M-5 read-only gate is UNCHANGED (the Viewer
        DELETE still 403s — the verb change never widens access)."""
        user, org = _org_with_role(VIEWER)
        contact = create_test_contact(org, is_customer=True)
        client = _client(user)
        r = client.delete(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        contact.refresh_from_db()
        assert contact.is_active is True
