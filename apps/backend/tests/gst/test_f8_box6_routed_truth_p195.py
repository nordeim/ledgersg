"""
P195 (report 2's L-01-r2) — the "Box1/Box6 routed" checklist item
checked only Box 1.

The audit's finding (verified at this tree, §0a): ``routed`` required
FILED/AMENDED and Box 1 > 0 — it never tested Box 6 despite the item's
own name (``box1_box6_routed``) and its detail claiming both. The
checklist could mark retained-asset routing complete when output tax
was never recorded.

The fix's shape (the audit's own remedy): require the appropriate
NON-ZERO Box 6 amount, and carry the RECONCILIATION OBSERVATION — the
filed Box 1/Box 6 figures beside the 9% standard-rate computation on
the declared open-market value; a divergent Box 6 reads as the
mixed-rate/override-reason history the P14 evidence trail documents
(the reasoned override path). The checklist stays a READ surface
(``never_blocks_filing`` — the reg-28/P111 disclosure doctrine).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

# the CHECK-satisfying derived-box set: box4 = box1+2+3, box8 = box6-box7,
# box18 = box8, box20 = 18+19 (zero supplies in 2/3/7/19 keeps the
# identities: box4 = box1, box8 = box6)


def _filed_f8(test_organisation, box1: str, box6: str) -> GSTReturn:
    """A FILED F8 with routed boxes (direct ORM — the filing path is
    not under test here; the row is the substrate)."""
    b1 = Decimal(box1)
    b6 = Decimal(box6)
    b8 = b6  # box7 = 0 → box8 = box6
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F8",
        period_start=date(2026, 4, 1),
        period_end=date(2026, 4, 30),
        filing_due_date=date(2026, 5, 30),
        status="FILED",
        box1_std_rated_supplies=b1,
        box4_total_supplies=b1,
        box6_output_tax=b6,
        box8_net_gst=b8,
        box18_net_gst_copy=b8,
        box20_total_tax=b8,
    )


def _routed_item(gst_return: GSTReturn) -> dict:
    from apps.gst.services.return_service import build_final_return_checklist

    checklist = build_final_return_checklist(gst_return)
    return next(i for i in checklist["items"] if i["item"] == "box1_box6_routed")


# ---------------------------------------------------------------------------
# 1. the truth (both boxes, or not done)
# ---------------------------------------------------------------------------


class TestTheRoutedTruth:
    def test_box1_without_box6_is_not_routed(self, test_organisation) -> None:
        """The audit's exact complaint: a FILED F8 with Box 1 > 0 and
        Box 6 = 0 must NOT read routed — the output tax was never
        recorded."""
        f8 = _filed_f8(test_organisation, "45000.0000", "0")
        item = _routed_item(f8)
        assert item["done"] is False, (
            "Box 1 routed without Box 6 is the audit's false-complete "
            "shape — output tax unrecorded"
        )
        assert "Box 6" in item["detail"]

    def test_both_boxes_read_routed(self, test_organisation) -> None:
        f8 = _filed_f8(test_organisation, "45000.0000", "4050.0000")
        item = _routed_item(f8)
        assert item["done"] is True

    def test_box6_without_box1_is_not_routed_either(self, test_organisation) -> None:
        """The symmetric hole: output tax recorded but no supply
        value routed is equally not-complete."""
        f8 = _filed_f8(test_organisation, "0", "4050.0000")
        item = _routed_item(f8)
        assert item["done"] is False

    def test_a_zero_box_f8_names_the_missing_figure(
        self, test_organisation
    ) -> None:
        f8 = _filed_f8(test_organisation, "0", "0")
        item = _routed_item(f8)
        assert item["done"] is False
        assert "Box 1" in item["detail"] or "Box 6" in item["detail"]


# ---------------------------------------------------------------------------
# 2. the reconciliation observation (the read surface, never a gate)
# ---------------------------------------------------------------------------


class TestTheReconciliationObservation:
    def test_the_routed_detail_carries_both_figures(self, test_organisation) -> None:
        """The done detail carries the actual filed Box 1/Box 6
        figures — the operator sees what the record says, not a bare
        claim."""
        f8 = _filed_f8(test_organisation, "45000.0000", "4050.0000")
        item = _routed_item(f8)
        assert item["done"] is True
        assert "45000" in item["detail"]
        assert "4050" in item["detail"]

    def test_the_standard_rate_match_is_named(self, test_organisation) -> None:
        """Box 6 == 9% of Box 1 → the observation reads the standard-
        rate computation (45000 × 9% = 4050)."""
        f8 = _filed_f8(test_organisation, "45000.0000", "4050.0000")
        item = _routed_item(f8)
        assert "9%" in item["detail"]

    def test_a_divergent_box6_names_the_override_trail(
        self, test_organisation
    ) -> None:
        """Box 6 ≠ 9% × Box 1 → the mixed-rate rider: the divergent
        figure is the operator's own box override with the
        override-reason trail (the P14 evidence doctrine — the reasoned
        override path the audit asks for)."""
        f8 = _filed_f8(test_organisation, "45000.0000", "2500.0000")
        item = _routed_item(f8)
        assert item["done"] is True
        assert "override" in item["detail"].lower(), (
            "a divergent Box 6 must read as the override-reason history, "
            "not as the standard-rate computation"
        )


# ---------------------------------------------------------------------------
# 3. the controls (the DRAFT pre-flight view + the never-blocks doctrine)
# ---------------------------------------------------------------------------


class TestTheControls:
    def test_a_draft_f8s_zero_boxes_stay_not_routed(self, test_organisation) -> None:
        """A DRAFT F8's zero boxes honestly read not-yet-routed (the
        P189 pre-flight row, unchanged)."""
        test_organisation.gst_dereg_date = date(2026, 4, 30)
        test_organisation.save(update_fields=["gst_dereg_date"])
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        item = _routed_item(f8)
        assert item["done"] is False

    def test_the_checklist_never_blocks_filing(self, test_organisation) -> None:
        """The doctrine stands: the checklist is the operator's
        pre-flight view — never_blocks_filing carries True (the F8's
        filing path is untouched by this item's truth)."""
        from apps.gst.services.return_service import build_final_return_checklist

        f8 = _filed_f8(test_organisation, "45000.0000", "0")
        checklist = build_final_return_checklist(f8)
        assert checklist["never_blocks_filing"] is True
