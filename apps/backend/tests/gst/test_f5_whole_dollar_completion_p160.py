"""P160 / Leg C — L-05's residual: the F5 whole-dollar completion + the
Box-4 filing derivation + the cross-box validators.

Audit 1's L-05: "Whole-dollar presentation covers Boxes
1/2/3/5/13/14/15/16/17/21 but IRAS: *only Boxes 6 and 7 carry cents;
'all other boxes' are whole dollars* (Boxes 9-12 omitted; Box 4 shown
to 2 dp though IRAS derives it from entered whole-dollar boxes). No
cross-box checks (15-17 ⊂ Box 1; 9 ⊂ Box 5; 10-12 ⊆ Box 7). Fix:
extend the set; compute Box 4 presentation as the sum of truncated
boxes; add cross-box validators on override."

Validated at source this session: P146/F-05 already added Box 4 to
``_WHOLE_DOLLAR_BOXES`` (the myTax auto-sum doctrine) — but Boxes
9-12 (the scheme/manual boxes) remain CENTED in the filing
presentation, Box 4 truncates its own 4dp figure rather than summing
the truncated 1+2+3, and the cross-box containment checks exist
nowhere.

The contract this file pins (RED first, then GREEN):

- **Boxes 9-12 join the whole-dollar set** (the static pin + the
  behavioural rows: cents drop toward zero, never round up; Boxes 6
  and 7 keep their exact cents).
- **Box 4's filing figure is the SUM of the truncated 1+2+3** (the
  myTax auto-sum identity — 999.99 + 0.99 + 0.00 presents the
  components as 999/0/0 → Box 4 filing = 999, never the truncated
  own-figure 1000).
- **The exact figures stay in ``boxes``** (the subledger truth is
  never degraded by the presentation).
- **The cross-box containment validators** ride the warnings
  envelope (the P135 doctrine — pure instance arithmetic, zero extra
  queries): Box 15/16/17 > Box 1, Box 9 > Box 5, Box 10/11/12 > Box 7
  each warn; the clean shape stays warning-free. WARNINGS, never
  refusals — the IRAS forms permit legitimate edge cases the filer
  must attest.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer

pytestmark = pytest.mark.django_db

SRC = Path(__file__).resolve().parents[2] / "apps" / "gst" / "serializers.py"


def _return(**boxes) -> GSTReturn:
    org = Organisation.objects.create(
        id=uuid4(),
        name="P160 Org",
        legal_name="P160 Org Pte Ltd",
        uen="T08LL0001A",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    defaults = {
        "box1_std_rated_supplies": Decimal("0"),
        "box2_zero_rated_supplies": Decimal("0"),
        "box3_exempt_supplies": Decimal("0"),
        "box4_total_supplies": Decimal("0"),
        "box5_total_taxable_purchases": Decimal("0"),
        "box6_output_tax": Decimal("0"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("0"),
        "box9_imports_under_schemes": Decimal("0"),
        "box10_tourist_refund": Decimal("0"),
        "box11_bad_debt_relief": Decimal("0"),
        "box12_pre_reg_input_tax": Decimal("0"),
        "box13_total_revenue": Decimal("0"),
        "box14_reverse_charge_supplies": Decimal("0"),
        "box15_electronic_marketplace": Decimal("0"),
        "box16_lvg_marketplace": Decimal("0"),
        "box17_lvg_own_supply": Decimal("0"),
        "box18_net_gst_copy": Decimal("0"),
        "box20_total_tax": Decimal("0"),
    }
    defaults.update(boxes)
    # the DB CHECK identities (chk_box4_total / chk_box8_net): the
    # derived boxes follow the components unless the caller sets them
    if "box4_total_supplies" not in boxes:
        defaults["box4_total_supplies"] = (
            defaults["box1_std_rated_supplies"]
            + defaults["box2_zero_rated_supplies"]
            + defaults["box3_exempt_supplies"]
        )
    if "box8_net_gst" not in boxes:
        defaults["box8_net_gst"] = (
            defaults["box6_output_tax"] - defaults["box7_input_tax_claimable"]
        )
    if "box18_net_gst_copy" not in boxes:
        defaults["box18_net_gst_copy"] = defaults["box8_net_gst"]
    if "box20_total_tax" not in boxes:
        defaults["box20_total_tax"] = defaults["box18_net_gst_copy"]
    if "box13_total_revenue" not in boxes:
        defaults["box13_total_revenue"] = defaults["box1_std_rated_supplies"]
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 1, 31) + timedelta(days=30),
        status="COMPUTED",
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        **defaults,
    )


class TestBoxes9To12JoinTheWholeDollarSet:
    def test_the_static_set_carries_boxes_9_to_12(self) -> None:
        src = SRC.read_text(encoding="utf-8")
        block = src.split("_WHOLE_DOLLAR_BOXES = frozenset(")[1].split("}")[0]
        for key in (
            "box9_imports_under_schemes",
            "box10_tourist_refund",
            "box11_bad_debt_relief",
            "box12_pre_reg_input_tax",
        ):
            assert key in block, (
                f"{key} joins the whole-dollar filing set (IRAS: only "
                "Boxes 6 and 7 carry cents)"
            )

    def test_box9_cents_drop_toward_zero(self) -> None:
        r = _return(box9_imports_under_schemes=Decimal("1234.5678"))
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box9_imports_under_schemes"] == "1234"

    def test_box10_11_12_present_whole_dollars(self) -> None:
        r = _return(
            box10_tourist_refund=Decimal("99.99"),
            box11_bad_debt_relief=Decimal("88.50"),
            box12_pre_reg_input_tax=Decimal("77.49"),
        )
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box10_tourist_refund"] == "99"
        assert amounts["box11_bad_debt_relief"] == "88"
        assert amounts["box12_pre_reg_input_tax"] == "77"

    def test_the_tax_boxes_keep_their_exact_figures(self) -> None:
        """Boxes 6 and 7 keep cents (the IRAS literal text's own pair)."""
        r = _return(
            box6_output_tax=Decimal("90.12"),
            box7_input_tax_claimable=Decimal("7.34"),
            box8_net_gst=Decimal("82.78"),
            box18_net_gst_copy=Decimal("82.78"),
            box20_total_tax=Decimal("82.78"),
        )
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box6_output_tax"] == "90.12"
        assert amounts["box7_input_tax_claimable"] == "7.34"


class TestBox4IsTheSumOfTruncatedComponents:
    def test_the_component_sum_not_the_own_figure(self) -> None:
        """1+2+3 = 999.99 + 0.99 + 0.00: the truncated components are
        999+0+0 → the Box-4 FILING figure is 999 (the myTax auto-sum),
        never the truncated own figure 1000."""
        r = _return(
            box1_std_rated_supplies=Decimal("999.99"),
            box2_zero_rated_supplies=Decimal("0.99"),
            box3_exempt_supplies=Decimal("0.00"),
            box4_total_supplies=Decimal("1000.98"),
        )
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box1_std_rated_supplies"] == "999"
        assert amounts["box2_zero_rated_supplies"] == "0"
        assert amounts["box3_exempt_supplies"] == "0"
        assert amounts["box4_total_supplies"] == "999", (
            "Box 4's filing figure is the sum of the truncated 1+2+3 "
            "(the myTax auto-sum identity)"
        )

    def test_a_whole_component_set_is_unchanged(self) -> None:
        """The identity shape: whole components sum to the same answer
        the own-figure truncation would give (no regression)."""
        r = _return(
            box1_std_rated_supplies=Decimal("1000"),
            box2_zero_rated_supplies=Decimal("200"),
            box3_exempt_supplies=Decimal("300"),
            box4_total_supplies=Decimal("1500"),
        )
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box4_total_supplies"] == "1500"

    def test_the_exact_boxes_figure_stays_in_boxes(self) -> None:
        """The subledger truth is never degraded by the presentation:
        the exact 4dp figures stay in `boxes` while `filing_amounts`
        presents the whole-dollar form (the CHECK identity's own
        box4 = 999.99 + 0.99 + 0.00)."""
        r = _return(
            box1_std_rated_supplies=Decimal("999.99"),
            box2_zero_rated_supplies=Decimal("0.99"),
            box4_total_supplies=Decimal("1000.98"),
        )
        boxes = GSTReturnDetailSerializer(r).data["boxes"]
        assert boxes["box1_std_rated_supplies"] == "999.99"
        assert boxes["box4_total_supplies"] == "1000.98"
        amounts = GSTReturnDetailSerializer(r).data["filing_amounts"]
        assert amounts["box4_total_supplies"] == "999"


class TestTheCrossBoxValidators:
    """The additive containment warnings on the envelope — the P135
    doctrine (pure instance arithmetic, zero extra queries), never a
    refusal: the IRAS forms permit legitimate edge cases the filer
    must attest."""

    def _warnings(self, **boxes) -> list[str]:
        r = _return(**boxes)
        return list(GSTReturnDetailSerializer(r).data["warnings"])

    def test_box15_above_box1_warns(self) -> None:
        warnings = self._warnings(
            box1_std_rated_supplies=Decimal("1000"),
            box15_electronic_marketplace=Decimal("1500"),
        )
        assert any("15" in w for w in warnings), (
            f"the Box-15 containment warning rides the envelope: {warnings}"
        )

    def test_box9_above_box5_warns(self) -> None:
        warnings = self._warnings(
            box5_total_taxable_purchases=Decimal("500"),
            box9_imports_under_schemes=Decimal("600"),
        )
        assert any("9" in w for w in warnings), (
            f"the Box-9 containment warning rides the envelope: {warnings}"
        )

    def test_box10_above_box7_warns(self) -> None:
        warnings = self._warnings(
            box7_input_tax_claimable=Decimal("30"),
            box10_tourist_refund=Decimal("40"),
        )
        assert any("10" in w for w in warnings), (
            f"the Box-10 containment warning rides the envelope: {warnings}"
        )

    def test_box11_and_12_above_box7_warn(self) -> None:
        warnings = self._warnings(
            box7_input_tax_claimable=Decimal("30"),
            box11_bad_debt_relief=Decimal("35"),
            box12_pre_reg_input_tax=Decimal("40"),
        )
        assert any("11" in w for w in warnings)
        assert any("12" in w for w in warnings)

    def test_the_clean_shape_stays_warning_free(self) -> None:
        """Containment satisfied everywhere → no cross-box entries
        (the zero-warning pin — the P124 design doctrine)."""
        warnings = self._warnings(
            box1_std_rated_supplies=Decimal("1000"),
            box5_total_taxable_purchases=Decimal("500"),
            box7_input_tax_claimable=Decimal("70"),
            box9_imports_under_schemes=Decimal("100"),
            box10_tourist_refund=Decimal("10"),
            box11_bad_debt_relief=Decimal("20"),
            box12_pre_reg_input_tax=Decimal("30"),
            box15_electronic_marketplace=Decimal("100"),
            box16_lvg_marketplace=Decimal("50"),
            box17_lvg_own_supply=Decimal("20"),
        )
        assert not any(
            "exceed" in w.lower() and "box" in w.lower() for w in warnings
        ), f"the clean containment stays quiet: {warnings}"

    def test_equality_does_not_warn(self) -> None:
        """A component EQUAL to its container is the boundary shape —
        containment is satisfied at equality (never warn)."""
        warnings = self._warnings(
            box1_std_rated_supplies=Decimal("1000"),
            box15_electronic_marketplace=Decimal("1000"),
            box5_total_taxable_purchases=Decimal("500"),
            box9_imports_under_schemes=Decimal("500"),
        )
        assert not any("15" in w for w in warnings)
        assert not any("9" in w for w in warnings)
