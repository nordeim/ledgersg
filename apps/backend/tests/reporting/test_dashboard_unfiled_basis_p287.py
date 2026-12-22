"""P287 Wave B2/B3 — the unfiled liability's own basis (the P286
self-audit's M-2 and L-1; ``docs/REMEDIATION_PLAN_2026-12-22_P287.md``
§1 Wave B, §3 decisions 5-6).

M-2 (the F7 overstatement): ``unfiled_gst_liability`` summed
``box18_net_gst_copy`` over every COMPUTED/REVIEWED return with NO
``return_type`` filter — an unfiled F7 correction carries the
corrected FULL-PERIOD box18, so beside a FILED F5 the card read
"Unfiled returns owed: Y" where the true incremental liability is
Y−X. The correction's delta accounting belongs to the amendment
flow's own disclosures, never a gross-liability card.

L-1 (the double presentation): the CURRENT prescribed period's own
COMPUTED return appeared in BOTH the card's Box 8 (the live
current-period value — the card's own basis) and the unfiled
sibling. The sibling now bounds to periods that ENDED before the
current prescribed period began (the ``current_prescribed_period``
anchor the card itself rides — P226's single source of truth).
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _today() -> date:
    return timezone.localdate()


def _month_end(d: date) -> date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])


def _return(
    org: Organisation,
    *,
    status: str,
    box18: str,
    period_end: date,
    return_type: str = "F5",
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type=return_type,
        period_start=period_end.replace(day=1),
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=30),
        status=status,
        box6_output_tax=box18,
        box7_input_tax_claimable="0",
        box8_net_gst=box18,
        box18_net_gst_copy=box18,
        box20_total_tax=box18,
    )


class TestTheUnfiledBasis:
    def test_b2_the_f7_correction_never_masquerades(
        self, test_organisation: Organisation
    ) -> None:
        """B2 (§3 decision 5): a COMPUTED F7 beside its FILED F5
        contributes ZERO to the unfiled line — the correction's
        full-period box18 is not an unfiled original liability (the
        delta story belongs to the amendment flow's disclosures)."""
        from apps.gst.services.return_service import GSTReturnService
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        # the fixture org rides the default QUARTERLY frequency — the
        # period CLOSED before the current quarter began, so ONLY the
        # return_type filter (not the period bound) can exclude the
        # F7 (the test isolates B2 from B3)
        period_start, _pe, _due = (
            GSTReturnService.current_prescribed_period(
                test_organisation.gst_filing_frequency,
                test_organisation.gst_prescribed_offset_months,
                _today(),
            )
        )
        closed_end = period_start - timedelta(days=1)
        _return(
            test_organisation,
            status="FILED",
            box18="200.0000",
            period_end=closed_end,
        )
        # the unfiled F7 correction of that filed period — the
        # corrected FULL-period box18 (330), never the delta (130)
        _return(
            test_organisation,
            status="COMPUTED",
            box18="330.0000",
            period_end=closed_end,
            return_type="F7",
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "0.0000", (
            "an unfiled F7's full-period box18 never counts as "
            "unfiled ORIGINAL liability (got "
            f"{result.get('unfiled_gst_liability')!r})"
        )

    def test_b2b_the_f8_final_return_still_counts(
        self, test_organisation: Organisation
    ) -> None:
        """B2's other half: an F8 (the final return — a genuine
        original filing) still lands in the unfiled sum."""
        from apps.gst.services.return_service import GSTReturnService
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        period_start, _pe, _due = (
            GSTReturnService.current_prescribed_period(
                test_organisation.gst_filing_frequency,
                test_organisation.gst_prescribed_offset_months,
                _today(),
            )
        )
        # the fixture org rides the default QUARTERLY frequency — a
        # period that CLOSED before the current quarter began
        _return(
            test_organisation,
            status="COMPUTED",
            box18="88.0000",
            period_end=period_start - timedelta(days=1),
            return_type="F8",
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "88.0000"

    def test_b3_the_current_period_is_the_cards_own_value(
        self, test_organisation: Organisation
    ) -> None:
        """B3 (§3 decision 6): a COMPUTED return for the CURRENT
        prescribed period is the card's Box 8 story (the live
        current-period value), never a second presentation in the
        unfiled sibling — the sibling bounds to periods that ENDED
        before the current period began (the same
        current_prescribed_period anchor the card rides)."""
        from apps.gst.services.return_service import GSTReturnService
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        period_start, period_end, _due = (
            GSTReturnService.current_prescribed_period(
                test_organisation.gst_filing_frequency,
                test_organisation.gst_prescribed_offset_months,
                _today(),
            )
        )
        # the current period's own COMPUTED preview
        _return(
            test_organisation,
            status="COMPUTED",
            box18="400.0000",
            period_end=period_end,
        )
        # a PRIOR period's unfiled computed return (the audit's
        # exhibit class — the one the line exists for)
        _return(
            test_organisation,
            status="COMPUTED",
            box18="117.0000",
            period_end=period_start - timedelta(days=1),
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "117.0000", (
            "the current period's preview (400) is the card's own "
            "Box 8, never the sibling's; the prior period's 117 is "
            "the sibling's whole story (got "
            f"{result.get('unfiled_gst_liability')!r}; current "
            f"period {period_start}..{period_end})"
        )

    def test_b3b_a_filed_current_period_stays_zero(
        self, test_organisation: Organisation
    ) -> None:
        """The boundary's other side: a FILED return for a PRIOR
        period contributes nothing (the filed family), and an org
        with only prior FILED returns carries the zero line."""
        from apps.gst.services.return_service import GSTReturnService
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        period_start, _, _due = (
            GSTReturnService.current_prescribed_period(
                test_organisation.gst_filing_frequency,
                test_organisation.gst_prescribed_offset_months,
                _today(),
            )
        )
        _return(
            test_organisation,
            status="FILED",
            box18="200.0000",
            period_end=period_start - timedelta(days=1),
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "0.0000"
