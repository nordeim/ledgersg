"""P146 / Leg D — the negative-box filing gate (audit report _3's F-04,
the deferred audit 1's M-08 code half) — **re-pinned at P179 (audit
report 2's H-01, the IRAS primary-source re-verification)**.

The finding (confirmed at source): nothing clamps or rejects negative
Box-13 values — the credit-note sign application drives a value box
negative on a credit-note-heavy quarter, and no gate in
``file_return`` checked box signs.

The P146 premise — "IRAS does not accept negative values on the F5 —
the excess credit is carried forward, never filed negative" — was
WRONG: the official IRAS "Completing GST returns (F5/F8)" guidance
(re-verified at P179) says: "If a credit note or reversal results in
a negative amount, enter a minus (-) sign before the figure.
However, negative amounts are not allowed in Box 13 (Revenue)."

The P179 doctrine (the module's surviving rows + the P179 companion
suite ``test_negative_box_gate_p179.py``): the hard refusal narrows to
**Box 13 alone** (the IRAS single exception — the v1.2.51
``chk_box13_nonnegative`` DB rung's exact boundary); every other box
carries the minus-sign allowance. Compute stays truthful (the working
panel shows the negative; the filer sees the real position).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

RETURN_SERVICE = Path("apps/gst/services/return_service.py")

pytestmark = pytest.mark.django_db


def _base_return(org, *, status: str, box13: str = "1000.00", box6: str = "90.00") -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 1, 31) + timedelta(days=30),
        status=status,
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal(box6),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal(box6),
        box13_total_revenue=Decimal(box13),
        box18_net_gst_copy=Decimal(box6),
        box20_total_tax=Decimal(box6),
    )


class TestNegativeBoxGateP146:
    def test_the_negative_computed_box_is_refused(self, test_organisation, test_user) -> None:
        """A credit-note-heavy quarter (negative Box 13, computed and
        stored truthfully) is refused at the statutory boundary — the
        typed refusal names the box (P179 re-pin: Box 13 is the IRAS
        single exception; the remedy is the P&L restatement, not the
        carry)."""
        ret = _base_return(test_organisation, status="COMPUTED", box13="-1000.00")
        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert err.value.code == "negative_box_value", (
            "the typed negative-box refusal (audit report _3's F-04)"
        )
        assert "box13_total_revenue" in str(err.value), "the box is named"
        assert "box 13" in str(err.value).lower(), (
            "the P179 re-pin: the refusal names the IRAS single exception"
        )

    def test_the_negative_override_is_refused_at_entry(self, test_organisation, test_user) -> None:
        """A negative file-time override on a value box is refused at
        ENTRY (the REVIEWED gate already passed) — the filer learns at
        the override, not at the submit."""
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

    def test_the_zero_regression_pin_still_files(self, test_organisation, test_user) -> None:
        """The clean positive filing is untouched by the gate."""
        ret = _base_return(test_organisation, status="COMPUTED")
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_the_negative_tax_box_is_exempt(self, test_organisation, test_user) -> None:
        """The tax boxes stay fileable negative — output tax can
        legitimately net negative under the s26 credit provisions
        (P179: with the Box-13-only rule this row is the general
        minus-sign allowance's own precedent)."""
        ret = _base_return(
            test_organisation, status="COMPUTED", box6="-90.00", box13="1000.00"
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED", (
            "a net-negative OUTPUT TAX box files (the s26 credit shape) — "
            "only Box 13 is gated"
        )

    def test_the_gate_source_shape(self) -> None:
        """The static gate (P179 re-pin): the Box-13-only set exists and
        the refusal is the typed negative_box_value inside
        file_return."""
        source = RETURN_SERVICE.read_text(encoding="utf-8")
        assert "NON_NEGATIVE_BOX_FIELDS" in source, (
            "the Box-13-only set (the IRAS single exception — audit 2's H-01)"
        )
        body = source.split("def file_return")[1].split("\n    def ")[0]
        assert 'code="negative_box_value"' in body, (
            "the typed refusal rides the filing path"
        )
        assert (
            'NON_NEGATIVE_BOX_FIELDS = frozenset({"box13_total_revenue"})'
            in source
        ), "the set's single member is Box 13"
