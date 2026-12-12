"""
P195 (report 2's H-06) — the F8 retained-asset threshold's missing
incoming-going-concern class.

The audit's finding: the S$10,000 calculation includes only rows
where ``input_tax_claimed`` is true. The model has an OUTGOING
``going_concern_transfer`` flag for the whole-business exception, but
no independent fact for assets ACQUIRED as part of a business
transferred as a going concern.

The IRAS basis (re-fetched live this cycle, "Cancelling GST
Registration"): the $10,000 class is the CONJUNCT — "assets on which
input tax has been claimed; and any assets which were obtained by you
as part of the business assets transferred to you as a going concern
from a GST-registered person".

The fix's shape:

  * schema rung **v1.2.55** adds
    ``gst.retained_asset.acquired_as_going_concern`` (BOOLEAN NOT
    NULL DEFAULT FALSE — ADD COLUMN ONLY; the census holds at
    41/137/35);
  * the fact is DISTINCT from the outgoing ``going_concern_transfer``
    exception flag (an asset can honestly be both — acquired via TOGC
    in year 1, leaving with the final TOGC);
  * the MES/A3PL deemed-claimed class rides the EXISTING
    ``input_tax_claimed`` boolean (its help_text already reads "(or
    deemed claimed)") — no new knob;
  * the three threshold surfaces re-aim to the conjunct
    ``input_tax_claimed OR acquired_as_going_concern``: the
    checklist's threshold sum, ``declare_final_return``'s cross-check
    sum, and the checklist's effective total;
  * the declaration JSONB GAINS ``threshold_class_sum`` beside
    ``claimed_class_sum`` (additive — the P151 doctrine: NULL/old
    rows simply lack the key);
  * the disclosure block's ``assets_rule`` + the checklist wording
    re-aim to the conjunct class;
  * NO historical inference: pre-rung rows read FALSE; the operator
    re-states the fact on the live schedule (the audit's own
    doctrine).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn, RetainedAsset
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_period(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p111 fixture shape — the
    F8's segment source; the derived-box CHECKs satisfied)."""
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


@pytest.fixture
def draft_f8(test_organisation, filed_period) -> GSTReturn:
    """A DRAFT F8 on the filed period (the P189 fixture shape: dereg
    2026-04-30, the segment Feb 1 → Apr 30)."""
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    return GSTReturnService.create_f8_final(org_id=test_organisation.id)


def _omv_item(gst_return: GSTReturn) -> dict:
    from apps.gst.services.return_service import build_final_return_checklist

    checklist = build_final_return_checklist(gst_return)
    return next(i for i in checklist["items"] if i["item"] == "omv_threshold_tested")


# ---------------------------------------------------------------------------
# 1. the fact itself (the column + the model + the API seams)
# ---------------------------------------------------------------------------


class TestTheAcquiredFact:
    def test_the_model_and_table_carry_the_fact(self, draft_f8) -> None:
        """The incoming-going-concern fact lands on the row (the rung
        v1.2.55 column), reads back through the ORM, and defaults
        FALSE for the callers that never state it."""
        asset = GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        assert asset.acquired_as_going_concern is True
        row = RetainedAsset.objects.get(pk=asset.pk)
        assert row.acquired_as_going_concern is True

    def test_the_fact_defaults_false(self, draft_f8) -> None:
        asset = GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Forklift",
            open_market_value=Decimal("1200.00"),
            input_tax_claimed=True,
        )
        assert asset.acquired_as_going_concern is False

    def test_the_api_serializer_accepts_the_flag(self) -> None:
        from apps.gst.serializers import GSTRetainedAssetSerializer

        payload = {
            "description": "Commercial oven",
            "open_market_value": "18000.5000",
            "input_tax_claimed": False,
            "acquired_as_going_concern": True,
        }
        serializer = GSTRetainedAssetSerializer(data=payload)
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["acquired_as_going_concern"] is True

    def test_the_schedule_read_carries_the_fact(self, draft_f8) -> None:
        from apps.gst.serializers import GSTReturnDetailSerializer

        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        payload = dict(GSTReturnDetailSerializer(draft_f8).data)
        schedule = payload["retained_asset_schedule"]
        assert schedule[0]["acquired_as_going_concern"] is True


# ---------------------------------------------------------------------------
# 2. the threshold conjunct (the $10,000 test's class)
# ---------------------------------------------------------------------------


class TestTheThresholdConjunct:
    def test_the_acquired_class_counts_toward_the_threshold(self, draft_f8) -> None:
        """claimed=False + acquired=True + OMV 45,000: the acquired
        class ALONE crosses the $10,000 threshold (the pre-fix bug
        understated it to 0 — the audit's understate-and-omit shape)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        item = _omv_item(draft_f8)
        assert "exceeds $10,000" in item["detail"]
        assert item["done"] is True

    def test_the_conjunct_sum_crosses_the_threshold(self, draft_f8) -> None:
        """claimed 8,000 + acquired 4,000 = 12,000 — the two classes
        SUM in the test (each alone would stay under)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe (claimed)",
            open_market_value=Decimal("8000.00"),
            input_tax_claimed=True,
        )
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Van (acquired via going concern)",
            open_market_value=Decimal("4000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        item = _omv_item(draft_f8)
        assert "exceeds $10,000" in item["detail"]

    def test_the_neither_flagged_row_stays_outside(self, draft_f8) -> None:
        """claimed=False + acquired=False (the never-claimed class,
        e.g. input-taxed land) stays OUTSIDE the threshold — the
        conjunct ADDS the acquired class, it does not widen to every
        row (the P189 mixed-histories doctrine stands)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Land (no input tax claimed)",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=False,
        )
        item = _omv_item(draft_f8)
        assert "does not exceed" in item["detail"]

    def test_the_declared_total_cross_check_accepts_the_acquired_class(
        self, draft_f8
    ) -> None:
        """The declared total must equal the CONJUNCT sum: 45,000 on
        the acquired-only schedule ACCEPTS (the pre-fix shape refused
        — the total never matched a claimed-class-only sum)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        declared = GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("45000.00"),
            retained_assets_none=False,
            going_concern_exception=False,
        )
        assert declared.retained_asset_declaration is not None
        assert declared.retained_asset_declaration["retained_assets_total_omv"] == (
            "45000.00"
        )

    def test_the_mismatch_refusal_names_the_conjunct_class(self, draft_f8) -> None:
        """A declared total that matches NEITHER class answers the
        typed mismatch carrying the conjunct class's own wording (the
        class the cross-check sums)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.declare_final_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                retained_assets_total_omv=Decimal("44000.00"),
                retained_assets_none=False,
                going_concern_exception=False,
            )
        assert "acquired" in str(exc.value), (
            "the cross-check's refusal must name the conjunct class "
            "(the claimed-or-acquired sum the declared total answers)"
        )


# ---------------------------------------------------------------------------
# 3. the declaration JSONB (the additive key) + the disclosure copy
# ---------------------------------------------------------------------------


class TestTheDeclarationAndDisclosure:
    def test_the_declaration_carries_both_class_sums(self, draft_f8) -> None:
        """``threshold_class_sum`` rides the declaration BESIDE
        ``claimed_class_sum`` — the two numbers differ exactly when an
        acquired-as-going-concern row exists (the additive P151
        doctrine: old rows lack the key, never a rewrite)."""
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe (claimed)",
            open_market_value=Decimal("8000.00"),
            input_tax_claimed=True,
        )
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Van (acquired via going concern)",
            open_market_value=Decimal("4000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        declared = GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("12000.00"),
            retained_assets_none=False,
            going_concern_exception=False,
        )
        declaration = declared.retained_asset_declaration
        # the DB column is NUMERIC(19,4) — the sums carry the DB scale
        assert declaration["claimed_class_sum"] == "8000.0000"
        assert declaration["threshold_class_sum"] == "12000.0000"

    def test_the_disclosure_names_the_acquired_class(self, draft_f8) -> None:
        """The F8 detail's ``assets_rule`` copy tells the WHOLE rule —
        the claimed class AND the acquired-as-going-concern class
        (the pre-fix copy quoted only the claimed half)."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        payload = dict(GSTReturnDetailSerializer(draft_f8).data)
        rule = payload["final_return_disclosure"]["assets_rule"]
        assert "going concern" in rule
        assert "acquired" in rule or "obtained" in rule, (
            "the disclosure's class wording must include the "
            "incoming going-concern acquisition (IRAS: assets obtained "
            "as part of a business transferred as a going concern JOIN "
            "the claimed class in the $10,000 test)"
        )
