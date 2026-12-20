"""P274 — the coverage deadline's Singapore civil date (the eight
reports' convergent UTC-truncation finding: R1-GST-03-family /
R4-GST-03 / R5-R16-H05 / R6-LSG27-H06 / R7-M03 / R8-AUD-H03).

**The finding (validated at source):** ``_coverage_deadline`` called
``gst_return.filed_at.date()`` on an AWARE UTC timestamp with
``TIME_ZONE="Asia/Singapore"`` + ``USE_TZ`` — a filing at 2026-12-21
00:04 SGT (2026-12-20 16:04 UTC) read the PRIOR day, collapsing the
earlier-of deadline one day early and marking every unsubmitted row
OVERDUE on the filing day itself (R8's live exhibit E24). The fix is
the ``coverage_position`` idiom's own basis — ``_tz.localdate()``
(the Asia/Singapore civil date), never the UTC ``.date()``.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

import pytest

from apps.core.models import GSTReturn
from apps.peppol.services.coverage_service import _coverage_deadline

_UTC = UTC

pytestmark = pytest.mark.django_db


def _return_with_filing(filed_at: Any, due: date) -> GSTReturn:
    return GSTReturn(
        period_start=date(2026, 11, 1),
        period_end=date(2026, 11, 30),
        filing_due_date=due,
        filed_at=filed_at,
        status="FILED",
    )


def test_a_a_1600_utc_filing_reads_the_next_singapore_civil_date() -> None:
    """16:00:00 UTC is 00:00:00 the NEXT Singapore day — the civil
    date is the 21st, never the truncated UTC 20th."""
    ret = _return_with_filing(
        datetime(2026, 12, 20, 16, 0, 0, tzinfo=_UTC),
        date(2026, 12, 31),
    )
    assert _coverage_deadline(ret, None) == date(2026, 12, 21)


def test_b_a_155959_utc_filing_reads_the_same_singapore_civil_date() -> None:
    """15:59:59 UTC is still the SAME Singapore day — the boundary
    bracket on both sides."""
    ret = _return_with_filing(
        datetime(2026, 12, 20, 15, 59, 59, tzinfo=_UTC),
        date(2026, 12, 31),
    )
    assert _coverage_deadline(ret, None) == date(2026, 12, 20)


def test_c_the_earlier_of_arm_still_applies() -> None:
    """A filing AFTER the due date collapses to the due date (the
    earlier-of rule's own arm, unchanged)."""
    ret = _return_with_filing(
        datetime(2026, 12, 20, 16, 0, 0, tzinfo=_UTC),
        date(2026, 12, 15),
    )
    assert _coverage_deadline(ret, None) == date(2026, 12, 15)


def test_d_a_prefiling_return_keeps_the_filing_due_date() -> None:
    """Pre-filing (no filed_at) the provisional deadline stays the
    filing due date — the statutory outer bound (the P263 rule)."""
    ret = GSTReturn(
        period_start=date(2026, 11, 1),
        period_end=date(2026, 11, 30),
        filing_due_date=date(2026, 12, 31),
    )
    assert _coverage_deadline(ret, date(2026, 12, 1)) == date(2026, 12, 31)


def test_e_a_sgt_aware_timestamp_agrees_with_its_own_civil_date() -> None:
    """An offset-carrying +08 timestamp truncates on ITS OWN civil
    date (the operator's own clock, never re-derived from UTC)."""
    ret = _return_with_filing(
        datetime(2026, 12, 21, 0, 4, 23, tzinfo=_UTC),
        date(2026, 12, 31),
    )
    # 2026-12-21 00:04:23 +08 (the R8 live exhibit's own stamp)
    assert _coverage_deadline(ret, None) == date(2026, 12, 21)
