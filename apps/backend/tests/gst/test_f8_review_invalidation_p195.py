"""
P195 (report 2's M-10) — the F8's review attestation outlives the
evidence it certified.

The audit's finding (verified at this tree, §0a):
``_get_f8_for_declaration`` permits DRAFT **and REVIEWED** rows, and
the three mutation surfaces (add asset / remove asset / the final
declarations) never touch ``status`` / ``reviewed_at`` /
``reviewed_by_id`` — a filing can retain a human-review attestation
after the retained-asset evidence and the declaration it was meant to
cover have changed.

The P158 precedent (the recompute path, :839-851): "the review stamps
die with the status they certify" — a regression to COMPUTED clears
the stamps. The audit's own remedy: "Return mutable F8 evidence to
COMPUTED and clear reviewer stamps on every schedule/declaration
mutation".

The fix's shape: a shared ``_reset_f8_review_on_mutation`` helper,
wired INSIDE each mutation's transaction — a REVIEWED F8 that gains or
loses a schedule row, or whose declaration is re-stated, returns to
COMPUTED with the stamps cleared (the operator re-reviews before
filing; the P154 segregation + P108 override gates re-engage on the
fresh stamps). DRAFT rows are untouched (nothing to clear — no
invented COMPUTED). The FILED/AMENDED immutability stands.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_period(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p111 fixture shape)."""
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
def reviewed_f8(test_organisation, test_user, filed_period) -> GSTReturn:
    """A COMPUTED→REVIEWED F8 carrying a real reviewer stamp (the
    status the mutation surfaces must reset)."""
    test_organisation.gst_dereg_date = date(2026, 4, 30)
    test_organisation.save(update_fields=["gst_dereg_date"])
    f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
    f8.status = "COMPUTED"
    f8.save(update_fields=["status"])
    return GSTReturnService.review_return(
        org_id=test_organisation.id, return_id=f8.id, reviewed_by_id=test_user.id
    )


def _asset(f8: GSTReturn, description: str) -> object:
    return GSTReturnService.add_retained_asset(
        org_id=f8.org_id,
        return_id=f8.id,
        description=description,
        open_market_value=Decimal("12000.0000"),
        input_tax_claimed=True,
    )


# ---------------------------------------------------------------------------
# 1. the three mutation surfaces reset a REVIEWED row
# ---------------------------------------------------------------------------


class TestTheReviewInvalidation:
    def test_adding_an_asset_resets_the_review(self, reviewed_f8) -> None:
        """A REVIEWED F8 + a new schedule row → COMPUTED + the stamps
        cleared (the attestation covered evidence that just changed)."""
        GSTReturnService.add_retained_asset(
            org_id=reviewed_f8.org_id,
            return_id=reviewed_f8.id,
            description="Delivery van",
            open_market_value=Decimal("45000.00"),
            input_tax_claimed=True,
        )
        row = GSTReturn.objects.get(pk=reviewed_f8.pk)
        assert row.status == "COMPUTED", (
            "the review attestation died with the evidence it certified"
        )
        assert row.reviewed_at is None
        assert row.reviewed_by_id is None

    def test_removing_an_asset_resets_the_review(self, reviewed_f8) -> None:
        """The removal surface resets identically (evidence that
        disappears is as material as evidence that appears)."""
        asset = _asset(reviewed_f8, "Lathe")
        GSTReturnService.remove_retained_asset(
            org_id=reviewed_f8.org_id,
            return_id=reviewed_f8.id,
            asset_id=asset.id,
        )
        row = GSTReturn.objects.get(pk=reviewed_f8.pk)
        assert row.status == "COMPUTED"
        assert row.reviewed_at is None
        assert row.reviewed_by_id is None

    def test_redeclaring_resets_the_review(self, reviewed_f8) -> None:
        """The declaration surface resets too — replacing the filing
        declarations after review invalidates that review."""
        _asset(reviewed_f8, "Lathe")
        GSTReturnService.declare_final_return(
            org_id=reviewed_f8.org_id,
            return_id=reviewed_f8.id,
            retained_assets_total_omv=Decimal("12000.00"),
            retained_assets_none=False,
            going_concern_exception=False,
        )
        row = GSTReturn.objects.get(pk=reviewed_f8.pk)
        assert row.status == "COMPUTED"
        assert row.reviewed_at is None
        assert row.reviewed_by_id is None


# ---------------------------------------------------------------------------
# 2. the controls (DRAFT untouched, re-review re-opens, FILED immutable)
# ---------------------------------------------------------------------------


class TestTheControls:
    def test_a_draft_mutation_leaves_the_row_draft(self, test_organisation, filed_period
    ) -> None:
        """A DRAFT row has no stamps to clear — the mutation must not
        invent a COMPUTED transition (no reviewer, nothing certified)."""
        test_organisation.gst_dereg_date = date(2026, 4, 30)
        test_organisation.save(update_fields=["gst_dereg_date"])
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.status == "DRAFT"
        GSTReturnService.add_retained_asset(
            org_id=f8.org_id,
            return_id=f8.id,
            description="Forklift",
            open_market_value=Decimal("2000.00"),
            input_tax_claimed=True,
        )
        row = GSTReturn.objects.get(pk=f8.pk)
        assert row.status == "DRAFT"

    def test_the_review_reopens_after_the_reset(self, reviewed_f8, test_user) -> None:
        """The COMPUTED the reset lands is the review path's own input
        state — ``review_return`` re-opens, and the fresh stamps carry
        the new attestation (the segregation + override gates see
        them)."""
        _asset(reviewed_f8, "Lathe")
        row = GSTReturn.objects.get(pk=reviewed_f8.pk)
        assert row.status == "COMPUTED"
        re_reviewed = GSTReturnService.review_return(
            org_id=reviewed_f8.org_id,
            return_id=reviewed_f8.id,
            reviewed_by_id=test_user.id,
        )
        assert re_reviewed.status == "REVIEWED"
        assert re_reviewed.reviewed_by_id == test_user.id
        assert re_reviewed.reviewed_at is not None

    def test_the_reset_lands_the_audit_evidence_row(self, reviewed_f8) -> None:
        """The reset is never a silent write: ``trg_audit_gst_return``
        lands the UPDATE evidence row on the status transition (the
        statutory-declaration artifact class — the mutation + its
        review invalidation are both on the immutable trail)."""
        from django.db import connection

        def _count() -> int:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT count(*) FROM audit.event_log "
                    "WHERE entity_table = 'return' AND entity_id = %s "
                    "AND action = 'UPDATE'",
                    [reviewed_f8.id],
                )
                return cursor.fetchone()[0]

        before = _count()
        _asset(reviewed_f8, "Lathe")
        after = _count()
        assert after > before, (
            "the F8's own UPDATE row (the review reset) lands on the "
            "audit trail — the invalidation is evidence, never a silent "
            "write"
        )

    def test_the_filed_f8_stays_immutable(self, reviewed_f8) -> None:
        """The standing doctrine: a FILED F8 is the statutory record —
        the reset never fires there because the gate refuses first."""
        from common.exceptions import ValidationError

        GSTReturn.objects.filter(pk=reviewed_f8.pk).update(status="FILED")
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.add_retained_asset(
                org_id=reviewed_f8.org_id,
                return_id=reviewed_f8.id,
                description="Anything",
                open_market_value=Decimal("1.00"),
                input_tax_claimed=True,
            )
        assert "immutable" in str(exc.value)
