"""P201 (audits 2026-12-12_3 N-2 / _5 R5-L2 / _7 R3-N2) — the negative
GST rate's typed refusal: a rate below zero never silently computes a
zero GST figure.

The audits' measured truth: ``calculate_line_gst``'s branch
``if rate and rate > 0: … else: gst_amount = 0.00`` made a NEGATIVE
rate indistinguishable from a zero-rated one on every line, document
total, journal posting and F5 box downstream — a data-entry fault
(minus-sign slips, a mis-seeded tax-code row) surfaced nowhere.

The contract: ``rate < 0`` answers the typed ``gst_rate_negative``
refusal at the calculation seam; ``rate == 0`` stays the honest
zero-rated shape (the BCRS/zero-rated doctrine unchanged); positive
rates compute exactly as before (the P13/B-2 rounding-quantum pins
hold).
"""

from decimal import Decimal

import pytest

from apps.gst.services import GSTCalculationService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


class TestNegativeRateRefusalP201:
    def test_a_negative_rate_answers_the_typed_refusal(self) -> None:
        """RED for R3-N2: the pre-fix branch fell through to the zero
        arm — gst_amount = 0.00, no signal anywhere."""
        with pytest.raises(ValidationError) as raised:
            GSTCalculationService.calculate_line_gst(
                amount=Decimal("100.00"), rate=Decimal("-0.09")
            )
        assert raised.value.code == "gst_rate_negative"

    def test_a_negative_zero_rate_edge_is_refused_too(self) -> None:
        """The boundary honesty: -0.0001 is a negative rate, not a
        zero-rated line."""
        with pytest.raises(ValidationError) as raised:
            GSTCalculationService.calculate_line_gst(
                amount=Decimal("100.00"), rate=Decimal("-0.0001")
            )
        assert raised.value.code == "gst_rate_negative"

    def test_zero_rate_stays_the_honest_zero_rated_shape(self) -> None:
        result = GSTCalculationService.calculate_line_gst(
            amount=Decimal("100.00"), rate=Decimal("0")
        )
        assert result["gst_amount"] == Decimal("0.00")
        assert result["total_amount"] == Decimal("100.00")

    def test_a_positive_rate_computes_unchanged(self) -> None:
        """The P13/B-2 pin: the cent-level quantum rounding survives
        the new gate untouched."""
        result = GSTCalculationService.calculate_line_gst(
            amount=Decimal("100.05"), rate=Decimal("0.09")
        )
        assert result["gst_amount"] == Decimal("9.00")
        assert result["total_amount"] == Decimal("109.05")

    def test_the_bcrs_exempt_shape_is_untouched(self) -> None:
        """The BCRS deposit doctrine stays: exempt before any rate
        branch is consulted."""
        result = GSTCalculationService.calculate_line_gst(
            amount=Decimal("100.00"), rate=Decimal("-0.09"),
            is_bcrs_deposit=True,
        )
        assert result["is_bcrs_exempt"] is True
        assert result["gst_amount"] == Decimal("0.00")
