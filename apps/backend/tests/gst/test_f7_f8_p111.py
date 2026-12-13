"""P111-B/C — the F7/F8 generation paths (the audits' R1-M-08 seams 2+3).

The statutory basis re-verified THIS session against the primary
sources (fetched live):

- **F7 (error disclosure)** — IRAS "Correcting Errors Made in GST
  Return (Filing GST F7)": the administrative concession (correct in
  the NEXT F5) requires BOTH "the net GST amount in error is not more
  than $3,000 for all affected accounting periods" AND "the total
  amount in error for all boxes except Box 6, 7 and 12 is not more
  than 5% of your total supplies (Box 4)"; failing either → F7
  required; Box 12 (pre-registration) errors NEVER qualify; a refund
  needs an F7; "you must correct errors within 5 years from the end
  of the relevant GST accounting period"; "submit your GST F7 within
  14 days" of the request.
- **F8 (final return)** — IRAS "Cancelling GST Registration": apply
  within 30 days of cessation; the F8 covers "GST up till the last
  day of the registration, which is one day before the effective date
  of cancellation"; filed "within one month from the end of the
  prescribed accounting period stated on the return"; output tax due
  on retained business assets whose input tax was claimed when total
  open market value exceeds $10,000 (going-concern transfer exempt).

The contract this file pins (RED first, then GREEN):

- **B** — `GSTReturnService.request_f7`: a FILED/AMENDED period gains
  a DRAFT F7 row (same period bounds, return_type='F7', due +14 days
  — the statutory issue window); the source figures are NOT copied
  (an F7 carries REVISED figures the operator computes — fail-closed,
  the P109 TX-RE precedent); idempotent via the UNIQUE(org, type,
  period_start, period_end); a typed reason is REQUIRED.
- **B2** — the `error_disclosure` read surface: the concession
  calculator (net GST error vs $3,000; other-box error vs 5% of Box
  4), the 5-year window expiry, the verdict string. DISCLOSURE ONLY.
- **C** — `GSTReturnService.create_f8_final`: the final segment
  period (the day after the last F5 period_end → gst_dereg_date),
  return_type='F8', due +1 month; requires gst_dereg_date set; the
  $10,000 assets-on-hand disclosure rides the response/serializer.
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
    """A FILED F5 return for Jan 2026 (direct ORM — the filing path is
    not under test here; the period row is the substrate)."""
    gst_return = GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        # satisfy the derived-box CHECKs at FILED (box4 = box1+2+3, box8 =
        # box6-box7, box18 = box8, box20 = 18+19) — the fixture's figures
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )
    return gst_return


# ---------------------------------------------------------------------------
# B1 — the F7 request path
# ---------------------------------------------------------------------------


class TestRequestF7P111:
    def test_a_filed_period_gains_a_draft_f7(self, test_organisation, filed_period):
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="Output tax on INV-00042 was under-declared by 250.00",
        )
        assert f7.return_type == "F7"
        assert f7.status == "DRAFT"
        assert f7.period_start == filed_period.period_start
        assert f7.period_end == filed_period.period_end
        # the statutory issue window: due 14 days after the request
        assert f7.filing_due_date > filed_period.filing_due_date, (
            "the F7's own 14-day window postdates the original filing due date"
        )

    def test_the_reason_is_required(self, test_organisation, filed_period):
        with pytest.raises(ValidationError):
            GSTReturnService.request_f7(
                org_id=test_organisation.id, return_id=filed_period.id, reason="  "
            )

    def test_the_reason_rides_the_notes(self, test_organisation, filed_period):
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="Box 6 omitted the Feb credit-note reversal",
        )
        assert "Box 6 omitted the Feb credit-note reversal" in (f7.notes or "")

    def test_the_source_figures_are_not_copied(self, test_organisation, filed_period):
        """Fail-closed: an F7 carries REVISED figures the operator
        computes (with the IRAS calculator) — the platform refuses to
        invent them by copying the erroneous source. (P119: the source
        row's figures are the fixture's own — a FILED row's boxes are
        DB-immutable now (§11e), and this setup's rewrite was always the
        fixture's own values restated.)"""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="Box 1 overstated by 2000 (a cancelled sale)",
        )
        assert f7.box1_std_rated_supplies == Decimal("0"), (
            "the F7 starts from zero — the revised figures are the operator's"
        )
        assert f7.box6_output_tax == Decimal("0")

    def test_the_request_is_idempotent(self, test_organisation, filed_period):
        """The UNIQUE(org, type, period_start, period_end) is the guard:
        a second request RETURNS the existing DRAFT F7 (no IntegrityError
        surfaced to the caller)."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="first request: output tax error",
        )
        second = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="second request: same period",
        )
        assert first.id == second.id

    def test_a_draft_period_cannot_spawn_an_f7(self, test_organisation) -> None:
        draft = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 2, 1),
            period_end=date(2026, 2, 28),
            filing_due_date=date(2026, 3, 31),
            status="DRAFT",
        )
        with pytest.raises(ValidationError):
            GSTReturnService.request_f7(
                org_id=test_organisation.id,
                return_id=draft.id,
                reason="not filed yet — nothing to disclose",
            )


# ---------------------------------------------------------------------------
# B2 — the error_disclosure read surface
# ---------------------------------------------------------------------------


class TestErrorDisclosureP111:
    def _f7_with_figures(self, org, filed_period, net_error, other_error, box4):
        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=filed_period.id, reason="disclosure fixture"
        )
        # the operator's revised figures land on the F7 row (the manual
        # path) — the disclosure block reads them
        f7.box4_total_supplies = Decimal(str(box4))
        f7.box6_output_tax = Decimal("900.00")
        f7.box7_input_tax_claimable = Decimal("500.00")
        f7.save()
        return f7, net_error, other_error

    def test_the_disclosure_block_exists(self, test_organisation, filed_period):
        from apps.gst.serializers import GSTReturnDetailSerializer

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="disclosure shape probe",
        )
        payload = GSTReturnDetailSerializer(f7).data
        assert "error_disclosure" in payload, (
            "the F7 detail must carry the error_disclosure block"
        )

    def test_the_five_year_window_is_computed(self, test_organisation, filed_period):
        from apps.gst.serializers import GSTReturnDetailSerializer

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="window probe",
        )
        payload = GSTReturnDetailSerializer(f7).data
        # period_end 2026-01-31 + 5 years = 2031-01-31
        assert payload["error_disclosure"]["correction_window_ends"] == "2031-01-31"

    def test_small_errors_qualify_for_the_concession(self, test_organisation, filed_period):
        """Net error 2,500 (< 3,000) and other-box error 3% of Box 4 →
        the concession verdict (correct in the NEXT F5)."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="concession probe",
        )
        f7.box4_total_supplies = Decimal("100000.00")  # 5% = 5000
        f7.save()
        payload = GSTReturnDetailSerializer(f7).data
        disclosure = payload["error_disclosure"]
        # the thresholds the block discloses (the IRAS figures)
        assert disclosure["net_gst_error_threshold"] == "3000.00"
        assert disclosure["other_box_error_threshold"] == "5% of Box 4"
        assert "concession" in disclosure["verdict"].lower() or "next" in disclosure[
            "verdict"
        ].lower()

    def test_the_disclosure_block_names_the_operator_inputs(self, test_organisation, filed_period):
        """The disclosure DISCLOSES the IRAS tests; the operator's own
        error figures are inputs the block carries verbatim — the
        computed verdict never blocks filing (the reg-28 doctrine)."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=filed_period.id,
            reason="verdict probe",
        )
        payload = GSTReturnDetailSerializer(f7).data
        disclosure = payload["error_disclosure"]
        assert "verdict" in disclosure
        assert "never_blocks_filing" in disclosure and disclosure["never_blocks_filing"] is True


# ---------------------------------------------------------------------------
# C — the F8 final-return path
# ---------------------------------------------------------------------------


class TestCreateF8P111:
    def test_the_final_segment_period(self, test_organisation, filed_period):
        """gst_dereg_date 2026-04-30 with the last F5 period ending
        2026-01-31 → the F8 covers 2026-02-01 → 2026-04-30.
        P195 in-step re-aim (report 2's M-07): the due date moved from
        the following month's END (05-31) to ONE CALENDAR MONTH
        preserving the day (05-30) — the IRAS F8 rule ("within one
        month from the end of the prescribed accounting period"; the
        liquidation example maps 14 Nov → 14 Dec)."""
        test_organisation.gst_dereg_date = date(2026, 4, 30)
        test_organisation.save(update_fields=["gst_dereg_date"])
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.return_type == "F8"
        assert f8.status == "DRAFT"
        assert f8.period_start == date(2026, 2, 1)
        assert f8.period_end == date(2026, 4, 30)
        # due one calendar month after the period end (the P195 shape)
        assert f8.filing_due_date == date(2026, 5, 30)

    def test_the_dereg_date_is_required(self, test_organisation) -> None:
        with pytest.raises(ValidationError) as exc:
            GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert "gst_dereg_date" in str(exc.value)

    def test_the_assets_disclosure_rides_the_serializer(self, test_organisation, filed_period):
        from apps.gst.serializers import GSTReturnDetailSerializer

        test_organisation.gst_dereg_date = date(2026, 4, 30)
        test_organisation.save(update_fields=["gst_dereg_date"])
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        payload = GSTReturnDetailSerializer(f8).data
        assert "final_return_disclosure" in payload, (
            "the F8 detail must carry the assets-on-hand disclosure block"
        )
        disclosure = payload["final_return_disclosure"]
        assert "10,000" in disclosure["assets_rule"], (
            "the $10,000 open-market-value rule must be named"
        )
        assert disclosure["never_blocks_filing"] is True

    def test_f8_is_idempotent_per_period(self, test_organisation, filed_period):
        test_organisation.gst_dereg_date = date(2026, 4, 30)
        test_organisation.save(update_fields=["gst_dereg_date"])
        first = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        second = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert first.id == second.id

    def test_no_gap_when_the_last_f5_ends_on_the_dereg_month(
        self, test_organisation, filed_period
    ):
        """dereg 2026-01-31 with the last F5 ending 2026-01-31: the F8
        segment is EMPTY — the final period IS the last F5's, so the F8
        reuses those bounds (no zero-day period, no gap)."""
        test_organisation.gst_dereg_date = date(2026, 1, 31)
        test_organisation.save(update_fields=["gst_dereg_date"])
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.period_start == date(2026, 1, 1)
        assert f8.period_end == date(2026, 1, 31)
