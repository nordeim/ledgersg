"""P145 — the RC-EXCLUDED apportionment + De Minimis basis (audit 1's H-01).

The 2026-12-09 independent audit (finding H-01, High, Verified —
the executed probe: 50%→67%, De Minimis False→True): the
reverse-charge value lands in Box 1 (correct — IRAS requires RC
imported services/LVG in Box 1) BUT the Box 1 total — RC value
included — feeds the partial-exemption apportionment ratio and
the De Minimis "taxable supplies" straight through:

- ``return_service.generate_f5``: ``taxable = box1 + box2`` →
  ``compute_apportionment(taxable=taxable, ...)`` and
  ``compute_de_minimis(taxable=taxable, ...)`` — ``box14`` is
  never subtracted from the basis.

IRAS's own rules (the audit's primary sources — the Partial
Exemption e-Tax Guide (6th ed.), N1 under the formula; the RC
guide (2nd ed.), fn to §4.1.4): RC imported services/LVG are
EXCLUDED from the numerator and denominator of the apportionment
formula and from the De Minimis "taxable supplies". The
RC-inclusive basis over-claims input tax for exactly the
population RC applies to — partially exempt businesses.

This suite pins the IRAS-correct basis end to end (code-only —
v1.2.35 holds):

- the audit's own probe fixture (SR 5,500 + ES 4,500 + an RS
  service 5,000): Box 1 stays 10,500 (the deemed supply stays in
  Box 1) but the ratio basis is 5,500/10,000 → **rate 55%**, RC
  GST 450 → **Box 7 = 247.50** (was 70% / 315.00 under the
  RC-inclusive basis — the deliberate P120-expectation rewrite
  documented in that file's own header);
- the De Minimis leg: exempt 12,000 / SR 150,000 / RC 400,000 (1
  month) stays **False** (the honest ratio 12,000/162,000 =
  7.41% > 5%) where the RC-inclusive basis satisfied it at
  2.14%;
- the zero-regression pins: a sales-only return computes the
  identical rate under both bases (no RC value → nothing
  excluded), and the fully-taxable RC filer still recovers the
  full pool at 100% THROUGH the apportionment.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from tests.conftest import create_test_contact
from tests.gst.test_rc_apportionment_p120 import (
    _purchase,
    _rs_code,
    _sale,
)

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _draft_return(org, start=date(2024, 1, 1), end=date(2024, 1, 31)) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


class TestRCExcludedRatioP145:
    def test_the_rc_value_is_excluded_from_the_ratio_basis(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """H-01's own numbers, IRAS-correct: SR 5,500 + ES 4,500 + an
        RS service 5,000 → Box 1 = 10,500 (the deemed supply STAYS in
        Box 1 — the IRAS box rule) but the apportionment basis is
        10,500 − 5,000 = 5,500 taxable / 4,500 exempt → rate 55%,
        never the RC-inclusive 70%."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("5500.00"), Decimal("495.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("4500.00"), Decimal("0.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("5000.00"), Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        # Box 1 unchanged — the RC value stays (IRAS: RC in Box 1).
        assert computed.box1_std_rated_supplies == Decimal("10500.00"), (
            "the RC deemed supply stays in Box 1 (the IRAS box rule) — "
            f"got {computed.box1_std_rated_supplies}"
        )
        assert computed.box14_reverse_charge_supplies == Decimal("5000.00")
        assert computed.box3_exempt_supplies == Decimal("4500.00")
        # The ratio basis excludes the RC value.
        assert computed.apportionment_rate == 55, (
            "the IRAS-correct standard-method rate (5,500/10,000 — the RC "
            "value excluded from numerator AND denominator), never the "
            f"RC-inclusive 70% — got {computed.apportionment_rate}"
        )
        assert computed.residual_input_tax == Decimal("450.00")
        assert computed.box7_input_tax_claimable == Decimal("247.50"), (
            "Box 7 carries the RC-EXCLUDED apportioned claim (55% of 450), "
            "never the RC-inclusive 70% figure (315.00) — got "
            f"{computed.box7_input_tax_claimable}"
        )
        expected_box8 = (
            Decimal("495.00") + Decimal("450.00")
        ) - Decimal("247.50")
        assert computed.box8_net_gst == expected_box8

    def test_de_minimis_stays_false_where_only_rc_inflates_the_basis(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The audit's De Minimis probe: exempt 12,000 / SR 150,000 /
        an RS service 400,000, one month. The honest ratio
        (12,000 / 162,000 = 7.41%) exceeds the reg-28 5% ceiling —
        the flag stays False; the RC-inclusive basis satisfied it at
        2.14% (the wrong-direction disclosure)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("150000.00"), Decimal("13500.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("12000.00"), Decimal("0.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("400000.00"), Decimal("36000.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.apportionment_rate == 93, (
            "150,000 / 162,000 = 92.59% → 93% whole-percent (the RC value "
            f"excluded) — got {computed.apportionment_rate}"
        )
        assert computed.de_minimis_satisfied is False, (
            "De Minimis must stay False where only RC value inflates the "
            "denominator — the honest ratio 12,000/162,000 = 7.41% exceeds "
            "the reg-28 5% ceiling; the RC-inclusive basis wrongly "
            "satisfied it at 2.14%"
        )

    def test_a_sales_only_return_is_unchanged(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The zero-regression pin: with no RC purchases the excluded
        value is zero — the rate is identical under both bases."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("5500.00"), Decimal("495.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("4500.00"), Decimal("0.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.apportionment_rate == 55, (
            "5,500/10,000 with no RC value — identical under both bases — "
            f"got {computed.apportionment_rate}"
        )
        assert computed.de_minimis_satisfied is False

    def test_the_fully_taxable_rc_filer_still_recovers_the_pool(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The 100% case survives the exclusion: SR 10,000 + an RS
        service 5,000 → taxable basis 5,000 / exempt 0 → 100% — the
        full RC pool still recovered THROUGH the apportionment,
        never by code."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("10000.00"), Decimal("900.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("5000.00"), Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        assert computed.apportionment_rate == 100
        assert computed.box7_input_tax_claimable == Decimal("450.00"), (
            "the fully-taxable case: the full RC pool through the "
            "apportionment (rate 100%) — the code never claims it"
        )
