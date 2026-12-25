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

P299 (the P298 changeset self-audit's A1/D2 — the prescribed grid's
own disclosure, docs/REMEDIATION_PLAN_2026-12-25_P299.md): the P298
cycle anchor was the REGISTRATION month, justified by "no org field
carries the assigned cycle" — false: ``Organisation.
gst_prescribed_offset_months`` (P111) IS the carried IRAS-assigned
offset, and the whole prescribed-grid family
(``create_return_periods``, ``current_prescribed_period``,
``last_ended_prescribed_period``) anchors on ``(m − offset) mod 3
== 0``. The disclosure now joins that family: the QUARTERLY grid
anchors on the org's own offset (NULL = calendar Jan/Apr/Jul/Oct)
with the first anchor at-or-after the registration month, and the
MONTHLY first period joins the create path's P158 forward anchor
(a mid-month registration's first period is the FOLLOWING month).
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


def _make_quarterly_org(
    organisation: Organisation, reg: date, offset: int | None = None
) -> None:
    organisation.gst_registered = True
    organisation.gst_reg_date = reg
    organisation.gst_filing_frequency = "QUARTERLY"
    organisation.gst_prescribed_offset_months = offset
    organisation.save(
        update_fields=[
            "gst_registered",
            "gst_reg_date",
            "gst_filing_frequency",
            "gst_prescribed_offset_months",
        ]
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
        """P299 re-aim (the original P298 pin walked the registration-month
        grid — the bug shape): a 2026-02-01 QUARTERLY registrant with NO
        prescribed offset (NULL = the CALENDAR grid Jan/Apr/Jul/Oct) owes
        its first prescribed period April→June — February and March are
        never prescribed periods for a calendar-aligned org (the create
        path's own first window). The pre-fix ``(month-1) % 3`` filter
        dropped February and March entirely; the P298 fix walked them on
        the wrong grid; the P299 fix walks the create path's own grid."""
        _make_quarterly_org(test_organisation, date(2026, 2, 1))
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "the registrant owes its first period"
        first = missing[0]
        assert first["period_start"] == date(2026, 4, 1), (
            "a NULL-offset (calendar-grid) registrant from February owes "
            "APRIL first — the first calendar-quarter anchor at-or-after "
            f"February (got {first['period_start']})"
        )
        assert first["period_end"] == date(2026, 6, 30), (
            "the calendar-grid quarter ends three months out "
            f"(got {first['period_end']})"
        )
        # February and March are never period starts on the calendar grid
        starts = {m["period_start"] for m in missing}
        assert not any(
            s in (date(2026, 2, 1), date(2026, 3, 1)) for s in starts
        ), (
            "a calendar-grid org's disclosure never names February or "
            "March as period starts (they are not prescribed periods)"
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
        """Pins the invariant: a period that has not yet ENDED is
never listed as a missing statutory return (the pre-fix ``while
cursor <= today`` named the still-open quarter).

P300/C1 re-aim: the P298 birth's registration (TODAY − 120 days
floored) left this pin VACUOUS on the current clock — under the
P299 anchor a NULL-offset org registered 2026-08 walks its first
period 2026-10-01→2026-12-31 (not yet ended) → ``missing == []`` →
the assertion loop never ran (a no-op implementation passed it),
and the comment "the previous ones are missing" was factually
false (the org owed nothing). The re-anchor is CLOCK-RELATIVE and
lands on the CURRENT MONTH'S OWN residue class mod 3, ~7+ months
back, while under the P299 anchor the same registration's disclosure is
non-empty on every clock month (the first period's end is ~5-7
months before today — the loop is non-vacuous always, and the
``assert missing`` guard makes a vacuous pass a FAILURE, the
C1 defect's own shape).

P301/C1 prose honesty (the fresh-eyes simulation's findings — the
prose fixed, the pinned behavior byte-identical): the pre-P298 walk
was CALENDAR-anchored (the 1/4/7/10 grid the P298-era docstring
names), so the residue-class re-anchor does NOT widen THAT walk's
discrimination (it stays 4-of-12, the P298 birth's own bound — only
the clock months sharing the grid's residue class name the
still-open quarter under the reverted walk); the 12-of-12 claims
belong to the two verified invariants instead: (i) the HEAD walk's
disclosure is NON-EMPTY on every clock month (the first period
ends ~5-7 months before today; the anchor arithmetic
``steps = m % 3`` puts the registration month ITSELF as the first
calendar anchor on the residue-0 clock months {Jan, Apr, Jul, Oct},
ONE month later (the NEXT month) on {Mar, Jun, Sep, Dec}, and TWO
months later on {Feb, May, Aug, Nov} — the anchor is always
AT-OR-AFTER the registration month, never earlier), and (ii) the
guard-REMOVAL drill on the HEAD grid (deleting the period_end <
today filter) lists the still-open quarter on every clock month —
the 12-of-12 discrimination; its RED row on this clock is the
still-open quarter 2026-10-01→2026-12-31 (a quarterly grid's
cursor months never include December itself — the (month − 1) % 3
filter excludes it, so the "2026-12-01→2026-12-31" row the P300
prose named is not emittable by the reverted walk either)."""
        # land on the CURRENT month's own residue class mod 3, ~7+
        # months back: the HEAD walk's disclosure stays non-empty
        # (the first period ends ~5-7 months before today) and the
        # guard-removal drill on the HEAD grid lists the still-open
        # quarter on every clock month (the 12-of-12 invariant; the
        # pre-P298 CALENDAR-anchored walk's own discrimination stays
        # 4-of-12 — the drill's RED row is the still-open quarter
        # 2026-10-01→2026-12-31)
        months_back = 7
        reg = TODAY - timedelta(days=months_back * 31)
        reg = date(reg.year, reg.month, 1)
        while reg.month % 3 != TODAY.month % 3:
            prev_month = reg.month - 1 or 12
            prev_year = reg.year - (reg.month == 1)
            reg = date(prev_year, prev_month, 1)
        _make_quarterly_org(test_organisation, reg)
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, (
            "the re-anchored registration owes ENDED periods on "
            "every clock month — the pin's loop must run (a vacuous "
            "pass is the C1 defect itself)"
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


class TestPrescribedGridP299:
    """P299 — the prescribed grid's own disclosure (the P298 changeset
    self-audit's A1/D2, docs/REMEDIATION_PLAN_2026-12-25_P299.md Wave A):
    the disclosure walks the ORG'S OWN prescribed grid — the offset
    field the P298 docstring claimed did not exist. RED on the P298
    tree (the registration-month anchor walks a grid the create path
    never generates)."""

    def test_a1_the_offset_grid_anchors_the_cycle(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the P298 tree: an offset=1 org (the Feb/May/Aug/Nov
        grid) registered 2026-01-15 owes its first prescribed period
        February→April — the first offset-grid anchor at-or-after
        January. The P298 registration-month walk names January→March,
        a period the create path never generates for this org."""
        _make_quarterly_org(test_organisation, date(2026, 1, 15), offset=1)
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "the registrant owes its first period"
        first = missing[0]
        assert first["period_start"] == date(2026, 2, 1), (
            "the offset=1 (Feb/May/Aug/Nov) grid's first anchor "
            "at-or-after January is FEBRUARY — the create path's own "
            f"first window (got {first['period_start']})"
        )
        assert first["period_end"] == date(2026, 4, 30), (
            "the offset-grid quarter ends three months out "
            f"(got {first['period_end']})"
        )
        # the grid walks the offset anchors only: Feb, May, Aug, Nov
        starts = [m["period_start"] for m in missing]
        for s in starts:
            assert s.month in (2, 5, 8, 11), (
                f"an offset=1 org's period starts ride the Feb/May/Aug/"
                f"Nov grid only (got {s})"
            )

    def test_a3_the_monthly_forward_anchor(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the P298 tree: a MONTHLY org registered 2026-01-15
        owes its first prescribed period February — the create path's
        own P158 forward anchor (a mid-month registration's first
        period is the FOLLOWING month; January was never a prescribed
        period for a mid-month registrant). The P298 floor anchored to
        January itself."""
        test_organisation.gst_registered = True
        test_organisation.gst_reg_date = date(2026, 1, 15)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_reg_date", "gst_filing_frequency"]
        )
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing, "the registrant owes its first period"
        first = missing[0]
        assert first["period_start"] == date(2026, 2, 1), (
            "a mid-month (Jan 15) monthly registrant's first prescribed "
            f"period is FEBRUARY, never January (got {first['period_start']})"
        )
        starts = {m["period_start"] for m in missing}
        assert date(2026, 1, 1) not in starts, (
            "January is not a prescribed period for a mid-month "
            "registrant (the create path never creates it)"
        )

    def test_a4_the_create_grid_parity(
        self, test_organisation: Organisation
    ) -> None:
        """RED on the P298 tree — THE CONTRACT PIN: an offset=1 org
        registered 2026-01-15; ``create_return_periods`` (the product's
        own prescribed-period generator) fills the window; the
        disclosure must then find NOTHING missing (the create path's
        starts are exactly the disclosure's grid), and deleting one
        created row must disclose exactly that period. The P298
        registration-month walk names January — a period the create
        path never generated — the grids disagree."""
        _make_quarterly_org(test_organisation, date(2026, 1, 15), offset=1)
        created = GSTReturnService.create_return_periods(
            org_id=UUID(str(test_organisation.id)),
            filing_frequency="QUARTERLY",
            start_date=date(2026, 1, 15),
        )
        assert created, "the create path generates the offset-grid periods"
        # the create path's own first window is February (the offset grid)
        assert created[0].period_start == date(2026, 2, 1)
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing == [], (
            "every period the create path generated is present — the "
            "disclosure's grid must agree with the create path's grid "
            f"(named {missing!r})"
        )
        # deleting one created row discloses EXACTLY that period
        first = created[0]
        first.delete()
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert missing == [
            {
                "period_start": date(2026, 2, 1),
                "period_end": date(2026, 4, 30),
                "filing_frequency": "QUARTERLY",
            }
        ], (
            "the deleted period — and only it — is disclosed missing "
            f"(got {missing!r})"
        )

    def test_a5_the_bulk_query_count_is_n_independent(
        self, test_organisation: Organisation
    ) -> None:
        """The B3-owed pin (the P113 CaptureQueriesContext convention):
        the disclosure's query count is N-independent — the ONE org
        fetch + the ONE bulk ``values_list``, never a per-period
        ``.exists()`` (an N+1 reintroduction scales this count and
        fails the pin). GREEN on the P298 tree (the regression guard
        the wave's docstring claimed but never pinned)."""
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        # a LONG registration: ~7 years of monthly periods walked
        test_organisation.gst_registered = True
        test_organisation.gst_reg_date = date(2020, 1, 1)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_registered", "gst_reg_date", "gst_filing_frequency"]
        )
        with CaptureQueriesContext(connection) as ctx:
            missing = GSTReturnService.get_missing_filing_periods(
                org_id=UUID(str(test_organisation.id))
            )
        assert len(missing) > 60, (
            "the long registration walks many periods (the N the count "
            f"must be independent of — got {len(missing)})"
        )
        assert len(ctx.captured_queries) <= 3, (
            "the disclosure is the ONE org fetch + the ONE bulk "
            f"values_list (got {len(ctx.captured_queries)} queries for "
            f"{len(missing)} periods — the N+1 class)"
        )
