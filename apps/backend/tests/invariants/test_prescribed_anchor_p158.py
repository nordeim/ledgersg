"""P158/Leg A — audit 1's L-04: the prescribed-period anchor consistency
+ the review-stamp regression cleanup (NO schema change).

L-04's own wording (re-validated at source this session): "Quarterly
generator anchors *backwards* to the calendar quarter when no offset is
set but *forwards* when an offset is set (mid-quarter `start_date`);
recompute from `REVIEWED` leaves stale `reviewed_at/by`;
`amend_return` docstring/state naming stale | Make anchoring consistent
and tested; clear review stamps on regression."

The contract this file pins (RED first, then GREEN):

- **The anchor is the P111 forward shape, uniformly.** The P111
  contract comment ("a period STARTS on the first month m (>= the
  start month) whose (m - offset) mod 3 == 0") is THE contract for BOTH
  branches. The pre-P158 calendar-aligned branch floored BACKWARD
  (`(m // 3) * 3`): a 10 Feb start generated a period beginning 1 Jan —
  BEFORE the request. The offset branch already ceiled forward. The
  same 10 Feb start, offset 0: 1 Apr. Two orgs, two answers, one
  contract — the inconsistency this leg closes.
- **The review stamps die with the status they certify.**
  `generate_f5`'s force path regresses REVIEWED → COMPUTED; the stale
  `reviewed_at`/`reviewed_by_id` the pre-P158 shape left behind
  contradicted the segregation gate's own comment ("a COMPUTED return
  carries no reviewer stamps"). The stamps clear on EVERY regression to
  COMPUTED; a plain recompute never invents them.
- **The at-anchor identity + the monthly shape are UNCHANGED** (the
  P111 pins hold byte-for-byte: every existing pin is an at-anchor
  start where floor and ceil agree).
"""

from __future__ import annotations

from datetime import date

import pytest

from apps.core.models import Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db


class TestTheForwardAnchorP158:
    """The calendar-aligned branch joins the offset branch's ceil."""

    def _periods(self, org, frequency="QUARTERLY", start=date(2026, 2, 10), periods=1):
        return GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency=frequency, start_date=start, periods=periods
        )

    def test_calendar_mid_quarter_start_anchors_forward(self, test_organisation) -> None:
        """10 Feb (calendar-aligned, offset NULL) anchors FORWARD to the
        Apr–Jun quarter — never the Jan–Mar period that starts BEFORE
        the request. The pre-P158 floor snapped backward."""
        created = self._periods(test_organisation)
        assert created, "a period must be created"
        assert created[0].period_start == date(2026, 4, 1)
        assert created[0].period_end == date(2026, 6, 30)

    def test_calendar_late_quarter_start_anchors_forward(self, test_organisation) -> None:
        """20 Mar (the quarter's last month) still anchors forward to
        Apr–Jun — the containing-quarter floor would land 1 Jan, three
        months before the request."""
        created = self._periods(test_organisation, start=date(2026, 3, 20))
        assert created[0].period_start == date(2026, 4, 1)
        assert created[0].period_end == date(2026, 6, 30)

    def test_calendar_november_start_crosses_the_year(self, test_organisation) -> None:
        """5 Nov anchors forward ACROSS the year boundary to Jan–Mar
        2027 (the year-crossing ceil case)."""
        created = self._periods(test_organisation, start=date(2026, 11, 5))
        assert created[0].period_start == date(2027, 1, 1)
        assert created[0].period_end == date(2027, 3, 31)

    def test_calendar_at_anchor_start_is_identity(self, test_organisation) -> None:
        """15 Jan (an anchor month, calendar-aligned) is the identity
        case — Jan–Mar, the P111 pin shape, unchanged under the ceil."""
        created = self._periods(test_organisation, start=date(2026, 1, 15))
        assert created[0].period_start == date(2026, 1, 1)
        assert created[0].period_end == date(2026, 3, 31)

    def test_no_period_starts_before_the_request_month(self, test_organisation) -> None:
        """The invariant across BOTH shapes: a calendar-aligned org and
        an offset org, each asked for periods from 10 Feb — neither may
        return a period whose start predates the request (two orgs, the
        P158 second-org doctrine: one org's exists() pre-check must not
        eat the other's)."""
        import uuid

        from apps.core.models import DocumentSequence

        org2 = Organisation.objects.create(
            id=uuid.uuid4(),
            name="Offset Organisation",
            legal_name="Offset Organisation Pte Ltd",
            uen="987654321B",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M87654321L",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
            gst_prescribed_offset_months=0,
        )
        for doc_type, prefix in [
            ("JOURNAL_ENTRY", "JE-"),
            ("SALES_INVOICE", "INV-"),
        ]:
            DocumentSequence.objects.create(
                org=org2, document_type=doc_type, prefix=prefix, next_number=1
            )
        for org in (test_organisation, org2):
            created = self._periods(org, periods=2)
            for row in created:
                assert row.period_start >= date(2026, 2, 1), (
                    f"{org.name}: the period starting {row.period_start} predates "
                    "the 2026-02-10 request (the backward floor)"
                )

    def test_offset_pair_still_anchors_forward(self, test_organisation) -> None:
        """The offset branch's own shape, re-pinned (the P111
        contract): 20 Mar with offset 1 anchors to May–Jul."""
        test_organisation.gst_prescribed_offset_months = 1
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation, start=date(2026, 3, 20))
        assert created[0].period_start == date(2026, 5, 1)
        assert created[0].period_end == date(2026, 7, 31)

    def test_monthly_is_offset_free(self, test_organisation: Organisation) -> None:
        """MONTHLY keeps calendar months regardless of the offset (the
        P111 doctrine — IRAS assigns monthly filers calendar months).
        P201 RE-AIM (audit _7 R5-L2): the monthly branch joins the
        P158 FORWARD-anchor contract — a 10 February start anchors to
        the NEXT month's day 1 (the pre-fix ``replace(day=1)`` walked
        the window BACKWARD to 1 February, before the request, while
        the quarterly branch anchored forward; two branches, two
        answers — now one)."""
        test_organisation.gst_prescribed_offset_months = 2
        test_organisation.gst_filing_frequency = "monthly"
        test_organisation.save(update_fields=[
            "gst_prescribed_offset_months", "gst_filing_frequency"
        ])
        created = self._periods(
            test_organisation, frequency="MONTHLY", start=date(2026, 2, 10), periods=2
        )
        assert [str(r.period_start) for r in created] == ["2026-03-01", "2026-04-01"]

    def test_due_dates_follow_the_forward_anchor(self, test_organisation) -> None:
        """The due date rides the anchored period, not the request date:
        Apr–Jun is due 31 Jul (the P111 '1 month after the period end'
        rule on the forward shape)."""
        created = self._periods(test_organisation, periods=1)
        assert created[0].period_end == date(2026, 6, 30)
        assert created[0].filing_due_date == date(2026, 7, 31)


class TestTheReviewStampRegressionP158:
    """The stamps die with the status they certify."""

    def _computed_return(self, org):
        created = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="QUARTERLY",
            start_date=date(2026, 1, 15), periods=1,
        )
        return GSTReturnService.generate_f5(org_id=org.id, return_id=created[0].id)

    def test_force_recompute_clears_the_review_stamps(self, test_organisation, test_user) -> None:
        """The force path regresses REVIEWED → COMPUTED; the stale
        `reviewed_at`/`reviewed_by_id` the pre-P158 shape left behind
        claimed a review of figures the recompute just replaced."""
        gst_return = self._computed_return(test_organisation)
        gst_return = GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=gst_return.id,
            reviewed_by_id=test_user.id,
        )
        assert gst_return.status == "REVIEWED"
        assert gst_return.reviewed_at is not None
        assert gst_return.reviewed_by_id == test_user.id

        regressed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=gst_return.id, force_recalculate=True
        )
        assert regressed.status == "COMPUTED"
        assert regressed.reviewed_at is None, (
            "the REVIEWED stamps must not outlive the status they certify"
        )
        assert regressed.reviewed_by_id is None

    def test_plain_recompute_never_invents_stamps(self, test_organisation, test_user) -> None:
        """A plain recompute (DRAFT or fresh COMPUTED) never INVENTS
        stamps — the clear is a regression cleanup, not a write."""
        gst_return = self._computed_return(test_organisation)
        again = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=gst_return.id, force_recalculate=True
        )
        assert again.status == "COMPUTED"
        assert again.reviewed_at is None
        assert again.reviewed_by_id is None
