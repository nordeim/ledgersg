"""P275 Wave E — the F7 request-lifetime display honesty (R8 §5.1's
named residual, ``docs/REMEDIATION_PLAN_2026-12-20_P275.md`` §1 E).

**The finding (R8, reasoned at the P273 tree, still true at P274):**
``file_return`` enforces ``_f7_correction_window_close(period_end)``
(P267) — an F7 whose five-year window closed cannot be FILED — but the
REQUESTED F7 row's ``filing_due_date`` (the 14-day request lifetime)
can still DISPLAY past the horizon if the request landed shortly
before expiry. The deadlines read shows a filing date that reads as
still-fileable while the file seam refuses it. The honest fix: the
serialized F7 row gains the ADDITIVE ``f7_window_closed`` disclosure
(computed from the same helper the file/amend/request seams enforce —
one policy, every surface).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn

pytestmark = pytest.mark.django_db


def _f7(
    org: Any,
    *,
    period_end: date,
    requested_at: date,
) -> GSTReturn:
    """An F7 REQUESTED just before its window closes — the 14-day
    request lifetime extends the displayed filing_due_date PAST the
    five-year horizon."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F7",
        period_start=period_end - timedelta(days=30),
        period_end=period_end,
        # the 14-day request lifetime (the displayed date)
        filing_due_date=requested_at + timedelta(days=14),
        status="REVIEWED",
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box13_total_revenue=Decimal("0"),
    )


class TestTheF7DisplayHonesty:
    def test_e1_a_closed_window_f7_row_discloses_it(
        self, test_organisation: Any, auth_client: Any
    ) -> None:
        """A period ending 2020-12-31 (window closes 2025-12-31)
        requested 2025-12-28 displays filing_due_date 2026-01-11 —
        the deadlines row must carry ``f7_window_closed: true``."""
        from django.utils import timezone as dj_tz

        today = dj_tz.localdate()
        _f7(
            test_organisation,
            period_end=today.replace(year=today.year - 6),
            requested_at=today - timedelta(days=7),
        )
        resp = auth_client.get(
            f"/api/v1/{test_organisation.id}/gst/returns/deadlines/?days=4000"
        )
        assert resp.status_code == 200, resp.content[:200]
        results = resp.json()["results"]
        f7_rows = [r for r in results if r["return_type"] == "F7"]
        assert f7_rows, "the F7 row is in the deadlines window"
        assert f7_rows[0]["f7_window_closed"] is True

    def test_e2_an_open_window_f7_row_stays_quiet(
        self, test_organisation: Any, auth_client: Any
    ) -> None:
        """A recent F7 request (the window open for years) carries the
        additive member as false — never a silent absence of the key."""
        _f7(
            test_organisation,
            period_end=date(2026, 11, 30),
            requested_at=date(2026, 12, 18),
        )
        resp = auth_client.get(
            f"/api/v1/{test_organisation.id}/gst/returns/deadlines/?days=60"
        )
        assert resp.status_code == 200, resp.content[:200]
        f7_rows = [r for r in resp.json()["results"] if r["return_type"] == "F7"]
        assert f7_rows, "the F7 row is in the window"
        assert f7_rows[0]["f7_window_closed"] is False

    def test_e3_an_f5_row_never_carries_the_disclosure(
        self, test_organisation: Any, auth_client: Any
    ) -> None:
        """The F5 family (the statutory cadence) has no correction-
        window gate — the member is present but always false (the
        additive-contract doctrine: every row of the deadlines read
        carries the same shape)."""
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 11, 1),
            period_end=date(2026, 11, 30),
            filing_due_date=date(2026, 12, 31),
            status="REVIEWED",
            box1_std_rated_supplies=Decimal("0"),
            box2_zero_rated_supplies=Decimal("0"),
            box3_exempt_supplies=Decimal("0"),
            box4_total_supplies=Decimal("0"),
            box5_total_taxable_purchases=Decimal("0"),
            box6_output_tax=Decimal("0"),
            box7_input_tax_claimable=Decimal("0"),
            box8_net_gst=Decimal("0"),
            box13_total_revenue=Decimal("0"),
        )
        resp = auth_client.get(
            f"/api/v1/{test_organisation.id}/gst/returns/deadlines/?days=60"
        )
        assert resp.status_code == 200, resp.content[:200]
        f5_rows = [r for r in resp.json()["results"] if r["return_type"] == "F5"]
        assert f5_rows
        assert f5_rows[0]["f7_window_closed"] is False
