"""
P195 (report 2's M-07) — the F8 final segment's selection bound + the
mid-month due-date arithmetic + the outstanding-returns refusal.

The audit's finding (verified at this tree, §0a):

  * ``last_end`` selects the latest F5 of ANY status — a future DRAFT
    period moves the final segment beyond deregistration, and the
    empty-segment fallback repeats the unfiltered selection (an
    inverted date pair reaches ``chk_return_dates`` — the audit's
    "database date-check error");
  * the due date is ALWAYS the last day of the following month — but
    the F8-specific IRAS wording is "within one month from the end of
    the prescribed accounting period stated on the return" and the
    liquidation example maps a 14 Nov period end to a **14 Dec**
    deadline (the disclosure block's own copy already reads "due 1
    month after the period" — the code contradicted its own doc);
  * NO outstanding-return refusal exists — IRAS requires all
    outstanding GST returns to be filed for/with the final return
    ("File all outstanding GST returns").

The fix's shape:

  * ``last_end`` selects FILED/AMENDED only, bounded by
    ``period_end <= gst_dereg_date``; the empty-segment fallback reads
    the SAME bounded set;
  * the typed ``outstanding_returns_unfiled`` refusal at BOTH gates:
    creation (``create_f8_final``) and finalization (``file_return``
    on an F8 — under the row lock, F8-conditional so F5 filing is
    untouched);
  * the due date: one calendar month after the deregistration date
    preserving the day, month-length clamped (30 Apr → 30 May;
    31 Jan → 28 Feb; 14 Nov → 14 Dec);
  * a future-dated DRAFT beyond the deregistration date never blocks
    and never moves the segment (the bound excludes it).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_period(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p111 fixture shape)."""
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


def _set_dereg(test_organisation, dereg: date) -> None:
    test_organisation.gst_dereg_date = dereg
    test_organisation.save(update_fields=["gst_dereg_date"])


def _add_f5(
    test_organisation,
    start: date,
    end: date,
    status: str = "DRAFT",
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(end.year, end.month, 28),
        status=status,
    )


# ---------------------------------------------------------------------------
# 1. the segment selection (FILED/AMENDED only, bounded by the dereg date)
# ---------------------------------------------------------------------------


class TestTheSegmentSelection:
    def test_a_future_draft_never_moves_the_segment(
        self, test_organisation, filed_period
    ) -> None:
        """A DRAFT F5 whose period ends BEYOND the deregistration date
        must not move the F8's segment past the deregistration — the
        pre-fix bug handed the fallback the DRAFT's own period_start
        and the inverted pair reached chk_return_dates."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        _add_f5(test_organisation, date(2026, 6, 1), date(2026, 6, 30), "DRAFT")
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.period_start == date(2026, 2, 1), (
            "the segment derives from the last FILED period only"
        )
        assert f8.period_end == date(2026, 4, 30)

    def test_an_amended_period_moves_the_segment_like_a_filed_one(
        self, test_organisation, filed_period
    ) -> None:
        """P195 re-shape: the row was
        ``test_a_computed_period_does_not_move_the_segment_either`` —
        with the outstanding-returns refusal (below), an unfiled F5
        inside the registration's life no longer REACHES the segment
        derivation (creation refuses first). The honest sibling that
        still reaches it: the AMENDED statutory record moves the
        segment exactly like a FILED one (the bounded set is
        FILED/AMENDED)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="AMENDED",
        )
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.period_start == date(2026, 4, 1), (
            "the AMENDED statutory record is the segment's boundary — "
            "the F8 covers only the final month"
        )
        assert f8.period_end == date(2026, 4, 30)

    def test_the_empty_segment_reuses_the_bounded_periods_own_bounds(
        self, test_organisation, filed_period
    ) -> None:
        """dereg == the last FILED period's end → the F8 reuses that
        period's own bounds (the standing P111 doctrine, now derived
        from the FILED set)."""
        _set_dereg(test_organisation, date(2026, 1, 31))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.period_start == date(2026, 1, 1)
        assert f8.period_end == date(2026, 1, 31)

    def test_no_prior_f5_falls_back_to_the_registration_start(
        self, test_organisation
    ) -> None:
        """No F5 rows at all → the fallback to gst_reg_date (the
        standing doctrine, unchanged)."""
        test_organisation.gst_reg_date = date(2025, 7, 1)
        test_organisation.save(update_fields=["gst_reg_date"])
        _set_dereg(test_organisation, date(2026, 4, 30))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.period_start == date(2025, 7, 1)
        assert f8.period_end == date(2026, 4, 30)


# ---------------------------------------------------------------------------
# 2. the due-date arithmetic (one calendar month, day preserved, clamped)
# ---------------------------------------------------------------------------


class TestTheDueDateArithmetic:
    def test_the_mid_month_dereg_preserves_the_day(
        self, test_organisation, filed_period
    ) -> None:
        """dereg 2026-04-15 → due 2026-05-15 (the IRAS liquidation
        example's shape: 14 Nov → 14 Dec, NOT the following month's
        end)."""
        _set_dereg(test_organisation, date(2026, 4, 15))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.filing_due_date == date(2026, 5, 15)

    def test_the_month_end_dereg_preserves_the_day_too(
        self, test_organisation, filed_period
    ) -> None:
        """dereg 2026-04-30 → due 2026-05-30 (the pre-fix shape said
        05-31 — the month-END convention the F5 cadence made look
        universal; the F8's own rule is the calendar month)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.filing_due_date == date(2026, 5, 30)

    def test_the_short_month_clamps(self, test_organisation, filed_period
    ) -> None:
        """dereg 2026-01-31 → due 2026-02-28 (February's length clamps
        the preserved day)."""
        _set_dereg(test_organisation, date(2026, 1, 31))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.filing_due_date == date(2026, 2, 28)

    def test_the_thirty_day_month_clamps_from_the_thirty_first(
        self, test_organisation, filed_period
    ) -> None:
        """dereg 2026-08-31 → due 2026-09-30 (September's 30 days clamp
        the preserved day — same answer as the old convention, the
        pin that proves the boundary)."""
        _set_dereg(test_organisation, date(2026, 8, 31))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.filing_due_date == date(2026, 9, 30)

    def test_the_december_dereg_rolls_the_year(
        self, test_organisation, filed_period
    ) -> None:
        """dereg 2026-12-14 → due 2027-01-14 (the year rolls with the
        month)."""
        _set_dereg(test_organisation, date(2026, 12, 14))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.filing_due_date == date(2027, 1, 14)


# ---------------------------------------------------------------------------
# 3. the outstanding-returns refusal (creation + finalization)
# ---------------------------------------------------------------------------


class TestTheOutstandingRefusal:
    def test_a_computed_f5_blocks_creation(self, test_organisation, filed_period
    ) -> None:
        """An unfiled F5 (COMPUTED) whose period ends inside the
        registration's life refuses the F8's creation — the IRAS
        order: file the outstanding return first (the segment then
        derives from the newly-FILED boundary)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        _add_f5(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28), "COMPUTED"
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert "outstanding" in str(exc.value).lower()
        assert getattr(exc.value, "code", "") == "outstanding_returns_unfiled"

    def test_a_reviewed_f5_blocks_creation(self, test_organisation, filed_period
    ) -> None:
        """REVIEWED is still unfiled — the statutory record is the
        boundary (a reviewed return has not been filed)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        _add_f5(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28), "REVIEWED"
        )
        with pytest.raises(ValidationError):
            GSTReturnService.create_f8_final(org_id=test_organisation.id)

    def test_the_refusal_names_the_outstanding_return(
        self, test_organisation, filed_period
    ) -> None:
        """The typed refusal carries the count + the remedy (file
        them first)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        _add_f5(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28), "DRAFT"
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.create_f8_final(org_id=test_organisation.id)
        message = str(exc.value)
        assert "1" in message and "file" in message.lower()

    def test_a_future_draft_beyond_dereg_does_not_block(
        self, test_organisation, filed_period
    ) -> None:
        """A DRAFT F5 whose period ends BEYOND the deregistration date
        is not an outstanding registration-period return — it must
        not block (the bound excludes it), and creation proceeds."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        _add_f5(test_organisation, date(2026, 6, 1), date(2026, 6, 30), "DRAFT")
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.return_type == "F8"

    def test_creation_with_no_outstanding_proceeds(
        self, test_organisation, filed_period
    ) -> None:
        """The control: only FILED F5s exist → creation proceeds (the
        fixture shape itself)."""
        _set_dereg(test_organisation, date(2026, 4, 30))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.status == "DRAFT"

    def test_the_finalization_recheck_refuses_the_filing(
        self, test_organisation, test_user, filed_period
    ) -> None:
        """The finalization gate: an F8 in hand + an unfiled F5
        appearing later (period_end <= dereg) → file_return on the F8
        answers the SAME typed refusal — the audit's
        'creation/finalization' pair. The F8 must be fileable-status
        so the gate (not the status check) refuses."""
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        _set_dereg(test_organisation, date(2026, 4, 30))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        f8.status = "COMPUTED"
        f8.computed_at = dj_tz.now()
        f8.save(update_fields=["status", "computed_at"])
        # the unfiled F5 lands AFTER the F8's creation
        _add_f5(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28), "DRAFT"
        )
        # the period must be past (the P145 open-period gate must not
        # pre-empt the row under test)
        f8.period_end = dj_tz.localdate() - timedelta(days=40)
        f8.save(update_fields=["period_end"])
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=f8.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-ACK-001",
            )
        assert getattr(exc.value, "code", "") == "outstanding_returns_unfiled"

    def test_the_f5s_own_filing_is_untouched_by_the_f8_gate(
        self, test_organisation, test_user, filed_period
    ) -> None:
        """The conditional's control: an F5 with an unfiled SIBLING F5
        still files itself (the finalization gate is F8-only)."""
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        # a second F5, COMPUTED, filing the FIRST one must not trip
        # any F8-shaped gate
        second = _add_f5(
            test_organisation, date(2026, 2, 1), date(2026, 2, 28), "COMPUTED"
        )
        second.period_end = dj_tz.localdate() - timedelta(days=40)
        second.save(update_fields=["period_end"])
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=second.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-002",
        )
        assert filed.status == "FILED"
