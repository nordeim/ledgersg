"""P237 / Leg B (M04's audit-recommended minimum — the F8
retained-asset exact-box gate; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P237.md``).

The pre-fix posture (LSG13-M01 / LSG15-M05, both "Verified live and
at source" in the 2026-12-17 reports):

- declaration presence is the ONLY retained-asset filing blocker
  (P232's ``retained_assets_undeclared``); the checklist
  (``build_final_return_checklist``) is a READ surface by the
  P189/P111 doctrine (``never_blocks_filing: True``) — so a
  qualifying claimed-or-acquired OMV above S$10,000 with the
  going-concern exception NOT declared files with Boxes 1/6 both
  ZERO: a locally FILED statutory record omitting the deemed supply
  and its output tax (the reports' executed case: OMV S$10,000.01,
  output tax S$900.00 at 9% before filing-presentation rounding).

The fix this wave (the reports' own floor — "require exact reviewed
overrides and reject missing/understated values with a typed
``retained_asset_boxes_incomplete`` error. Keep the explicit zero
and exception paths"): at file time, AFTER the declaration gate,
derive the qualifying claimed-or-acquired conjunct sum from the
SCHEDULE (the declaration's own cross-check already pins it equal);
when it EXCEEDS S$10,000 (IRAS: output tax is due on the whole
value) and neither the explicit-none nor the going-concern
exception declaration stands, Box 1 must carry at least the
qualifying OMV and Box 6 at least the 9% output tax quantized to
cents (the filing-presentation precision — the reports' own
S$900.00 on S$10,000.01). Over-statement stays fileable (the
period's own supplies ride the same boxes — the gate rejects
MISSING/UNDERSTATED only, the audit's own words). The auto-include
compute (deriving the boxes at compute time) and the
cross-cancellation straddle family stay REGISTERED — their own
wave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from django.utils import timezone as dj_timezone

from apps.core.models import AppUser, GSTReturn, Organisation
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
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


@pytest.fixture
def draft_f8(
    test_organisation: Organisation, filed_period: GSTReturn
) -> GSTReturn:
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    return GSTReturnService.create_f8_final(org_id=test_organisation.id)


def _claim_asset(
    f8: GSTReturn,
    omv: str,
    *,
    description: str = "Company car (COE P237)",
    input_tax_claimed: bool = True,
    going_concern_transfer: bool = False,
) -> None:
    GSTReturnService.add_retained_asset(
        org_id=f8.org_id,
        return_id=f8.id,
        description=description,
        open_market_value=Decimal(omv),
        input_tax_claimed=input_tax_claimed,
        going_concern_transfer=going_concern_transfer,
    )


def _computed(f8: GSTReturn) -> GSTReturn:
    f8.status = "COMPUTED"
    f8.computed_at = dj_timezone.now()
    f8.save(update_fields=["status", "computed_at"])
    f8.refresh_from_db()
    return f8


def _reviewed(f8: GSTReturn) -> GSTReturn:
    f8.status = "REVIEWED"
    f8.computed_at = dj_timezone.now()
    f8.save(update_fields=["status", "computed_at"])
    f8.refresh_from_db()
    return f8


def _file(
    f8: GSTReturn,
    actor: AppUser,
    boxes: dict[str, str] | None = None,
) -> GSTReturn:
    decimal_boxes = (
        {name: Decimal(value) for name, value in boxes.items()} if boxes else None
    )
    return GSTReturnService.file_return(
        org_id=f8.org_id,
        return_id=f8.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P237-F8",
        boxes=decimal_boxes,
        override_reason=(
            "P237 fixture: the retained-asset routing figures" if boxes else None
        ),
    )


class TestTheExactBoxGateP237:
    def test_b1_the_audit_case_refuses_zero_boxes(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """THE RED row (the reports' executed case): one claimed
        asset OMV S$10,000.01, declared, COMPUTED, Boxes 1/6 zero →
        the TYPED ``retained_asset_boxes_incomplete`` carrying both
        numbers (the qualifying OMV and the 9% output tax)."""
        _claim_asset(draft_f8, "10000.01")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.01"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        with pytest.raises(ValidationError) as raised:
            _file(_computed(draft_f8), test_user)
        assert raised.value.code == "retained_asset_boxes_incomplete"
        message = str(raised.value)
        assert "10000.01" in message, "the qualifying OMV rides the refusal"
        assert "900.00" in message, "the 9% output tax rides the refusal"

    def test_b2_the_exact_routing_files(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The remedy: Box 1 routed with the whole OMV and Box 6 with
        the 9% output tax (the cent-quantized presentation figure) →
        the F8 files."""
        _claim_asset(draft_f8, "10000.01")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.01"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        filed = _file(
            _reviewed(draft_f8),
            test_user,
            boxes={
                "box1_std_rated_supplies": "10000.01",
                "box6_output_tax": "900.00",
            },
        )
        assert filed.status == "FILED"
        assert filed.box1_std_rated_supplies == Decimal("10000.0100")
        assert filed.box6_output_tax == Decimal("900.0000")

    def test_b3_overstated_boxes_still_file(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """Over-statement is the period's-own-supplies family (the
        final return carries the period's supplies beside the deemed
        supply) — the gate rejects missing/understated only."""
        _claim_asset(draft_f8, "10000.01")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.01"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        filed = _file(
            _reviewed(draft_f8),
            test_user,
            boxes={
                "box1_std_rated_supplies": "20000.00",
                "box6_output_tax": "1800.00",
            },
        )
        assert filed.status == "FILED"

    def test_b4_an_understated_box6_refuses(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The understatement half: Box 1 routed but Box 6 one cent
        under the 9% figure → the typed refusal."""
        _claim_asset(draft_f8, "10000.01")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.01"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        with pytest.raises(ValidationError) as raised:
            _file(
                _reviewed(draft_f8),
                test_user,
                boxes={
                    "box1_std_rated_supplies": "10000.01",
                    "box6_output_tax": "899.99",
                },
            )
        assert raised.value.code == "retained_asset_boxes_incomplete"

    def test_b5_an_understated_box1_refuses(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The value half: Box 6 routed but Box 1 one cent under the
        qualifying OMV → the typed refusal (the supply value is the
        missing figure)."""
        _claim_asset(draft_f8, "10000.01")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.01"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        with pytest.raises(ValidationError) as raised:
            _file(
                _reviewed(draft_f8),
                test_user,
                boxes={
                    "box1_std_rated_supplies": "10000.00",
                    "box6_output_tax": "900.00",
                },
            )
        assert raised.value.code == "retained_asset_boxes_incomplete"

    def test_b6_the_threshold_boundary_is_exceeding_only(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The IRAS boundary: a qualifying OMV of exactly S$10,000.00
        does NOT exceed the threshold — no output tax is due on the
        retained assets, the gate skips, the F8 files with its
        period's own (here zero) boxes."""
        _claim_asset(draft_f8, "10000.00")
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("10000.00"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        filed = _file(_computed(draft_f8), test_user)
        assert filed.status == "FILED"

    def test_b7_the_going_concern_exception_path_files(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The exception path (the audit's own acceptance): a
        qualifying asset (claimed — inside the conjunct class, above
        the threshold) whose whole business left with the
        going-concern transfer, the exception declared (every row
        transfer-flagged) → no deemed supply, the gate skips."""
        _claim_asset(
            draft_f8,
            "45000.00",
            input_tax_claimed=True,
            going_concern_transfer=True,
        )
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("45000.00"),
            retained_assets_none=False,
            going_concern_exception=True,
            actor_id=test_user.id,
        )
        filed = _file(_computed(draft_f8), test_user)
        assert filed.status == "FILED"

    def test_b8_the_explicit_none_path_files(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The explicit-zero path: no schedule, the 'no retained
        assets' declaration → the gate skips (nothing to route)."""
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("0"),
            retained_assets_none=True,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        filed = _file(_computed(draft_f8), test_user)
        assert filed.status == "FILED"

    def test_b9_the_unclaimed_unacquired_class_stays_outside(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The P195/H-06 conjunct doctrine (the mixed-histories
        shape): a never-claimed, never-acquired OMV of S$50,000
        stays OUTSIDE the class — the qualifying sum is the claimed
        row's S$5,000 alone (declared total 5,000, the cross-check's
        own honest shape), below the threshold → the gate skips."""
        _claim_asset(
            draft_f8,
            "50000.00",
            input_tax_claimed=False,
            description="Land (never-claimed, outside the class)",
        )
        _claim_asset(
            draft_f8,
            "5000.00",
            input_tax_claimed=True,
            description="Company car (COE P237-MIX)",
        )
        GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("5000.00"),
            retained_assets_none=False,
            going_concern_exception=False,
            actor_id=test_user.id,
        )
        filed = _file(_computed(draft_f8), test_user)
        assert filed.status == "FILED"
