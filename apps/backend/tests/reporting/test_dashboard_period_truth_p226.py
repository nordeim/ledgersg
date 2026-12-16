"""P226 (LSG10-M06, the 2026-12-16 report 2) — the dashboard's GST
period + due-date truth: the prescribed-period arithmetic, not a
hard-coded calendar quarter with a day-30 due date.

The finding (report 2 verified it LIVE: a MONTHLY demo org was shown
``current_gst_period 2026-10-01…2026-12-31`` with
``filing_due_date 2027-01-30`` — a calendar quarter + day 30 — while
``return_service`` correctly derives the month window + the
last-day-of-following-month due date ``2027-01-31``):
``dashboard_service.py`` computed the period from ``today`` alone,
ignoring the org's ``gst_filing_frequency`` and
``gst_prescribed_offset_months``; the wrong shapes hit every monthly
filer, every staggered-quarter registrant (Dec–Feb, supported since
P111), and every 31-day due month.

The fix: the dashboard reads the org's own frequency + prescribed
offset and derives the window through the SAME prescribed-period
arithmetic ``create_return_periods`` carries (the single source of
truth), exposed as ``GSTReturnService.current_prescribed_period`` —
MONTHLY: the calendar month, due the last day of the following month;
QUARTERLY: the (m − offset) mod 3 anchor window, due the last day of
the month after period end; the day-30 shape is gone.

The rows: MONTHLY (RED: the unfixed dashboard answers a quarter) ·
offset-QUARTERLY Dec–Feb (RED) · calendar-QUARTERLY unchanged (the
regression guard) · the due date is never day 30 of a 31-day month ·
the deadline alert carries the same truth.
"""

from __future__ import annotations

import uuid
from calendar import monthrange
from datetime import date
from typing import Any

import pytest
from django.core.cache import cache
from django.utils import timezone

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _make_org(frequency: str, offset: int | None) -> Organisation:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"dashp226_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P226 Dashboard Period Tester",
        is_active=True,
    )
    org = Organisation.objects.create(
        name=f"P226 {frequency} org",
        uen="T226PD" + uuid.uuid4().hex[:4].upper(),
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
    Role.objects.create(org=org, name="Owner", description="Full access")
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=Role.objects.get(org=org),
        is_default=True,
        invited_at=date(2024, 1, 1),
        accepted_at=date(2024, 1, 1),
    )
    return org


# P235: the typed shape (the tests-tree mypy slice)
def _period(org: Organisation) -> dict[str, Any]:
    cache.clear()
    data: dict[str, Any] = DashboardService().get_dashboard_data(str(org.id))[
        "current_gst_period"
    ]
    return data


def _last_day_of_next_month(d: date) -> date:
    m = d.month + 1
    y = d.year
    if m > 12:
        m, y = 1, y + 1
    return date(y, m, monthrange(y, m)[1])


class TestDashboardPeriodTruthP226:
    def test_monthly_org_gets_the_calendar_month_window(self) -> None:
        """A MONTHLY filer's current period is the calendar month and
        the due date is the LAST day of the following month. (RED on
        the unfixed tree: the dashboard answers a calendar QUARTER +
        day 30 — the audit's live repro.)"""
        org = _make_org("MONTHLY", None)
        today = timezone.localdate()
        period = _period(org)
        assert period["start_date"] == today.replace(day=1).isoformat()
        assert period["end_date"] == today.replace(
            day=monthrange(today.year, today.month)[1]
        ).isoformat()
        assert period["filing_due_date"] == _last_day_of_next_month(
            today
        ).isoformat()

    def test_offset_quarterly_org_gets_the_staggered_window(self) -> None:
        """A Dec–Feb staggered-quarter registrant (offset 11): the
        window anchors where (m − 11) mod 3 == 0 — never the calendar
        quarter. (RED on the unfixed tree: the dashboard ignores the
        offset entirely.)"""
        org = _make_org("QUARTERLY", 11)
        today = timezone.localdate()
        period = _period(org)
        start = date.fromisoformat(period["start_date"])
        end = date.fromisoformat(period["end_date"])
        due = date.fromisoformat(period["filing_due_date"])
        # the anchor arithmetic: the period STARTS on an anchor month
        m_start = start.year * 12 + (start.month - 1)
        assert (m_start - 11) % 3 == 0, (
            f"the period must start on an offset-11 anchor, got {start}"
        )
        assert start.day == 1
        # the window is exactly 3 calendar months
        m_end = end.year * 12 + (end.month - 1)
        assert m_end - m_start == 2
        assert end.day == monthrange(end.year, end.month)[1]
        # the due date is the last day of the month after period end
        assert due == _last_day_of_next_month(end)
        # and the window CONTAINS today (the current period)
        assert start <= today <= end, (
            f"the current period must contain today, got {start}..{end}"
        )

    def test_calendar_quarterly_org_is_unchanged(self) -> None:
        """The calendar-aligned QUARTERLY default keeps its
        Oct–Dec/Jan–Mar shape (the regression guard — the fix must not
        move the default posture)."""
        org = _make_org("QUARTERLY", None)
        today = timezone.localdate()
        period = _period(org)
        start = date.fromisoformat(period["start_date"])
        end = date.fromisoformat(period["end_date"])
        due = date.fromisoformat(period["filing_due_date"])
        q = (today.month - 1) // 3  # 0-based calendar quarter
        assert start == date(today.year, q * 3 + 1, 1)
        assert end.day == monthrange(end.year, end.month)[1]
        m_end = end.year * 12 + (end.month - 1)
        assert m_end - (start.year * 12 + (start.month - 1)) == 2
        assert due == _last_day_of_next_month(end)

    def test_the_due_date_is_never_day_30_of_a_31_day_month(self) -> None:
        """The day-30 shape is gone: every due date answers the last
        day of its month (Jan 31, Mar 31, May 31, Jul 31, Aug 31, Oct
        31, Dec 31 — the audit's own 2027-01-30-vs-31 repro class)."""
        for frequency, offset in (("MONTHLY", None), ("QUARTERLY", None)):
            org = _make_org(frequency, offset)
            due = date.fromisoformat(_period(org)["filing_due_date"])
            assert due.day == monthrange(due.year, due.month)[1], (
                f"{frequency}: the due date must be the last day of the "
                f"month, got {due}"
            )

    def test_the_deadline_alert_carries_the_same_due_date(self) -> None:
        """The compliance-alerts block (the second hard-coded site)
        reads the SAME prescribed-period arithmetic — one truth, two
        consumers. P227 (V6) re-aimed the alert to the LAST ENDED
        period's due date (the filing actually upcoming — the current
        period's due date is always >= 28 days out, so the pre-P227
        keying never fired inside the 14-day window); when the alert
        fires, its message names the upcoming filing's own due date."""
        from apps.gst.services.return_service import GSTReturnService

        org = _make_org("MONTHLY", None)
        cache.clear()
        data = DashboardService().get_dashboard_data(str(org.id))
        alerts = data["compliance_alerts"]
        gst_alert = next(
            (a for a in alerts if "gst_filing" in str(a.get("id", ""))), None
        )
        # the alert's own truth: the LAST ENDED period's due date (the
        # filing actually upcoming), derived through the same anchor
        # arithmetic — never a day-30 figure
        today = timezone.localdate()
        _, _, upcoming_due = GSTReturnService.last_ended_prescribed_period(
            "MONTHLY", None, today
        )
        if gst_alert is not None:
            assert upcoming_due.strftime("%d %b %Y") in gst_alert["message"], (
                f"the alert must name the upcoming filing's due date "
                f"{upcoming_due} (the last-ended period's — the P227 "
                f"re-key), got: {gst_alert['message']}"
            )
        # and the period block itself never lies about the month end
        # (the CURRENT window — the card keeps its own truth)
        assert _period(org)["filing_due_date"] == _last_day_of_next_month(
            today
        ).isoformat()
