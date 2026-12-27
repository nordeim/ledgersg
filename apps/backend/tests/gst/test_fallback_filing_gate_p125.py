"""P125 — the fallback-filing REVIEWED gate (audit 2's H-02).

The 2026-12-07 independent audit (report 2, H-02): the F5
computation's transaction-currency fallback for unstamped rows
misstates the SGD boxes for FX documents, and the fix's later legs
are "excluding fallback rows or **gating behind REVIEWED**, adding a
regression test, and backfilling history". P120 made the fallback
loud (the ``legacy_fallback_rows`` count), P124 surfaced it (the
F5-panel note) — but the filing path was unchanged: a
fallback-riding return could still be filed straight from COMPUTED
with no human review.

The P125 contract (the P108 house pattern — "the REVIEWED status is
the gate that already existed unrouted-for-<the seam>"):

- ``file_return`` on a return whose stored ``legacy_fallback_rows >
  0`` is REFUSED unless the status is REVIEWED — the plain-filing
  path closes for fallback-riding returns, whatever the boxes
  payload (the P108 gate already covers filer-written figures);
- the normal case (``legacy_fallback_rows = 0``) keeps the plain
  review-free filing path (no behavior change);
- the gate is satisfiable two ways: the review transition (the
  explicit human acknowledgment) or re-stamping the documents +
  recomputing (the count shrinks to 0 and the plain path reopens).

Validation order in ``file_return`` (the pinned contract):
  1. box NAME allow-list (unknown key → 400, unchanged)
  2. override REASON (boxes without a real reason → 400, unchanged)
  3. the P108 REVIEW gate (boxes + status != REVIEWED → 400, unchanged)
  4. the P125 fallback gate (count > 0 + status != REVIEWED → 400)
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
def fallback_base(test_organisation, test_user):
    """A COMPUTED return whose compute rode legacy fallback rows —
    the pre-filing state that has NOT passed the review transition."""
    return GSTReturn.objects.create(
        org_id=test_organisation.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="COMPUTED",
        # P125: the P120 count — 3 unstamped document lines rode the
        # transaction-currency fallback into these boxes.
        legacy_fallback_rows=3,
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
def clean_base(test_organisation, test_user):
    """The same shape, but every contributing row carried a stamped
    SGD base amount — the normal case (legacy_fallback_rows = 0)."""
    return GSTReturn.objects.create(
        org_id=test_organisation.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="COMPUTED",
        legacy_fallback_rows=0,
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
def reviewed_fallback(test_organisation, test_user, fallback_base):
    """The fallback-riding return AFTER the review transition (the
    explicit human acknowledgment — the gate's designed exit)."""
    return GSTReturnService.review_return(
        org_id=test_organisation.id,
        return_id=fallback_base.id,
        reviewed_by_id=test_user.id,
    )


class TestTheFallbackFilingGate:
    @pytest.mark.django_db
    def test_plain_filing_of_fallback_rows_from_computed_is_refused(
        self, test_organisation, test_user, fallback_base
    ):
        """RED for the gate: a COMPUTED return riding 3 legacy
        fallback rows cannot be filed plain — no figures presented as
        computed may reach IRAS through the fallback seam without a
        human review."""
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=fallback_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P125-GATE-1",
            )
        msg = str(excinfo.value)
        assert "review" in msg.lower()
        assert "3" in msg  # the count is named
        assert "fallback" in msg.lower()

    @pytest.mark.django_db
    def test_reviewed_fallback_return_files(
        self, test_organisation, test_user, reviewed_fallback
    ):
        """The gate is satisfiable: after the review transition the
        fallback-riding return files (the human acknowledgment is the
        designed exit)."""
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=reviewed_fallback.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P125-GATE-2",
        )
        assert filed.status == "FILED"

    @pytest.mark.django_db
    def test_zero_fallback_plain_filing_stays_review_free(
        self, test_organisation, test_user, clean_base
    ):
        """The normal case is unchanged: a stamped period (count 0)
        files plain from COMPUTED with no review detour."""
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=clean_base.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P125-GATE-3",
        )
        assert filed.status == "FILED"

    @pytest.mark.django_db
    def test_boxes_override_path_unchanged(
        self, test_organisation, test_user, fallback_base
    ):
        """The P108 contract rides unchanged on top of the fallback
        gate: REVIEWED + the manual figure + a real reason files (both
        gates satisfied by the same transition). P319/A: the manual
        figure rides the REVIEW seam now (the store-overrides-pre-review
        leg — the reviewer certifies the figures that file); the
        file-time tender is the confirming no-op."""
        reviewed = GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=fallback_base.id,
            reviewed_by_id=test_user.id,
            boxes={"box11_bad_debt_relief": Decimal("50.00")},
            override_reason=REASON,
        )
        assert reviewed.box11_bad_debt_relief == Decimal("50.00")
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=fallback_base.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P125-GATE-4",
        )
        assert filed.status == "FILED"
        assert filed.box11_bad_debt_relief == Decimal("50.00")

    @pytest.mark.django_db
    def test_draft_fallback_return_is_refused_by_the_status_gate(
        self, test_organisation, test_user, fallback_base
    ):
        """P145 doctrine update (audit 1's H-02): a DRAFT return is no
        longer fileable AT ALL — the P145 status gate closes the
        never-computed shell class (FILEABLE_STATUSES is now exactly
        {COMPUTED, REVIEWED}), so the P125 fallback gate's DRAFT leg is
        subsumed by it: the refusal now names the compute step, not the
        review transition. The fallback gate itself still covers the
        COMPUTED leg (the test above)."""
        fallback_base.status = "DRAFT"
        fallback_base.save(update_fields=["status"])
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=fallback_base.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P125-GATE-5",
            )
        assert "compute" in str(excinfo.value).lower()
