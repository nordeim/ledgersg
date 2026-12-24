"""P298 — the quarterly missing-periods disclosure (the R3-M01 family,
report `docs/Independent_Code_Review_Audit_Report_2026-12-23_6.md`).

The pre-fix posture (validated at source + reproduced standalone by the
report's own execution): ``get_missing_filing_periods`` walked the
cursor monthly and computed ``period_end`` as the last day of the
cursor's OWN month — the ``step`` (3 for QUARTERLY) only gated which
months became period STARTS. A quarterly registrant read one-month
periods (``2026-01-01 → 2026-01-31``) labelled QUARTERLY while the
same org's real return covers ``2026-01-01 → 2026-03-31``; the walk
also listed the not-yet-ended quarter as "missing" (``while cursor <=
today``), anchored quarters to calendar months 1/4/7/10 (silently
dropping a non-January registration's first months), and ran one
``.exists()`` per period (N+1).

The fix (Wave B of docs/REMEDIATION_PLAN_2026-12-25_P298.md): the
period spans ``step`` months from the registration month (the cycle
anchor), ``period_end`` is the last day of ``(cursor + step − 1)``
months, only periods with ``period_end < today`` are disclosed, and
the existing rows are fetched in ONE bulk query.

The registration-month cycle anchor is the least-assumption shape:
IRAS assigns the staggered quarterly cycle per registration (the
audit's own "should be configurable" note rides the register under the
tax-owner ruling family — no org field carries the assigned cycle
today).
"""

from __future__ import annotations

from datetime import date, timedelta
from uuid import UUID

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

TODAY = timezone.localdate()


def _make_quarterly_org(organisation: Organisation, reg: date) -> None:
    organisation.gst_registered = True
    organisation.gst_reg_date = reg
    organisation.gst_filing_frequency = "QUARTERLY"
    organisation.save(
        update_fields=["gst_registered", "gst_reg_date", "gst_filing_frequency"]
    )


class TestQuarterlyMissingPeriodsP298:
    def test_b1_the_quarterly_span_is_three_months(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the unfixed tree: a January QUARTERLY registrant's
        missing period must span the quarter (Jan→Mar), never the
        cursor's own single month (Jan→Jan) — the disclosure the
        audits reproduced reading one-month rows labelled QUARTERLY."""
        _make_quarterly_org(test_organisation, date(2026, 1, 1))
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "a fresh registrant with no returns has missing periods"
        first = missing[0]
        assert first["period_start"] == date(2026, 1, 1), (
            f"the first quarter starts at the registration month "
            f"(got {first['period_start']})"
        )
        assert first["period_end"] == date(2026, 3, 31), (
            "the QUARTERLY period spans three months "
            f"(got {first['period_start']} → {first['period_end']})"
        )
        assert first["filing_frequency"] == "QUARTERLY"

    def test_b2_the_non_january_registration_drops_no_months(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the unfixed tree: a 2026-02-01 QUARTERLY registrant's
        FIRST missing period is February→April (the cycle anchors on
        the registration month) — the pre-fix ``(month-1) % 3`` filter
        silently dropped February and March from the disclosure
        entirely."""
        _make_quarterly_org(test_organisation, date(2026, 2, 1))
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "the registrant owes its first period"
        first = missing[0]
        assert first["period_start"] == date(2026, 2, 1), (
            "the first period starts at the registration month, "
            f"never April (got {first['period_start']})"
        )
        assert first["period_end"] == date(2026, 4, 30), (
            "the registration-anchored quarter ends three months out "
            f"(got {first['period_end']})"
        )
        # every period row is a full quarter from the anchor
        for row in missing:
            span = (
                row["period_end"] - row["period_start"] + timedelta(days=1)
            ).days
            assert 89 <= span <= 92, (
                f"a quarter is ~90 days (row {row['period_start']} → "
                f"{row['period_end']} = {span}d)"
            )

    def test_b3_the_in_progress_period_is_not_missing(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the unfixed tree: a period that has not yet ENDED is
        never listed as a missing statutory return (the pre-fix
        ``while cursor <= today`` named the still-open quarter)."""
        # register exactly one full quarter before today: the current
        # quarter is in progress, the previous ones are missing.
        months_back = 4
        reg = TODAY - timedelta(days=months_back * 30)
        reg = date(reg.year, reg.month, 1)
        _make_quarterly_org(test_organisation, reg)
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        for row in missing:
            assert row["period_end"] < TODAY, (
                "a not-yet-ended period is not a skipped statutory "
                f"return (got {row['period_start']} → {row['period_end']})"
            )

    def test_b4_existing_returns_are_not_missing(
        self, test_organisation: Organisation
    ) -> None:
        """The disclosure only names periods with NO return row — the
        bulk one-query contract (one values_list, never a per-period
        .exists())."""
        _make_quarterly_org(test_organisation, date(2026, 1, 1))
        GSTReturn.objects.create(
            org_id=test_organisation.id,
            period_start=date(2026, 1, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="FILED",
            legacy_fallback_rows=0,
        )
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        starts = {m["period_start"] for m in missing}
        assert date(2026, 1, 1) not in starts, (
            "the quarter WITH a return row is not missing"
        )
        # every other row stays a three-month quarter
        for row in missing:
            if row["period_start"].month == 1:
                continue
            assert row["period_end"].month == (
                row["period_start"].month + 2
            ) % 12 or row["period_end"].month == row["period_start"].month + 2, (
                f"quarterly rows span three months ({row})"
            )

    def test_b5_the_monthly_cadence_holds(
        self, test_organisation: Organisation
    ) -> None:
        """The control: the MONTHLY org's periods stay one-month spans
        (the already-correct frequency) and the in-progress month is
        excluded under the same honest rule."""
        test_organisation.gst_registered = True
        test_organisation.gst_reg_date = date(2026, 1, 1)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_reg_date", "gst_filing_frequency"]
        )
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "the monthly cadence still discloses"
        for row in missing:
            assert row["period_end"] < TODAY, (
                "the in-progress month is not missing either"
            )
            assert row["period_end"].month == row["period_start"].month, (
                f"monthly rows stay one-month spans ({row})"
            )
