"""P146 / Leg E — the whole-dollar filing surface's completion (audit
report _3's F-05 + F-14, the deferred audit 1's L-04's two gaps).

The finding (confirmed at source): ``filing_amounts`` truncates the
value boxes to whole dollars (P99/A11) but (a) Box 4 — a VALUE box —
is missing from ``_WHOLE_DOLLAR_BOXES`` (``gst/serializers.py:292-305``),
so the myTax transcription surface shows Box 4 in cents next to
truncated components, and (b) the frontend never consumes it — the
filer-facing panel renders the raw cents (``reports-client.tsx:1000``).
Plus F-14: ``get_net_gst`` emits the raw 4dp with no quantize
(``:210-212``), inconsistent with every other money surface.

This suite pins the BACKEND half (the Box-4 truncation + the 2dp list
quantize); the frontend wiring rides the reports-page vitest re-pin.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer, GSTReturnListSerializer

pytestmark = pytest.mark.django_db


def _return(*, box4: str = "1000.9900", box6: str = "90.1234") -> GSTReturn:
    org = Organisation.objects.create(
        id=uuid4(),
        name="P146 Org",
        legal_name="P146 Org Pte Ltd",
        uen="T08LL0001A",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 1, 31) + timedelta(days=30),
        status="COMPUTED",
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.9900"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal(box4),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal(box6),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal(box6),
        box13_total_revenue=Decimal("1000.9900"),
        box18_net_gst_copy=Decimal(box6),
        box20_total_tax=Decimal(box6),
    )


class TestFilingAmountsBox4P146:
    def test_box4_joins_the_whole_dollar_set(self) -> None:
        """Box 4 (total supplies — a VALUE box, auto-summed by myTax
        from Boxes 1+2+3) truncates with its components, never presents
        cents beside truncated figures."""
        data = GSTReturnDetailSerializer(_return()).data
        assert data["filing_amounts"]["box4_total_supplies"] == "1000", (
            "the whole-dollar truncation (cents dropped toward zero — "
            "audit report _3's F-05: Box 4 was the missing value box)"
        )
        assert data["filing_amounts"]["box1_std_rated_supplies"] == "1000"
        assert data["filing_amounts"]["box13_total_revenue"] == "1000"

    def test_the_tax_boxes_keep_their_exact_figures(self) -> None:
        """The tax boxes are untouched by the truncation (the IRAS F7
        concession covers the VALUE boxes alone)."""
        data = GSTReturnDetailSerializer(_return()).data
        assert data["filing_amounts"]["box6_output_tax"] == "90.12"


class TestListNetGstQuantizeP146:
    def test_the_list_surface_quantizes_to_2dp(self) -> None:
        """F-14: the list's net GST emits 2dp like every other money
        surface (the raw 4dp leak)."""
        data = GSTReturnListSerializer(_return()).data
        assert data["net_gst"] == "90.12", (
            "the 2dp quantize (HALF_UP at the presentation seam) — never "
            "the raw 4dp storage figure"
        )
