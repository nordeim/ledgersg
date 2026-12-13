"""
P193 (report 1's M-4) — a late FILING keeps its durable lateness
evidence: the FILED/AMENDED surface derives ``filed_late`` (+
``days_late``) from the stored ``filed_at`` vs ``filing_due_date``.

The audit's live evidence: Q3 2026 (due 2026-10-31) was filed on
2026-12-11; BEFORE filing the return showed ``filing_late: true``,
AFTER filing the flag read ``false`` — the lateness evidence vanished
at the exact moment penalty exposure began (IRAS late-filing penalties
accrue per month). ``filed_at`` and ``filing_due_date`` are stored so
the lateness IS derivable; the P160 ``filing_late`` contract (unfiled
AND past due) is UNCHANGED — this leg adds the filed-side twin the
audit asked for: ``filed_late`` (bool) + ``days_late`` (int, 0 when
on time), derived, never stored (the refusal-to-invent doctrine:
IRAS assesses the penalties; the flag only discloses the facts).
"""

import uuid
from datetime import UTC, date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import (
    GSTReturnDetailSerializer,
    GSTReturnListSerializer,
)

pytestmark = pytest.mark.django_db


def _org() -> Organisation:
    uid = uuid.uuid4()
    return Organisation.objects.create(
        id=uid,
        name=f"Filed Late Org {uid.hex[:6]}",
        uen=f"T{uid.hex[:9].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M{uid.hex[:8].upper()}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _filed_return(
    org: Organisation, due: date, filed_on: date, status: str = "FILED"
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=due - timedelta(days=92),
        period_end=due - timedelta(days=32),
        filing_due_date=due,
        status=status,
        filed_at=timezone.datetime(
            filed_on.year, filed_on.month, filed_on.day, tzinfo=UTC
        ),
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


class TestFiledLateP193:
    def test_late_filing_keeps_its_lateness_evidence(self) -> None:
        """RED for M-4: a return filed 41 days past its due date shows
        ``filed_late: true`` + ``days_late: 41`` — the pre-fix surface
        answered ``filing_late: false`` the moment it was filed, and
        carried no filed-side flag at all."""
        org = _org()
        row = _filed_return(
            org, due=date(2026, 10, 31), filed_on=date(2026, 12, 11)
        )

        detail = GSTReturnDetailSerializer(row).data
        assert detail["filed_late"] is True, (
            "a filing 41 days past due must carry filed_late: true — "
            "the P160 banner's evidence vanishing at the penalty moment "
            "is report 1's M-4"
        )
        assert detail["days_late"] == 41

        listed = GSTReturnListSerializer(row).data
        assert listed["filed_late"] is True
        assert listed["days_late"] == 41

    def test_on_time_filing_is_not_late(self) -> None:
        """The honest complement: an on-time filing shows
        ``filed_late: false`` + ``days_late: 0``."""
        org = _org()
        row = _filed_return(
            org, due=date(2026, 10, 31), filed_on=date(2026, 10, 15)
        )
        detail = GSTReturnDetailSerializer(row).data
        assert detail["filed_late"] is False
        assert detail["days_late"] == 0

    def test_due_day_filing_is_not_late(self) -> None:
        """Filed ON the due date: not late (the boundary)."""
        org = _org()
        row = _filed_return(
            org, due=date(2026, 10, 31), filed_on=date(2026, 10, 31)
        )
        detail = GSTReturnDetailSerializer(row).data
        assert detail["filed_late"] is False

    def test_amended_returns_carry_the_flag_too(self) -> None:
        """The AMENDED twin keeps the same derivation (both are the
        filed statutory record)."""
        org = _org()
        row = _filed_return(
            org, due=date(2026, 10, 31), filed_on=date(2026, 12, 1),
            status="AMENDED",
        )
        detail = GSTReturnDetailSerializer(row).data
        assert detail["filed_late"] is True

    def test_unfiled_returns_keep_the_p160_contract(self) -> None:
        """The standing ``filing_late`` contract is UNCHANGED: an
        UNFILED past-due return shows ``filing_late: true`` (the P160
        banner) and no ``filed_late`` truth (it has not been filed —
        the derived value stays false, never invented)."""
        org = _org()
        row = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 8, 1),
            period_end=date(2026, 9, 30),
            filing_due_date=date(2026, 10, 31),
            status="DRAFT",
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        detail = GSTReturnDetailSerializer(row).data
        assert detail["filing_late"] is True, (
            "the P160 unfiled-and-past-due contract HOLDS (the banner "
            "keeps rendering)"
        )
        assert detail["filed_late"] is False, (
            "an unfiled return has no filed_late truth to derive — "
            "never invented"
        )
