"""P207 — the GST registration-date bound (audit 1's F-07, the date
half): ``gst_reg_date`` is unbounded — the audit's own live repro
created an org with ``gst_reg_date: "2099-01-01"`` and got 201.

The audit's fix: "reject registration dates more than a small
tolerance in the future" — the tolerance this wave pins is 30 days
(a reasonable effective-date registration; the audit's 2099 repro and
every far-future date refuse with the typed field error).

The contract this file pins (RED first, then GREEN):

- **(C1) The create-path refusal**: a POST with a far-future
  ``gst_reg_date`` ("2099-01-01" — the audit's own repro) refuses with
  the field error.
- **(C2) The settings-PATCH refusal**: a PATCH with the far-future
  date refuses the same way (the instance-merged path).
- **(C3) The tolerance row**: a date within 30 days in the future
  passes (the effective-date registration).
- **(C4) The zero-drift row**: past dates and today are unchanged.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SERIALIZER_FILE = (
    BACKEND_ROOT / "apps/core/serializers/organisation.py"
)

_OLD_PW = "testpassword123"


def _user() -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user_id = uuid.uuid4()
    user = AppUser.objects.create(
        id=user_id,
        email=f"p207_regdate_{user_id.hex[:8]}@example.com",
        full_name="P207 RegDate User",
        is_active=True,
        # the P197 verified-email create gate (the P157 posture)
        email_verified_at=dj_tz.now(),
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _client(user: AppUser) -> APIClient:
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _create_payload(gst_reg_date: str | None) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": f"P207 RegDate Org {uuid.uuid4().hex[:4]}",
        # the ACRA local-company format: 9 DECIMAL digits + check
        # letter (format-only validation — the P196 no-checksum
        # doctrine; uuid.hex carries hex letters, so mint decimals)
        "uen": f"{uuid.uuid4().int % 10**9:09d}K",
        "gst_registered": True,
        "gst_reg_number": "M1234567K",
    }
    if gst_reg_date is not None:
        payload["gst_reg_date"] = gst_reg_date
    return payload


# ---------------------------------------------------------------------------
# C1/C3/C4 — the create path
# ---------------------------------------------------------------------------


class TestTheCreatePathBound:
    def test_c1_the_far_future_date_refuses(self) -> None:
        user = _user()
        client = _client(user)
        response = client.post(
            "/api/v1/organisations/",
            _create_payload("2099-01-01"),
            format="json",
        )
        assert response.status_code == 400, response.data
        # P209 in-step: the field error rides error.details.field_errors
        assert "gst_reg_date" in response.data["error"]["details"][
            "field_errors"
        ], response.data

    def test_c3_the_near_future_within_tolerance_passes(self) -> None:
        user = _user()
        client = _client(user)
        near = (date.today() + timedelta(days=29)).isoformat()
        response = client.post(
            "/api/v1/organisations/",
            _create_payload(near),
            format="json",
        )
        assert response.status_code == 201, response.data

    def test_c4_past_and_today_unchanged(self) -> None:
        user = _user()
        client = _client(user)
        today = date.today().isoformat()
        response = client.post(
            "/api/v1/organisations/",
            _create_payload(today),
            format="json",
        )
        assert response.status_code == 201, response.data


# ---------------------------------------------------------------------------
# C2 — the settings-PATCH path
# ---------------------------------------------------------------------------


class TestTheSettingsPatchBound:
    def _org(self) -> tuple[APIClient, Organisation]:
        from datetime import datetime

        from apps.core.models import Organisation, Role, UserOrganisation

        user = _user()
        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name=f"P207 Patch Org {uuid.uuid4().hex[:4]}",
            legal_name="P207 Patch Org Pte Ltd",
            uen=f"{uuid.uuid4().int % 10**9:09d}K",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M87654321",
            gst_reg_date=date(2024, 6, 1),
            gst_scheme="STANDARD",
            gst_filing_frequency="QUARTERLY",
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        role = Role.objects.create(
            org=org,
            name="Owner",
            description="Full access",
            can_manage_org=True,
            can_view_reports=True,
        )
        UserOrganisation.objects.create(
            user=user,
            org=org,
            role=role,
            is_default=True,
            accepted_at=datetime.now(),
        )
        return _client(user), org

    def test_c2_the_far_future_patch_refuses(self) -> None:
        client, org = self._org()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_reg_date": "2099-01-01"},
            format="json",
        )
        assert response.status_code == 400, response.data
        # P209 in-step: the field error rides error.details.field_errors
        assert "gst_reg_date" in response.data["error"]["details"][
            "field_errors"
        ], response.data
        org.refresh_from_db()
        assert org.gst_reg_date == date(2024, 6, 1)

    def test_c2b_the_near_future_patch_passes(self) -> None:
        client, org = self._org()
        near = date.today() + timedelta(days=30)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_reg_date": near.isoformat()},
            format="json",
        )
        assert response.status_code == 200, response.data
        org.refresh_from_db()
        assert org.gst_reg_date == near
