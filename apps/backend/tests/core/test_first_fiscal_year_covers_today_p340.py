"""
P340 / A6 — a new organisation's first fiscal year must CONTAIN today.

Found by the fixed live-audit harness (HAR-01 turned out to be half a
product defect): ``_create_first_fiscal_year`` always started the year in
the CURRENT calendar year, so for any ``fy_start_month`` later than
today's month (December, June, April — common Singapore fiscal years)
every seeded period lay in the future and NO period covered today.
Verified locally: a December-FY organisation created on 2027-01-01 got
2027-12-01 … 2028-11-30 and could not post anything dated today ("No
open fiscal period found").

The rows pin the date so the contract holds whenever the suite runs.
"""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.core.models import AppUser, FiscalPeriod, FiscalYear, Organisation
from apps.core.services import organisation_service

pytestmark = pytest.mark.django_db


def _org_with_fy(start_month: int) -> Organisation:
    suffix = AppUser.objects.count()
    user = AppUser.objects.create_user(
        email=f"p340-fy-{start_month}-{suffix}@example.sg",
        password="testpassword123",
        full_name="P340 FY",
        email_verified_at=timezone.now(),
    )
    return organisation_service.create_organisation(
        user=user,
        name=f"P340 FY{start_month}",
        uen=f"2026{70000 + start_month + suffix % 1000}D",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=start_month,
    )


@pytest.mark.parametrize(
    ("today", "start_month", "expected_start", "expected_end"),
    [
        (date(2027, 1, 15), 1, date(2027, 1, 1), date(2027, 12, 31)),
        (date(2027, 1, 15), 12, date(2026, 12, 1), date(2027, 11, 30)),
        (date(2027, 1, 15), 6, date(2026, 6, 1), date(2027, 5, 31)),
        (date(2027, 7, 15), 6, date(2027, 6, 1), date(2028, 5, 31)),
        (date(2027, 12, 15), 12, date(2027, 12, 1), date(2028, 11, 30)),
    ],
)
def test_first_fiscal_year_covers_today(
    today: date, start_month: int, expected_start: date, expected_end: date
) -> None:
    with patch.object(timezone, "localdate", return_value=today):
        org = _org_with_fy(start_month)

    fy = FiscalYear.objects.get(org=org)
    assert fy.start_date == expected_start, (fy.label, fy.start_date)
    assert fy.end_date == expected_end, (fy.label, fy.end_date)
    assert fy.start_date <= today <= fy.end_date, "the first fiscal year must contain today"

    periods = list(
        FiscalPeriod.objects.filter(org=org)
        .order_by("start_date")
        .values_list("start_date", "end_date")
    )
    assert len(periods) == 12, periods
    assert periods[0][0] == expected_start and periods[-1][1] == expected_end
    # contiguous: each period starts the day after the previous one ends
    for (_, prev_end), (next_start, _) in zip(periods[:-1], periods[1:], strict=True):
        assert (next_start - prev_end).days == 1
    assert any(start <= today <= end for start, end in periods), (
        "no seeded period covers today — the organisation could not post"
    )


def test_december_fy_label_names_both_years() -> None:
    """The non-calendar label keeps its ``FY<start>-<end>`` shape with the
    corrected start year."""
    with patch.object(timezone, "localdate", return_value=date(2027, 1, 15)):
        org = _org_with_fy(12)
    assert FiscalYear.objects.get(org=org).label == "FY2026-2027"
