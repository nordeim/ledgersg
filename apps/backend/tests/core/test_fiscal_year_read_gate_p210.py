"""P210/X-2 — the fiscal-year list read gate (the external API
authorization audit's finding 2, validated live by its sweep).

The audit: "GET …/fiscal-years/ 403 for Viewer while GET
…/fiscal-periods/ is 200 — FiscalYearListView puts CanCreateJournals
at class level (apps/core/views/organisations.py:297), spilling a
write gate onto reads; the sibling periods view doesn't. Inconsistent
read posture."

Validated at this tree: the view is GET-ONLY (the docstring's stale
"POST: Create new fiscal year" names a method that does not exist —
the org-creation bootstrap mints the fiscal years); the class-level
``CanCreateJournals`` gate therefore gates NOTHING but the read — a
pure spill. This suite pins the read joining the sibling posture:

1. the Viewer GET answers 200 with the ``{results, count}`` envelope
   (the read-only role reads the fiscal calendar);
2. the fresh-org shape — the bootstrapped fiscal years list non-empty
   (the org bootstrap seeds the year + periods);
3. the plain-403 era is gone — a Viewer no longer sees a bare 403 on
   a read surface.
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


def _org_with_role(role_flags: dict[str, bool]) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p210fy_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P210 Fiscal Probe",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P210 Fiscal Org {uuid.uuid4().hex[:6]}",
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


class TestFiscalYearReadGateP210:
    def test_viewer_lists_fiscal_years(self) -> None:
        """Row 1 — the read joins the sibling posture: the Viewer GET
        answers 200 with the {results, count} envelope (pre-P210 the
        class-level CanCreateJournals spilled the write gate onto the
        read — a 403 for the read-only role)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.get(f"/api/v1/{org.id}/fiscal-years/")
        assert r.status_code == status.HTTP_200_OK, (
            f"the fiscal-year read must be member-open (got {r.status_code})"
        )
        body = r.json()
        assert set(body.keys()) == {"results", "count"}
        assert body["count"] == len(body["results"])

    def test_the_bootstrapped_org_lists_a_nonempty_year(self) -> None:
        """Row 2 — the real consumer shape: the org-creation bootstrap
        mints the fiscal year + periods, so the list is non-empty for a
        bootstrapped org (the same probe the audit ran — the pickers
        the frontend builds on)."""
        from apps.core.services import organisation_service

        user, org = _org_with_role(VIEWER)
        # the bootstrap: the chart + the fiscal year + periods (the
        # org-creation service's own private mint, exercised directly —
        # the same rows POST /organisations/ seeds)
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT core.seed_default_chart_of_accounts(%s, false)", [str(org.id)])
        organisation_service._create_first_fiscal_year(org, 1)

        client = _client(user)
        r = client.get(f"/api/v1/{org.id}/fiscal-years/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert body["count"] >= 1, "the bootstrapped org lists its fiscal year"

    def test_the_sibling_periods_posture_holds(self) -> None:
        """Row 3 — the control: the sibling fiscal-periods read stays
        member-open (the posture this wave aligns the years read to —
        pinned so the pair moves together)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.get(f"/api/v1/{org.id}/fiscal-periods/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert set(body.keys()) == {"results", "count"}
