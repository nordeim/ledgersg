"""P146 / Leg D — the negative-box filing gate (audit report _3's F-04,
the deferred audit 1's M-08 code half).

The finding (confirmed at source): nothing clamps or rejects negative
Box-13 (and Boxes 1/2/3/5) values — the credit-note sign application
(``calculation_service.py:227, :286-294``) drives a value box negative
on a credit-note-heavy quarter, the file-time override validates only
finite + allow-listed (``return_service.py:612-631``), and no gate in
``file_return`` checks box signs. IRAS does not accept negative values
on the F5 — the excess credit is carried forward, never filed negative.

The P146 doctrine (the plan's registered decision): the gate lands at
the STATUTORY BOUNDARY (filing), never at compute — compute stays
truthful (the working panel shows the negative; the filer sees the
real position). The tax boxes (Box 6 output tax, Box 7 input tax) are
EXEMPT — output tax can legitimately net negative under the s26
credit provisions; the VALUE boxes (supply/revenue/relief) are gated.
The DB CHECK + the GL-account sourcing ride the next schema rung.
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
    def test_the_negative_computed_box_is_refused(self, test_organisation, test_user):
        """A credit-note-heavy quarter (negative Box 13, computed and
        stored truthfully) is refused at the statutory boundary — the
        typed refusal names the box and the carry-forward remedy."""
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
        assert "carry" in str(err.value).lower(), "the remedy is stated"

    def test_the_negative_override_is_refused_at_entry(self, test_organisation, test_user):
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

    def test_the_zero_regression_pin_still_files(self, test_organisation, test_user):
        """The clean positive filing is untouched by the gate."""
        ret = _base_return(test_organisation, status="COMPUTED")
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_the_negative_tax_box_is_exempt(self, test_organisation, test_user):
        """The tax boxes stay exempt — output tax can legitimately net
        negative under the s26 credit provisions (the carry-forward
        case belongs to the VALUE boxes alone)."""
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
            "only the value boxes are gated"
        )

    def test_the_gate_source_shape(self):
        """The static gate: the value-box set exists and the refusal is
        the typed negative_box_value inside file_return."""
        source = RETURN_SERVICE.read_text(encoding="utf-8")
        assert "FILING_VALUE_BOX_FIELDS" in source, (
            "the value-box set (the OVERRIDABLE set minus the tax boxes)"
        )
        body = source.split("def file_return")[1].split("\n    def ")[0]
        assert 'code="negative_box_value"' in body, (
            "the typed refusal rides the filing path"
        )
        set_def = source.split("FILING_VALUE_BOX_FIELDS = ")[1].split("\n)")[0]
        assert 'field not in ("box6_output_tax", "box7_input_tax_claimable")' in set_def, (
            "the tax boxes are excluded from the gated set (the comprehension)"
        )
