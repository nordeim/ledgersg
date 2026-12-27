"""P319/E2 (r3's I-03) — the F8 deemed-tax rate derived from the SR
code in force at the tax point.

The pre-fix posture: BOTH the compute-time deemed tax and the
file-time exact-box gate hard-code ``Decimal("0.09")`` — the 9%
standard-rate literal. The tax-code table already carries the
effective-dated rate history (SR: 0.07 -> 2022-12-31, 0.08 ->
2023-12-31, 0.09 -> 2024-01-01), and the seeded rates are the
platform's own source of truth — the literal is a frozen copy that
would silently diverge the day a rate row changes.

The fix: the rate derives from the org's SR code in force at the
return's tax point (``TaxCodeService.get_tax_code_by_code(org,
"SR", as_of=period_end)`` — the org-scoped row wins over the system
row; the literal remains only the no-code-in-force fallback).

The pin: an org-scoped SR row effective over the F8's window at 8%
routes the deemed tax at 8% (both the compute and the filing gate),
and the seeded 9% posture is unchanged where no override row exists.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import AppUser, GSTReturn, Organisation, TaxCode
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


@pytest.fixture
def filed_period(test_organisation: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        filed_at=date(2026, 2, 10),
        filed_by=None,
        iras_confirmation="IRAS-ACK-P319",
        **_FILED_BOXES,
    )


@pytest.fixture
def draft_f8(
    test_organisation: Organisation, filed_period: GSTReturn
) -> GSTReturn:
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    return GSTReturnService.create_f8_final(org_id=test_organisation.id)


def _claim_asset(f8: GSTReturn, omv: str) -> None:
    from apps.core.models import RetainedAsset

    RetainedAsset.objects.create(
        org_id=f8.org_id,
        return_obj_id=f8.id,
        description="Company car (P319 rate derivation)",
        open_market_value=Decimal(omv),
        input_tax_claimed=True,
    )


def _declare(f8: GSTReturn, actor: AppUser, total: str) -> None:
    GSTReturnService.declare_final_return(
        org_id=f8.org_id,
        return_id=f8.id,
        retained_assets_total_omv=Decimal(total),
        retained_assets_none=False,
        going_concern_exception=False,
        actor_id=actor.id,
    )


def _compute(f8: GSTReturn) -> GSTReturn:
    computed = GSTReturnService.generate_f5(
        org_id=f8.org_id, return_id=f8.id, force_recalculate=True
    )
    computed.refresh_from_db()
    return computed


def _org_sr_rate_row(
    org: Organisation, rate: Decimal, *, effective_from: date = date(2024, 1, 1)
) -> TaxCode:
    """An org-scoped SR rate row effective over the F8's window — the
    org-scoped row wins over the system row (the resolution rule)."""
    return TaxCode.objects.create(
        org=org,
        code="SR",
        name=f"SR (org rate {rate})",
        description="the org's own effective SR rate",
        rate=rate,
        is_gst_charged=True,
        is_output=True,
        is_input=False,
        is_claimable=True,
        effective_from=effective_from,
    )


class TestTheDeemedTaxRateDerivationP319:
    def test_e2_a_the_compute_derives_the_rate_from_the_sr_code(
        self,
        draft_f8: GSTReturn,
        test_user: AppUser,
        test_organisation: Organisation,
    ) -> None:
        """THE exhibit: the org's SR code in force at the F8's period
        carries 8% — the deemed supply's output tax computes at 8%
        (S$800.00 on the S$10,000.01 qualifying OMV), never the frozen
        9% literal (S$900.00)."""
        _org_sr_rate_row(test_organisation, Decimal("0.08"))
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        assert computed.status == "COMPUTED"
        assert computed.box1_std_rated_supplies == Decimal("10000.01")
        assert computed.box6_output_tax == Decimal("800.00"), (
            "the output tax derives from the SR code in force (8%), not "
            "the 9% literal"
        )
        assert computed.box8_net_gst == Decimal("800.00")

    def test_e2_b_the_seeded_nine_percent_posture_holds(
        self,
        draft_f8: GSTReturn,
        test_user: AppUser,
        test_organisation: Organisation,
    ) -> None:
        """The control: with no org-scoped rate row, the seeded system
        SR row (0.09) drives the deemed tax — the current statutory
        posture is unchanged."""
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        assert computed.box6_output_tax == Decimal("900.00"), (
            "the seeded 9% row drives the deemed tax where no override "
            "row exists"
        )

    def test_e2_c_the_filing_gate_derives_the_same_rate(
        self,
        draft_f8: GSTReturn,
        test_user: AppUser,
        test_organisation: Organisation,
        test_tax_codes: Any,
    ) -> None:
        """The file-time exact-box gate derives the same rate: the org
        SR row at 8% makes the expected Box 6 the 8% tax (S$800.00 on
        the S$10,000.01 OMV) — a tender below THAT is the typed
        refusal (the gate's own arithmetic on the derived rate)."""
        _org_sr_rate_row(
            test_organisation,
            Decimal("0.08"),
            effective_from=date(2025, 1, 1),
        )
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        # the p237 family's own fixture posture: the direct status flip
        # (no review stamps — the gate lane the fixture owns)
        draft_f8.status = "REVIEWED"
        draft_f8.save(update_fields=["status"])
        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P319-E2C",
                boxes={
                    "box1_std_rated_supplies": Decimal("10000.01"),
                    "box6_output_tax": Decimal("700.00"),
                },
                override_reason="the understated tender the gate refuses",
            )
        assert err.value.code == "retained_asset_boxes_incomplete", (
            "the under-8% tender refuses at the gate"
        )
        assert "S$800.00" in str(err.value), (
            "the refusal names the 8%-derived expected tax, not the 9% "
            "literal"
        )
