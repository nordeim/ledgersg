"""P243 — the ADR-11 family (the reports strict-param guard): report
``_18_4``'s L02 row (verified live —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_4.md`` §6.1).

The pre-fix posture (validated at source): ``FinancialReportView``
reads ``report_type``/``start_date``/``end_date``/``as_at_date`` and
silently IGNORES every other query-param name — a mistyped
``?report=balance-sheet`` or ``?type=balance_sheet`` returns the
DEFAULT profit-and-loss report (a plausible-but-wrong statutory
report with a 200 status), and a mistyped date param name silently
drops the date window. The audit's own framing: "a mistyped parameter
yields a plausible but wrong statutory report."

The fix (ADR-P243 §ADR-11): the strict allowlist on this statutory
surface — an unknown query-param NAME answers the typed 400
``unknown_query_param`` naming the offending key and the accepted
set. (The DRF-wide strict-serializer posture — the POST-side sibling
``_18_4`` also observed on ``gst/calculate`` — stays REGISTERED as
the broader class; this wave closes the executed statutory surface.)
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from django.utils import timezone as dj_tz
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

URL = "/api/v1/{org}/reports/financial/"


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
    )
    return client


def _org() -> tuple[Organisation, APIClient]:
    org = Organisation.objects.create(
        name=f"P243 Reports Org {uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED", base_currency="SGD",
    )
    user = AppUser.objects.create(
        id=uuid4(), email=f"p243-reports-{uuid4().hex[:6]}@example.com",
        full_name="P243 Reports", is_active=True,
        email_verified_at=dj_tz.now(),
    )
    role = Role.objects.create(
        org=org, name="P243", description="p243", can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    return org, _client(user)


class TestTheStrictParamGuardP243:
    def test_j1_the_mistyped_param_name_refuses(self) -> None:
        """The headline row (the audit's live shape): ``?report=``
        (the mistyped name) answers the typed 400 naming the offending
        key — never the default report's 200. RED on the unfixed tree
        (a profit-and-loss 200)."""
        org, client = _org()
        response = client.get(
            URL.format(org=org.id) + "?report=balance-sheet"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            "a mistyped param name must refuse — a plausible-but-wrong "
            "statutory report is the worst failure mode"
        )
        body: Any = response.data
        text = str(
            body.get("error", {}).get("message")
            if isinstance(body, dict) and "error" in body
            else body
        ).lower()
        assert "report" in text, (
            "the refusal names the offending key: "
            f"{response.data!r}"
        )

    def test_j2_the_accepted_params_control(self) -> None:
        """The control: the accepted set (``report_type``, the date
        params) passes byte-unchanged — including the trial-balance
        report this org's empty books answer."""
        org, client = _org()
        response = client.get(
            URL.format(org=org.id)
            + "?report_type=trial_balance&as_at_date=2026-01-31"
        )
        assert response.status_code == status.HTTP_200_OK

    def test_j3_the_unknown_value_refusal_control(self) -> None:
        """The control: an unknown VALUE for the known param keeps
        its pre-existing typed refusal (the P7/F-11 contract)."""
        org, client = _org()
        response = client.get(
            URL.format(org=org.id) + "?report_type=cash_flow"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
