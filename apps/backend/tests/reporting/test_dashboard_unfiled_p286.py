"""P286 Wave E1 — the dashboard's unfiled GST liability (report 5's
L-03 registered arm; ``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1
Wave E, §3 decision 5).

The audit's exhibit: the dashboard's ``gst_payable`` card showed
0.00 while a computed, overdue return carried 117.00 — the card's
value is the CURRENT period's Box 8 (correct, and the subtitle
discloses the basis), but the UNFILED liability was invisible: an
operator reading the dashboard could believe nothing is owed while
an unfiled computed return's net GST accrues penalties.

The fix (the audit's "show the unfiled computed amount separately"
arm): the dashboard payload gains ``unfiled_gst_liability`` — the
sum of ``box18_net_gst_copy`` over the org's unfiled-computed
returns (status COMPUTED or REVIEWED; FILED/AMENDED are the filed
family, DRAFT carries no computation yet, EXPIRED is the F7
tombstone) — with the ``_display`` formatting. The current-period
Box 8 semantics stay, now standing beside their owed sibling.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _today() -> date:
    return timezone.localdate()


def _return(
    org: Organisation,
    *,
    status: str,
    box18: str,
    period_end: date,
) -> GSTReturn:
    """A GSTReturn row honouring the box8/box18/box20 CHECK family
    (box8 = box6 - box7; box18 = box8; box20 = box18 + box19 — the
    same fixture shape the P285 Wave D archive tests used)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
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


class TestTheUnfiledGstLiability:
    def test_e1a_sums_computed_and_reviewed_only(
        self, test_organisation: Organisation
    ) -> None:
        """The unfiled liability is the sum of box18 over COMPUTED and
        REVIEWED returns — FILED/AMENDED are filed (the settlement
        surface owns them), DRAFT carries no computation, EXPIRED is
        the F7 tombstone."""
        # P287/B3's rider: the fixtures sit BEFORE the current
        # prescribed period began (the fixture org rides the default
        # QUARTERLY frequency — the pre-P287 prev-month dates fell
        # INSIDE the current quarter and are now the card's own
        # story, not the sibling's)
        from apps.gst.services.return_service import GSTReturnService
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        period_start, _period_end, _due = (
            GSTReturnService.current_prescribed_period(
                test_organisation.gst_filing_frequency,
                test_organisation.gst_prescribed_offset_months,
                _today(),
            )
        )
        last_closed_end = period_start - timedelta(days=1)
        _return(
            test_organisation,
            status="COMPUTED",
            box18="117.0000",
            period_end=last_closed_end,
        )
        _return(
            test_organisation,
            status="REVIEWED",
            box18="50.0000",
            period_end=last_closed_end - timedelta(days=31),
        )
        # the filed family and the non-computed states contribute NOTHING
        _return(
            test_organisation,
            status="FILED",
            box18="99.0000",
            period_end=last_closed_end - timedelta(days=62),
        )
        _return(
            test_organisation,
            status="AMENDED",
            box18="10.0000",
            period_end=last_closed_end - timedelta(days=93),
        )
        _return(
            test_organisation,
            status="DRAFT",
            box18="7.0000",
            period_end=last_closed_end - timedelta(days=124),
        )
        _return(
            test_organisation,
            status="EXPIRED",
            box18="5.0000",
            period_end=last_closed_end - timedelta(days=155),
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "167.0000", (
            "the unfiled liability sums COMPUTED (117) + REVIEWED (50) "
            f"(got {result.get('unfiled_gst_liability')!r})"
        )
        assert result["unfiled_gst_liability_display"] == "SGD 167.00", (
            "the display formatting follows the card's own convention"
        )

    def test_e1b_the_empty_dashboard_carries_the_zero_fields(
        self, test_organisation: Organisation
    ) -> None:
        """The empty shape carries the fields (a fresh org's dashboard
        renders the zero line, never a missing key)."""
        from apps.reporting.services.dashboard_service import (
            DashboardService,
        )

        result = DashboardService().get_dashboard_data(
            str(test_organisation.id)
        )
        assert result["unfiled_gst_liability"] == "0.0000"
        assert result["unfiled_gst_liability_display"] == "SGD 0.00"
