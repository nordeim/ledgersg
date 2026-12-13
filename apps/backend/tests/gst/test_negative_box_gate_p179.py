"""P179 / Leg F (audit report 2's H-01 — the negative-box gate is
over-broad; the IRAS premise re-verified from the official page this
session):

The IRAS "Completing GST returns (F5/F8)" guidance says: "If a credit
note or reversal results in a negative amount, enter a minus (-) sign
before the figure. However, negative amounts are not allowed in Box 13
(Revenue)." The P146 premise ("IRAS does not accept negative values on
the F5 — the excess credit is carried forward, never filed negative")
was WRONG: it refuses every negative VALUE box, so a valid
credit-note-heavy period cannot be filed as computed — operators are
forced to misstate the statutory period.

The P179 doctrine: the hard refusal narrows to **Box 13 alone** (the
IRAS single exception — already pinned at the DB layer by the P178
v1.2.51 ``chk_box13_nonnegative`` rung); every other box may carry a
negative amount (the minus-sign allowance, with the credit-note
evidence the override trail already captures). The compute path stays
truthful — this is the FILING boundary only.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

RETURN_SERVICE_PATH = "apps/gst/services/return_service.py"

pytestmark = pytest.mark.django_db


def _base_return(
    org,
    *,
    status: str,
    box1: str = "1000.00",
    box13: str = "1000.00",
    box6: str = "90.00",
    month: int = 6,
) -> GSTReturn:
    """A computed/reviewed return whose box set satisfies the
    derived-total CHECKs for whatever signs the caller passes (the
    month varies so several rows can coexist for one org)."""
    box1 = Decimal(box1)
    box2 = Decimal("0")
    box3 = Decimal("0")
    box4 = box1 + box2 + box3
    box6 = Decimal(box6)
    box7 = Decimal("0")
    box8 = box6 - box7
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, month, 1),
        period_end=date(2024, month, 28),
        filing_due_date=date(2024, month, 28) + timedelta(days=30),
        status=status,
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        box1_std_rated_supplies=box1,
        box2_zero_rated_supplies=box2,
        box3_exempt_supplies=box3,
        box4_total_supplies=box4,
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=box6,
        box7_input_tax_claimable=box7,
        box8_net_gst=box8,
        box13_total_revenue=Decimal(box13),
        box18_net_gst_copy=box8,
        box20_total_tax=box8,
    )


class TestNegativeBoxesFileP179:
    def test_a_negative_box1_computed_position_files(self, test_organisation, test_user) -> None:
        """A credit-note-heavy period whose Box 1 nets negative FILES —
        the IRAS minus-sign allowance (RED at base: the P146 gate
        refuses every negative value box)."""
        ret = _base_return(
            test_organisation, status="COMPUTED", box1="-1000.00", box13="0.00"
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED", (
            "a negative Box 1 (credit notes exceed the period's "
            "standard-rated supplies) files per the IRAS minus-sign rule"
        )

    def test_negative_boxes_2_3_5_file(self, test_organisation, test_user) -> None:
        """The other supply/purchase boxes: each negative member files
        (the parameterised form of the same rule)."""
        for index, (box, value) in enumerate(
            (
                ("box2", "-200.00"),
                ("box3", "-50.00"),
                ("box5", "-80.00"),
            )
        ):
            ret = _base_return(
                test_organisation, status="COMPUTED", month=6 + index
            )
            setattr(ret, box, Decimal(value))
            if box == "box2":
                ret.box4_total_supplies = (
                    ret.box1_std_rated_supplies
                    + ret.box2_zero_rated_supplies
                    + ret.box3_exempt_supplies
                )
            filed = GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
            assert filed.status == "FILED", f"{box} must file (the minus-sign rule)"

    def test_a_negative_box13_still_refuses_at_the_boundary(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Box 13 is the IRAS single exception — the negative revenue
        still refuses (the P178 DB rung chk_box13_nonnegative and the
        service gate agree)."""
        ret = _base_return(
            test_organisation, status="COMPUTED", box13="-1000.00"
        )
        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert err.value.code == "negative_box_value"
        assert "box13_total_revenue" in str(err.value)

    def test_a_negative_box13_override_still_refuses_at_entry(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The entry gate's Box-13 half: a negative Box-13 override is
        refused at ENTRY (the REVIEWED gate already passed)."""
        ret = _base_return(test_organisation, status="REVIEWED")
        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
                boxes={"box13_total_revenue": "-5.00"},
                override_reason="credit notes exceed the quarter's supplies",
            )
        assert err.value.code == "negative_box_value"

    def test_a_negative_box1_override_is_accepted_at_entry(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The entry gate's minus-sign half: a negative Box-1 override
        lands (with the evidence trail) and files."""
        ret = _base_return(test_organisation, status="REVIEWED")
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
            boxes={"box1_std_rated_supplies": "-100.00"},
            override_reason="credit notes exceed the period's supplies",
        )
        assert filed.status == "FILED"
        assert filed.box1_std_rated_supplies == Decimal("-100.00")
        assert filed.box4_total_supplies == Decimal("-100.00"), (
            "the derived identity follows the override"
        )

    def test_the_gate_source_pins_the_box13_only_set(self) -> None:
        """The static shape: the negative rule rides a Box-13-only set
        (NON_NEGATIVE_BOX_FIELDS), never the old every-value-box set."""
        from pathlib import Path

        source = Path(RETURN_SERVICE_PATH).read_text(encoding="utf-8")
        assert "NON_NEGATIVE_BOX_FIELDS" in source, (
            "the Box-13-only set (the IRAS single exception) exists"
        )
        assert 'NON_NEGATIVE_BOX_FIELDS = frozenset({"box13_total_revenue"})' in source
        # the old every-value-box set is gone from the gate's rule
        body = source.split("def file_return")[1].split("\n    def ")[0]
        assert "FILING_VALUE_BOX_FIELDS" not in body, (
            "the negative rule no longer rides the every-value-box set (H-01)"
        )
