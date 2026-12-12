"""P156 / Leg B — the longer-period adjustment proposal (audit 1's
M-09 (d)+(e)).

The 2026-12-09 independent audit (finding M-09, Medium, Verified): "no
longer-period adjustment — IRAS says each period's claim is only
provisional; the code only *mentions* it". The remedy: "add a
longer-period adjustment workflow (computed on the F5 of the last
period of the longer period); label the current figure 'provisional'".

The statutory basis, re-verified against the PRIMARY source this
session (IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
Recovery", Ninth Edition, published 30 Jan 2026):

- **para 8.2** — every period's apportionment "is only provisionally
  allowed and an adjustment is required to be made to the input tax
  claimed over a longer period";
- **para 8.4** — calendar Jan-Mar quarters → the tax year (the longer
  period) runs 1 Apr to 31 Mar;
- **para 8.9** — the adjustment recomputes "how much input tax is
  claimable in the longer period by using the same input tax
  apportionment method as explained in paragraph 7" (the reg-35
  branch included — para 6.3: "the same test will have to be applied
  at the end of a longer period");
- **para 8.10** — "the difference in the amount computed for the longer
  period and the amount already claimed in each prescribed accounting
  period in that longer period (whether an over-claim or under-claim)
  should be adjusted for accordingly in Box 7 … of the first GST F5
  return after the longer period";
- **paras 8.7-8.8** — the De Minimis second determination at the
  longer-period end (the four-row table);
- **Appendix 3** — the guide's own worked example, reproduced here as
  the EXACT-ARITHMETIC fixture: taxable 1,000,000/1,500,000/900,000/
  1,200,000; exempt 100,000/59,000/40,000/520,000; residual
  12,374.05/10,112.76/7,894.31/14,355.62 → the 86.48%→86% annual rate
  → $38,473.60 recoverable vs $39,316.39 provisionally claimed → the
  **$842.79 over-claim**, adjusted in Box 7 of the return ending
  30 Jun (the first return after the longer period).

The surface: ``GET /gst/returns/{id}/lpa-proposal/`` — a PURE READ on
the P153 F7-proposal template (the refusal-to-invent doctrine: nothing
is written; the operator applies the adjustment through the
box-override path with the P108 REVIEWED gate). NO new column — the
proposal computes from the stored quarterly workings.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db


def _quarter(
    org,
    start: date,
    *,
    box1: str = "0",
    box2: str = "0",
    box3: str = "0",
    box14: str = "0",
    box15: str = "0",
    box16: str = "0",
    residual: str = "0",
    claimed: str = "0",
    reg33: str = "0",
    incidental: str = "0",
    de_minimis: bool = False,
    status: str = "COMPUTED",
) -> GSTReturn:
    """A quarterly return carrying the stored statutory workings — the
    LPA's aggregation inputs (the P151 _book precedent: the stored
    figures ARE the statutory record, including each period's own
    de_minimis_satisfied determination)."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    y, m = start.year, start.month + 3
    if m > 12:
        m -= 12
        y += 1
    end = date(y, m, 1) - timedelta(days=1)
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=30),
        status=status,
        box1_std_rated_supplies=box1,
        box2_zero_rated_supplies=box2,
        box3_exempt_supplies=box3,
        box4_total_supplies=str(Decimal(box1) + Decimal(box2) + Decimal(box3)),
        box14_reverse_charge_supplies=box14,
        box15_electronic_marketplace=box15,
        box16_lvg_marketplace=box16,
        residual_input_tax=residual,
        apportioned_input_tax=claimed,
        de_minimis_satisfied=de_minimis,
        exempt_reg33_supplies=reg33,
        exempt_incidental_supplies=incidental,
        computed_at=dj_tz.now(),
    )


def _target(org, start: date) -> GSTReturn:
    """The first quarterly return AFTER the completed tax year (the
    calendar-quarter doctrine: the Apr-Jun return — the guide's para
    8.4 row 1 + Appendix 3's own 'adjusted in … the return ending
    30 Jun')."""
    q = _quarter(org, start, status="DRAFT")
    return q


# ---------------------------------------------------------------------------
# the guide's own worked example (Appendix 3) — exact arithmetic
# ---------------------------------------------------------------------------


class TestTheGuidesAppendix3ExampleP156:
    def test_the_exact_numbers(
        self, test_organisation: Organisation
    ) -> None:
        """The guide's own four quarters → the 86% annual rate →
        $38,473.60 recoverable vs $39,316.39 claimed → the $842.79
        OVER-claim, adjusted in Box 7 of THIS return (the first F5
        after the longer period 1 Apr 2024 – 31 Mar 2025)."""
        org = test_organisation
        _quarter(org, date(2024, 4, 1), box1="1000000", box3="100000",
                 residual="12374.05", claimed="11260.39", de_minimis=False)
        _quarter(org, date(2024, 7, 1), box1="1500000", box3="59000",
                 residual="10112.76", claimed="10112.76", de_minimis=True)
        _quarter(org, date(2024, 10, 1), box1="900000", box3="40000",
                 residual="7894.31", claimed="7894.31", de_minimis=True)
        _quarter(org, date(2025, 1, 1), box1="1200000", box3="520000",
                 residual="14355.62", claimed="10048.93", de_minimis=False)
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        assert proposal["longer_period"] == {
            "start": "2024-04-01", "end": "2025-03-31",
        }
        annual = proposal["annual"]
        assert Decimal(annual["taxable"]) == Decimal("4600000.00")
        assert Decimal(annual["exempt"]) == Decimal("719000.00")
        assert Decimal(annual["denominator"]) == Decimal("5319000.00")
        assert annual["rate"] == 86, (
            "4,600,000/5,319,000 = 86.48% → the WHOLE percent 86 (para "
            f"7.2) — got {annual['rate']}"
        )
        assert Decimal(annual["residual_total"]) == Decimal("44736.74")
        assert Decimal(annual["recoverable"]) == Decimal("38473.60"), (
            "44,736.74 × 86% — the guide's own figure — got "
            f"{annual['recoverable']}"
        )
        assert Decimal(proposal["claimed_total"]) == Decimal("39316.39")
        assert proposal["adjustment"]["direction"] == "over"
        assert Decimal(proposal["adjustment"]["amount"]) == Decimal("842.79"), (
            "39,316.39 − 38,473.60 — the guide's own $842.79 over-claim"
        )
        dm = proposal["de_minimis_second_determination"]
        # the annual monthly average (719,000/12 = 59,917) busts the
        # $40,000 ceiling → NOT satisfied; the quarterly flags ride
        # from the stored rows (the guide's own table: No/Yes/Yes/No).
        assert dm["annual_satisfied"] is False
        assert dm["quarterly_satisfied"] == [False, True, True, False]
        assert dm["verdict"] == "adjustment_required"
        assert "Box 7" in proposal["adjustment"]["remedy"]


# ---------------------------------------------------------------------------
# the annual reg-35 branch (para 6.3 + 7.1(d) at the annual level)
# ---------------------------------------------------------------------------


class TestTheAnnualReg35BranchP156:
    def test_the_reg33_annual_numerator_when_the_annual_test_passes(
        self, test_organisation: Organisation
    ) -> None:
        """The annual reg-35 test (para 6.3) satisfied → the reg-33
        value rides the annual NUMERATOR: four quarters each taxable
        100,000 + reg-33 2,000 (non-reg-33 500) → annual numerator
        408,000 / denominator 410,000 → 99.51% → 100%."""
        org = test_organisation
        for month in (4, 7, 10):
            _quarter(org, date(2024, month, 1), box1="100000", box3="2500",
                     residual="100", claimed="97", reg33="2000")
        _quarter(org, date(2025, 1, 1), box1="100000", box3="2500",
                 residual="100", claimed="97", reg33="2000")
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        annual = proposal["annual"]
        assert annual["reg35_satisfied"] is True, (
            "annual non-reg-33 2,000 ≤ 5% of 410,000 (= 20,500) — the "
            "annual Regulation 35 Test passes (para 6.3)"
        )
        assert Decimal(annual["numerator"]) == Decimal("408000.00"), (
            "the satisfied branch adds the annual reg-33 (4 × 2,000) to "
            f"the numerator — got {annual['numerator']}"
        )
        assert annual["rate"] == 100


# ---------------------------------------------------------------------------
# the direction + the honest nil-year shape
# ---------------------------------------------------------------------------


class TestTheDirectionP156:
    def test_the_underclaim_direction(
        self, test_organisation: Organisation
    ) -> None:
        """Under-claimed quarters → the adjustment is an ADD: claimed
        total 400 vs the annual recoverable 3,960 → −3,560 under."""
        org = test_organisation
        for month in (4, 7, 10):
            _quarter(org, date(2024, month, 1), box1="100000", box3="1000",
                     residual="1000", claimed="100")
        _quarter(org, date(2025, 1, 1), box1="100000", box3="1000",
                 residual="1000", claimed="100")
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        assert proposal["adjustment"]["direction"] == "under"
        assert Decimal(proposal["adjustment"]["amount"]) == Decimal("3560.00")

    def test_the_nil_year_is_the_honest_none(
        self, test_organisation: Organisation
    ) -> None:
        """An all-zero year: no supplies, no residual (the fail-closed
        basis) → direction 'none' — never an invented adjustment."""
        org = test_organisation
        for month in (4, 7, 10):
            _quarter(org, date(2024, month, 1))
        _quarter(org, date(2025, 1, 1))
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        assert proposal["adjustment"]["direction"] == "none"
        assert Decimal(proposal["adjustment"]["amount"]) == Decimal("0.00")
        assert proposal["annual"]["rate"] is None


# ---------------------------------------------------------------------------
# the De Minimis second determination (paras 8.7-8.8 — the four-row table)
# ---------------------------------------------------------------------------


class TestTheDeMinimisSecondDeterminationP156:
    def test_the_claim_back_verdict(
        self, test_organisation: Organisation
    ) -> None:
        """Para 8.7's row: a quarter that FAILED the De Minimis inside a
        year that PASSES at the annual re-test → 'claim back the exempt
        input tax not claimed previously'. Q1 exempt 6,000 on 100,000
        taxable (6% — fails); the others exempt 3,000 on 100,000 (2.9% —
        pass) → the annual 15,000/415,000 = 3.6% + a 1,250 monthly
        average → PASSES → the claim-back verdict."""
        org = test_organisation
        _quarter(org, date(2024, 4, 1), box1="100000", box3="6000",
                 de_minimis=False)
        for month in (7, 10):
            _quarter(org, date(2024, month, 1), box1="100000", box3="3000",
                     de_minimis=True)
        _quarter(org, date(2025, 1, 1), box1="100000", box3="3000",
                 de_minimis=True)
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        dm = proposal["de_minimis_second_determination"]
        assert dm["annual_satisfied"] is True
        assert dm["quarterly_satisfied"] == [False, True, True, True]
        assert dm["verdict"] == "claim_back", (
            "the 8.7 row: not satisfied per period + satisfied at the "
            "longer period → claim back the exempt input tax not "
            f"claimed — got {dm['verdict']}"
        )

    def test_the_adjust_verdict_when_the_annual_retest_fails(
        self, test_organisation: Organisation
    ) -> None:
        """Para 8.8's row: a quarter that PASSED inside a year that
        FAILS at the annual re-test → 'adjust for the input tax claimed
        previously'."""
        org = test_organisation
        _quarter(org, date(2024, 4, 1), box1="10000", box3="400",
                 de_minimis=True)
        for month in (7, 10):
            _quarter(org, date(2024, month, 1), box1="10000", box3="400",
                     de_minimis=True)
        _quarter(org, date(2025, 1, 1), box1="10000", box3="60000",
                 de_minimis=False)
        target = _target(org, date(2025, 4, 1))
        proposal = GSTReturnService.propose_lpa(
            org_id=org.id, return_id=target.id
        )
        dm = proposal["de_minimis_second_determination"]
        assert dm["annual_satisfied"] is False
        assert dm["quarterly_satisfied"] == [True, True, True, False]
        assert dm["verdict"] == "adjustment_required"


# ---------------------------------------------------------------------------
# the typed refusals + the endpoint
# ---------------------------------------------------------------------------


class TestTheRefusalsAndTheEndpointP156:
    def test_the_non_quarterly_target_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        """A monthly period is not the LPA surface — the typed
        ``lpa_not_quarterly``."""
        from django.utils import timezone as dj_tz

        org = test_organisation
        monthly = GSTReturn.objects.create(
            org=org, return_type="F5",
            period_start=date(2025, 4, 1), period_end=date(2025, 4, 30),
            filing_due_date=date(2025, 5, 28), status="COMPUTED",
            computed_at=dj_tz.now(),
        )
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as exc:
            GSTReturnService.propose_lpa(org_id=org.id, return_id=monthly.id)
        assert exc.value.code == "lpa_not_quarterly"

    def test_a_quarter_before_the_first_after_the_year_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        """The Oct-Dec return is not the first return after the longer
        period — the typed ``lpa_not_first_period`` (the LPA rides the
        Apr-Jun return per the calendar-quarter doctrine)."""
        org = test_organisation
        oct_q = _quarter(org, date(2024, 10, 1))
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as exc:
            GSTReturnService.propose_lpa(org_id=org.id, return_id=oct_q.id)
        assert exc.value.code == "lpa_not_first_period"

    def test_no_prior_period_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        """The first-ever return has no longer period behind it — the
        typed ``lpa_no_prior_period``."""
        org = test_organisation
        target = _target(org, date(2025, 4, 1))
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as exc:
            GSTReturnService.propose_lpa(org_id=org.id, return_id=target.id)
        assert exc.value.code == "lpa_no_prior_period"

    def test_the_endpoint_read_refuses_the_outsider(
        self, api_client: APIClient, test_organisation: Organisation
    ) -> None:
        """GET /gst/returns/{id}/lpa-proposal/ — IsOrgMember (the
        F7-proposal's own permission: a pure read)."""
        response = api_client.get(
            f"/api/v1/{test_organisation.id}/gst/returns/"
            f"{uuid.uuid4()}/lpa-proposal/"
        )
        assert response.status_code in (401, 403)

    def test_the_endpoint_returns_the_proposal(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """The read surfaces the proposal dict (the wrap_response
        convention: the payload rides the top level)."""
        org = test_organisation
        _quarter(org, date(2024, 4, 1), box1="100000", box3="1000",
                 residual="1000", claimed="100")
        for month in (7, 10):
            _quarter(org, date(2024, month, 1), box1="100000", box3="1000",
                     residual="1000", claimed="100")
        _quarter(org, date(2025, 1, 1), box1="100000", box3="1000",
                 residual="1000", claimed="100")
        target = _target(org, date(2025, 4, 1))
        response = auth_client.get(
            f"/api/v1/{org.id}/gst/returns/{target.id}/lpa-proposal/"
        )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["annual"]["rate"] == 99
        assert body["adjustment"]["direction"] == "under"
