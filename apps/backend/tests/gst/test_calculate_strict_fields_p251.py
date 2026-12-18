"""P251 — the strict calculate serializer (the plan's §2.2; the
LSG18-L02 remainder: the five 2026-12-18 reports' unknown-input
family, closed on the reporting seam at P243 but never on the
calculate seam).

The audit's live E-matrix probe: ``POST /api/v1/{org_id}/gst/calculate/``
with ``{"amount": ..., "is_inclusive": true}`` — a field the
endpoint has NEVER accepted — silently returned a 200 computed
answer (DRF's default posture drops unknown body keys). The
mistyped-argument class is exactly the P243 reporting finding: a
plausible-but-wrong call yields a plausible-but-wrong statutory
answer instead of an honest refusal.

The design (ADR-P251-2 — the reporting seam's own idiom): the
serializer's ``validate()`` rejects unknown body-field NAMES with
the typed ``unknown_request_field`` (the 400 envelope naming the
offending key and the accepted set — never a silent drop).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

CALCULATE = "/api/v1/{org_id}/gst/calculate/"
PW = "p251-strict-calc-pass"


def _caller(api: APIClient, org: Any) -> str:
    user = AppUser.objects.create(
        email="p251-calc@ledgersg.example",
        full_name="P251 Calc Caller",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    from apps.core.models import Role, UserOrganisation

    role = Role.objects.create(
        org=org,
        name="P251 Caller",
        description="The calculate probe's membership",
        can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    login = api.post(
        "/api/v1/auth/login/",
        {"email": user.email, "password": PW},
        format="json",
        HTTP_X_LEDGERSG_API_CLIENT="v1",
    )
    assert login.status_code == status.HTTP_200_OK, login.content
    access = login.json()["tokens"]["access"]
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return str(org.id)


class TestStrictCalculateSerializer:
    """c1 + c2 — the typed unknown-field refusal on the calculate seam."""

    def test_c1_unknown_field_refuses_typed(
        self, api_client: APIClient, test_organisation: Any
    ) -> None:
        org_id = _caller(api_client, test_organisation)

        resp = api_client.post(
            CALCULATE.format(org_id=org_id),
            {"amount": "1000.00", "tax_code": "SR", "is_inclusive": True},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST, resp.content
        # The DRF serializer envelope: the field's own error entry
        # (never a silent drop — the unknown NAME is the finding).
        body = resp.json()
        text = str(body)
        assert "is_inclusive" in text, body

    def test_c2_known_fields_still_compute(
        self, api_client: APIClient, test_organisation: Any
    ) -> None:
        org_id = _caller(api_client, test_organisation)

        resp = api_client.post(
            CALCULATE.format(org_id=org_id),
            {"amount": "1000.00", "tax_code": "SR"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK, resp.content
