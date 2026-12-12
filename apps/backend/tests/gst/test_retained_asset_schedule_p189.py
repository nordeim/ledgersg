"""P189 / audit 2's M-08 — the F8 retained-asset schedule + the
final-return checklist.

The 2026-12-11 independent audit (report 2, M-08): "F8 retained-asset
GST is a disclosure, not a complete filing workflow … P111 explicitly
assigns the $10,000 retained-asset rule to a disclosure. No reviewed
model captures retained-asset open market value, historical input tax
or going-concern exceptions. IRAS requires applicable retained assets
and certain pre-cancellation supplies in Box 1/6. Fix / test: Add a
retained-asset schedule and final-return checklist with explicit
zero/exception declarations and filing-declaration evidence. Test
below/above $10,000, mixed input-tax histories, going concern and
late invoices."

The P189 contract (docs/REMEDIATION_PLAN_2026-12-11_P189.md §1):

- **the schedule is a TABLE** — ``gst.retained_asset`` (schema rung
  v1.2.52 ADDITIVE-ONLY, the P186 ``reminder_delivery`` template):
  one row per retained asset on the F8, each carrying the open
  market value, the ``input_tax_claimed`` boolean (the audit's
  "historical input tax"), and the ``going_concern_transfer`` flag;
- **the declarations ride the return** — the
  ``retained_asset_declaration`` JSONB column on ``gst."return"``
  (the P151 doctrine: NULL = a pre-rung F8, the honest state): the
  operator's explicit total, the explicit ZERO declaration
  (``retained_assets_none``), and the explicit EXCEPTION declaration
  (``going_concern_exception``);
- **the checklist is a READ SURFACE, never a filing blocker** (the
  reg-28/P111 disclosure doctrine): five rows on the F8 detail
  serializer, each ``{item, done, detail}``, with
  ``never_blocks_filing: True`` carried from the P111 block;
- **the API surface** (the P156 ``incidental-exempt`` precedent):
  ``POST /gst/returns/{id}/retained-assets/`` (add) ·
  ``DELETE /gst/returns/{id}/retained-assets/{asset_id}/`` (remove) ·
  ``POST /gst/returns/{id}/declare-final/`` (the three declarations)
  — CanFileGST-gated, F8-only, DRAFT/REVIEWED only (a FILED F8's
  declarations are the statutory record, immutable);
- **Box 1/6 routing stays the operator's own overrides** — the
  platform never computes the output tax on the schedule (the
  audit's own confidence note: a completeness gap, not a claim every
  F8 is wrong).

The 16 rows: 4 schedule · 4 declaration · 3 threshold · 2 checklist ·
2 mixed-history · 1 API.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_period(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p111 fixture shape — the
    F8's segment source)."""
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
    """A DRAFT F8 on the filed period (the P111 shape: dereg
    2026-04-30, the segment Feb 1 → Apr 30)."""
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    return GSTReturnService.create_f8_final(org_id=test_organisation.id)


# ---------------------------------------------------------------------------
# 1. the schedule rows
# ---------------------------------------------------------------------------


class TestTheSchedule:
    def test_add_writes_the_row(self, draft_f8) -> None:
        asset = GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Company car (COE ABC1234)",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
            source_document_ref="FA-2024-018",
        )
        assert asset.description == "Company car (COE ABC1234)"
        assert asset.open_market_value == Decimal("45000.00")
        assert asset.input_tax_claimed is True
        assert asset.going_concern_transfer is False
        assert str(asset.org_id) == str(draft_f8.org_id)

    def test_a_duplicate_description_is_refused(self, draft_f8) -> None:
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Machinery lathe",
            open_market_value=Decimal("4000.00"),
            input_tax_claimed=True,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.add_retained_asset(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                description="Machinery lathe",
                open_market_value=Decimal("5000.00"),
                input_tax_claimed=True,
            )
        assert "already on the schedule" in str(exc.value)

    def test_remove_deletes_the_row(self, draft_f8) -> None:
        asset = GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Laptop fleet",
            open_market_value=Decimal("1200.00"),
            input_tax_claimed=True,
        )
        GSTReturnService.remove_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            asset_id=asset.id,
        )
        from apps.core.models import RetainedAsset

        assert not RetainedAsset.objects.filter(id=asset.id).exists()

    def test_a_non_f8_return_refuses_the_schedule(self, filed_period) -> None:
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.add_retained_asset(
                org_id=filed_period.org_id,
                return_id=filed_period.id,
                description="Not an F8",
                open_market_value=Decimal("100.00"),
                input_tax_claimed=True,
            )
        assert "F8" in str(exc.value)


# ---------------------------------------------------------------------------
# 2. the declaration rows
# ---------------------------------------------------------------------------


class TestTheDeclarations:
    def test_a_declared_total_must_match_the_schedule_sum(self, draft_f8) -> None:
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Car",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
        )
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe",
            open_market_value=Decimal("4000.00"),
            input_tax_claimed=True,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.declare_final_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                retained_assets_total_omv=Decimal("50000.00"),  # sum is 49000
                retained_assets_none=False,
                going_concern_exception=False,
            )
        assert "49000" in str(exc.value) and "50000" in str(exc.value)

    def test_the_none_declaration_requires_an_empty_schedule(self, draft_f8) -> None:
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Car",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.declare_final_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                retained_assets_total_omv=Decimal("0"),
                retained_assets_none=True,
                going_concern_exception=False,
            )
        assert "schedule is not empty" in str(exc.value)

    def test_the_going_concern_exception_requires_uniform_rows(self, draft_f8) -> None:
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Car",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
            going_concern_transfer=True,
        )
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe (kept, not transferred)",
            open_market_value=Decimal("4000.00"),
            input_tax_claimed=True,
            going_concern_transfer=False,
        )
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.declare_final_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                retained_assets_total_omv=Decimal("49000.00"),
                retained_assets_none=False,
                going_concern_exception=True,
            )
        assert "going-concern" in str(exc.value)

    def test_a_filed_f8_refuses_the_declaration(self, draft_f8) -> None:
        draft_f8.status = "FILED"
        draft_f8.save(update_fields=["status"])
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.declare_final_return(
                org_id=draft_f8.org_id,
                return_id=draft_f8.id,
                retained_assets_total_omv=Decimal("0"),
                retained_assets_none=True,
                going_concern_exception=False,
            )
        assert "immutable" in str(exc.value)


# ---------------------------------------------------------------------------
# 3. the threshold rows (below / above $10,000)
# ---------------------------------------------------------------------------


class TestTheTenThousandThreshold:
    def test_below_the_threshold_is_named(self, draft_f8) -> None:
        from apps.gst.services.return_service import build_final_return_checklist

        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe",
            open_market_value=Decimal("8000.00"),
            input_tax_claimed=True,
        )
        checklist = build_final_return_checklist(draft_f8)
        omv_item = next(i for i in checklist["items"] if i["item"] == "omv_threshold_tested")
        assert "does not exceed" in omv_item["detail"]
        assert omv_item["done"] is True

    def test_above_the_threshold_is_named_with_the_routing(self, draft_f8) -> None:
        from apps.gst.services.return_service import build_final_return_checklist

        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Car",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
        )
        checklist = build_final_return_checklist(draft_f8)
        omv_item = next(i for i in checklist["items"] if i["item"] == "omv_threshold_tested")
        assert "exceeds $10,000" in omv_item["detail"]
        assert "Box 1" in omv_item["detail"] and "Box 6" in omv_item["detail"]

    def test_the_test_rides_the_declared_total_when_present(self, draft_f8) -> None:
        from apps.gst.services.return_service import build_final_return_checklist

        declared = GSTReturnService.declare_final_return(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            retained_assets_total_omv=Decimal("0"),
            retained_assets_none=True,
            going_concern_exception=False,
        )
        checklist = build_final_return_checklist(declared)
        total_item = next(i for i in checklist["items"] if i["item"] == "total_declared")
        omv_item = next(i for i in checklist["items"] if i["item"] == "omv_threshold_tested")
        assert total_item["done"] is True
        assert "declared" in omv_item["detail"].lower()


# ---------------------------------------------------------------------------
# 4. the checklist rows (the read surface)
# ---------------------------------------------------------------------------


class TestTheChecklist:
    def _detail(self, gst_return: GSTReturn) -> dict:
        from apps.gst.serializers import GSTReturnDetailSerializer

        return dict(GSTReturnDetailSerializer(gst_return).data)

    def test_the_checklist_rides_the_f8_detail(self, draft_f8) -> None:
        payload = self._detail(draft_f8)
        assert "final_return_checklist" in payload
        checklist = payload["final_return_checklist"]
        assert checklist["never_blocks_filing"] is True
        assert {i["item"] for i in checklist["items"]} == {
            "schedule_entered",
            "total_declared",
            "omv_threshold_tested",
            "going_concern_declared",
            "box1_box6_routed",
        }

    def test_a_fresh_f8_shows_the_preflight_view(self, draft_f8) -> None:
        payload = self._detail(draft_f8)
        checklist = payload["final_return_checklist"]
        assert all(i["done"] is False for i in checklist["items"]), (
            "a fresh DRAFT F8 with nothing declared shows every item open "
            "(the operator's pre-flight view)"
        )


# ---------------------------------------------------------------------------
# 5. the mixed-history rows (the audit's "mixed input-tax histories")
# ---------------------------------------------------------------------------


class TestTheMixedHistories:
    def test_the_threshold_scope_excludes_the_never_claimed_class(self, draft_f8) -> None:
        """P195 in-step re-aim: the row was
        ``test_the_threshold_scope_names_the_claimed_class_only`` —
        the doctrine widened to the claimed-OR-acquired conjunct
        (report 2's H-06), so the name's "claimed class only" is
        stale; the LOGIC stands: the never-claimed, never-acquired
        class stays OUTSIDE the $10,000 test."""
        from apps.gst.services.return_service import build_final_return_checklist

        # claimed: 8000; never-claimed-never-acquired: 9000 — the
        # conjunct class alone is UNDER the threshold; the naive sum
        # would be over
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Lathe (input tax claimed)",
            open_market_value=Decimal("8000.00"),
            input_tax_claimed=True,
        )
        GSTReturnService.add_retained_asset(
            org_id=draft_f8.org_id,
            return_id=draft_f8.id,
            description="Land (no input tax claimed)",
            open_market_value=Decimal("9000.00"),
            input_tax_claimed=False,
            acquired_as_going_concern=False,
        )
        checklist = build_final_return_checklist(draft_f8)
        omv_item = next(i for i in checklist["items"] if i["item"] == "omv_threshold_tested")
        assert "does not exceed" in omv_item["detail"], (
            "the never-claimed, never-acquired class stays outside the "
            "$10,000 test (IRAS: the class is the claimed-or-acquired "
            "conjunct) — 8000 in the conjunct class vs the 17000 "
            "naive sum"
        )

    def test_the_schedule_read_carries_both_classes(self, draft_f8) -> None:
        from apps.gst.services.return_service import build_final_return_checklist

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
            description="Land (not claimed)",
            open_market_value=Decimal("9000.00"),
            input_tax_claimed=False,
        )
        checklist = build_final_return_checklist(draft_f8)
        schedule_item = next(i for i in checklist["items"] if i["item"] == "schedule_entered")
        assert schedule_item["done"] is True
        assert "2" in schedule_item["detail"]


# ---------------------------------------------------------------------------
# 6. the API row (the seam shapes)
# ---------------------------------------------------------------------------


class TestTheApiSeams:
    def test_the_url_routes_exist(self) -> None:
        from django.urls import reverse

        # the org-scoped mount: /api/v1/<org>/gst/... (the app_name
        # namespace rides the include)
        assert reverse("gst:gst-return-retained-assets", args=[UUID_ORG, UUID_RET]) == (
            f"/api/v1/{UUID_ORG}/gst/returns/{UUID_RET}/retained-assets/"
        )
        assert reverse(
            "gst:gst-return-retained-asset-row",
            args=[UUID_ORG, UUID_RET, UUID_ASSET],
        ) == (
            f"/api/v1/{UUID_ORG}/gst/returns/{UUID_RET}/retained-assets/{UUID_ASSET}/"
        )
        assert reverse("gst:gst-return-declare-final", args=[UUID_ORG, UUID_RET]) == (
            f"/api/v1/{UUID_ORG}/gst/returns/{UUID_RET}/declare-final/"
        )


UUID_ORG = "00000000-0000-0000-0000-000000000001"
UUID_RET = "00000000-0000-0000-0000-000000000002"
UUID_ASSET = "00000000-0000-0000-0000-000000000003"
