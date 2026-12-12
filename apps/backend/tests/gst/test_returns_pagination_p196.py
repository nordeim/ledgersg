"""P196 / audit report 2's L-02-r2 — the paginated GST returns surface.

The 2026-12-12 independent audit (report 2, L-02): "``list_returns``
materializes ``list(queryset)`` and the view returns all serialized
rows without limit/offset, unlike the project's paginated list
doctrine." The recommended fix named the shape: "Add deterministic
ordering with an ``id`` tiebreaker, SQL COUNT/LIMIT/OFFSET and the
standard ``{results,count,next,previous}`` envelope while preserving
default compatibility as appropriate."

The finding validated at source (this cycle's own read):
``GSTReturnService.list_returns`` materialized
``list(queryset.order_by("-period_start"))`` — no tiebreaker (the
pagination module's own docstring: "Postgres tie order is not stable
across executions, so paginated surfaces need a deterministic total
order") — and ``GSTReturnListCreateView.get`` answered
``{"results", "count": len(...)}`` for every request, ignoring
``limit``/``offset`` entirely. The returns surface was the one list
surface still outside the P24/BE-M1 additive pagination contract the
contacts, documents, payments and bank-transactions surfaces already
carry (the P28 pushdown family pins their SQL-bounded shape).

The P196 contract (docs/REMEDIATION_PLAN_2026-12-12_P196.md §1.1):

- the service returns the LAZY queryset ordered by
  ``-period_start, id`` (the deterministic total order);
- the view mirrors the contacts shape EXACTLY: with ``limit`` ABSENT
  the response stays byte-identical ``{results, count}`` (every
  existing consumer — the web reports hook, the e2e specs, the
  bootstrap — keeps working); with it, the queryset slice renders SQL
  LIMIT/OFFSET and ``page_envelope`` lands
  ``{results, count(TOTAL), next, previous}`` with the caller's
  ``status``/``year`` filters preserved in the page URLs;
- garbage ``limit``/``offset`` ride ``parse_limit_offset``'s own typed
  400s (P7/F-11 + P25/BE-L4: ``offset`` without ``limit`` is the
  caller's paging bug);
- the P28 pushdown family gains its fifth surface (the SQL-bounded +
  COUNT(*) rows live in ``test_pagination_pushdown_p28.py``).

The 6 rows: 1 back-compat control · 2 envelope (the page shape + the
count-as-TOTAL) · 1 filter preservation · 1 tiebreaker · 2 garbage
params.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db

PW = "p196-returns-pagination-pass"


def _return(
    org: Organisation,
    *,
    period_start: date,
    period_end: date,
    status: str = "DRAFT",
    return_type: str = "F5",
) -> GSTReturn:
    """A direct-model return row (the p186 house shape) — the service's
    overlap/frequency gates do not govern the LIST surface under test."""
    return GSTReturn.objects.create(
        org=org,
        return_type=return_type,
        period_start=period_start,
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=31),
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


@pytest.fixture
def returns_fx(test_organisation, test_user) -> dict:
    """Five returns — MORE rows than the limit=2 probe, with a mixed
    status set (2 DRAFT / 2 COMPUTED / 1 FILED) so the filter rows bind,
    and ONE equal-period_start pair so the tiebreaker probe has a tie
    to break: an F5 + its F7 (the overlap trigger's own design note —
    "F7s share the amended F5's window by design ... the predicate
    never bites across types"; two F5s of one org can NEVER share a
    period_start, the P193 trigger refuses the overlap). The tie
    pair's expected page order is the ASCENDING UUID (the id
    tiebreaker's direction — the ids are UUIDs, so the fixture derives
    the expected order rather than assuming insert order)."""
    org = test_organisation
    tie_f5 = _return(
        org,
        period_start=date(2026, 7, 1),
        period_end=date(2026, 9, 30),
        status="DRAFT",
        return_type="F5",
    )
    tie_f7 = _return(
        org,
        period_start=date(2026, 7, 1),
        period_end=date(2026, 8, 15),
        status="DRAFT",
        return_type="F7",
    )
    rows = {
        "q1": _return(
            org,
            period_start=date(2026, 1, 1),
            period_end=date(2026, 3, 31),
            status="FILED",
        ),
        "q2": _return(
            org,
            period_start=date(2026, 4, 1),
            period_end=date(2026, 6, 30),
            status="COMPUTED",
        ),
        "tie_f5": tie_f5,
        "tie_f7": tie_f7,
        "q4": _return(
            org,
            period_start=date(2026, 10, 1),
            period_end=date(2026, 12, 31),
            status="COMPUTED",
        ),
    }
    first, second = sorted((tie_f5, tie_f7), key=lambda r: r.id)
    return {
        "org": org,
        "user": test_user,
        "rows": rows,
        "tie_first": first,
        "tie_second": second,
    }


class TestTheBackcompatEnvelope:
    def test_limit_absent_stays_results_count_only(self, auth_client, returns_fx) -> None:
        """The P24 additive contract's back-compat half: with ``limit``
        ABSENT the response is byte-identical ``{results, count}`` —
        no ``next``/``previous`` keys appear (the control row; every
        existing consumer keeps working)."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert set(response.data.keys()) == {"results", "count"}
        assert response.data["count"] == 5
        assert len(response.data["results"]) == 5


class TestThePaginatedEnvelope:
    def test_the_p24_envelope_lands_with_count_as_total(self, auth_client, returns_fx) -> None:
        """``?limit=2&offset=1``: ``results`` is the 2-row page,
        ``count`` is the TOTAL matching rows (5 — the SQL COUNT), and
        ``next``/``previous`` are absolute URLs per the P24 semantics."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/?limit=2&offset=1"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert set(response.data.keys()) == {"results", "count", "next", "previous"}
        assert response.data["count"] == 5, "count is the TOTAL, not len(results)"
        assert len(response.data["results"]) == 2
        assert response.data["next"] is not None
        assert "offset=3" in response.data["next"]
        assert response.data["previous"] is not None
        assert "offset=0" in response.data["previous"]

    def test_the_last_page_answers_next_none(self, auth_client, returns_fx) -> None:
        """offset+limit >= total: ``next`` is None (the DRF semantics —
        no page beyond the set)."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/?limit=2&offset=4"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert response.data["count"] == 5
        assert len(response.data["results"]) == 1
        assert response.data["next"] is None
        assert response.data["previous"] is not None

    def test_paging_within_a_filtered_set_does_not_widen_it(
        self, auth_client, returns_fx
    ) -> None:
        """The page URLs carry the caller's filters — paging within
        ``?status=DRAFT`` must not widen the set (P24's own doctrine):
        count is the DRAFt total, and every row on the page is DRAFT."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/?status=DRAFT&limit=1"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert response.data["count"] == 2, "the filtered set's total, not the org's"
        assert len(response.data["results"]) == 1
        assert response.data["results"][0]["status"] == "DRAFT"
        assert response.data["next"] is not None
        assert "status=DRAFT" in response.data["next"], (
            "the next URL must carry the caller's filter (paging within a "
            "filtered set must not widen it)"
        )


class TestOrderingTiebreak:
    def test_the_equal_period_pair_pages_without_skip_or_dup(
        self, auth_client, returns_fx
    ) -> None:
        """Two returns share the exact same ``period_start`` (the tie
        the audit's deterministic-ordering ask names); paging limit=1
        across the whole set must carry every row exactly once AND the
        equal pair in the ``id`` order (the ``-period_start, id``
        deterministic total order the pagination module's docstring
        demands — without the tiebreak a page boundary can skip or
        duplicate a row)."""
        url = f"/api/v1/{returns_fx['org'].id}/gst/returns/"
        seen: list[str] = []
        offset = 0
        while True:
            response = auth_client.get(url + f"?limit=1&offset={offset}")
            assert response.status_code == status.HTTP_200_OK, response.data
            page = response.data["results"]
            if not page:
                break
            seen.append(page[0]["id"])
            if response.data["next"] is None:
                break
            offset += 1
        assert response.data["count"] == 5
        assert len(seen) == 5
        assert len(set(seen)) == 5, "the tie must not skip or duplicate rows"

        # the deterministic total order, pinned end-to-end: newest
        # period_start first (q4 2026-10-01 → the 07-01 tie pair → q2
        # 04-01 → q1 01-01), and within the equal pair the ASCENDING
        # id (the tiebreaker's direction — the ids are UUIDs, so
        # ascending is byte-order, not insert order)
        rows = returns_fx["rows"]
        expected = [
            rows["q4"],
            returns_fx["tie_first"],
            returns_fx["tie_second"],
            rows["q2"],
            rows["q1"],
        ]
        assert seen == [str(r.id) for r in expected], (
            "the set pages in the deterministic total order "
            "(-period_start, id)"
        )


class TestGarbageParams:
    def test_limit_zero_is_the_typed_400(self, auth_client, returns_fx) -> None:
        """P7/F-11 on this surface: ``limit=0`` is garbage (the contract
        is [1, 1000]) — a typed 400, never a silently-clamped page."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/?limit=0"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_offset_without_limit_is_the_typed_400(self, auth_client, returns_fx) -> None:
        """P25/BE-L4 on this surface: ``offset`` requires ``limit`` — a
        well-formed offset alone is a paging bug and surfaces as the
        typed 400 (the pre-P25 behaviour silently ignored it and
        returned the full set)."""
        response = auth_client.get(
            f"/api/v1/{returns_fx['org'].id}/gst/returns/?offset=2"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
