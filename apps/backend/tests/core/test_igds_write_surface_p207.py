"""P207 — the IGDS onboarding write surface (audit 1's F-02, the
2026-12-13 report's Medium): ``igds_approved`` finally has a write
surface — the remedy the P206 file-seam refusal message names.

The audit's measured finding (report 1, F-02, Verified by grep):

- ``core.organisation.igds_approved`` (schema line 202; model
  ``organisation.py:127``) is READ in ``return_service.py`` and
  ``gst/serializers.py:464`` only; **no serializer, service, view or
  UI writes it** — the whole Boxes 18-21 section, the monthly-filing
  obligation IGDS carries (IRAS: IGDS-approved businesses file
  monthly), and the Python/SQL parity tests exercise a state that no
  customer can reach except by direct SQL.
- An IGDS-approved customer cannot be onboarded correctly; the only
  pre-P206 way to get Box 19 values through the API was the F-01
  escape hatch (closed by P206's typed refusal).

The audit's own fix: "add ``igds_approved`` to the org settings PATCH
under the existing ``gst_settings`` step-up scope (audit-logged,
requires ``gst_registered``), force ``filing_frequency=MONTHLY`` when
set (and refuse unset→quarterly creation for IGDS orgs), expose it in
the org payload."

The contract this file pins (RED first, then GREEN):

- **(B1) The approval lands + the monthly force**: a PATCH
  ``{"igds_approved": true}` on a GST-registered QUARTERLY org
  persists the flag AND forces ``gst_filing_frequency="MONTHLY"``
  (both fields in ``updated_fields`` — IRAS: IGDS-approved businesses
  file monthly).
- **(B2) The hard-monthly refusal**: a PATCH moving the frequency off
  MONTHLY while the org is (instance-merged) IGDS-approved refuses
  with the typed field error (the monthly obligation is hard).
- **(B3) The GST-consistency refusal**: ``{"igds_approved": true}` on
  a non-GST-registered org refuses (the DB CHECK
  ``chk_igds_requires_gst`` surfaces as the typed 400, never the
  IntegrityError 500 — the P11/M-5 doctrine).
- **(B4) The settings GET envelope** carries ``igds_approved``.
- **(B5) The org payload** (``OrganisationSerializer``) carries
  ``igds_approved`` + ``gst_filing_frequency`` (F-02's exposure row +
  F-07's frequency-visibility row).
- **(B6) The step-up pin**: ``igds_approved`` is in the
  GST-critical subset (the ``gst_settings`` step-up scope — a
  source-grep row, the P194 precedent).
- **(B7) Zero-drift**: a PATCH without the new keys keeps today's
  behaviour byte-identical (updated_fields names ONLY the sent keys).
"""

from __future__ import annotations

import re
import uuid
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation, UserOrganisation

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]
VIEWS_FILE = BACKEND_ROOT / "apps/core/views/organisations.py"
SERIALIZER_FILE = (
    BACKEND_ROOT / "apps/core/serializers/organisation.py"
)

_OLD_PW = "testpassword123"


# ---------------------------------------------------------------------------
# helpers (the settings-integration fixture shapes)
# ---------------------------------------------------------------------------


def _user() -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user_id = uuid.uuid4()
    user = AppUser.objects.create(
        id=user_id,
        email=f"p207_igds_{user_id.hex[:8]}@example.com",
        full_name="P207 IGDS User",
        is_active=True,
        # the P150 grandfather stamp — the factor-less privileged Owner
        # passes the gst_settings step-up gate (the P194 doctrine)
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _org(
    gst_registered: bool = True,
    igds: bool = False,
    frequency: str = "QUARTERLY",
) -> Organisation:
    from apps.core.models import Organisation

    # P221 in-step: an approved org is born WITH its evidence (the
    # chk_igds_evidence CHECK fires at INSERT — the approval without
    # a reference is the A3-M05 finding itself).
    # P235: the typed shape (the tests-tree mypy slice)
    _kw: dict[str, str | date] = {}
    if igds:
        _kw = {
            "igds_approval_reference": "IGDS-P207-0001",
            "igds_approval_date": date(2024, 1, 1),
        }
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P207 IGDS Org {uuid.uuid4().hex[:4]}",
        legal_name="P207 IGDS Org Pte Ltd",
        uen=f"IGDS{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=gst_registered,
        gst_reg_number="M12345678" if gst_registered else "",
        gst_reg_date=date(2024, 1, 1) if gst_registered else None,
        gst_scheme="STANDARD",
        gst_filing_frequency=frequency,
        igds_approved=igds,
        fy_start_month=1,
        base_currency="SGD",
        timezone="Asia/Singapore",
        is_active=True,
        **_kw,
    )


def _owner(org: Organisation, user: AppUser) -> UserOrganisation:
    from datetime import datetime

    from apps.core.models import Role, UserOrganisation

    role = Role.objects.create(
        org=org,
        name="Owner",
        description="Full access",
        can_manage_org=True,
        can_manage_users=True,
        can_manage_coa=True,
        can_create_invoices=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_view_reports=True,
        can_export_data=True,
        is_system=True,
    )
    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        accepted_at=datetime.now(),
    )


def _client(user: AppUser) -> APIClient:
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


@pytest.fixture
def substrate() -> tuple[APIClient, Organisation]:
    user = _user()
    org = _org()
    _owner(org, user)
    return _client(user), org


@pytest.fixture
def igds_org() -> tuple[APIClient, Organisation]:
    user = _user()
    org = _org(gst_registered=True, igds=True, frequency="MONTHLY")
    # P221 in-step: an approved org carries its evidence (the
    # chk_igds_evidence CHECK + the reference-required surface — the
    # approval without evidence is the A3-M05 finding itself).
    org.igds_approval_reference = "IGDS-P207-0001"
    org.igds_approval_date = date(2024, 1, 1)
    _owner(org, user)
    return _client(user), org


# ---------------------------------------------------------------------------
# B1-B3 — the write surface
# ---------------------------------------------------------------------------


class TestTheApprovalPatch:
    def test_b1_the_approval_lands_and_forces_monthly(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        client, org = substrate
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-P207-0002",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.data
        data = response.data
        assert "igds_approved" in data["updated_fields"], (
            f"the approval must be named in updated_fields — "
            f"got {data['updated_fields']!r}"
        )
        assert "gst_filing_frequency" in data["updated_fields"], (
            f"the monthly force must be named in updated_fields — "
            f"got {data['updated_fields']!r}"
        )
        org.refresh_from_db()
        assert org.igds_approved is True, "the approval persisted"
        assert org.gst_filing_frequency == "MONTHLY", (
            "IRAS: IGDS-approved businesses file monthly — the force"
        )

    def test_b1b_already_monthly_no_force_row(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """(B1b) A MONTHLY org gaining the approval writes only the one
        field (the force is a no-op when already monthly)."""
        client, org = substrate
        org.gst_filing_frequency = "MONTHLY"
        org.save()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-P207-0003",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.data
        # P221 in-step: the evidence triple lands beside the flag (the
        # approval's own write names all its columns now)
        assert response.data["updated_fields"] == [
            "igds_approved",
            "igds_approval_reference",
            "igds_approval_date",
        ]

    def test_b2_the_hard_monthly_refusal(self, igds_org: tuple[APIClient, Organisation]) -> None:
        client, org = igds_org
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "QUARTERLY"},
            format="json",
        )
        assert response.status_code == 400, response.data
        # P209 in-step: the field error rides error.details.field_errors
        assert "gst_filing_frequency" in response.data["error"]["details"][
            "field_errors"
        ], response.data
        org.refresh_from_db()
        assert org.gst_filing_frequency == "MONTHLY", "the refusal held"

    def test_b2b_the_contradictory_payload_refuses(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """(B2b) A payload carrying BOTH the approval and a non-monthly
        frequency is the explicit conflict — refused loudly (never the
        silent override of the operator's contradictory word)."""
        client, org = substrate
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "gst_filing_frequency": "QUARTERLY",
                "igds_approval_reference": "IGDS-P207-0004",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 400, response.data
        org.refresh_from_db()
        assert org.igds_approved is False, "nothing persisted"

    def test_b3_igds_requires_gst_registration(self) -> None:
        user = _user()
        org = _org(gst_registered=False)
        _owner(org, user)
        client = _client(user)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-P207-0005",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 400, response.data
        # P209 in-step: the field error rides error.details.field_errors
        assert "igds_approved" in response.data["error"]["details"][
            "field_errors"
        ], response.data
        org.refresh_from_db()
        assert org.igds_approved is False

    def test_b3b_the_unapproval_row(self, igds_org: tuple[APIClient, Organisation]) -> None:
        """(B3b) The un-approval PATCH: flipping the approval OFF is the
        operator's own revocation (post-IRAS) — it lands WITHOUT the
        force (the monthly obligation dies with the approval)."""
        client, org = igds_org
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": False},
            format="json",
        )
        assert response.status_code == 200, response.data
        # P221 in-step: the un-approval clears the evidence triple —
        # the write names the flag + the three cleared columns.
        assert response.data["updated_fields"] == [
            "igds_approved",
            "igds_approval_reference",
            "igds_approval_date",
            "igds_attestation_text",
        ]
        org.refresh_from_db()
        assert org.igds_approved is False
        assert org.igds_approval_reference is None
        assert org.igds_approval_date is None


# ---------------------------------------------------------------------------
# B4/B5 — the exposure pair
# ---------------------------------------------------------------------------


class TestTheExposure:
    def test_b4_the_settings_get_carries_igds_approved(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        client, org = substrate
        response = client.get(f"/api/v1/{org.id}/settings/")
        assert response.status_code == 200, response.data
        assert "igds_approved" in response.data, (
            f"the settings GET must carry igds_approved — "
            f"got {sorted(response.data.keys())}"
        )
        assert response.data["igds_approved"] is False

    def test_b5_the_org_payload_carries_the_pair(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        client, org = substrate
        response = client.get(f"/api/v1/{org.id}/")
        assert response.status_code == 200, response.data
        assert "igds_approved" in response.data, (
            f"the org payload must carry igds_approved — "
            f"got {sorted(response.data.keys())}"
        )
        assert "gst_filing_frequency" in response.data, (
            "the org payload must carry gst_filing_frequency "
            "(F-07's visibility row)"
        )
        assert response.data["igds_approved"] is False
        assert response.data["gst_filing_frequency"] == "QUARTERLY"


# ---------------------------------------------------------------------------
# B6/B7 — the source pin + the zero-drift control
# ---------------------------------------------------------------------------


class TestTheSourcePins:
    def test_b6_the_step_up_scope_covers_igds(self) -> None:
        """(B6) The audit's own scope row: the IGDS approval is the
        tax-registration shape — the gst_settings step-up covers it."""
        source = VIEWS_FILE.read_text(encoding="utf-8")
        m = re.search(
            r"_GST_CRITICAL_SETTINGS[^=]*=\s*frozenset\(\s*\{(.*?)\}\s*\)",
            source,
            re.DOTALL,
        )
        assert m, "the GST-critical frozenset must exist"
        body = m.group(1)
        assert '"igds_approved"' in body, (
            "igds_approved must sit in the GST-critical subset (the "
            "step-up scope — the audit's own row)"
        )

    def test_b7_the_zero_drift_control(self, substrate: tuple[APIClient, Organisation]) -> None:
        """(B7) A PATCH with the classic keys keeps today's behaviour —
        updated_fields names ONLY the sent keys (the P7/F-10 contract)."""
        client, org = substrate
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"base_currency": "SGD", "fy_start_month": 2},
            format="json",
        )
        assert response.status_code == 200, response.data
        assert sorted(response.data["updated_fields"]) == [
            "base_currency",
            "fy_start_month",
        ], response.data["updated_fields"]
        org.refresh_from_db()
        assert org.fy_start_month == 2
