"""P243 — the ADR-8 family (the GST deadline surface): report
``_18_4``'s M04 row (Reasoned from source, live state consistent —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_4.md`` §5).

The pre-fix posture (validated at source): ``get_upcoming_deadlines``
filters ``filing_due_date__gte=today`` — an OVERDUE unfiled return
(DRAFT/COMPUTED/REVIEWED past its due date) NEVER appears in the
deadline surface, and nothing flags the periods with NO return row at
all. The demo org's own shape (a MONTHLY registrant with only January
FILED) read ``upcoming_deadlines: []`` while nine unfiled periods
accrued IRAS late-filing penalties — "the product's central promise
(IRAS F5-ready) fails silently on the most penalty-bearing state."

The fix (ADR-P243 §ADR-8): the lower bound drops for the unfiled
statuses (an overdue return appears, the additive ``overdue`` flag on
the list row), and the response carries the additive
``missing_periods`` disclosure (the expected periods derived from the
org's ``gst_filing_frequency`` + ``gst_reg_date`` with no return row
— the audit's arm (b)).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

TODAY = timezone.localdate()


def _return(
    org: Organisation,
    *,
    status: str,
    due_offset_days: int,
) -> GSTReturn:
    """A return whose due date rides TODAY + the offset (the overdue
    rows past, the in-window rows future — never a frozen calendar
    that drifts)."""
    due = TODAY + timedelta(days=due_offset_days)
    end = due - timedelta(days=30)
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=end - timedelta(days=30),
        period_end=end,
        filing_due_date=due,
        status=status,
        computed_at=None
        if status == "DRAFT"
        else timezone.make_aware(datetime(2026, 1, 20, 12, 0)),
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


class TestTheDeadlineSurfaceP243:
    def test_g1_the_overdue_unfiled_return_appears(
        self, test_organisation: Organisation
    ) -> None:
        """The headline row: a COMPUTED return past its due date
        appears in the deadline surface. RED on the unfixed tree
        (the ``__gte=today`` bound excludes it — the silence the
        audit named)."""
        _return(
            test_organisation,
            status="COMPUTED",
            due_offset_days=-10,
        )
        rows = GSTReturnService.get_upcoming_deadlines(
            org_id=UUID(str(test_organisation.id)), days=30
        )
        assert len(rows) == 1, (
            "an overdue unfiled return must surface (the penalty-"
            "bearing state is exactly the one the banner must not "
            "hide)"
        )
        assert rows[0].status == "COMPUTED"

    def test_g2_the_future_window_control(
        self, test_organisation: Organisation
    ) -> None:
        """The control: a return due within the window appears
        (byte-unchanged)."""
        _return(
            test_organisation,
            status="REVIEWED",
            due_offset_days=10,
        )
        rows = GSTReturnService.get_upcoming_deadlines(
            org_id=UUID(str(test_organisation.id)), days=30
        )
        assert len(rows) == 1

    def test_g3_the_filed_exclusion_control(
        self, test_organisation: Organisation
    ) -> None:
        """The control: FILED/AMENDED rows stay excluded (a filed
        return is not a deadline)."""
        _return(
            test_organisation,
            status="FILED",
            due_offset_days=-10,
        )
        rows = GSTReturnService.get_upcoming_deadlines(
            org_id=UUID(str(test_organisation.id)), days=30
        )
        assert len(rows) == 0

    def test_g4_the_missing_periods_disclosure(
        self, test_organisation: Organisation
    ) -> None:
        """The arm (b) row: the expected periods with NO return row
        are named (the monthly org's February 2026 with only January
        FILED — the audit's own live shape)."""
        test_organisation.gst_reg_date = date(2026, 1, 1)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_reg_date", "gst_filing_frequency"])
        _return(
            test_organisation,
            status="FILED",
            due_offset_days=-320,
        )
        missing = GSTReturnService.get_missing_filing_periods(
            org_id=UUID(str(test_organisation.id))
        )
        assert any(m["period_start"] == date(2026, 2, 1) for m in missing), (
            "February 2026 — an expected period with no return row — "
            f"must be named (got {missing!r})"
        )
        assert len(missing) >= 2

    def test_g5_the_list_row_carries_the_overdue_flag(
        self, test_organisation: Organisation
    ) -> None:
        """The serializer row: the list row carries the additive
        ``overdue`` flag (the consumer banner renders the state)."""
        _return(
            test_organisation,
            status="COMPUTED",
            due_offset_days=-10,
        )
        rows = GSTReturnService.get_upcoming_deadlines(
            org_id=UUID(str(test_organisation.id)), days=30
        )
        from apps.gst.serializers import GSTReturnListSerializer

        data = GSTReturnListSerializer(rows, many=True).data
        assert len(data) == 1
        assert "overdue" in data[0], (
            "the row must carry the additive overdue flag"
        )
        assert data[0]["overdue"] is True


class TestTheDeadlinesViewP243:
    def test_g6_the_view_carries_missing_periods(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:  # noqa: TC002 — the conftest fixture's own type
        """The view row: the response envelope carries the additive
        ``missing_periods`` disclosure beside the rows (the audit's
        arm (b) at the API surface)."""
        from rest_framework.test import APIClient
        from rest_framework_simplejwt.tokens import RefreshToken


        test_organisation.gst_reg_date = date(2026, 1, 1)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(
            update_fields=["gst_reg_date", "gst_filing_frequency"]
        )
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
        )
        response = client.get(
            f"/api/v1/{test_organisation.id}/gst/returns/deadlines/"
        )
        assert response.status_code == 200, response.data
        body = response.data
        assert "missing_periods" in body, (
            "the envelope carries the missing-periods disclosure"
        )
        assert any(
            m["period_start"] == date(2026, 2, 1)
            for m in body["missing_periods"]
        )
