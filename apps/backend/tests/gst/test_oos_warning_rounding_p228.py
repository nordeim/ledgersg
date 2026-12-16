"""P228 / Leg A — the OOS warning-line rounding gate (W4): the
review-note's out-of-scope figure must round HALF_UP like every
other money surface (the p187 doctrine).

The finding (confirmed at source): the P227 warning line renders the
OOS figure with ``f"{oos:.2f}"`` (the decimal-context default =
ROUND_HALF_EVEN) while the apportionment block quantizes
``ROUND_HALF_UP`` — the two consumer surfaces can disagree on the
last cent (``Decimal("10.1250")`` → "10.12" vs "10.13"), drifting
from the repo's own p187 money doctrine the corpus pins.

The fix: the warning quantizes HALF_UP (the p187 population re-pins
in-step, its own instruction).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from apps.core.models import GSTReturn
from apps.gst.serializers import GSTReturnDetailSerializer

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


# P235: the typed shape (the tests-tree mypy slice)
def _return(test_organisation: Organisation, **boxes: Decimal) -> GSTReturn:
    defaults: dict[str, Any] = {
        "org_id": test_organisation.id,
        "period_start": date(2024, 1, 1),
        "period_end": date(2024, 1, 31),
        "filing_due_date": date(2024, 2, 29),
        "status": "COMPUTED",
        "return_type": "F5",
        "box1_std_rated_supplies": Decimal("100.00"),
        "box6_output_tax": Decimal("9.00"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("9.00"),
        "box13_total_revenue": Decimal("110.1250"),
        "box13_document_basis": Decimal("100.0000"),
        "box13_gl_variance": Decimal("0.0000"),
        "box18_net_gst_copy": Decimal("9.00"),
    }
    defaults.update(boxes)
    defaults["box4_total_supplies"] = (
        defaults.get("box1_std_rated_supplies", Decimal("0"))
        + defaults.get("box2_zero_rated_supplies", Decimal("0"))
        + defaults.get("box3_exempt_supplies", Decimal("0"))
    )
    defaults["box6_output_tax"] = defaults["box8_net_gst"] + defaults["box7_input_tax_claimable"]
    defaults["box20_total_tax"] = defaults["box18_net_gst_copy"]
    return GSTReturn.objects.create(**defaults)


class TestOosWarningRoundingP228:
    """W4: the x.xx50 shape rounds HALF_UP at BOTH consumer surfaces."""

    def test_the_warning_line_rounds_half_up(
        self, test_organisation: Organisation
    ) -> None:
        """THE W4 ROW: a stored OOS of 10.1250 renders "10.13" in the
        review-note warning (the f-string's HALF_EVEN gave "10.12" —
        the last-cent disagreement with the apportionment block)."""
        row = _return(
            test_organisation,
            box13_total_revenue=Decimal("110.1250"),
            box13_document_basis=Decimal("100.0000"),
            box13_gl_variance=Decimal("0.0000"),
            box13_out_of_scope=Decimal("10.1250"),
        )
        data = GSTReturnDetailSerializer(row).data
        oos_notes = [w for w in data["warnings"] if "out-of-scope" in w.lower()]
        assert oos_notes, "the OOS warning line must fire on a non-zero OOS"
        assert "10.13" in oos_notes[0], (
            f"the warning must round HALF_UP (10.1250 → 10.13, the p187 "
            f"money doctrine), got: {oos_notes[0]}"
        )
        assert "10.12" not in oos_notes[0], (
            "the HALF_EVEN figure leaked — the two consumer surfaces disagree on the last cent"
        )

    def test_the_apportionment_field_agrees(
        self, test_organisation: Organisation
    ) -> None:
        """The companion surface: the apportionment field renders the
        same HALF_UP figure — the two surfaces never disagree."""
        row = _return(
            test_organisation,
            box13_out_of_scope=Decimal("10.1250"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "10.13"
