"""P108/B — the manual-box review gate (R2-H-01 seam c).

The 2026-12-06 independent audit (report 2, H-01): "Boxes 9–12/15–17/
19/21 are filer-supplied (H-12 allow-list) with no cross-validation
against computed boxes … A user could file a mis-stated return from
figures presented as COMPUTED." The audit's own remedy: "cross-
validate manual boxes **or mark DRAFT-until-reviewed**".

The chosen contract: filing with a ``boxes`` payload (the filer
writing figures the subledger did not compute) must pass the human
review gate first — the return's status must be REVIEWED. The
override reason + the computed-vs-filed delta trail (P14/H-05b)
stay as-is; plain filings of the computed figures (no boxes) remain
review-free.

Validation order (the contract this file pins):
  1. box NAME allow-list (unknown key → 400, unchanged)
  2. override REASON (boxes without a real reason → 400, unchanged)
  3. the REVIEW gate (boxes + a real reason + status COMPUTED → 400
     naming the review route; REVIEWED → files with the trail)
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

REASON = "Bad-debt relief adjustment for Feb write-off (audited schedule BD-7 attached)"


@pytest.fixture
def computed_base(test_organisation, test_user):
    """A COMPUTED return (the filed_base shape) — the pre-filing state
    that has NOT passed the review transition."""
    return GSTReturn.objects.create(
        org_id=test_organisation.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="COMPUTED",
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


@pytest.fixture
def reviewed_base(test_organisation, test_user, computed_base):
    """The same return AFTER the review transition (the human gate)."""
    return GSTReturnService.review_return(
        org_id=test_organisation.id,
        return_id=computed_base.id,
        reviewed_by_id=test_user.id,
    )


class TestTheReviewGate:
    @pytest.mark.django_db
    def test_boxes_from_computed_with_reason_is_refused(
        self, test_organisation, test_user, computed_base
    ):
        """RED for the gate: a COMPUTED return (never reviewed) cannot
        file filer-written figures — the mis-stated-return seam."""
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=computed_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-GATE-1",
                boxes={"box6_output_tax": Decimal("85.00")},
                override_reason=REASON,
            )
        err = str(excinfo.value).lower()
        assert "review" in err, "the typed error must name the review route (POST /review/ first)"
        computed_base.refresh_from_db()
        assert computed_base.status == "COMPUTED", "the return is untouched"

    @pytest.mark.django_db
    def test_boxes_from_reviewed_file_with_the_trail(
        self, test_organisation, test_user, computed_base
    ):
        """GREEN path under P319/A: the reviewer supplies the revised
        figure at the review transition (the store-overrides-pre-review
        leg); the plain filing of the figures the reviewer saw FILEs,
        and the delta trail still persists (the evidence contract is
        unchanged — the review seam's own REVIEWED FIGURES trail)."""
        result = GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=computed_base.id,
            reviewed_by_id=test_user.id,
            boxes={"box6_output_tax": Decimal("85.00")},
            override_reason=REASON,
        )
        assert result.status == "REVIEWED"
        assert result.box6_output_tax == Decimal("85.00")
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=computed_base.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-GATE-2",
        )
        assert filed.status == "FILED"
        assert filed.box6_output_tax == Decimal("85.00")
        assert "box6_output_tax" in (filed.notes or ""), (
            "the reviewed-figures trail must persist the box delta in notes"
        )
        assert "Bad-debt relief" in (filed.notes or "")

    @pytest.mark.django_db
    def test_no_boxes_from_computed_still_files(self, test_organisation, test_user, computed_base):
        """Control: filing the computed figures unchanged stays
        review-free (the gate bites only on filer-written figures)."""
        result = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=computed_base.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-GATE-3",
        )
        assert result.status == "FILED"

    @pytest.mark.django_db
    def test_the_reason_check_still_precedes_the_gate(
        self, test_organisation, test_user, computed_base
    ):
        """Order pin: boxes without a reason surface the REASON error
        (not the gate error) — the P14 refusal keeps its message."""
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=computed_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-GATE-4",
                boxes={"box6_output_tax": Decimal("85.00")},
            )
        assert "reason" in str(excinfo.value).lower()

    @pytest.mark.django_db
    def test_the_name_check_still_precedes_everything(
        self, test_organisation, test_user, computed_base
    ):
        """Order pin: an unknown box key surfaces the NAME error even
        without a reason (the P14 contract)."""
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=computed_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-GATE-5",
                boxes={"org_id": "00000000-0000-0000-0000-000000000000"},
            )
        assert "invalid box name" in str(excinfo.value).lower()

    @pytest.mark.django_db
    def test_manual_only_boxes_need_review_too(self, test_organisation, test_user, computed_base):
        """The audit's core case: boxes 9-12/15-21 have NO computed
        counterpart — filing them from COMPUTED is exactly the
        mis-stated-return seam the gate closes."""
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=computed_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-GATE-6",
                boxes={"box9_imports_under_schemes": Decimal("50.00")},
                override_reason="MES import scheme capture (A11 evidence attached)",
            )
        assert "review" in str(excinfo.value).lower()
