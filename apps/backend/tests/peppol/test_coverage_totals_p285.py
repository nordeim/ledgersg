"""P285 Wave B2 — the totals' own honesty (reports 2 GST-03, 4 F-H04,
6 H08; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

The audits' executed find (reports 4 and 6, live-verified): a
``LATE_SUBMITTED`` or ``TIMING_UNKNOWN`` row falls into NO primary
bucket — ``coverage_position`` counts only ``status == "SUBMITTED"``
in ``totals["submitted"]``, so two evidenced declarations read an
ALL-ZERO totals dict (the audits' exact exhibit), ``sum(totals)``
cannot be reconciled to ``len(rows)``, and the dialog renders
"SUBMITTED 0" over evidenced rows. The fix: an evidenced submission
is a submission — LATE and TIMING_UNKNOWN ride ``submitted`` (the
disclosure counters ``late_submitted`` / ``timing_unknown`` keep the
honesty beside it).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from datetime import timezone as dt_timezone
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover — the annotation-only imports
    from apps.core.models import GSTReturn, Organisation

import pytest

from apps.peppol.services.coverage_service import (
    coverage_position,
    declare_document,
)
from tests.peppol.test_coverage_stale_read_p270 import _make_return

pytestmark = pytest.mark.django_db

# the SGT offset (the civil-date idiom the deadline comparison reads)
SGT = dt_timezone(timedelta(hours=8))


def _declare(
    org: Any,
    ret: GSTReturn,
    user: Any,
    ref: str,
    *,
    evidence: str | None,
    submitted_at: datetime | None,
    deadline_days_after_period: int = 30,
) -> Any:
    payload: dict[str, Any] = {
        "direction": "INWARD",
        "document_ref": ref,
        "document_type": "INVOICE",
        "document_date": ret.period_start.isoformat(),
        "supply_type": "STANDARD_RATED",
        "net_amount": "80.00",
        "gst_amount": "7.20",
    }
    if evidence is not None:
        payload["evidence_ref"] = evidence
    if submitted_at is not None:
        payload["submitted_at"] = submitted_at.isoformat()
    return declare_document(
        org=org, gst_return=ret, payload=payload, user=user
    )


class TestTheTotalsHonestyP285:
    def test_b2a_late_and_timing_unknown_count_as_submitted(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The RED lane: the audits' exact exhibit — one LATE and one
        TIMING_UNKNOWN declaration, and the totals must reconcile to
        the rows (all-zero totals over evidenced rows is the
        finding)."""
        # a period whose deadline has long passed
        ret = _make_return(
            test_organisation, date(2026, 1, 1), date(2026, 1, 31)
        )
        # LATE: evidence + a timestamp past the deadline
        _declare(
            test_organisation,
            ret,
            test_user,
            "SUP-LS-285",
            evidence="IRAS-LS-285",
            submitted_at=datetime(2026, 3, 15, 10, 0, tzinfo=SGT),
        )
        # TIMING_UNKNOWN: evidence, no timestamp
        _declare(
            test_organisation,
            ret,
            test_user,
            "SUP-TU-285",
            evidence="IRAS-TU-285",
            submitted_at=None,
        )

        position = coverage_position(test_organisation, ret)
        totals = position["totals"]
        assert totals["submitted"] == 2, (
            "P285 B2a RED: LATE_SUBMITTED and TIMING_UNKNOWN rows "
            f"vanish from the totals (submitted={totals['submitted']} "
            "over two evidenced rows — the audits' all-zero exhibit)"
        )
        # the disclosure counters ride beside (the honesty arm)
        assert totals["late_submitted"] == 1
        assert totals["timing_unknown"] == 1
        # the reconciliation invariant: the five disjoint primary
        # buckets count every row exactly once
        primary = (
            totals["submitted"]
            + totals["declared"]
            + totals["pending"]
            + totals["overdue"]
            + totals["excluded"]
        )
        assert primary == len(position["rows"]), (
            "the primary buckets must reconcile to the active rows "
            f"({primary} counted over {len(position['rows'])} rows)"
        )

    def test_b2b_a_timely_row_stays_submitted_alone(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The no-regression arm: a timely evidenced row counts 1 in
        submitted, 0 in the late/timing counters."""
        ret = _make_return(
            test_organisation, date(2026, 1, 1), date(2026, 1, 31)
        )
        _declare(
            test_organisation,
            ret,
            test_user,
            "SUP-OK-285",
            evidence="IRAS-OK-285",
            submitted_at=datetime(2026, 2, 10, 9, 0, tzinfo=SGT),
        )
        position = coverage_position(test_organisation, ret)
        totals = position["totals"]
        assert totals["submitted"] == 1
        assert totals["late_submitted"] == 0
        assert totals["timing_unknown"] == 0
        assert totals["review_required"] == 0
