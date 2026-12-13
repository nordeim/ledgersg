"""P179 / Leg M (audit report 2's M-06 — the document-preview summary
quantizes inherit the AMBIENT Decimal rounding mode):

``calculate_document_gst``'s summary quantizes
(``calculation_service.py:179-183``) and the F5 box payload's quantize
(``:418``) omit the explicit ``rounding=`` argument — a raw 4dp line
amount at the exact cent half (``1.005``) summarizes to ``1.00`` under
the default ROUND_HALF_EVEN context, while the house money() convention
(common/decimal_utils — HALF_UP everywhere) gives ``1.01``. The
per-line GST already quantizes HALF_UP explicitly (:83); the summary
boundaries must match.
"""

from __future__ import annotations

from decimal import localcontext

import pytest

from apps.gst.services import GSTCalculationService

pytestmark = pytest.mark.django_db


class TestTheSummaryRoundingP179:
    def test_an_exact_half_cent_summarizes_up(self) -> None:
        """RED at base: 1.005 at the cent boundary summarizes to 1.01
        (the house HALF_UP convention), never the ambient HALF_EVEN's
        1.00."""
        result = GSTCalculationService.calculate_document_gst(
            [{"amount": "1.005", "rate": "0"}]
        )
        assert result["summary"]["total_net"] == "1.01", (
            f"the exact-half boundary rounded {result['summary']['total_net']} "
            "— the summary quantize inherits the ambient ROUND_HALF_EVEN (M-06)"
        )

    def test_the_explicit_mode_wins_over_a_polluted_context(self) -> None:
        """The immunity half: even under an ambient context pinned to
        HALF_EVEN (a caller's localcontext), the summary quantizes
        HALF_UP — the explicit mode, not the ambient default."""
        import decimal

        with localcontext() as ctx:
            ctx.rounding = decimal.ROUND_HALF_EVEN
            result = GSTCalculationService.calculate_document_gst(
                [{"amount": "1.005", "rate": "0"}]
            )
        assert result["summary"]["total_net"] == "1.01", (
            "an ambient HALF_EVEN context must not leak into the summary"
        )

    def test_the_summary_quantizes_carry_the_explicit_mode(self) -> None:
        """The source pin: every summary quantize in the calculation
        service names its rounding mode (the money() house rule)."""
        from pathlib import Path

        source = Path(
            "apps/gst/services/calculation_service.py"
        ).read_text(encoding="utf-8")
        body = source.split("def calculate_document_gst")[1].split("\n    @staticmethod")[0]
        bare_quantizes = [
            line.strip()
            for line in body.splitlines()
            if ".quantize(Decimal(\"0.01\"))" in line
        ]
        assert not bare_quantizes, (
            f"bare (mode-less) summary quantizes survive: {bare_quantizes}"
        )
        # the payload site too (the F5 boxes' public string boundary)
        box_body = source.split("def get_f5_box_amounts")[1]
        assert (
            'payload[box] = str(value.quantize(Decimal("0.01")))'
            not in box_body
        ), "the F5 box payload quantize is mode-less (M-06)"
