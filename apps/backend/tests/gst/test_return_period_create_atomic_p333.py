"""P333 / Wave A1 — the period-create refusal is ONE unit of work.

The 2026-12-30 remediation wave's validated defect: ``GSTReturnService.
create_return_periods`` loops creating periods with no enclosing
``transaction.atomic()``. A typed refusal raised at period N (an overlap
→ ``DuplicateResource`` → 409) leaves periods 1..N-1 written, and
because ``wrap_response`` converts the refusal into a normal 409
Response, ``ATOMIC_REQUESTS`` COMMITS the request transaction — the
partial calendar persists.

The second half (the same request's envelope): the API guide documents
the 409's ``error.details`` (``conflicting_return_id`` and the four
period members); ``common.views.wrap_response`` rendered only
``code`` + ``message`` and dropped ``e.details`` for every typed branch.

The observable contract this module pins (database rows + the HTTP
envelope — no mocks):

  A1-a  a 3-slot create whose slot 3 overlaps an existing FILED window
        answers 409 AND leaves ZERO new ``gst.return`` rows for the org
        (the two earlier slots roll back with the refusal);
  A1-b  the 409 body carries ``error.details`` with the documented keys,
        and the 400 frequency-conflict branch carries its documented
        details too (every typed branch);
  A1-c  the envelope keeps its documented shape when ``details`` is absent
        (``details: {}`` — re-aimed at P334/F2 to the guide's unified envelope);
  A1-d  the happy path still creates every requested period (the
        enclosing atomic block never swallows a successful create).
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

# the API guide's documented ``overlapping_period`` details members
DOCUMENTED_OVERLAP_DETAILS = frozenset(
    {
        "conflicting_return_id",
        "conflicting_period_start",
        "conflicting_period_end",
        "requested_period_start",
        "requested_period_end",
    }
)


def _monthly(org: Organisation) -> None:
    org.gst_filing_frequency = "MONTHLY"
    org.save(update_fields=["gst_filing_frequency"])


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the period row is the substrate)."""
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filed_at=timezone.now(),
        filing_declaration={"amendments": []},
        **_BOXES,
    )


def _create(auth_client: Any, org: Organisation, **body: Any) -> Any:
    return auth_client.post(f"/api/v1/{org.id}/gst/returns/", body, format="json")


class TestThePeriodCreateRefusalIsAtomicP333:
    def test_a1a_the_overlap_refusal_rolls_back_the_earlier_slots(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """THE exhibit: slots 1-2 (Jan, Feb 2026) are created before slot
        3 (Mar 2026) meets the FILED 15 Mar–14 Apr window and refuses.
        Pre-fix: the 409 answered with Jan + Feb COMMITTED. The refusal
        must leave the org's ``gst.return`` count exactly where it
        started."""
        org = test_organisation
        _monthly(org)
        _filed_f5(org, date(2026, 3, 15), date(2026, 4, 14))
        before = GSTReturn.objects.filter(org_id=org.id).count()
        assert before == 1, "the substrate: exactly the FILED window"

        response = _create(
            auth_client, org, filing_frequency="MONTHLY", start_date="2026-01-01", periods=3
        )

        assert response.status_code == status.HTTP_409_CONFLICT, (
            f"P333 A1-a: the slot-3 overlap must answer 409; got "
            f"{response.status_code} {getattr(response, 'data', None)!r}"
        )
        assert response.data["error"]["code"] == "overlapping_period"
        after = GSTReturn.objects.filter(org_id=org.id).count()
        assert after == before, (
            "P333 A1-a: the refused create must leave ZERO new gst.return rows "
            f"(before={before}, after={after}) — the Jan/Feb slots rolled back "
            "with the slot-3 refusal"
        )
        assert not GSTReturn.objects.filter(
            org_id=org.id, period_start__in=(date(2026, 1, 1), date(2026, 2, 1))
        ).exists(), "the slot-1/slot-2 (January, February) rows must not survive"

    def test_a1b_the_409_carries_the_documented_details(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The envelope: ``error.details`` carries the five documented
        members naming the conflicting and the requested windows."""
        org = test_organisation
        _monthly(org)
        filed = _filed_f5(org, date(2026, 3, 15), date(2026, 4, 14))

        response = _create(
            auth_client, org, filing_frequency="MONTHLY", start_date="2026-03-01", periods=1
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        error = response.data["error"]
        assert error["code"] == "overlapping_period"
        details = error.get("details")
        assert isinstance(details, dict), (
            f"P333 A1-b: the 409 must carry error.details (the documented "
            f"contract); got keys {sorted(error)}"
        )
        assert set(details) >= DOCUMENTED_OVERLAP_DETAILS, (
            f"P333 A1-b: details must carry {sorted(DOCUMENTED_OVERLAP_DETAILS)}; "
            f"got {sorted(details)}"
        )
        assert details["conflicting_return_id"] == str(filed.id)
        assert details["conflicting_period_start"] == "2026-03-15"
        assert details["conflicting_period_end"] == "2026-04-14"
        assert details["requested_period_start"] == "2026-03-01"
        assert details["requested_period_end"] == "2026-03-31"

    def test_a1b2_the_400_branch_carries_its_details_too(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """Every typed branch: the frequency echo-check's documented 400
        (``filing_frequency_conflict`` with the org's own value and the
        requested one) carries ``details`` as well."""
        org = test_organisation
        _monthly(org)

        response = _create(
            auth_client, org, filing_frequency="QUARTERLY", start_date="2026-01-01", periods=1
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        error = response.data["error"]
        assert error["code"] == "filing_frequency_conflict"
        assert error.get("details") == {
            "org_filing_frequency": "MONTHLY",
            "requested_frequency": "QUARTERLY",
        }

    def test_a1c_the_envelope_keeps_its_shape_when_details_is_absent(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The control: a typed refusal raised WITHOUT details renders
        exactly ``{code, message}`` — no empty ``details`` key is
        invented (the pre-fix shape, byte-identical). The GET detail
        seam is the details-less refusal through ``wrap_response``
        (``get_return`` raises ``ResourceNotFound`` carrying none)."""
        org = test_organisation
        ghost = uuid.uuid4()

        not_found = auth_client.get(f"/api/v1/{org.id}/gst/returns/{ghost}/", format="json")

        assert not_found.status_code == status.HTTP_404_NOT_FOUND
        assert not_found.data["error"]["code"] == "not_found"
        # P334/F2 re-aim: the API guide documents the unified envelope
        # with ``details`` ALWAYS present (``{}`` when the exception
        # carries none — the P209 403/404 examples). The P333 A1-c pin
        # asserted the opposite for this one path; one exception now has
        # ONE envelope whichever path renders it.
        assert not_found.data["error"]["details"] == {}, (
            "the documented shape: details present, empty when none"
        )

    def test_a1d_the_happy_path_still_creates_every_period(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The enclosing atomic block never swallows a successful
        create: three free slots → 201 with three rows."""
        org = test_organisation
        _monthly(org)
        before = GSTReturn.objects.filter(org_id=org.id).count()

        response = _create(
            auth_client, org, filing_frequency="MONTHLY", start_date="2026-01-01", periods=3
        )

        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert response.data["count"] == 3
        assert GSTReturn.objects.filter(org_id=org.id).count() == before + 3
