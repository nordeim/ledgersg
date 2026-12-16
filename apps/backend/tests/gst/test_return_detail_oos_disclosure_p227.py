"""P227 / Leg A — the box-13 out-of-scope disclosure gate (V8, this
session's own find): the return DETAIL read must carry the OOS
figure that explains a zero variance — the consumer-facing half of
the P226 LSG10-L03 close.

The finding (confirmed at source): ``box13_out_of_scope`` rides the
COMPUTE payload only. The stored ``gst.return`` row has no such
column and ``GSTReturnDetailSerializer`` exposes the basis + the
variance alone — a filer seeing GL 110 / basis 100 / variance 0.00
has no visibility into the 10.00 out-of-scope revenue that explained
it. The "disclosed reconciling item" was one layer short of the
consumer.

The fix: the detail read DERIVES the figure from stored values —
``box13_out_of_scope = box13 − box13_document_basis −
box13_gl_variance`` (the exact identity the Python compute wrote:
variance = GL − basis − OOS) — and the Box-13 review-note site names
it when non-zero. No schema change; the disclosure rides the
existing ``boxes`` payload.

P228 (W1) re-aim, in-step: the derivation was FALSE on legacy
pre-P183 rows (the v1.2.49 rung added the basis/variance pair as
DEFAULT 0 with no backfill — a legacy row derived its ENTIRE revenue
as out-of-scope, and the legacy/computed-pure-OS shapes are
stored-identical). The v1.2.71 rung STORES the compute's own OOS
figure (``gst."return".box13_out_of_scope``); this gate's fixtures
carry the stored field now (the same consumer assertions, the stored
truth), and the legacy false-positive class is pinned by the P228
gate (``tests/gst/test_oos_stored_disclosure_p228.py``).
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
    """A COMPUTED return with the caller's box figures (the p108
    shape — the derived identities hold at status COMPUTED)."""
    defaults: dict[str, Any] = {
        "org_id": test_organisation.id,
        "period_start": date(2024, 1, 1),
        "period_end": date(2024, 1, 31),
        "filing_due_date": date(2024, 2, 29),
        "status": "COMPUTED",
        "return_type": "F5",
        "box1_std_rated_supplies": Decimal("100.00"),
        "box4_total_supplies": Decimal("100.00"),
        "box6_output_tax": Decimal("9.00"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("9.00"),
        "box13_total_revenue": Decimal("110.00"),
        "box13_document_basis": Decimal("100.00"),
        "box13_gl_variance": Decimal("0.0000"),
        "box18_net_gst_copy": Decimal("9.00"),
        "box20_total_tax": Decimal("9.00"),
    }
    defaults.update(boxes)
    defaults["box4_total_supplies"] = (
        defaults.get("box1_std_rated_supplies", Decimal("0"))
        + defaults.get("box2_zero_rated_supplies", Decimal("0"))
        + defaults.get("box3_exempt_supplies", Decimal("0"))
    )
    defaults["box6_output_tax"] = defaults["box8_net_gst"] + defaults.get(
        "box7_input_tax_claimable", Decimal("0")
    )
    defaults["box18_net_gst_copy"] = defaults["box8_net_gst"]
    defaults["box20_total_tax"] = defaults["box18_net_gst_copy"] + defaults.get(
        "box19_deferred_import_gst", Decimal("0")
    )
    return GSTReturn.objects.create(**defaults)


class TestBox13OutOfScopeDisclosureP227:
    """V8: the derived disclosure reaches the API consumer."""

    def test_the_oos_figure_rides_the_boxes_payload(
        self, test_organisation: Organisation
    ) -> None:
        row = _return(
            test_organisation, box13_out_of_scope=Decimal("10.0000")
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "10.00", (
            "the OOS figure is the consumer-facing explanation of a "
            "zero variance — GL 110 − basis 100 − variance 0 = 10.00"
        )

    def test_the_review_note_names_the_oos_figure_when_nonzero(
        self, test_organisation: Organisation
    ) -> None:
        """The Box-13 warning line names the OOS reconciling item —
        the filer's explanation for a quiet variance."""
        row = _return(
            test_organisation, box13_out_of_scope=Decimal("10.0000")
        )
        data = GSTReturnDetailSerializer(row).data
        oos_notes = [
            w for w in data["warnings"] if "out-of-scope" in w.lower()
        ]
        assert oos_notes, (
            "a zero variance explained by out-of-scope revenue must "
            "carry its own disclosure line — the filer sees WHY the "
            f"variance is quiet (warnings: {data['warnings']})"
        )
        assert "10.00" in oos_notes[0]

    def test_a_zero_oos_shape_carries_no_oos_noise(
        self, test_organisation: Organisation
    ) -> None:
        """GL 100 / basis 100 / variance 0 with no OOS — the figure
        reads 0.00 and no OOS warning line appears."""
        row = _return(
            test_organisation,
            box13_total_revenue=Decimal("100.00"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "0.00"
        assert not [
            w for w in data["warnings"] if "out-of-scope" in w.lower()
        ]

    def test_an_unexplained_divergence_still_warns(
        self, test_organisation: Organisation
    ) -> None:
        """The P183 teeth: an UNEXPLAINED variance (GL 120 / basis
        100 / variance 20, OOS 0) still carries the reconciliation
        warning — the OOS disclosure never masks a real gap."""
        row = _return(
            test_organisation,
            box13_total_revenue=Decimal("120.00"),
            box13_gl_variance=Decimal("20.0000"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "0.00"
        assert any(
            "diverges" in w for w in data["warnings"]
        ), "the unexplained-divergence warning keeps its teeth"
