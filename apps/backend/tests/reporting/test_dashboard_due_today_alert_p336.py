"""P336 / B4 — the dashboard's GST filing alert is SILENT on the due day
(this wave's own baseline find, DASH-01 — the P274 test
``test_f_the_approaching_window_keeps_its_medium_arm`` went RED on
2026-12-31 alone and in the suite).

The defect: ``generate_compliance_alerts``'s approaching arm required
``days_remaining > 0`` against the CALENDAR due date (the last day of
the month after the period), and the overdue arm reads only actual
return rows with ``filing_due_date < today``. On a month end
``days_remaining == 0`` — no arm fires, and the filer sees nothing on
the one day that still avoids the penalty.

The contract: the approaching arm covers ``0 <= days_remaining <= 14``;
the due day is its own HIGH alert ("due today") — the penalty starts
tomorrow, the filer is told today.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

import pytest

if TYPE_CHECKING:
    from apps.core.models import Organisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _monthly_org(test_organisation: Organisation) -> Organisation:
    test_organisation.gst_registered = True
    test_organisation.gst_filing_frequency = "MONTHLY"
    test_organisation.save(update_fields=["gst_registered", "gst_filing_frequency"])
    return test_organisation


def _filing_alerts(org: Organisation) -> list[dict[str, Any]]:
    alerts = DashboardService().generate_compliance_alerts(str(org.id))
    return [a for a in alerts if a["id"].startswith("gst_filing")]


class TestTheDueDayIsAlerted:
    def test_the_due_day_fires_its_own_high_alert(
        self, test_organisation: Organisation
    ) -> None:
        org = _monthly_org(test_organisation)
        with patch(
            "apps.reporting.services.dashboard_service.timezone.localdate",
            return_value=date(2027, 1, 31),
        ):
            alerts = _filing_alerts(org)
        due_today = [a for a in alerts if a["id"] == f"gst_filing_due_today_{org.id}"]
        assert due_today, f"the due day must not be silent — got {[a['id'] for a in alerts]}"
        assert due_today[0]["severity"] == "HIGH"
        assert "due today" in due_today[0]["message"].lower()

    def test_one_day_out_keeps_the_approaching_copy(
        self, test_organisation: Organisation
    ) -> None:
        org = _monthly_org(test_organisation)
        with patch(
            "apps.reporting.services.dashboard_service.timezone.localdate",
            return_value=date(2027, 1, 30),
        ):
            alerts = _filing_alerts(org)
        approaching = [a for a in alerts if a["id"] == f"gst_filing_{org.id}"]
        assert approaching and approaching[0]["severity"] == "MEDIUM"
        assert "due in 1 day" in approaching[0]["message"]

    def test_a_filed_prescribed_return_stays_silent_on_the_due_day(
        self, test_organisation: Organisation
    ) -> None:
        from decimal import Decimal

        from django.utils import timezone as dj_tz

        from apps.core.models import GSTReturn

        org = _monthly_org(test_organisation)
        GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 12, 1),
            period_end=date(2026, 12, 31),
            filing_due_date=date(2027, 1, 31),
            status="FILED",
            filed_at=dj_tz.now(),
            computed_at=dj_tz.now(),
            box1_std_rated_supplies=Decimal("100.0000"),
            box4_total_supplies=Decimal("100.0000"),
            box6_output_tax=Decimal("9.0000"),
            box8_net_gst=Decimal("9.0000"),
            box18_net_gst_copy=Decimal("9.0000"),
            box20_total_tax=Decimal("9.0000"),
        )
        with patch(
            "apps.reporting.services.dashboard_service.timezone.localdate",
            return_value=date(2027, 1, 31),
        ):
            assert _filing_alerts(org) == []
