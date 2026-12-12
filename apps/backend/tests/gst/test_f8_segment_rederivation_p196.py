"""P196 / the P195-registered edge — the F8-segment re-derivation after
a post-creation F5 filing.

The P195 plan's own forward row (docs/REMEDIATION_PLAN_2026-12-12_P195.md
§2 Leg B): "the F8-segment re-derivation edge (a post-creation F5
filing inside the F8's segment — the remedy today is the admin path; a
re-derive row registers with P196+, NOT this wave's invention)."

The finding validated at source (this cycle's own read):
``create_f8_final`` derives the F8's segment from the last
FILED/AMENDED F5 bounded by ``period_end <= gst_dereg_date`` — but the
derivation runs AT CREATION ONLY. A post-creation F5 filing with
``period_end`` inside a live (DRAFT/COMPUTED/REVIEWED) F8's segment
leaves the F8's ``period_start`` stale: the covered days are now
double-reported, and the F8's own filing would be refused by the P193
overlap gate — a stuck row (no return-delete surface exists, the P195
session's own note).

The P196 contract (docs/REMEDIATION_PLAN_2026-12-12_P196.md §1.5):

- the re-derivation fires INSIDE the F5's ``file_return`` transaction,
  after the F5's own gates pass: the F8 row is locked
  (``select_for_update`` — lock order: the F5 first, the F8 second; the
  F8's own filing locks only the F8, so no cycle) and its segment
  re-derives with the SAME bounded formula as creation
  (``period_start = f5.period_end + 1 day``);
- the degenerate tail (the newly-filed F5 ends ON the deregistration
  date — the whole remaining segment covered) reuses the F5's own
  ``period_start``, the creation clamp mirrored exactly;
- a REVIEWED F8 re-enters COMPUTED with the reviewer stamps cleared
  (the M-10 doctrine reused — "the review stamps die with the mutation
  that invalidated them"), ONE save carrying every field (one UPDATE,
  one evidence row);
- FILED/AMENDED F8s are NEVER touched (the statutory record never
  mutates; an F5 over a FILED F8's segment is the P193 gate's own
  "F8s are their own type" standing posture — out of this leg's
  registered scope, pinned here as the boundary control);
- the notes land the timestamped re-derivation evidence line and
  ``trg_audit_gst_return`` lands the UPDATE row (never a silent write).

The 8 rows: 3 re-derivation (the DRAFT + COMPUTED + REVIEWED classes)
· 1 degenerate tail · 1 evidence (the notes line + the audit row) ·
3 controls (the F5 files normally, the FILED F8 untouched, the
beyond-dereg bound).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


@pytest.fixture
def jan_filed(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (the p195 fixture shape) — the
    registration's filed record the F8's segment derives from."""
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


def _dereg(test_organisation, dereg: date) -> None:
    test_organisation.gst_dereg_date = dereg
    test_organisation.save(update_fields=["gst_dereg_date"])


def _f8(test_organisation, jan_filed, *, status: str = "DRAFT", test_user=None) -> GSTReturn:
    """The live F8 (segment Feb 1 -> Apr 30, dereg Apr 30)."""
    _dereg(test_organisation, date(2026, 4, 30))
    f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
    assert f8.period_start == date(2026, 2, 1)
    assert f8.period_end == date(2026, 4, 30)
    if status != "DRAFT":
        f8.status = status
        f8.computed_at = dj_tz.now()
        if status == "REVIEWED" and test_user is not None:
            f8.reviewed_at = dj_tz.now()
            f8.reviewed_by_id = test_user.id
        f8.save(update_fields=["status", "computed_at", "reviewed_at", "reviewed_by_id"])
    return f8


def _file_computed_f5(test_organisation, test_user, start: date, end: date) -> GSTReturn:
    """Create + file a COMPUTED F5 inside the segment (the post-creation
    filing the edge names; the period is long closed against today)."""
    f5 = GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(end.year, end.month, 28),
        status="COMPUTED",
        computed_at=dj_tz.now(),
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )
    filed = GSTReturnService.file_return(
        org_id=test_organisation.id,
        return_id=f5.id,
        filed_by_id=test_user.id,
        filing_reference=f"IRAS-P196-{end:%m%d}",
    )
    assert filed.status == "FILED"
    return filed


class TestTheReDerivation:
    def test_a_draft_f8s_segment_rederives_on_a_post_creation_f5_filing(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The edge's primary shape: a DRAFT F8 (segment Feb 1 -> Apr 30)
        + an F5 for Apr 1 -> Apr 10 filed after the creation → the F8's
        period_start re-derives to Apr 11 (RED at base: the stale Feb 1
        stands — the covered days double-report) and the F5 itself
        completes its filing normally (the side effect is never a
        refusal)."""
        f8 = _f8(test_organisation, jan_filed, status="DRAFT")
        assert f8.status == "DRAFT"

        filed = _file_computed_f5(
            test_organisation, test_user, date(2026, 4, 1), date(2026, 4, 10)
        )
        assert filed.status == "FILED", "the F5's own filing is never refused"

        f8.refresh_from_db()
        assert f8.period_start == date(2026, 4, 11), (
            "the segment follows the FILED record — the F8 covers only "
            "the tail after the newly-filed F5"
        )
        assert f8.period_end == date(2026, 4, 30), "the deregistration end never moves"

    def test_a_computed_f8_rederives_too(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The COMPUTED class: the re-derivation is status-agnostic for
        every pre-filing F8."""
        f8 = _f8(test_organisation, jan_filed, status="COMPUTED")
        assert f8.status == "COMPUTED"

        _file_computed_f5(
            test_organisation, test_user, date(2026, 3, 1), date(2026, 3, 31)
        )

        f8.refresh_from_db()
        assert f8.period_start == date(2026, 4, 1)
        assert f8.status == "COMPUTED", "the status itself is untouched"

    def test_a_reviewed_f8_reenters_computed_with_stamps_cleared(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The M-10 doctrine reused at the re-derivation seam: a REVIEWED
        F8 whose certified window just changed cannot keep its reviewer
        stamps — the row returns to COMPUTED, the stamps clear (the
        operator re-reviews before filing; the P154/P108 gates re-engage
        on the fresh cycle)."""
        f8 = _f8(test_organisation, jan_filed, status="REVIEWED", test_user=test_user)
        assert f8.reviewed_at is not None
        assert f8.reviewed_by_id == test_user.id

        _file_computed_f5(
            test_organisation, test_user, date(2026, 4, 1), date(2026, 4, 10)
        )

        f8.refresh_from_db()
        assert f8.period_start == date(2026, 4, 11)
        assert f8.status == "COMPUTED", "the review stamps die with the window they certified"
        assert f8.reviewed_at is None
        assert f8.reviewed_by_id is None

    def test_the_degenerate_tail_reuses_the_f5s_own_bounds(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The creation clamp mirrored: an F5 filed with period_end ON
        the deregistration date covers the whole remaining segment —
        the F8's period_start would read past its own period_end, so it
        reuses the newly-filed F5's own period_start (exactly the
        creation shape's empty-segment clamp)."""
        f8 = _f8(test_organisation, jan_filed, status="DRAFT")

        _file_computed_f5(
            test_organisation, test_user, date(2026, 4, 1), date(2026, 4, 30)
        )

        f8.refresh_from_db()
        assert f8.period_start == date(2026, 4, 1), (
            "the degenerate tail reuses the newly-filed F5's own bounds "
            "(the creation clamp mirrored)"
        )
        assert f8.period_end == date(2026, 4, 30)


class TestTheEvidence:
    def test_the_notes_and_audit_row_land(self, test_organisation, test_user, jan_filed) -> None:
        """The re-derivation is never a silent write: the notes gain the
        timestamped evidence line naming the F5 filing that moved the
        boundary, and ``trg_audit_gst_return`` lands the UPDATE row on
        the audit log."""
        from django.db import connection

        f8 = _f8(test_organisation, jan_filed, status="DRAFT")
        before_notes = f8.notes or ""

        _file_computed_f5(
            test_organisation, test_user, date(2026, 4, 1), date(2026, 4, 10)
        )

        f8.refresh_from_db()
        assert f8.notes != before_notes, "the notes carry the re-derivation line"
        assert "2026-04-11" in f8.notes, "the line names the new segment start"
        assert "2026-04-01" in f8.notes and "2026-04-10" in f8.notes, (
            "the line names the F5 filing that moved the boundary"
        )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log "
                "WHERE entity_table = 'return' AND entity_id = %s "
                "AND action = 'UPDATE'",
                [f8.id],
            )
            updated_rows = cursor.fetchone()[0]
        assert updated_rows >= 1, (
            "trg_audit_gst_return must land the UPDATE evidence row for "
            "the re-derivation"
        )


class TestTheControls:
    def test_the_filed_f8_is_never_touched(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The FILED control: the statutory record never mutates —
        P201 (audits 2026-12-12_6 LSG-M-02 / _3 N-5) CLOSED the
        F5-over-FILED-F8 forward row this control used to pin as a
        standing posture: the F5 candidate now meets the typed
        ``overlapping_filed_period`` refusal at the file seam (the
        pre-existing-F5 shape — created before the F8's filing, its
        window past the dereg bound), and the FILED F8's dates and
        status stay byte-identical because NOTHING may double-declare
        over it (a stronger boundary than the old never-mutates
        pin: the mutation path is refused outright)."""
        f8 = _f8(test_organisation, jan_filed, status="COMPUTED")
        # the pre-existing stale F5: created WHILE the F8 is still live
        # (a live F8 never blocks — the re-derivation doctrine), its
        # window past the dereg bound
        stale = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 4, 1),
            period_end=date(2026, 5, 15),
            filing_due_date=date(2026, 6, 28),
            status="COMPUTED",
            computed_at=dj_tz.now(),
            legacy_fallback_rows=0,
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        # the F8 files over the same supplies — the stale F5 predates it
        f8.status = "FILED"
        f8.filed_at = dj_tz.now()
        f8.filed_by_id = test_user.id
        f8.save(update_fields=["status", "filed_at", "filed_by_id"])
        before_start = f8.period_start
        before_notes = f8.notes

        from common.exceptions import DuplicateResource

        with pytest.raises(DuplicateResource) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=stale.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P196-F8",
            )
        assert raised.value.code == "overlapping_filed_period"

        f8.refresh_from_db()
        assert f8.period_start == before_start, "a FILED F8 never moves"
        assert f8.status == "FILED"
        assert f8.notes == before_notes

    def test_an_f5_ending_beyond_dereg_never_moves_the_f8(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The bounded-set doctrine on the re-derivation path: an F5
        whose period_end sits BEYOND the deregistration date is outside
        the bounded selection — the F8's segment does not follow it
        (the P195/M-07 bound: nothing pushes the F8 past the
        registration's end)."""
        f8 = _f8(test_organisation, jan_filed, status="DRAFT")
        before_start = f8.period_start

        _file_computed_f5(
            test_organisation, test_user, date(2026, 5, 1), date(2026, 5, 20)
        )

        f8.refresh_from_db()
        assert f8.period_start == before_start, (
            "the bound excludes periods ending beyond the deregistration "
            "date — the F8 never follows them"
        )

    def test_a_taken_email_style_no_op_never_fires_here(
        self, test_organisation, test_user, jan_filed
    ) -> None:
        """The idempotence control: filing an F5 whose period_end falls
        BEFORE the F8's segment start (impossible without an overlapping
        FILED F5 in this fixture — so the boundary is pinned from the
        other side): the F8 created AFTER the post-creation filing
        derives fresh at creation, and a re-filed duplicate never
        happens (FILED rows are immutable — the second file refuses at
        the status gate, never reaching the re-derivation)."""
        f8 = _f8(test_organisation, jan_filed, status="DRAFT")

        f5 = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 4, 1),
            period_end=date(2026, 4, 10),
            filing_due_date=date(2026, 4, 28),
            status="COMPUTED",
            computed_at=dj_tz.now(),
            legacy_fallback_rows=0,
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=f5.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P196-1",
        )
        f8.refresh_from_db()
        moved_start = f8.period_start
        assert moved_start == date(2026, 4, 11)

        # the FILED row is immutable — the re-file refuses at the status
        # gate and the F8's segment never moves again
        with pytest.raises(ValidationError):
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=f5.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P196-2",
            )
        f8.refresh_from_db()
        assert f8.period_start == moved_start
