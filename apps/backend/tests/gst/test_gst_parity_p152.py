"""P152 / Leg B (audit 2's M-05) — the preview↔server parity batch:
the server engine over the SHARED contract fixture
(docs/parity_fixtures/gst_parity_p152.json — the same rows the web
suite's gst-parity.p152.test.ts asserts the preview against). A drift
on either side fails its own suite: the parity the discipline alone
used to carry is now a gate.
"""

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from apps.gst.services.calculation_service import GSTCalculationService

FIXTURE = (
    Path(__file__).resolve().parents[4]
    / "docs"
    / "parity_fixtures"
    / "gst_parity_p152.json"
)
ROWS = json.loads(FIXTURE.read_text(encoding="utf-8"))


def _eq(actual, expected: str) -> bool:
    return Decimal(str(actual)) == Decimal(expected)


@pytest.mark.parametrize("row", ROWS, ids=[r["name"] for r in ROWS])
class TestTheServerSideParityBatchP152:
    def test_the_line_figures(self, row):
        """The server's own engine reproduces every fixture row: the
        base-derivation chain + the GST on the 2dp statutory base."""
        # the shared base-derivation arithmetic (the P128 contract):
        # gross → the discount at 4dp HALF_UP (pct/100) → the 2dp base
        gross = Decimal(row["quantity"]) * Decimal(row["unit_price"])
        discount_amount = (gross * Decimal(row["discount_pct"]) / Decimal("100")).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP
        )
        base = (gross - discount_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        assert base == Decimal(row["derived"]["line_base_2dp"])

        result = GSTCalculationService.calculate_line_gst(
            amount=base,
            rate=Decimal(row["rate"]),
            is_bcrs_deposit=row["is_bcrs_deposit"],
        )
        assert _eq(result["net_amount"], row["expected"]["line_subtotal"])
        assert _eq(result["gst_amount"], row["expected"]["gst_amount"])
        assert _eq(result["total_amount"], row["expected"]["line_total"])
        assert result["is_bcrs_exempt"] == row["expected"]["is_bcrs_exempt"]


class TestTheDocumentTotalsP152:
    def test_the_summary_equals_the_sum_of_the_lines(self) -> None:
        """Per IRAS: the GST sums per line, never on totals — the
        document summary is the exact sum of the line figures."""
        lines = [
            {
                "id": f"line-{i}",
                "amount": Decimal(row["derived"]["line_base_2dp"]),
                "rate": Decimal(row["rate"]),
                "is_bcrs_deposit": row["is_bcrs_deposit"],
            }
            for i, row in enumerate(ROWS)
        ]
        result = GSTCalculationService.calculate_document_gst(lines)
        summary = result["summary"]
        expected_net = sum(
            (Decimal(row["expected"]["line_subtotal"]) for row in ROWS), Decimal("0")
        )
        expected_gst = sum(
            (Decimal(row["expected"]["gst_amount"]) for row in ROWS), Decimal("0")
        )
        assert _eq(summary["total_net"], str(expected_net))
        assert _eq(summary["total_gst"], str(expected_gst))
        assert _eq(
            summary["total_amount"], str(expected_net + expected_gst)
        )


class TestTheConstantsPinP152:
    def test_the_shared_contract_constants(self) -> None:
        """The rounding quantum (the cent) + the standard rate — the
        two constants the preview engine's TS suite pins on its side
        (the 9/109 tax fraction)."""
        result = GSTCalculationService.calculate_line_gst(
            amount=Decimal("27.50"), rate=Decimal("0.09")
        )
        # THE half-up probe: 27.50 × 0.09 = 2.475 → 2.48 (HALF_UP, never
        # the banker's 2.47 the default rounding would give)
        assert result["gst_amount"] == Decimal("2.48")

        # the standard rate is 9% (the fixture's SR rows carry it)
        sr_rows = [r for r in ROWS if r["tax_code"] == "SR" and not r["rate_override"]]
        assert sr_rows and all(Decimal(r["rate"]) == Decimal("0.09") for r in sr_rows)
