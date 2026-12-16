"""P227 / Leg A — the settings-vocabulary gate (V7, this session's
own find): the settings PATCH must refuse to WRITE a filing
frequency the system cannot serve.

The finding (confirmed at source): the settings PATCH's
``gst_filing_frequency`` ChoiceField accepted ``semi_annual`` /
``SEMI_ANNUAL`` while ``create_return_periods`` refuses it with the
typed ``filing_frequency_conflict`` (the P201 legacy doctrine —
legacy ROWS are tolerated with a typed refusal) and
``current_prescribed_period`` silently degrades it to calendar
quarters. An org could be POSTed into a state the system treats as
legacy/unknown: no periods creatable, a bogus dashboard window.

The fix: the WRITE surface (the settings ChoiceField) drops the
value — new writes refuse with the choice error naming the allowed
values. The DB CHECK stays permissive for pre-existing legacy rows
(the P201 doctrine: its own gate writes one directly to prove the
typed conflict), and the model's legacy label entries stay for
reads.
"""

from __future__ import annotations

import uuid
from datetime import date

import pytest
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db


def _owner_and_org() -> tuple[AppUser, Organisation]:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p227vocab_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P227 Vocabulary Tester",
        is_active=True,
        email_verified_at=dj_tz.now(),
        # the p221 shape: the factor-less privileged Owner passes the
        # gst_settings step-up gate while the enrolment window is open
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    org = Organisation.objects.create(
        name="P227 Vocab Org",
        uen="T227VB" + uuid.uuid4().hex[:4].upper(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    owner_role = Role.objects.create(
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
    from datetime import datetime

    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=owner_role,
        is_default=True,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )
    return user, org


# P235: the typed shape (the tests-tree mypy slice)
def _auth_client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    token = str(RefreshToken.for_user(user).access_token)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


class TestSettingsVocabularyP227:
    """V7: semi_annual is not writable; the served frequencies are."""

    def test_the_semi_annual_patch_is_refused(self) -> None:
        user, org = _owner_and_org()
        client = _auth_client(user)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            data={"gst_filing_frequency": "semi_annual"},
            content_type="application/json",
        )
        assert response.status_code == 400, (
            "the settings PATCH must refuse a frequency the system "
            "cannot serve (create_return_periods refuses it with the "
            "typed conflict; the dashboard degrades silently)"
        )
        assert "semi_annual" in str(
            response.json()
        ), "the choice error names the rejected value"

    def test_the_uppercase_form_is_refused_too(self) -> None:
        user, org = _owner_and_org()
        client = _auth_client(user)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            data={"gst_filing_frequency": "SEMI_ANNUAL"},
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_the_served_frequencies_still_patch(self) -> None:
        """MONTHLY and QUARTERLY — the frequencies IRAS assigns and
        the system serves end-to-end — remain writable (both cases,
        the vocabulary's own tolerance)."""
        user, org = _owner_and_org()
        client = _auth_client(user)
        for value in ("MONTHLY", "quarterly"):
            response = client.patch(
                f"/api/v1/{org.id}/settings/",
                data={"gst_filing_frequency": value},
                content_type="application/json",
            )
            assert response.status_code == 200, (
                f"{value} is a served frequency — the PATCH must "
                f"accept it (got {response.status_code}: "
                f"{getattr(response, 'content', b'')[:200].decode(errors='replace')})"
            )

    def test_the_p201_legacy_row_doctrine_survives(self) -> None:
        """The P201 contract: a PRE-EXISTING semi_annual row (written
        before the vocabulary tightened) still answers the typed
        ``filing_frequency_conflict`` on the create path — legacy
        rows are tolerated with a typed refusal, never a crash."""
        from apps.gst.services.return_service import GSTReturnService
        from common.exceptions import ValidationError

        org = Organisation.objects.create(
            name="P227 Legacy Org",
            uen="T227LC" + uuid.uuid4().hex[:4].upper(),
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
            gst_filing_frequency="SEMI_ANNUAL",  # the legacy row
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_return_periods(
                org_id=org.id,
                filing_frequency="MONTHLY",
                start_date=date(2026, 3, 1),
                periods=1,
            )
        assert raised.value.code == "filing_frequency_conflict"
        assert "SEMI_ANNUAL" in str(raised.value)
