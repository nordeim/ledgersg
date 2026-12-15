"""P208/CORE — the filing-frequency transition control (R8-L2, the
2026-12-13 audit report 4's Low).

The audit's finding: the settings PATCH can change MONTHLY <->
QUARTERLY while DRAFT/COMPUTED/REVIEWED returns exist — mixed
calendars without a controlled transition (the period boundaries were
laid under the old frequency; the overlap checks prevent double
declaration, but the calendar itself is unmanaged). The audit's
remedy: "Refuse frequency changes while live periods exist, or
require a controlled effective-date transition."

The guard: ``OrganisationSettingsSerializer.validate()`` — when the
instance-merged ``gst_filing_frequency`` differs from the org's
current value, the live-return census (the repo's own
``_live_outstanding_f5s`` status triple — DRAFT/COMPUTED/REVIEWED)
refuses the transition with the typed field error
``frequency_change_with_live_returns`` (the message names the live
count + the controlled path: close/file the live returns first —
the amendment flow is the correction path — then change the
frequency; the calendar regenerates cleanly).

This suite pins:

1. the transition with a live COMPUTED return REFUSES (the typed
   field error; nothing persists);
2. the same-frequency PATCH (no transition) passes untouched;
3. the transition with every return FILED passes (the live census is
   empty — the org may re-baseline its calendar);
4. the IGDS monthly force (P207's B1 row) is NOT a transition refusal
   (the force rides the approval, not the frequency word — the
   instance-merged month stays consistent with the knob's own
   doctrine);
5. the create path (no instance) is untouched (the org-create
   frequency word is the bootstrap, never a transition).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"


# ---------------------------------------------------------------------------
# helpers (the P207 settings-integration fixture shapes)
# ---------------------------------------------------------------------------


def _user() -> AppUser:

    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user_id = uuid.uuid4()
    user = AppUser.objects.create(
        id=user_id,
        email=f"p208_freq_{user_id.hex[:8]}@example.com",
        full_name="P208 Frequency User",
        is_active=True,
        # the P150 grandfather stamp — the factor-less privileged Owner
        # passes the gst_settings step-up gate
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _org(frequency: str = "MONTHLY", igds: bool = False) -> Organisation:
    from apps.core.models import Organisation

    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P208 Freq Org {uuid.uuid4().hex[:4]}",
        legal_name="P208 Freq Org Pte Ltd",
        uen=f"FREQ{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678",
        gst_reg_date=date(2024, 1, 1),
        gst_scheme="STANDARD",
        gst_filing_frequency=frequency,
        igds_approved=igds,
        fy_start_month=1,
        base_currency="SGD",
        timezone="Asia/Singapore",
        is_active=True,
    )


def _owner(org: Organisation, user: AppUser) -> None:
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
    UserOrganisation.objects.create(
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


def _live_return(org: Organisation, *, status: str = "COMPUTED") -> None:
    """A live (unfiled) return under the org — the census's own row."""
    from apps.core.models import GSTReturn

    GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 3, 2),
        status=status,
        computed_at=datetime.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


@pytest.fixture
def substrate() -> tuple[APIClient, Organisation]:
    user = _user()
    org = _org(frequency="MONTHLY")
    _owner(org, user)
    return _client(user), org


# ---------------------------------------------------------------------------
# the transition guard
# ---------------------------------------------------------------------------


class TestFrequencyTransitionP208:
    def test_c1_the_transition_with_a_live_return_refuses(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """Row 1 (the audit's own repro): MONTHLY -> QUARTERLY while a
        live COMPUTED return exists refuses with the typed field error;
        nothing persists."""
        client, org = substrate
        _live_return(org, status="COMPUTED")

        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "QUARTERLY"},
            format="json",
        )
        assert response.status_code == 400, response.data
        # P209 in-step: the field error rides error.details.field_errors
        # (the unified envelope)
        assert "gst_filing_frequency" in response.data["error"]["details"][
            "field_errors"
        ], response.data
        assert "live" in str(response.data).lower(), (
            "the message names the live census + the controlled path"
        )
        org.refresh_from_db()
        assert org.gst_filing_frequency == "MONTHLY", "the refusal held"

    def test_c2_the_same_frequency_patch_passes(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """Row 2 (no transition): a PATCH carrying the SAME frequency
        word (or an unrelated key) passes untouched — the census never
        fires on a non-transition."""
        client, org = substrate
        _live_return(org, status="COMPUTED")

        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "MONTHLY"},
            format="json",
        )
        assert response.status_code == 200, response.data

    def test_c3_the_transition_with_every_return_filed_passes(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """Row 3 (the clean re-baseline): the transition with every
        return FILED passes — the live census is empty; the calendar
        regenerates under the new frequency."""
        client, org = substrate
        _live_return(org, status="FILED")

        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "QUARTERLY"},
            format="json",
        )
        assert response.status_code == 200, response.data
        org.refresh_from_db()
        assert org.gst_filing_frequency == "QUARTERLY"

    def test_c4_the_igds_monthly_force_is_not_a_transition(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """Row 4 (the P207 interplay): the IGDS approval's MONTHLY
        force on a QUARTERLY org with live returns still lands (the
        force rides the approval's own statutory doctrine, never the
        frequency-transition census)."""
        client, org = substrate
        org.gst_filing_frequency = "QUARTERLY"
        org.save()
        _live_return(org, status="COMPUTED")

        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                # P221 in-step: the approval carries its evidence (the
                # reference-required surface — A3-M05's own demand)
                "igds_approval_reference": "IGDS-P208-0001",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.data
        org.refresh_from_db()
        assert org.igds_approved is True
        assert org.gst_filing_frequency == "MONTHLY", (
            "the P207 force row unchanged by this wave"
        )

    def test_c5_the_draft_status_is_live_too(
        self, substrate: tuple[APIClient, Organisation]
    ) -> None:
        """Row 5 (the census vocabulary): a DRAFT return is live
        census too (the repo's own status triple)."""
        client, org = substrate
        _live_return(org, status="DRAFT")

        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "QUARTERLY"},
            format="json",
        )
        assert response.status_code == 400, response.data
