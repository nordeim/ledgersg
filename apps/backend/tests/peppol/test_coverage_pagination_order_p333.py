"""P333 / Wave F1 — the coverage read's pagination order is total.

``coverage_position`` ordered the period's rows by ``("deadline",
"document_ref")`` only — not unique across directions/types — so the
LIMIT/OFFSET window had an arbitrary order among tied rows: the same
row could answer on two pages (or on none). The fix appends
``direction``, ``document_type``, ``id`` so the order is total and every
page is stable.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import coverage_position
from tests.peppol.test_coverage_stale_read_p270 import _make_return

pytestmark = pytest.mark.django_db


def _row(
    org: Any, gst_return: Any, *, direction: str, document_type: str, ref: str
) -> InvoiceNowCoverageDocument:
    return InvoiceNowCoverageDocument(
        org=org,
        gst_return=gst_return,
        direction=direction,
        channel="NON_PEPPOL",
        document_type=document_type,
        document_ref=ref,
        document_date=date(2026, 2, 1),
        counterparty_name="P333 tie buyer",
        supply_type="STANDARD_RATED",
        net_amount=Decimal("10.0000"),
        gst_amount=Decimal("0.9000"),
        deadline=date(2099, 4, 30),
        is_manual=True,
    )


class TestTheCoveragePaginationOrderIsTotalP333:
    def test_f1_two_rows_sharing_deadline_and_ref_keep_a_stable_non_repeating_order(
        self, test_organisation: Any
    ) -> None:
        """Four rows share deadline + document_ref and differ only by
        direction / document_type; the physical insert order is the
        REVERSE of the sorted order so a scan-order tie-break answers
        the wrong sequence. Two pages of two, read twice: every row
        appears exactly once, in the same total order both times."""
        org = test_organisation
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        ref = "INV-TIE-0001"
        # inserted in REVERSE of (direction, document_type) order
        rows = [
            _row(org, q1, direction="OUTWARD", document_type="INVOICE", ref=ref),
            _row(org, q1, direction="OUTWARD", document_type="CREDIT_NOTE", ref=ref),
            _row(org, q1, direction="INWARD", document_type="INVOICE", ref=ref),
            _row(org, q1, direction="INWARD", document_type="CREDIT_NOTE", ref=ref),
        ]
        InvoiceNowCoverageDocument.objects.bulk_create(rows)
        expected = [
            ("INWARD", "CREDIT_NOTE"),
            ("INWARD", "INVOICE"),
            ("OUTWARD", "CREDIT_NOTE"),
            ("OUTWARD", "INVOICE"),
        ]

        def pages() -> list[tuple[str, str]]:
            out: list[tuple[str, str]] = []
            for offset in (0, 2):
                page = coverage_position(org, q1, limit=2, offset=offset)
                out.extend((r["direction"], r["document_type"]) for r in page["rows"])
            return out

        first, second = pages(), pages()
        assert first == expected, f"P333 F1: the total order; got {first}"
        assert second == expected, "the order is stable across repeated reads"
        assert len({(d, t) for d, t in first}) == 4, "no row repeats across the two pages"
