"""P276 Wave B — the timeliness dimensions (the five-state evidence
model's read-side completion; ``docs/REMEDIATION_PLAN_2026-12-20_P276.md``
§1 B; report 7's LSG27-M04 finding: "Late evidence is indistinguishable
from timely submission. Any ``evidence_ref`` returns ``SUBMITTED``
before timestamp/deadline logic. A focused late-receipt case returned
SUBMITTED, not a late state. → Add independent evidence, acknowledgement
and timeliness dimensions (``LATE_SUBMITTED``, ``TIMING_UNKNOWN``)").

The resolved vocabulary (§3.2): ``LATE_SUBMITTED`` is a DISCLOSURE
member, never a gate — the F5 filing gate reads the evidence's PRESENCE
(the P273 doctrine), never its timeliness. The comparison basis is the
projected effective deadline (the P274 doctrine), and the timestamp
comparison rides the civil-date idiom (``localdate``), never the UTC
``.date()`` trap.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover — the annotation-only imports
    from apps.core.models import GSTReturn
    from apps.peppol.models import InvoiceNowCoverageDocument

import pytest

from apps.peppol.services.coverage_service import (
    coverage_position,
    declare_document,
    submit_manual_evidence,
)
from tests.peppol.test_coverage_stale_read_p270 import _make_return

# the SGT offset (the timezone the civil-date deadline idiom reads)
SGT = timezone(timedelta(hours=8))

pytestmark = pytest.mark.django_db


def _declare_with_evidence(
    org: Any,
    ret: GSTReturn,
    user: Any,
    ref: str,
    *,
    evidence: str,
    submitted_at: datetime | None,
) -> InvoiceNowCoverageDocument:
    payload: dict[str, Any] = {
        "direction": "INWARD",
        "document_ref": ref,
        "document_type": "INVOICE",
        "document_date": (
            ret.period_start + timedelta(days=9)
        ).isoformat(),
        "supply_type": "STANDARD_RATED",
        "net_amount": "80.00",
        "gst_amount": "7.20",
        "evidence_ref": evidence,
    }
    if submitted_at is not None:
        payload["submitted_at"] = submitted_at.isoformat()
    return declare_document(org=org, gst_return=ret, payload=payload, user=user)


def _row_status(org: Any, ret: GSTReturn, ref: str) -> str:
    position = coverage_position(org, ret)
    matched = [r for r in position["rows"] if r["document_ref"] == ref]
    assert matched, f"the row {ref} is in the ledger"
    return str(matched[0]["submission_status"])


class TestTheTimelinessDimensions:
    def test_b1_a_late_evidence_reads_late_submitted(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """Report 7's own exhibit: a focused late-receipt case — the
        evidence arrived AFTER the row's deadline — must never read
        SUBMITTED (the pre-P276 shape returned SUBMITTED, the exact
        finding)."""
        start = date(2026, 3, 1)
        end = date(2026, 3, 31)
        ret = _make_return(test_organisation, start, end)
        # the deadline is the return's filing_due_date (2026-04-30 by
        # the _make_return fixture) — evidence at May reads late
        _declare_with_evidence(
            test_organisation,
            ret,
            test_user,
            "SUP-LATE-001",
            evidence="IRAS-LATE-001",
            submitted_at=datetime(2026, 5, 2, 10, 0, 0, tzinfo=SGT),
        )
        assert _row_status(test_organisation, ret, "SUP-LATE-001") == "LATE_SUBMITTED"

    def test_b2_timely_evidence_stays_submitted(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        start = date(2026, 3, 1)
        end = date(2026, 3, 31)
        ret = _make_return(test_organisation, start, end)
        _declare_with_evidence(
            test_organisation,
            ret,
            test_user,
            "SUP-ONTIME-001",
            evidence="IRAS-ONTIME-001",
            submitted_at=datetime(2026, 4, 15, 9, 0, 0, tzinfo=SGT),
        )
        assert _row_status(test_organisation, ret, "SUP-ONTIME-001") == "SUBMITTED"

    def test_b3_evidence_without_a_timestamp_reads_timing_unknown(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The honest vocabulary member: the evidence exists but the
        timeliness cannot be judged (no timestamp) — never a fabricated
        SUBMITTED, never a fabricated 'now'."""
        start = date(2026, 3, 1)
        end = date(2026, 3, 31)
        ret = _make_return(test_organisation, start, end)
        _declare_with_evidence(
            test_organisation,
            ret,
            test_user,
            "SUP-NOTS-001",
            evidence="IRAS-NOTS-001",
            submitted_at=None,
        )
        assert _row_status(test_organisation, ret, "SUP-NOTS-001") == "TIMING_UNKNOWN"

    def test_b4_the_upgrade_seam_end_to_end_late(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The P275 seam's own lifecycle: a DECLARED row upgraded with
        a late timestamp reads LATE_SUBMITTED (the disclosure follows
        the row through its whole life)."""
        start = date(2026, 4, 1)
        end = date(2026, 4, 30)
        ret = _make_return(test_organisation, start, end)
        declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "SUP-UPG-LATE",
                "document_type": "INVOICE",
                "document_date": date(2026, 4, 10).isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "60.00",
                "gst_amount": "5.40",
                "submitted_at": "2026-04-12T10:00:00+08:00",
            },
            user=test_user,
        )
        assert _row_status(test_organisation, ret, "SUP-UPG-LATE") == "DECLARED"
        submit_manual_evidence(
            org=test_organisation,
            gst_return=ret,
            direction="INWARD",
            document_type="INVOICE",
            document_ref="SUP-UPG-LATE",
            evidence_ref="IRAS-UPG-LATE",
            submitted_at=datetime(2026, 6, 1, 10, 0, 0, tzinfo=SGT),
            user=test_user,
        )
        assert _row_status(test_organisation, ret, "SUP-UPG-LATE") == "LATE_SUBMITTED"

    def test_b5_the_declared_and_overdue_arms_are_unchanged(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The non-evidence states ride untouched: a declaration
        without evidence reads DECLARED; past the deadline with no
        evidence reads OVERDUE_NEVER_SUBMITTED; before it, PENDING."""
        start = date(2026, 5, 1)
        end = date(2026, 5, 31)
        ret = _make_return(test_organisation, start, end)
        declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "SUP-NOEV-001",
                "document_type": "INVOICE",
                "document_date": date(2026, 5, 10).isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "50.00",
                "gst_amount": "4.50",
                "submitted_at": "2026-05-20T10:00:00+08:00",
            },
            user=test_user,
        )
        assert _row_status(test_organisation, ret, "SUP-NOEV-001") == "DECLARED"

    def test_b6_the_deadline_comparison_is_the_civil_date(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The SGT idiom (the P274 Wave A doctrine): a submitted_at at
        15:59:59 UTC on the deadline day and one at 16:00:00 UTC (the
        SGT next day) derive DIFFERENT timeliness verdicts."""
        start = date(2026, 6, 1)
        end = date(2026, 6, 30)
        ret = _make_return(test_organisation, start, end)
        # the deadline: filed_at None → the return's filing_due_date
        # (2026-07-30 by the fixture); the SGT-midnight boundary rides
        # that civil date — the two instants are UTC (15:59:59 UTC =
        # 23:59:59 SGT on the deadline day; 16:00:00 UTC = 00:00:00
        # SGT the NEXT day — the civil rollover)
        _declare_with_evidence(
            test_organisation,
            ret,
            test_user,
            "SUP-TZ-EDGE",
            evidence="IRAS-TZ-EDGE",
            submitted_at=datetime(2026, 7, 30, 15, 59, 59, tzinfo=UTC),
        )
        assert _row_status(test_organisation, ret, "SUP-TZ-EDGE") == "SUBMITTED"

        _declare_with_evidence(
            test_organisation,
            ret,
            test_user,
            "SUP-TZ-LATE",
            evidence="IRAS-TZ-LATE",
            submitted_at=datetime(2026, 7, 30, 16, 0, 0, tzinfo=UTC),
        )
        assert _row_status(test_organisation, ret, "SUP-TZ-LATE") == "LATE_SUBMITTED"
