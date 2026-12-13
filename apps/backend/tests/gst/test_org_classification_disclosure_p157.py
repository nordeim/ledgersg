"""P157 Leg B — the reg-34 org-classification rider (the P156 forward
register's #2): the ``gst_org_classification`` policy key + the LIVE
apportionment disclosure.

The P156 workings block carries a STATIC reg-34 caveat (the generic
"non-regulation 34 businesses (IRAS guide para 5.1 …)" string —
``serializers.py``'s ``reg34_caveat``) because the org's classification
was not modelled. The P156 plan's own forward register named the remedy:
"the regulation-34 org classification setting (the same
organisation_setting surface) — until then the reg-33 disclosure carries
the caveat."

This sprint's Leg A minted the policy surface; this rider adds the
``gst_org_classification`` key and consumes it where the caveat lives:

- **The additive field**: the apportionment workings gain
  ``org_classification`` (``"standard"`` when unset) — the additive-key
  contract, the P156 keys unchanged.
- **The LIVE caveat**: a regulation-34 business's ``reg34_caveat``
  becomes the classification's own notice ("This organisation is
  classified as a regulation 34 business — the regulation-33 numerator
  treatment does not apply"); the standard org keeps the P156 generic
  caveat.
- **DISCLOSURE-ONLY (the P156 decision holds)**: the classification is
  an org-managed fact, NEVER a compute input — the recovery rate and
  every computed figure are IDENTICAL in both classifications; the
  REVIEWED box-override path stays the reg-34 remedy (the
  refusal-to-invent doctrine).
- **The fail-safe reader**: a missing row reads ``standard``; a corrupt
  row (an out-of-vocabulary stored value) also reads ``standard`` — the
  disclosure never invents a classification the validator never wrote.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.gst.test_partial_exemption_completion_p156 import (
    _draft_return,
    _mirror_code,
    _residual_pool,
    _sale,
    create_test_contact,
)

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation, TaxCode

pytestmark = pytest.mark.django_db

GENERIC_CAVEAT_MARK = "non-regulation"
LIVE_CAVEAT_MARK = "classified as a regulation 34 business"


def _classified_return(test_organisation, test_accounts, test_tax_codes, value):
    """A computed return over the reg-35-satisfied substrate (the P156
    shape: taxable 100k + reg33 10k + non-reg33 3k + residual 450)."""
    from apps.core.services import org_policy_service
    from apps.gst.services import GSTReturnService

    org = test_organisation
    org_policy_service.set_policy(
        org, "gst_org_classification", {"classification": value}
    )
    contact = create_test_contact(org, is_customer=False)
    _sale(
        org,
        contact,
        test_tax_codes["SR"],
        test_accounts["4000"],
        Decimal("100000.00"),
        Decimal("9000.00"),
    )
    _sale(
        org,
        contact,
        _mirror_code(org, "ES33"),
        test_accounts["4000"],
        Decimal("10000.00"),
        Decimal("0.00"),
    )
    _sale(
        org,
        contact,
        test_tax_codes["ES"],
        test_accounts["4000"],
        Decimal("3000.00"),
        Decimal("0.00"),
    )
    _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
    ret = _draft_return(org)
    return GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)


class TestTheLiveDisclosure:
    def test_the_standard_org_keeps_the_generic_caveat(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        from apps.gst.serializers import GSTReturnDetailSerializer

        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _sale(
            org,
            contact,
            test_tax_codes["SR"],
            test_accounts["4000"],
            Decimal("100000.00"),
            Decimal("9000.00"),
        )
        _residual_pool(org, contact, test_accounts["5000"], Decimal("450.00"))
        ret = _draft_return(org)
        from apps.gst.services import GSTReturnService

        computed = GSTReturnService.generate_f5(org_id=org.id, return_id=ret.id)
        block = GSTReturnDetailSerializer(computed).data["apportionment"]
        assert block["org_classification"] == "standard"
        assert GENERIC_CAVEAT_MARK in block["reg34_caveat"], (
            "the P156 generic caveat survives for the standard org"
        )
        assert LIVE_CAVEAT_MARK not in block["reg34_caveat"]

    def test_the_reg34_org_carries_the_live_notice(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        from apps.gst.serializers import GSTReturnDetailSerializer

        computed = _classified_return(
            test_organisation, test_accounts, test_tax_codes,
            "regulation_34_business",
        )
        block = GSTReturnDetailSerializer(computed).data["apportionment"]
        assert block["org_classification"] == "regulation_34_business"
        assert LIVE_CAVEAT_MARK in block["reg34_caveat"], (
            "the classified org's caveat IS the classification notice"
        )
        assert "REVIEWED" in block["reg34_caveat"], (
            "the box-override remedy rides the notice"
        )

    def test_the_classification_is_disclosure_only(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The recovery rate and the computed basis are IDENTICAL under
        both classifications — the org-managed fact is never a compute
        input (the REVIEWED box-override path is the reg-34 remedy). The
        honest pin: re-serialize the SAME computed return with the
        classification flipped — only the disclosure keys may move."""
        from apps.core.services import org_policy_service
        from apps.gst.serializers import GSTReturnDetailSerializer

        computed = _classified_return(
            test_organisation, test_accounts, test_tax_codes, "standard"
        )
        block_std = GSTReturnDetailSerializer(computed).data["apportionment"]
        # the P156 pins survive the classification save unchanged
        assert block_std["reg35_test_satisfied"] is True
        assert block_std["recovery_rate"] == 97
        assert Decimal(block_std["numerator_used"]) == Decimal("110000.00")

        org_policy_service.set_policy(
            test_organisation,
            "gst_org_classification",
            {"classification": "regulation_34_business"},
        )
        block_34 = GSTReturnDetailSerializer(computed).data["apportionment"]
        assert block_34["org_classification"] == "regulation_34_business"
        assert block_34["recovery_rate"] == block_std["recovery_rate"], (
            "DISCLOSURE-ONLY: the classification never moves the compute"
        )
        assert Decimal(block_34["numerator_used"]) == Decimal(
            block_std["numerator_used"]
        )
        assert Decimal(block_34["denominator_used"]) == Decimal(
            block_std["denominator_used"]
        )
        assert Decimal(block_34["apportioned_input_tax"]) == Decimal(
            block_std["apportioned_input_tax"]
        )


class TestTheFailSafeReader:
    def test_the_missing_row_reads_standard(self, test_organisation) -> None:
        from apps.core.services import org_policy_service

        assert (
            org_policy_service.get_classification(test_organisation) == "standard"
        )

    def test_the_corrupt_row_also_reads_standard(self, test_organisation) -> None:
        """A stored out-of-vocabulary value (a pre-validator row, a direct
        DB poke) must NOT invent a classification — the reader fails to
        the standard disclosure."""
        from apps.core.models import OrganisationSetting
        from apps.core.services import org_policy_service

        OrganisationSetting.objects.create(
            org=test_organisation,
            setting_key="gst_org_classification",
            setting_value={"classification": "bank-ish"},
            description="the corrupt-row pin",
        )
        assert (
            org_policy_service.get_classification(test_organisation) == "standard"
        )
