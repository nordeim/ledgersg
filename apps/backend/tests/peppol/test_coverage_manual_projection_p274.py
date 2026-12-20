"""P274 — the manual declaration's PROJECTED effective deadline (the
stale-manual-deadline finding: R4-GST-02 / R5-R16-H05(H) /
R6-LSG27-H07 / R7-H03 / R8-AUD-H04).

**The finding (validated at source):** ``build_coverage_ledger``
preserves manual rows verbatim (the P264 doctrine — correct), but
``coverage_position`` read the STORED ``row.deadline``: after an
early filing the automatic rows collapse to
``min(filed_at, filing_due_date)`` while the manual rows keep the
later declaration-time deadline — the overdue status was UNDERSTATED
for manual rows (R8's live exhibit: the manual row kept
2026-12-31 and read PENDING on a return whose every other row had
collapsed to 2026-12-20 and read OVERDUE).

The fix is the READ-SIDE projection (the P273 register's own
disposition): the stored row stays immutable (the append-only
trigger is never asked to UPDATE); the position read derives each
MANUAL row's effective deadline from the return's own earlier-of arm
and both the status comparison and a new additive
``effective_deadline`` row member carry it (the provenance
disclosure — the API guide states the projection's rule).
"""

from datetime import UTC, date, datetime
from typing import Any
from unittest.mock import patch

import pytest

from apps.core.models import Contact, GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    build_coverage_ledger,
    coverage_position,
    declare_document,
)
from tests.peppol.test_coverage_stale_read_p270 import (
    _make_document,
    _make_return,
)

_UTC = UTC

pytestmark = pytest.mark.django_db


@pytest.fixture
def contact(test_organisation: Any) -> Contact:
    return Contact.objects.create(
        org=test_organisation,
        contact_type="CUSTOMER",
        name="P274 Projection Contact",
        uen="202612351M",
    )


@pytest.fixture
def nov(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 11, 1), date(2026, 11, 30))


def _position(org: Any, ret: GSTReturn, today: date) -> dict[str, Any]:
    # patch only the NO-ARG "today" read — the filed_at-carrying call
    # (the P274 SGT civil-date conversion) must keep the REAL
    # conversion, so the side_effect dispatches on the arguments
    from django.utils import timezone as dj_timezone

    real_localdate = dj_timezone.localdate
    with patch(
        "apps.peppol.services.coverage_service._tz.localdate",
        side_effect=lambda *args: today if not args else real_localdate(args[0]),
    ):
        return coverage_position(org, ret)


def test_a_a_manual_row_projects_the_filing_collapsed_deadline(
    test_organisation: Any, nov: GSTReturn
) -> None:
    """An early filing (filed 2026-12-10, due 2026-12-31) collapses
    the manual row's EFFECTIVE deadline to the filing date — the read
    derives it from the return, the stored row stays immutable."""
    manual = declare_document(
        org=test_organisation,
        gst_return=nov,
        payload={
            "direction": "INWARD",
            "document_type": "INVOICE",
            "document_ref": "SUP-PROJ-001",
            "document_date": "2026-11-15",
            "supply_type": "STANDARD_RATED",
            "net_amount": "100",
            "gst_amount": "9",
            # NO submitted_at and NO evidence: the pure-pending manual
            # row — the OVERDUE-projection arm's own subject (a
            # submitted_at alone would read DECLARED, the P263
            # attempt-assertion doctrine, deadline-independent)
        },
    )
    # the stored deadline is the declaration-time provisional (the
    # filing due date — the P263 rule at declaration time)
    assert manual.deadline == date(2026, 12, 30)

    # the early filing
    nov.status = "FILED"
    nov.filed_at = datetime(2026, 12, 10, 4, 0, 0, tzinfo=_UTC)
    nov.save(update_fields=["status", "filed_at"])

    position = _position(test_organisation, nov, date(2026, 12, 15))
    row = next(r for r in position["rows"] if r["document_ref"] == "SUP-PROJ-001")
    # the stored member is preserved verbatim (the immutable row)
    assert row["deadline"] == "2026-12-30"
    # the PROJECTED member is the return's own earlier-of arm
    assert row["effective_deadline"] == "2026-12-10"
    # and the status rides the projected deadline: 15 Dec > 10 Dec with
    # no evidence → OVERDUE (the pre-P274 read said PENDING)
    assert row["submission_status"] == "OVERDUE_NEVER_SUBMITTED"
    assert position["totals"]["overdue"] == 1


def test_b_a_prefiling_manual_row_keeps_the_stored_deadline(
    test_organisation: Any, nov: GSTReturn
) -> None:
    """Pre-filing the projection equals the stored deadline (the
    filing due date) — no projection divergence before a filing
    exists."""
    declare_document(
        org=test_organisation,
        gst_return=nov,
        payload={
            "direction": "INWARD",
            "document_type": "INVOICE",
            "document_ref": "SUP-PROJ-002",
            "document_date": "2026-11-15",
            "supply_type": "STANDARD_RATED",
            "net_amount": "100",
            "gst_amount": "9",
        },
    )
    position = _position(test_organisation, nov, date(2026, 12, 1))
    row = next(r for r in position["rows"] if r["document_ref"] == "SUP-PROJ-002")
    assert row["deadline"] == "2026-12-30"
    assert row["effective_deadline"] == "2026-12-30"
    assert row["submission_status"] == "PENDING"


def test_c_a_filed_late_return_projects_the_due_date(
    test_organisation: Any, nov: GSTReturn
) -> None:
    """A filing AFTER the due date projects the DUE date (the
    earlier-of arm) — the manual row overdue figure is honest in both
    directions."""
    declare_document(
        org=test_organisation,
        gst_return=nov,
        payload={
            "direction": "INWARD",
            "document_type": "INVOICE",
            "document_ref": "SUP-PROJ-003",
            "document_date": "2026-11-15",
            "supply_type": "STANDARD_RATED",
            "net_amount": "100",
            "gst_amount": "9",
        },
    )
    nov.status = "FILED"
    nov.filed_at = datetime(2027, 1, 15, 4, 0, 0, tzinfo=_UTC)
    nov.save(update_fields=["status", "filed_at"])
    position = _position(test_organisation, nov, date(2027, 1, 20))
    row = next(r for r in position["rows"] if r["document_ref"] == "SUP-PROJ-003")
    assert row["effective_deadline"] == "2026-12-30"
    assert row["submission_status"] == "OVERDUE_NEVER_SUBMITTED"


def test_d_a_source_row_keeps_its_stored_deadline(
    test_organisation: Any, contact: Any, nov: GSTReturn
) -> None:
    """The control: SOURCE rows (the build's own materialisation)
    keep the stored deadline as the effective one — the build already
    re-materialises them at the filing seam (the P263 collapse)."""
    _make_document(
        test_organisation, contact, number="INV-PROJ-001", issue=date(2026, 11, 5)
    )
    build_coverage_ledger(test_organisation, nov)
    nov.status = "FILED"
    nov.filed_at = datetime(2026, 12, 10, 4, 0, 0, tzinfo=_UTC)
    nov.save(update_fields=["status", "filed_at"])
    # the FILING seam re-runs the build (the return_service P263
    # rebuild); simulate it directly:
    build_coverage_ledger(test_organisation, nov)
    position = _position(test_organisation, nov, date(2026, 12, 15))
    row = next(r for r in position["rows"] if r["document_ref"] == "INV-PROJ-001")
    assert row["effective_deadline"] == "2026-12-10"
    assert row["submission_status"] == "OVERDUE_NEVER_SUBMITTED"


def test_e_the_manual_stored_row_is_never_mutated(
    test_organisation: Any, nov: GSTReturn
) -> None:
    """The append-only trigger's own contract: the read's projection
    never writes — the stored manual row keeps its declaration-time
    deadline byte-for-byte after any number of reads."""
    declare_document(
        org=test_organisation,
        gst_return=nov,
        payload={
            "direction": "INWARD",
            "document_type": "INVOICE",
            "document_ref": "SUP-PROJ-004",
            "document_date": "2026-11-15",
            "supply_type": "STANDARD_RATED",
            "net_amount": "100",
            "gst_amount": "9",
        },
    )
    nov.status = "FILED"
    nov.filed_at = datetime(2026, 12, 10, 4, 0, 0, tzinfo=_UTC)
    nov.save(update_fields=["status", "filed_at"])
    _position(test_organisation, nov, date(2026, 12, 15))
    _position(test_organisation, nov, date(2026, 12, 16))
    stored = InvoiceNowCoverageDocument.objects.get(document_ref="SUP-PROJ-004")
    assert stored.deadline == date(2026, 12, 30)
    assert stored.is_manual is True
