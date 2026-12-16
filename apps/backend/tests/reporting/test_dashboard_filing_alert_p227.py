"""P227 / Leg A — the dashboard filing-deadline alert gate (V6, this
session's own find): the "GST Filing Approaching" alert must key off
the filing ACTUALLY upcoming — the last ENDED period's due date —
not the current in-progress window.

The finding (confirmed by an exhaustive 2025-2028 sweep over every
frequency/offset shape): the alert block read the CURRENT
prescribed period's due date and fired on ``0 < days_remaining <=
14`` — but the current period's due date is always >= 28 days out
(minimum: a Jan-31 monthly period whose due date is Feb 28). The
alert NEVER fired: not pre-P226 (the constant day-30 shape), not
post-P226 (the prescribed-period truth). Dead logic preserved by the
rewrite.

The fix: a pure helper ``last_ended_prescribed_period`` (the most
recent prescribed period whose end date is before today — the same
anchor arithmetic, shifted back one period) and the alert re-keys to
ITS due date. A monthly filer on Dec 20 sees the Nov period's Dec-31
due date (11 days) — the alert fires. The current-period CARD (the
P226 fix) is untouched.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

import pytest
from django.core.cache import cache

from apps.core.models import Organisation
from apps.gst.services.return_service import GSTReturnService
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _make_org(frequency: str, offset: int | None) -> Organisation:
    return Organisation.objects.create(
        name=f"P227 {frequency} org",
        uen="T227DA" + uuid.uuid4().hex[:4].upper(),
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        gst_filing_frequency=frequency,
        gst_prescribed_offset_months=offset,
    )


# P235: the typed shape (the tests-tree mypy slice)
def _gst_alert(org: Organisation, today: date) -> dict[str, Any] | None:
    cache.clear()
    alerts = DashboardService().get_dashboard_data(
        str(org.id), today=today
    )["compliance_alerts"]
    alert: dict[str, Any] | None = next(
        (a for a in alerts if "gst_filing" in str(a.get("id", ""))), None
    )
    return alert


class TestLastEndedPrescribedPeriodP227:
    """The helper: the last ENDED period — the filing actually
    upcoming."""

    def test_monthly_today_mid_month(self) -> None:
        # Dec 16 2026: the last ended monthly period is Nov (ended
        # Nov 30), due Dec 31
        start, end, due = GSTReturnService.last_ended_prescribed_period(
            "MONTHLY", None, date(2026, 12, 16)
        )
        assert (start, end, due) == (
            date(2026, 11, 1), date(2026, 11, 30), date(2026, 12, 31)
        )

    def test_monthly_on_the_period_start_day(self) -> None:
        # Dec 1 2026: the Nov period ended Nov 30 — it is the last
        # ended period even one day after its end
        _, end, due = GSTReturnService.last_ended_prescribed_period(
            "MONTHLY", None, date(2026, 12, 1)
        )
        assert (end, due) == (date(2026, 11, 30), date(2026, 12, 31))

    def test_offset_quarterly_dec_feb_shape(self) -> None:
        # The P111 staggered registrant (offset 11: Dec-Feb windows —
        # the p226 gate's own shape). On 2026-04-10 the current window
        # is Mar-May 2026; the last ENDED window is Dec 2025-Feb 2026,
        # due Mar 31 2026.
        start, end, due = GSTReturnService.last_ended_prescribed_period(
            "QUARTERLY", 11, date(2026, 4, 10)
        )
        assert (start, end, due) == (
            date(2025, 12, 1), date(2026, 2, 28), date(2026, 3, 31)
        )

    def test_calendar_quarterly_mid_window(self) -> None:
        # calendar quarters: on 2026-05-15 the current window is
        # Apr-Jun; the last ended is Jan-Mar, due Apr 30
        start, end, due = GSTReturnService.last_ended_prescribed_period(
            "QUARTERLY", None, date(2026, 5, 15)
        )
        assert (start, end, due) == (
            date(2026, 1, 1), date(2026, 3, 31), date(2026, 4, 30)
        )

    def test_february_due_date_clamps_to_the_month_end(self) -> None:
        # a Jan-31-ended MONTHLY period's due date is the last day of
        # Feb — never day 30 (the P226 clamping doctrine, carried)
        _, _, due = GSTReturnService.last_ended_prescribed_period(
            "MONTHLY", None, date(2028, 2, 10)
        )
        assert due == date(2028, 2, 29)  # the leap-year clamp


class TestTheFilingAlertP227:
    """V6: the alert fires inside the 14-day window of the UPCOMING
    filing (the last-ended period's due date) and stays quiet
    outside it."""

    def test_the_alert_fires_inside_the_14_day_window(self) -> None:
        """A monthly org viewed on Dec 20 2026: the Nov period's
        Dec-31 due date is 11 days out — the alert MUST fire. (The
        unfixed block never fires: the CURRENT period's due date —
        Jan 31 — is 42 days out.)"""
        org = _make_org("MONTHLY", None)
        gst_alert = _gst_alert(org, date(2026, 12, 20))
        assert gst_alert is not None, (
            "the filing-deadline alert must fire 11 days before the "
            "Nov period's Dec-31 due date (the last-ended period — "
            "the filing actually upcoming)"
        )
        assert "31 Dec 2026" in gst_alert["message"]

    def test_the_alert_stays_quiet_outside_the_window(self) -> None:
        """A monthly org viewed on Dec 5 2026: the upcoming due date
        (Dec 31) is 26 days out — no alert."""
        org = _make_org("MONTHLY", None)
        assert _gst_alert(org, date(2026, 12, 5)) is None

    def test_the_current_period_card_is_unchanged(self) -> None:
        """The P226 regression guard: the current-period CARD still
        reads the CURRENT window (one truth, two consumers — the card
        shows the in-progress period, the alert watches the upcoming
        filing)."""
        org = _make_org("MONTHLY", None)
        cache.clear()
        data = DashboardService().get_dashboard_data(
            str(org.id), today=date(2026, 12, 20)
        )
        period = data["current_gst_period"]
        assert period["start_date"] == "2026-12-01"
        assert period["end_date"] == "2026-12-31"
        assert period["filing_due_date"] == "2027-01-31"
