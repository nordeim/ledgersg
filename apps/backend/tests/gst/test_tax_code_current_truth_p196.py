"""P196 / audit report 1's L-3 — the tax-code LIST row truth.

The 2026-12-12 independent audit (report 1, L-3): "Tax-code list
returns multiple rows per code (SR x3: 7%, 8%, 9%) with ``name:null``
/ ``is_system:true`` on the legacy rows and ``is_system:false`` on the
9% org row. A client keyed by ``code`` (my first script) silently
picks a legacy row. Server guard works (a 7% row on a 2026 invoice ->
400 'not effective on the document date'), so this is a UX/API-clarity
issue only." The recommended fix: "Add ``is_current``/``effective_to``
and a ``?as_of=`` filter; default the picker to rows effective today."

The finding validated at source (this cycle's own read): the
``?effective_on=`` as-of affordance ALREADY exists (the P2 contract —
the web invoice picker passes the document date; ``use-tax-codes.ts``:
"one row per code, org rows shadowing system rows"), and the DEFAULT
list is the pinned B-3/H-04 full-history contract ("newest rate first
within each code" — the rate-history management truth that must stay).
The residual the audit names is the ROW-LEVEL truth:
``TaxCodeListSerializer`` carries ``effective_from`` but NOT
``effective_to`` and NOT ``is_current`` — a client keyed by ``code``
has no way to pick today's row without extra window arithmetic.

The P196 minute (docs/REMEDIATION_PLAN_2026-12-12_P196.md §1.3):
``is_current`` (the row's own truth against TODAY, regardless of any
``effective_on`` filter — a 2023 row returned by an as-of list
honestly reads false) + ``effective_to`` join the LIST row additively
(the P151 doctrine — every consumer that ignores them is unaffected;
the web picker reads code/name/rate only, verified). The default list
STAYS full-history; the audit's ``?as_of=`` name is already shipped as
``effective_on`` — one thing, one name.

The 5 rows: 1 history trio · 1 effective_to surfacing · 1 as-of
honesty · 1 org-shadow · 1 additive control.
"""

from __future__ import annotations

from datetime import date

import pytest
from rest_framework import status

from apps.core.models import TaxCode

pytestmark = pytest.mark.django_db

LIST_URL_FMT = "/api/v1/{org}/gst/tax-codes/"


def _system_rate_rows(code: str) -> list[TaxCode]:
    """The schema-seeded system rate history for a code (the test DB
    loads database_schema.sql wholesale — the SR trio 9/8/7% is live)."""
    rows = list(
        TaxCode.objects.filter(org_id=None, code=code).order_by("-effective_from")
    )
    assert rows, f"the system seed must carry {code}'s rate history"
    return rows


class TestTheHistoryTrio:
    def test_the_default_list_marks_the_current_row(self, auth_client, test_organisation) -> None:
        """The audit's own observation, on the default (full-history)
        list: the SR trio carries ``is_current`` — TRUE on the 9% row
        (in force today), FALSE on the 8% and 7% rows (RED at base: the
        key does not exist)."""
        response = auth_client.get(
            LIST_URL_FMT.format(org=test_organisation.id)
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        sr_rows = [r for r in response.data["results"] if r["code"] == "SR"]
        rates = {row["rate"]: row for row in sr_rows}
        assert set(rates) == {"0.0900", "0.0800", "0.0700"}, rates.keys()

        assert rates["0.0900"]["is_current"] is True
        assert rates["0.0800"]["is_current"] is False
        assert rates["0.0700"]["is_current"] is False

    def test_the_effective_to_bound_surfaces(self, auth_client, test_organisation) -> None:
        """The window's other bound joins the row (additive): the 8%
        row reads 2023-12-31, the 7% row 2022-12-31, the current row
        NULL (RED at base: the field is absent)."""
        response = auth_client.get(
            LIST_URL_FMT.format(org=test_organisation.id)
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        rates = {row["rate"]: row for row in response.data["results"] if row["code"] == "SR"}
        assert rates["0.0900"]["effective_to"] is None
        assert rates["0.0800"]["effective_to"] == "2023-12-31"
        assert rates["0.0700"]["effective_to"] == "2022-12-31"
        # the from-bound the row already carried — unchanged
        assert rates["0.0900"]["effective_from"] == "2024-01-01"


class TestTheAsOfHonesty:
    def test_an_as_of_list_keeps_is_current_the_row_truth(
        self, auth_client, test_organisation
    ) -> None:
        """``?effective_on=2023-06-01`` returns the 8% SR row — the row
        in force THEN, not today — so ``is_current`` reads FALSE on it:
        the flag is the row's own truth, never the filter's echo (an
        as-of consumer can never mistake a historical row for a current
        one)."""
        response = auth_client.get(
            LIST_URL_FMT.format(org=test_organisation.id) + "?effective_on=2023-06-01"
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        sr_rows = [r for r in response.data["results"] if r["code"] == "SR"]
        assert len(sr_rows) == 1, "the as-of list answers one row per code"
        assert sr_rows[0]["rate"] == "0.0800"
        assert sr_rows[0]["is_current"] is False, (
            "the 8% row is in force on 2023-06-01 but NOT today — the "
            "flag stays the row's truth"
        )


class TestTheOrgShadow:
    def test_the_org_row_shadows_the_identical_band_and_a_distinct_band_reads_its_own_truth(
        self, auth_client, test_organisation
    ) -> None:
        """The P14/M-10 shadowing contract (the default list dedupes
        per identical band — the pre-P14 list showed every code twice)
        plus the row truth: the org's 9% row (the IDENTICAL
        2024-01-01/NULL band) shadows the system 9% row — the default
        list carries exactly ONE 9% row, the ORG one (``is_system:
        false``, the audit's own live observation) reading
        ``is_current: true``; and a DISTINCT org band a client might
        add — a future-dated rate change — rides beside it as its own
        row reading ``is_current: false`` (the from-bound truth)."""
        TaxCode.objects.create(
            org_id=test_organisation.id,
            code="SR",
            name="SR (org)",
            description="Standard-Rated Supply (org override)",
            rate="0.0900",
            is_gst_charged=True,
            is_output=True,
            is_claimable=True,
            f5_supply_box=1,
            f5_tax_box=6,
            display_order=10,
            effective_from=date(2024, 1, 1),
            effective_to=None,
        )
        TaxCode.objects.create(
            org_id=test_organisation.id,
            code="SR",
            name="SR (org, 2030 change)",
            description="Standard-Rated Supply (the announced 2030 rate)",
            rate="0.1000",
            is_gst_charged=True,
            is_output=True,
            is_claimable=True,
            f5_supply_box=1,
            f5_tax_box=6,
            display_order=11,
            effective_from=date(2030, 1, 1),
            effective_to=None,
        )

        response = auth_client.get(
            LIST_URL_FMT.format(org=test_organisation.id)
        )
        assert response.status_code == status.HTTP_200_OK, response.data

        sr_rows = [r for r in response.data["results"] if r["code"] == "SR"]
        nine_rows = [r for r in sr_rows if r["rate"] == "0.0900"]
        assert len(nine_rows) == 1, (
            "the P14/M-10 shadow: the org's identical band replaces the "
            "system 9% row"
        )
        assert nine_rows[0]["is_system"] is False, "the shadowing row is the ORG row"
        assert nine_rows[0]["is_current"] is True

        # the DISTINCT future band survives as its own row — its own truth
        future = [r for r in sr_rows if r["rate"] == "0.1000"]
        assert len(future) == 1
        assert future[0]["is_current"] is False, (
            "the 2030 band is not yet in force — the from-bound truth"
        )


class TestTheAdditiveControl:
    def test_the_standing_list_contract_is_unchanged(
        self, auth_client, test_organisation
    ) -> None:
        """The additive control: the pre-P196 fields keep their exact
        shape (the web picker reads id/code/name/rate — the P2
        contract) and the envelope stays ``{results, count}``."""
        response = auth_client.get(
            LIST_URL_FMT.format(org=test_organisation.id)
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert set(response.data.keys()) == {"results", "count"}

        row = response.data["results"][0]
        for key in ("id", "code", "name", "rate", "rate_display", "is_system", "effective_from"):
            assert key in row, f"the standing field {key} must survive"
