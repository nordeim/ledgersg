"""P160 / Leg D — audit 2's I-04: the returns-dashboard late flag.

Audit 2's I-04: "Late-filing penalties/interest are not computed. Out
of scope for the engine (IRAS assesses them), but a due-date reminder
+ late-flag on the returns dashboard would be cheap and high-value."

Validated at source this session: ``days_until_due`` exists on the
LIST serializer (positive = days remaining; the DRAFT-with-no-due-date
shape answers 0) — but there is NO late/overdue flag anywhere on the
returns surface. The cheap-and-high-value shape (the audit's own
remedy, the refusal-to-invent doctrine applied): a DERIVED
``filing_late`` boolean — pure instance arithmetic on the stored
``filing_due_date`` + the status (zero extra queries, the
``days_until_due`` precedent's own shape) — live on the unfiled
statuses past the due date, quiet on FILED/AMENDED (a filed return is
never late — the IRAS assessment of penalties is a separate matter
the flag never claims to compute).

The contract this file pins (RED first, then GREEN):

- an unfiled return past its due date carries ``filing_late: true`` on
  BOTH the LIST and DETAIL surfaces;
- a FILED (or AMENDED) return is never late — the flag is quiet no
  matter how far past the due date;
- an unfiled return before its due date is not late;
- a return with no due date is not late (the DRAFT shape);
- the web dashboard badge renders the late state (the vitest row rides
  the web suite).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer, GSTReturnListSerializer

pytestmark = pytest.mark.django_db

FILED_STATUSES = ("FILED", "AMENDED")
UNFILED_STATUSES = ("DRAFT", "COMPUTED", "REVIEWED")


def _return(*, due: date, status: str = "COMPUTED") -> GSTReturn:
    org = Organisation.objects.create(
        id=uuid4(),
        name="P160 late Org",
        legal_name="P160 Late Org Pte Ltd",
        uen=f"T08LL{uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=due,
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


class TestTheFilingLateFlag:
    def test_an_unfiled_return_past_due_is_late(self) -> None:
        r = _return(due=date(2024, 1, 31), status="COMPUTED")
        assert GSTReturnListSerializer().get_filing_late(r) is True
        assert GSTReturnDetailSerializer().get_filing_late(r) is True

    def test_the_field_rides_both_surfaces(self) -> None:
        """The field is on BOTH serializers' envelope (the list + the
        detail — the dashboard reads the list, the return page reads
        the detail)."""
        r = _return(due=date(2024, 1, 31), status="COMPUTED")
        list_data = GSTReturnListSerializer(r).data
        detail_data = GSTReturnDetailSerializer(r).data
        assert list_data["filing_late"] is True
        assert detail_data["filing_late"] is True

    def test_a_filed_return_is_never_late(self) -> None:
        for status in FILED_STATUSES:
            r = _return(due=date(2024, 1, 31), status=status)
            assert GSTReturnListSerializer().get_filing_late(r) is False, (
                f"a {status} return is never late (the filing happened)"
            )

    def test_an_unfiled_future_due_date_is_not_late(self) -> None:
        r = _return(due=timezone.localdate() + timedelta(days=30), status="COMPUTED")
        assert GSTReturnListSerializer().get_filing_late(r) is False

    def test_a_return_with_no_due_date_is_not_late(self) -> None:
        # the column is NOT NULL — the None branch is the unsaved
        # instance's shape (the method's own guard)
        r = _return(due=date(2024, 1, 31), status="DRAFT")
        r.filing_due_date = None
        assert GSTReturnListSerializer().get_filing_late(r) is False

    def test_the_due_date_boundary(self) -> None:
        """Due TODAY is not late (the filer still has the day); due
        YESTERDAY is late."""
        r_today = _return(due=timezone.localdate(), status="COMPUTED")
        assert GSTReturnListSerializer().get_filing_late(r_today) is False
        r_yesterday = _return(due=timezone.localdate() - timedelta(days=1), status="COMPUTED")
        assert GSTReturnListSerializer().get_filing_late(r_yesterday) is True


class TestTheSourcePins:
    def test_the_flag_is_derived_not_stored(self) -> None:
        """The refusal-to-invent doctrine: pure instance arithmetic on
        the stored due date + status — no new column, no recompute
        trigger, the days_until_due precedent's own shape."""
        from pathlib import Path

        src = (
            Path(__file__).resolve().parents[2]
            / "apps"
            / "gst"
            / "serializers.py"
        ).read_text(encoding="utf-8")
        assert "filing_late" in src, "the derived field exists"
        block = src.split("def get_filing_late")[1].split("\n    def ")[0]
        assert "localdate" in block or "now" in block, (
            "the flag derives from the live clock (never a stored stamp)"
        )
