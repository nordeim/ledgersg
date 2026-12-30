"""P333 / Wave E2 — a date-expired F7 request computes/reviews nowhere.

``file_return`` refuses an F7 past its ``filing_due_date`` with the typed
``f7_request_expired`` (IRAS deletes an F7 request not submitted within
14 days), but ``generate_f5`` and ``review_return`` carried no such gate:
an expired request (still DRAFT/COMPUTED/REVIEWED, not yet tombstoned)
could be computed and reviewed — the operator walked the whole workflow
only to meet the refusal at the file seam. The fix shares ONE predicate
across the three seams (the compute and review seams refuse with the same
typed code); the non-expired F7 path is unchanged.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db

_BOXES = {
    "box1_std_rated_supplies": Decimal("0"),
    "box2_zero_rated_supplies": Decimal("0"),
    "box3_exempt_supplies": Decimal("0"),
    "box4_total_supplies": Decimal("0"),
    "box5_total_taxable_purchases": Decimal("0"),
    "box6_output_tax": Decimal("0"),
    "box7_input_tax_claimable": Decimal("0"),
    "box8_net_gst": Decimal("0"),
}


def _filed_f5(org: Organisation, period_end: date) -> GSTReturn:
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F5",
        period_start=period_end - timedelta(days=29),
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=28),
        status="FILED",
        filed_at=timezone.now(),
        filing_declaration={"amendments": []},
        **_BOXES,
    )


def _f7(org: Organisation, source: GSTReturn, *, due: date, status: str) -> GSTReturn:
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F7",
        period_start=source.period_start,
        period_end=source.period_end,
        filing_due_date=due,
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        source_return_id=source.id,
        **_BOXES,
    )


class TestADateExpiredF7RefusesComputeAndReviewP333:
    def test_e2a_an_expired_f7_refuses_the_compute_with_the_typed_code(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        expired = _f7(
            test_organisation, source, due=timezone.localdate() - timedelta(days=1), status="DRAFT"
        )

        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{expired.id}/", format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"P333 E2-a: the expired F7 compute must refuse; got "
            f"{response.status_code} {getattr(response, 'data', None)!r}"
        )
        assert response.data["error"]["code"] == "f7_request_expired", response.data
        assert GSTReturn.objects.get(id=expired.id).status == "DRAFT", "the row never computed"

    def test_e2b_an_expired_f7_refuses_the_review_with_the_typed_code(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        expired = _f7(
            test_organisation,
            source,
            due=timezone.localdate() - timedelta(days=1),
            status="COMPUTED",
        )

        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{expired.id}/review/", {}, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"P333 E2-b: the expired F7 review must refuse; got "
            f"{response.status_code} {getattr(response, 'data', None)!r}"
        )
        assert response.data["error"]["code"] == "f7_request_expired", response.data
        assert GSTReturn.objects.get(id=expired.id).status == "COMPUTED", "the row never reviewed"

    def test_e2c_a_live_f7_still_computes_and_reviews(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The control: inside the window (due tomorrow) both seams accept
        — the non-expired F7 path is unchanged."""
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        live = _f7(
            test_organisation, source, due=timezone.localdate() + timedelta(days=1), status="DRAFT"
        )

        computed = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{live.id}/", format="json"
        )
        assert computed.status_code == status.HTTP_200_OK, computed.data
        assert GSTReturn.objects.get(id=live.id).status == "COMPUTED"

        reviewed = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{live.id}/review/", {}, format="json"
        )
        assert reviewed.status_code == status.HTTP_200_OK, reviewed.data
        assert GSTReturn.objects.get(id=live.id).status == "REVIEWED"
