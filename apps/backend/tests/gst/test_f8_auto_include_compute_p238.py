"""P238 / M04-deeper — the F8 auto-include compute + the
cross-cancellation straddle family (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P238.md``; the ADR: ADR-P238 in
the same file).

The pre-fix posture (LSG13-M01's recommended fix, first half — the
P237 wave landed the FILE-time half, the typed
``retained_asset_boxes_incomplete`` refusal; the COMPUTE half stayed
REGISTERED as this wave):

- ``generate_f5`` has NO F8 branch — the boxes come from
  ``get_f5_box_amounts`` over the segment window (the documents) and
  the retained-asset schedule NEVER enters the compute. The P189
  schedule contract froze the P111 disclosure doctrine ("the platform
  never computes the output tax on the schedule … the supply is a
  document the operator issues via the existing Box 1/6 override
  surface") — so a qualifying claimed-or-acquired OMV above S$10,000
  computed with Boxes 1/6 zero, and the operator had to hand-route
  the deemed supply through REVIEWED overrides to clear the P237
  gate.

ADR-P238 (the compute seam's own decision record): the qualifying
class (the schedule rows where ``input_tax_claimed OR
acquired_as_going_concern`` — the P195/H-06 conjunct class, the
$10,000 test's own scope) EXCEEDING S$10,000 with neither the
going-concern exception nor the explicit-none declaration standing
now derives into the statutory boxes AT COMPUTE — Box 1 += the
qualifying OMV, Box 6 += the output tax quantized to cents
ROUND_HALF_UP (the reports' own S$900.00 on the S$10,000.01 case),
Box 4/Box 8 re-derived (the chk_box4_total / chk_box8_net
identities), the 18/20 pair re-derived via the shared
``_derive_igds_boxes`` helper. The placement sits AFTER the
partial-exemption apportionment (the deemed supply rides Boxes 1/6
directly per the IRAS box rule; the reg-28/para-7.2 bases stay on
the trading-period figures). The double-count question is closed by
construction: every recompute re-reads the base boxes fresh from the
documents and re-adds the deemed supply exactly once.

What does NOT change: the P237 file-time gate (the backstop for the
override path), the operator's box-override surface (over-statement
files), the going-concern exception and explicit-none paths, the
FILED/AMENDED immutability, the segment re-derivation (windows only,
never boxes), the SQL twin (``gst.compute_f5_return`` creates its
own F5 rows and never serves the F8 journey).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import AppUser, GSTReturn, InvoiceLine, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ImmutabilityError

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
    """A FILED F5 for January — the F8's segment derives from its
    end (2026-02-01 → the 2026-04-30 deregistration date)."""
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
    description: str = "Company car (COE P238)",
    input_tax_claimed: bool = True,
    going_concern_transfer: bool = False,
    acquired_as_going_concern: bool = False,
) -> None:
    from apps.core.models import RetainedAsset

    RetainedAsset.objects.create(
        org_id=f8.org_id,
        return_obj_id=f8.id,
        description=description,
        open_market_value=Decimal(omv),
        input_tax_claimed=input_tax_claimed,
        going_concern_transfer=going_concern_transfer,
        acquired_as_going_concern=acquired_as_going_concern,
    )


def _declare(
    f8: GSTReturn,
    actor: AppUser,
    total: str,
    *,
    none: bool = False,
    exception: bool = False,
) -> None:
    GSTReturnService.declare_final_return(
        org_id=f8.org_id,
        return_id=f8.id,
        retained_assets_total_omv=Decimal(total),
        retained_assets_none=none,
        going_concern_exception=exception,
        actor_id=actor.id,
    )


def _seed_segment_sale(
    org: Organisation, net: str, gst: str, issue: date, tax_code: Any, account: Any
) -> Any:
    """An APPROVED standard-rated sale INSIDE the F8's final segment —
    the trading supplies the deemed supply straddles (LSG13-M01's
    acceptance evidence: "straddling-supply cases produce exact Boxes
    1/6" — the period's own supplies and the retained-asset deemed
    supply coexist in the same boxes)."""
    from tests.conftest import create_test_contact, create_test_invoice

    contact = create_test_contact(org)
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=issue,
        due_date=date(issue.year, issue.month, 28),
        status="APPROVED",
        total_excl=Decimal(net),
        gst_total=Decimal(gst),
        total_incl=Decimal(net) + Decimal(gst),
        document_number=f"INV-P238-{issue:%m%d}-{net}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="segment trading supply",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal(net),
        tax_code=tax_code,
        tax_rate=tax_code.rate,
        line_amount=Decimal(net),
        gst_amount=Decimal(gst),
        total_amount=Decimal(net) + Decimal(gst),
        base_line_amount=Decimal(net),
        base_gst_amount=Decimal(gst),
    )
    return doc


def _compute(f8: GSTReturn, *, force: bool = False) -> GSTReturn:
    computed = GSTReturnService.generate_f5(
        org_id=f8.org_id, return_id=f8.id, force_recalculate=force
    )
    computed.refresh_from_db()
    return computed


class TestTheAutoIncludeCompute:
    def test_a1_the_audit_case_computes_the_deemed_supply(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """THE RED ROW: one claimed asset OMV S$10,000.01, declared,
        computed → the deemed supply lands in the statutory boxes —
        Box 1 the OMV, Box 6 the cents-quantized 9% output tax
        (S$900.00 on S$10,000.01), Boxes 4/8 the re-derived identities
        (today: the compute writes the documents' figures alone — the
        schedule never enters, Boxes 1/6 stay zero)."""
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        assert computed.status == "COMPUTED"
        assert computed.box1_std_rated_supplies == Decimal("10000.01"), (
            "the qualifying OMV routes into Box 1 at compute (ADR-P238)"
        )
        assert computed.box6_output_tax == Decimal("900.00"), (
            "the 9% output tax quantized to cents routes into Box 6"
        )
        assert computed.box4_total_supplies == Decimal("10000.01")
        assert computed.box8_net_gst == Decimal("900.00")
        assert computed.box18_net_gst_copy == Decimal("0")
        assert computed.box20_total_tax == Decimal("0"), (
            "the non-IGDS blank pair (the re-derived 18/20 identity)"
        )

    def test_a2_the_straddle_row_exact_boxes(
        self,
        draft_f8: GSTReturn,
        test_user: AppUser,
        test_organisation: Organisation,
        test_tax_codes: Any,
        test_accounts: Any,
    ) -> None:
        """LSG13-M01's straddling-supply case: the final segment
        carries ACTUAL standard-rated supplies (S$2,000 + S$180 GST,
        a segment-dated invoice) BESIDE the deemed supply — Box 1
        carries BOTH classes (12,000.01), Box 6 both GST figures
        (1,080.00): no double-count, no loss, the exact boxes."""
        _seed_segment_sale(
            test_organisation,
            "2000.00",
            "180.00",
            date(2026, 3, 15),
            test_tax_codes["SR"],
            test_accounts["4000"],
        )
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        assert computed.box1_std_rated_supplies == Decimal("12000.01")
        assert computed.box6_output_tax == Decimal("1080.00")
        assert computed.box4_total_supplies == Decimal("12000.01")
        assert computed.box8_net_gst == Decimal("1080.00")

    def test_a3_the_recompute_is_idempotent(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """A forced recompute re-reads the base boxes fresh from the
        documents and re-adds the deemed supply EXACTLY ONCE — the
        recomputed row is byte-identical (no compounding)."""
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        first = _compute(draft_f8)
        second = _compute(first, force=True)
        assert second.box1_std_rated_supplies == Decimal("10000.01")
        assert second.box6_output_tax == Decimal("900.00")
        assert second.box8_net_gst == Decimal("900.00")
        assert second.status == "COMPUTED"

    def test_a4_the_threshold_boundary_and_the_unclaimed_class(
        self, draft_f8: GSTReturn
    ) -> None:
        """The $10,000 test scopes to EXCEEDS (exactly S$10,000.00 →
        no deemed supply) and to the conjunct class (a never-claimed,
        never-acquired asset — whatever its OMV — never enters the
        boxes)."""
        _claim_asset(
            draft_f8,
            "10000.00",
            description="Boundary asset (P238)",
        )
        _claim_asset(
            draft_f8,
            "50000.00",
            description="Unclaimed asset (P238)",
            input_tax_claimed=False,
            acquired_as_going_concern=False,
        )
        computed = _compute(draft_f8)
        assert computed.box1_std_rated_supplies == Decimal("0")
        assert computed.box6_output_tax == Decimal("0")

    def test_a5_the_exception_and_none_paths_stay(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The going-concern exception (every row transfer-flagged,
        the whole business to a GST-registered person) and the
        explicit-none declaration are the no-deemed-supply paths —
        the compute respects both, exactly as the P237 file gate
        does."""
        # the exception: the claimed asset left with the business
        _claim_asset(
            draft_f8,
            "10000.01",
            going_concern_transfer=True,
        )
        _declare(draft_f8, test_user, "10000.01", exception=True)
        computed = _compute(draft_f8)
        assert computed.box1_std_rated_supplies == Decimal("0")
        assert computed.box6_output_tax == Decimal("0")

    def test_a5b_the_mixed_history_conjunct_sum(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The mixed-history schedule (LSG13-M01's own family): a
        claimed row (S$6,000.01) + a never-claimed row (S$9,000,
        outside the class) + an acquired-as-going-concern row
        (S$4,000, the incoming class) — the deemed supply rides the
        CONJUNCT sum alone (10,000.01 → S$900.00), the unclaimed
        S$9,000 never enters the boxes."""
        _claim_asset(
            draft_f8, "6000.01", description="Claimed van (P238)"
        )
        _claim_asset(
            draft_f8,
            "9000.00",
            description="Unclaimed lot (P238)",
            input_tax_claimed=False,
            acquired_as_going_concern=False,
        )
        _claim_asset(
            draft_f8,
            "4000.00",
            description="Acquired going concern (P238)",
            input_tax_claimed=False,
            acquired_as_going_concern=True,
        )
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        assert computed.box1_std_rated_supplies == Decimal("10000.01")
        assert computed.box6_output_tax == Decimal("900.00")

    def test_a6_the_journey_files_without_overrides(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The operator's journey simplification (the audit's own
        remedy shape): compute (the auto-include lands) → review →
        file WITHOUT box overrides → the FILED record carries the
        routed boxes — the P237 gate passes naturally, the manual
        REVIEWED-override workaround is no longer needed."""
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        GSTReturnService.review_return(
            org_id=computed.org_id, return_id=computed.id, reviewed_by_id=test_user.id
        )
        filed = GSTReturnService.file_return(
            org_id=computed.org_id,
            return_id=computed.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P238-F8",
            boxes=None,
            override_reason=None,
        )
        assert filed.status == "FILED"
        assert filed.box1_std_rated_supplies == Decimal("10000.0100")
        assert filed.box6_output_tax == Decimal("900.0000")
        assert filed.box8_net_gst == Decimal("900.0000")

    def test_a7a_filed_immutable_refuses_recompute(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The statutory record never recomputes (the existing
        immutability gate — the control row)."""
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        GSTReturnService.review_return(
            org_id=computed.org_id, return_id=computed.id, reviewed_by_id=test_user.id
        )
        filed = GSTReturnService.file_return(
            org_id=computed.org_id,
            return_id=computed.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P238-F8-IMM",
            boxes=None,
            override_reason=None,
        )
        assert filed.status == "FILED"
        with pytest.raises(ImmutabilityError) as raised:
            _compute(filed, force=True)
        assert "immutable" in str(raised.value).lower()

    def test_a7b_the_exception_after_compute_drops_the_supply(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        """The flags re-read EVERY compute: an F8 computed WITH the
        deemed supply, then exception-declared (the going-concern
        transfer confirmed), recomputes WITHOUT it — the deemed
        supply follows the live declaration state, never a stale
        figure."""
        _claim_asset(
            draft_f8, "10000.01", going_concern_transfer=True
        )
        # no declaration yet → the compute sees a qualifying schedule
        first = _compute(draft_f8)
        assert first.box1_std_rated_supplies == Decimal("10000.01")
        # the exception declaration lands AFTER the compute
        _declare(draft_f8, test_user, "10000.01", exception=True)
        second = _compute(first, force=True)
        assert second.box1_std_rated_supplies == Decimal("0")
        assert second.box6_output_tax == Decimal("0")


class TestTheChecklistHonesty:
    """The read surface (build_final_return_checklist): a COMPUTED
    F8 whose boxes carry the deemed supply reads the auto-include
    detail (the compute routed it — verify at review), never the
    stale "route … at filing" copy; the fresh-DRAFT copy stays (the
    p189 pin)."""

    @staticmethod
    def _routed_item(gst_return: GSTReturn) -> dict[str, Any]:
        from apps.gst.services.return_service import build_final_return_checklist

        checklist = build_final_return_checklist(gst_return)
        return next(
            i for i in checklist["items"] if i["item"] == "box1_box6_routed"
        )

    def test_c1_the_computed_row_names_the_compute(
        self, draft_f8: GSTReturn, test_user: AppUser
    ) -> None:
        _claim_asset(draft_f8, "10000.01")
        _declare(draft_f8, test_user, "10000.01")
        computed = _compute(draft_f8)
        item = self._routed_item(computed)
        assert item["done"] is False, (
            "the done flag stays FILED-only (the evidence doctrine)"
        )
        assert "compute" in item["detail"].lower(), (
            "a COMPUTED row whose boxes carry the deemed supply must "
            "read as the compute's routing, not the stale manual-"
            "override instruction"
        )
        assert "10000.01" in item["detail"]
        assert "900.00" in item["detail"]

    def test_c2_the_fresh_draft_copy_unchanged(
        self, draft_f8: GSTReturn
    ) -> None:
        item = self._routed_item(draft_f8)
        assert item["done"] is False
        assert "route" in item["detail"].lower(), (
            "a fresh DRAFT F8 (never computed) keeps the manual "
            "routing instruction (the p189 pin's own copy)"
        )
