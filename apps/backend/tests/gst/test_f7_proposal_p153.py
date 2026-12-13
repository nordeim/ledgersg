"""P153 / Leg A — the F7 assistance view (audit 2's M-04): the
proposed revised figures from the subledger, as explicitly-labelled
drafts the operator confirms box-by-box.

The problem (confirmed at source at ``8b6876a8``): an F7 correction
carries the operator's transcribed figures — the platform refuses to
invent them (right), so the worst place for a transcription error had
no assistance at all. The audit's fix: pre-fill PROPOSED figures from
the subledger as drafts the operator must confirm, with the M-02
delta-trail; keep refusal-to-invent as the default.

The design (NO schema rung): ``propose_f7_figures`` — a READ that
sides the source FILED figures against the LIVE subledger compute
(the 21 boxes with the deltas, never applied); the confirm trail rides
the filing declaration's additive ``f7_proposal`` key (the M-02
delta-trail shape).
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.gst.services.calculation_service import GSTCalculationService
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _org() -> Organisation:
    return Organisation.objects.create(
        name=f"F7 Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _filed_source(org: Organisation) -> GSTReturn:
    """A FILED F5 with CHECK-satisfying figures (the P111 pattern)."""
    return GSTReturn.objects.create(
        org=org,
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


class TestTheF7ProposalP153:
    def test_the_proposal_is_the_21_box_side_by_side(self) -> None:
        """The filed figures against the live subledger compute — the
        explicitly-labelled draft the operator confirms box-by-box."""
        org = _org()
        source = _filed_source(org)
        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=source.id, reason="the January misstatement"
        )
        proposal = GSTReturnService.propose_f7_figures(
            org_id=org.id, f7_return_id=f7.id
        )
        assert proposal["draft"] is True
        assert proposal["never_applied_automatically"] is True
        assert len(proposal["boxes"]) == 21
        by_box = {row["box"]: row for row in proposal["boxes"]}
        # the filed side carries the source row's figures
        assert by_box["box1_std_rated_supplies"]["filed"] == "10000.0000"
        assert by_box["box6_output_tax"]["filed"] == "900.0000"
        # the delta is proposed − filed (the correction's direction)
        b1 = by_box["box1_std_rated_supplies"]
        assert Decimal(b1["delta"]) == Decimal(b1["proposed"]) - Decimal(
            b1["filed"]
        )

    def test_the_proposed_figures_are_the_live_subledger_compute(self) -> None:
        """The subledger NOW — not a copy of the source figures: the
        proposal's proposed side IS the F5 box computation for the
        period, whatever it currently says."""
        org = _org()
        source = _filed_source(org)
        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=source.id, reason="the January misstatement"
        )
        proposal = GSTReturnService.propose_f7_figures(
            org_id=org.id, f7_return_id=f7.id
        )
        live = GSTCalculationService.get_f5_box_amounts(
            org.id, "2026-01-01", "2026-01-31"
        )
        by_box = {row["box"]: row for row in proposal["boxes"]}
        for box, amounts in live.items():
            if box in by_box and amounts is not None:
                assert Decimal(by_box[box]["proposed"]) == Decimal(str(amounts)), (
                    f"the proposed figure for {box} must be the live compute"
                )

    def test_the_refusal_cases(self) -> None:
        org = _org()
        source = _filed_source(org)
        GSTReturnService.request_f7(
            org_id=org.id, return_id=source.id, reason="the January misstatement"
        )
        # an F5 row is not an F7
        with pytest.raises(ValidationError):
            GSTReturnService.propose_f7_figures(
                org_id=org.id, f7_return_id=source.id
            )
        # a filed F7 is not a DRAFT
        filed_f7 = GSTReturn.objects.create(
            org=org,
            return_type="F7",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 14),
            status="FILED",
        )
        with pytest.raises(ValidationError):
            GSTReturnService.propose_f7_figures(
                org_id=org.id, f7_return_id=filed_f7.id
            )
        # a DRAFT F7 whose period has no FILED source
        orphan = GSTReturn.objects.create(
            org=org,
            return_type="F7",
            period_start=date(2027, 6, 1),
            period_end=date(2027, 6, 30),
            filing_due_date=date(2027, 7, 14),
            status="DRAFT",
        )
        with pytest.raises(ValidationError):
            GSTReturnService.propose_f7_figures(org_id=org.id, f7_return_id=orphan.id)

    def test_the_proposal_is_never_applied(self) -> None:
        """The refusal-to-invent doctrine UNCHANGED: the proposal is a
        read — the F7 row's boxes stay empty until the operator's own
        compute/confirm."""
        org = _org()
        source = _filed_source(org)
        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=source.id, reason="the January misstatement"
        )
        before = {
            "box1": f7.box1_std_rated_supplies,
            "box6": f7.box6_output_tax,
        }
        GSTReturnService.propose_f7_figures(org_id=org.id, f7_return_id=f7.id)
        f7.refresh_from_db()
        # the row's figures are IDENTICAL before and after the read
        # (the columns carry their 0.0000 defaults — the proposal
        # writes nothing)
        assert f7.box1_std_rated_supplies == before["box1"]
        assert f7.box6_output_tax == before["box6"]


class TestTheF7FileTrailP153:
    def test_filing_an_f7_lands_the_m02_style_delta_trail(self) -> None:
        """The confirm trail: the declaration's additive f7_proposal
        key — the source figures against the confirmed values, the
        same delta-trail as M-02."""
        from apps.core.models import AppUser

        org = _org()
        source = _filed_source(org)
        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=source.id, reason="the January misstatement"
        )
        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email=f"filer_{uuid.uuid4().hex[:8]}@example.com",
            full_name="The Filer",
            is_active=True,
        )
        # the operator computes (the F5's own path) then files
        GSTReturnService.generate_f5(org_id=org.id, return_id=f7.id)
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=f7.id,
            filed_by_id=user.id,
            filing_reference="F7-2026-001",
        )
        declaration = filed.filing_declaration
        assert declaration is not None
        trail = declaration["f7_proposal"]
        assert trail is not None
        assert trail["source_return"] == str(source.id)
        assert trail["by"] == str(user.id)
        assert trail["at"]
        confirmed = {row["box"]: row for row in trail["confirmed"]}
        assert confirmed["box1_std_rated_supplies"]["source_filed"] == "10000.0000"
        # the confirmed value = the filed figure on the F7 row
        assert Decimal(confirmed["box1_std_rated_supplies"]["filed_value"]) == (
            filed.box1_std_rated_supplies
        )
        # the delta direction: filed_value − source_filed
        assert Decimal(confirmed["box1_std_rated_supplies"]["delta"]) == (
            Decimal(confirmed["box1_std_rated_supplies"]["filed_value"])
            - Decimal("10000.0000")
        )

    def test_a_plain_f5_filing_carries_no_f7_trail(self) -> None:
        """The key is additive and F7-specific — a plain F5 filing
        keeps its declaration shape unchanged."""
        from apps.core.models import AppUser

        org = _org()
        # a DRAFT F5 for a NEW period, computed + filed (no source
        # needed — the plain-F5 filing shape is what is under test)
        draft = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 4, 1),
            period_end=date(2026, 4, 30),
            filing_due_date=date(2026, 5, 31),
            status="DRAFT",
        )
        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email=f"filer_{uuid.uuid4().hex[:8]}@example.com",
            full_name="The Filer",
            is_active=True,
        )
        GSTReturnService.generate_f5(org_id=org.id, return_id=draft.id)
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=draft.id,
            filed_by_id=user.id,
            filing_reference="F5-2026-04",
        )
        assert filed.filing_declaration is not None
        assert "f7_proposal" not in filed.filing_declaration
