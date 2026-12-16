"""P108/D+E — the F5 read surface's statutory notes.

R1-I-02 (de-minimis, re-verified 2026-12-06 against IRAS "Completing
GST Return"): net GST payable/refundable under S$5 is not collected
or refunded — and is not carried forward. The F5 read surface must
say so: ``net_gst_de_minimis`` on the detail serializer.

R1-M-02's minimum cut (the apportionment disclosure): businesses
making exempt supplies AND reverse charge in the same period are the
partially-exempt population — Box 7 requires input-tax apportionment,
which the platform does not model. The detail serializer surfaces a
``warnings`` list (pure instance arithmetic on box3/box14 — zero
extra queries, the query-budget doctrine).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.serializers import GSTReturnDetailSerializer

pytestmark = pytest.mark.django_db


def _return(test_organisation, **boxes) -> GSTReturn:
    """A COMPUTED return with the caller's box figures. The derived
    boxes (4/8's 18/20 pair) are recomputed from the caller's values so
    the DB CHECKs (chk_box4_total, chk_box8_net, chk_box18_net,
    chk_box20_total) hold at status COMPUTED."""
    defaults: dict = {
        "org_id": test_organisation.id,
        "period_start": date(2024, 1, 1),
        "period_end": date(2024, 1, 31),
        "filing_due_date": date(2024, 2, 29),
        "status": "COMPUTED",
        "box1_std_rated_supplies": Decimal("1000.00"),
        "box4_total_supplies": Decimal("1000.00"),
        "box6_output_tax": Decimal("90.00"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("90.00"),
        "box13_total_revenue": Decimal("1000.00"),
        # P227: the honest basis a REAL computed return carries (the
        # compute writes basis + variance together — the basis-unset
        # synthetic shape never occurs in production, and the P227
        # derived-OOS disclosure reads the identity GL − basis −
        # variance; the tie shape keeps the warnings quiet)
        "box13_document_basis": Decimal("1000.00"),
        "box18_net_gst_copy": Decimal("90.00"),
        "box20_total_tax": Decimal("90.00"),
    }
    defaults.update(boxes)
    # the derived identities (the DB CHECKs enforce them at COMPUTED):
    # box4 = 1+2+3, box6 = box8 + box7 (the caller's box8 is the point
    # of these tests — de-minimis values), box18 = box8, box20 = 18+19.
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


class TestDeMinimis:
    def test_a_small_payable_flags_de_minimis(self, test_organisation) -> None:
        row = _return(test_organisation, box8_net_gst=Decimal("4.99"))
        data = GSTReturnDetailSerializer(row).data
        assert data["net_gst_de_minimis"] is True

    def test_a_small_refundable_flags_de_minimis(self, test_organisation) -> None:
        row = _return(test_organisation, box8_net_gst=Decimal("-4.99"))
        data = GSTReturnDetailSerializer(row).data
        assert data["net_gst_de_minimis"] is True

    def test_the_boundary_at_five_dollars_is_not_de_minimis(self, test_organisation) -> None:
        """IRAS: 'less than $5' — the $5 boundary itself is collected."""
        row = _return(test_organisation, box8_net_gst=Decimal("5.00"))
        data = GSTReturnDetailSerializer(row).data
        assert data["net_gst_de_minimis"] is False

    def test_a_normal_net_gst_is_not_de_minimis(self, test_organisation) -> None:
        row = _return(test_organisation, box8_net_gst=Decimal("90.00"))
        data = GSTReturnDetailSerializer(row).data
        assert data["net_gst_de_minimis"] is False


class TestApportionmentWarning:
    def test_exempt_plus_reverse_charge_warns(self, test_organisation) -> None:
        """box3 (exempt supplies) and box14 (reverse charge) both
        nonzero — the partially-exempt population; the warning must
        name apportionment."""
        row = _return(
            test_organisation,
            box3_exempt_supplies=Decimal("500.00"),
            box4_total_supplies=Decimal("1500.00"),
            box14_reverse_charge_supplies=Decimal("1000.00"),
        )
        data = GSTReturnDetailSerializer(row).data
        warnings = " ".join(data["warnings"]).lower()
        assert "apportionment" in warnings

    def test_exempt_without_reverse_charge_is_quiet(self, test_organisation) -> None:
        row = _return(
            test_organisation,
            box3_exempt_supplies=Decimal("500.00"),
            box4_total_supplies=Decimal("1500.00"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["warnings"] == []

    def test_reverse_charge_without_exempt_is_quiet(self, test_organisation) -> None:
        row = _return(test_organisation, box14_reverse_charge_supplies=Decimal("1000.00"))
        data = GSTReturnDetailSerializer(row).data
        assert data["warnings"] == []

    def test_the_plain_return_is_quiet(self, test_organisation) -> None:
        row = _return(test_organisation)
        data = GSTReturnDetailSerializer(row).data
        assert data["warnings"] == []
        assert data["net_gst_de_minimis"] is False
