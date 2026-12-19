"""P210/X-3 — the GST returns read gate (the external API
authorization audit's finding 3, validated live by its sweep).

The audit: "GST returns list/detail reads 403 for Viewer (CanFileGST
gates the list view's GET too) — a 'read-only' Viewer can see
gst_payable on the dashboard but not the returns surface. Fail-closed;
flagging in case read-only visibility was the intent."

The intent decision (the audit's own open question, taken per the
standing best-judgment mandate): read-only visibility IS the intent —
the P14/M-5 doctrine names the Viewer read-only, the dashboard already
surfaces the GST figures to the Viewer, and the four sibling GST reads
(F7 proposal, LPA proposal, deadlines, turnover status) are member-open
at this tree. The reads open; every write keeps the CanFileGST gate
(method-level, the typed refusal — same code as the sibling gates):

1. the Viewer lists the returns (200, the {results, count} envelope);
2. the Viewer reads a return detail (200);
3. the Viewer POSTing the create path answers the typed 403
   ``permission_denied`` (the write gate moves to the method);
4. the Viewer POSTing the F5 recompute answers the typed 403;
5. the Viewer POSTing file/review answers the typed 403 (the write
   family's controls — the class-level gates stay armed);
6. the capable control — an Accountant-class member (can_file_gst)
   POSTs the create path and reaches the serializer (the gate no
   longer blocks the capable caller).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation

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

FILER = {**VIEWER, "can_file_gst": True}


def _org_with_role(role_flags: dict[str, bool]) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p210gst_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P210 GST Probe",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P210 GST Org {uuid.uuid4().hex[:6]}",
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


def _a_return(org: Organisation) -> GSTReturn:
    from datetime import datetime
    from decimal import Decimal

    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 1, 31) + timedelta(days=30),
        status="DRAFT",
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
        computed_at=timezone.make_aware(datetime(2026, 2, 1)),
    )


class TestGstReadGateP210:
    def test_viewer_lists_returns(self) -> None:
        """Row 1 — the list read joins the sibling posture (the Viewer
        reads the returns surface the dashboard already summarizes)."""
        user, org = _org_with_role(VIEWER)
        _a_return(org)
        client = _client(user)
        r = client.get(f"/api/v1/{org.id}/gst/returns/")
        assert r.status_code == status.HTTP_200_OK, (
            f"the returns list must be member-open (got {r.status_code})"
        )
        body = r.json()
        assert set(body.keys()) == {"results", "count"}
        assert body["count"] == 1

    def test_viewer_reads_a_return_detail(self) -> None:
        """Row 2 — the detail read opens likewise."""
        user, org = _org_with_role(VIEWER)
        ret = _a_return(org)
        client = _client(user)
        r = client.get(f"/api/v1/{org.id}/gst/returns/{ret.id}/")
        assert r.status_code == status.HTTP_200_OK, (
            f"the return detail must be member-open (got {r.status_code})"
        )
        assert r.json()["id"] == str(ret.id)

    def test_viewer_create_refused_typed(self) -> None:
        """Row 3 — the write gate MOVES to the method (the typed 403 —
        the create path stays CanFileGST-only)."""
        user, org = _org_with_role(VIEWER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/gst/returns/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"

    def test_viewer_recompute_refused_typed(self) -> None:
        """Row 4 — the F5 recompute POST keeps the write gate."""
        user, org = _org_with_role(VIEWER)
        ret = _a_return(org)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/gst/returns/{ret.id}/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN
        body = r.json()
        assert body["error"]["code"] == "permission_denied"

    def test_viewer_file_refused_typed(self) -> None:
        """Row 5a — the file POST stays gated (the class-level armed
        surface unchanged)."""
        user, org = _org_with_role(VIEWER)
        ret = _a_return(org)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/gst/returns/{ret.id}/file/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN

    def test_viewer_review_refused_typed(self) -> None:
        """Row 5b — the review POST stays gated."""
        user, org = _org_with_role(VIEWER)
        ret = _a_return(org)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/gst/returns/{ret.id}/review/", {}, format="json")
        assert r.status_code == status.HTTP_403_FORBIDDEN

    def test_the_capable_filer_reaches_the_serializer(self) -> None:
        """Row 6 — the control: a can_file_gst member POSTing the
        create path passes the gate (the serializer's own typed 400 —
        the gate no longer blocks the capable caller)."""
        user, org = _org_with_role(FILER)
        client = _client(user)
        r = client.post(f"/api/v1/{org.id}/gst/returns/", {}, format="json")
        assert r.status_code == status.HTTP_400_BAD_REQUEST, (
            "the capable filer must reach the serializer, not the gate "
            f"(got {r.status_code}: {getattr(r, 'content', b'')[:200]!r})"
        )
        body = r.json()
        assert body["error"]["code"] == "validation_error"
