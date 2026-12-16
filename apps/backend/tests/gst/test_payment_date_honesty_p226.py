"""P226 (LSG10-L02, the 2026-12-16 report 2) — the payment-date
honesty gate: the settlement evidence must render the DATE the
operator declared, never the UTC instant it was stamped as.

The finding (report 2 reproduced it LIVE): a payment declared for
``2026-12-10`` read back as ``payment.paid_at =
"2026-12-09T16:00:00+00:00"`` (midnight SGT re-serialised as the UTC
instant of the PREVIOUS day) and the already-recorded refusal message
printed ``2026-12-09`` — two surfaces off by one day against the
operator's own declaration. The top-level ``paid_at`` (the DRF
DateTimeField render) answered ``2026-12-10T00:00:00+08:00`` —
correct; only the nested ``get_payment`` surface (the raw
``isoformat()`` of the UTC-stored stamp) and the message lied.

The fix: ``get_payment`` renders the org-zone DATE
(``timezone.localtime(...).date().isoformat()`` — the declared
``payment_date`` carried home verbatim); the already-recorded message
formats the localtime date. The top-level DateTimeField surface keeps
its timestamp shape (the API contract).

The rows: the nested payment surface renders the declared date (RED:
the unfixed surface renders the UTC instant) · the already-recorded
message names the same date · the top-level surface keeps the
+08:00 timestamp contract.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.serializers import GSTReturnDetailSerializer
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_return(test_organisation: Organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p149 substrate shape)."""
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


class TestPaymentDateHonestyP226:
    def test_the_nested_payment_surface_renders_the_declared_date(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """The audit's own repro: a payment declared for 2026-12-10
        must read back ``paid_at: "2026-12-10"`` on the nested payment
        surface — never the UTC instant of the previous day. (RED on
        the unfixed tree: ``2026-12-09T16:00:00+00:00``.)"""
        GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 12, 10),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P226",
        )
        filed_return.refresh_from_db()
        payload = GSTReturnDetailSerializer(filed_return).data
        nested = payload["payment"]
        assert nested["paid_at"] == "2026-12-10", (
            f"the nested surface must render the declared DATE, got "
            f"{nested['paid_at']!r} (the UTC-instant off-by-one the "
            "audit reproduced live)"
        )

    def test_the_already_recorded_message_names_the_declared_date(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """The refusal message must print the org-zone date of the
        recorded payment (2026-12-10), never the UTC date
        (2026-12-09)."""
        GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 12, 10),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P226",
        )
        with pytest.raises(ValidationError) as exc_info:
            GSTReturnService.pay_return(
                org_id=filed_return.org_id,
                return_id=filed_return.id,
                actor_id=test_user.id,
                payment_date=date(2026, 12, 11),
                payment_amount=Decimal("900.00"),
                payment_reference="GIRO-P226-B",
            )
        message = str(exc_info.value)
        assert "2026-12-10" in message, (
            f"the message must name the recorded payment's org-zone "
            f"date 2026-12-10, got: {message}"
        )
        assert "2026-12-09" not in message, (
            "the UTC-instant date must not appear in the message"
        )

    def test_the_top_level_surface_keeps_the_timestamp_contract(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """The top-level ``paid_at`` keeps its aware-timestamp shape
        (the DRF render — ``+08:00`` midnight SGT), the API contract
        the audit itself read correctly."""
        GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 12, 10),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P226",
        )
        filed_return.refresh_from_db()
        payload = GSTReturnDetailSerializer(filed_return).data
        top_level = str(payload["paid_at"])
        assert top_level.startswith("2026-12-10T00:00:00"), (
            f"the top-level surface keeps the SGT-midnight timestamp, "
            f"got {top_level!r}"
        )
        assert timezone.localtime(filed_return.paid_at).date() == date(
            2026, 12, 10
        )
