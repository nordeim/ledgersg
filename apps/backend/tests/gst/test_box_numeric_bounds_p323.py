"""P323 / Wave A — the box-write lane's NUMERIC(19,4) bound closure
(the wave's own A row, live-verified on the running stack before the
fix landed: box1="1e15" rode the parse+finite gates and answered
DataError → HTTP 500; box1="1.00001" SILENTLY ROUNDED at the write
while the response + the notes' delta trail echoed the un-rounded
figure — the certified-vs-stored divergence).

The class is the exact one P274 closed for the coverage service's
``_amount`` ("an oversized or over-precise value reached PostgreSQL
and answered DataError → 500"): every one of the 21 box columns is
NUMERIC(19,4) — 15 integer digits + 4 decimal places, the at-bound
value 999999999999999.9999 legal, 10^15 itself over the column's
head.

The family's rows (TDD RED-first — the magnitude + precision rows
measured RED against the pre-fix gates, then GREEN after the
``_validate_override_box_value`` extension):
- the magnitude refusal (the 500-class closed at the boundary);
- the precision refusal (the silent round + the response/DB
  divergence closed at the boundary — the filing loop dies with it);
- the at-bound control (999999999999999.9999 files its review —
  the column's own bound is legal, never over-refused);
- the parse + finite controls re-run (the P316/BE-M2 pair the
  pre-fix gates already carried — the extension narrows exactly
  the two missing bounds, nothing else).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _computed_return(org: Organisation) -> GSTReturn:
    """A COMPUTED return — the review seam's own input shape (the
    P319 family's own helper, carried verbatim)."""
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 1, 31) + timedelta(days=30),
        status="COMPUTED",
        computed_at=dj_tz.now(),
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


class TestBoxNumericBoundsP323:
    """The box tender's magnitude + precision bounds — the column's
    own NUMERIC(19,4) contract, mirrored at the boundary the way the
    coverage service's _amount mirrors it (P274)."""

    def test_a1_the_magnitude_rider_answers_the_typed_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE wave's own exhibit: box1="1e15" (16 integer digits —
        over the column's 15) rode the parse+finite gates and answered
        the un-caught DataError → HTTP 500. The typed refusal keeps
        the 400 envelope family; the plain value rides the message
        (the P206 convention)."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box1_std_rated_supplies": "1e15"},  # type: ignore[dict-item]  # the raw string tender is the exhibit (the JSON boundary)
                override_reason="the magnitude exhibit for the P323 family",
            )
        assert "1e15" in str(err.value)
        assert "10^15" in str(err.value)
        # the row itself is untouched (the transaction never commits)
        ret.refresh_from_db()
        assert ret.status == "COMPUTED"

    def test_a2_the_precision_rider_answers_the_typed_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE second exhibit: box1="1.00001" (5 decimal places —
        over the column's 4) SILENTLY ROUNDED at the write while the
        response + the notes' delta trail echoed the un-rounded value
        — the certified-vs-stored divergence, and the derived filing
        loop (the re-tender diverges from the stored rounded value →
        the P319 refusal → the re-review rounds again). The typed
        refusal closes the loop at the boundary."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box1_std_rated_supplies": "1.00001"},  # type: ignore[dict-item]  # the raw string tender is the exhibit
                override_reason="the precision exhibit for the P323 family",
            )
        assert "1.00001" in str(err.value)
        assert "4 decimal places" in str(err.value)
        ret.refresh_from_db()
        assert ret.status == "COMPUTED"

    def test_a3_the_at_bound_control_stays_legal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: 999999999999999.9999 (15 integer digits +
        4dp — exactly the column's own bound) is legal at the write —
        the closure narrows the two missing bounds, never the column's
        own at-bound value."""
        ret = _computed_return(test_organisation)
        reviewed = GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            reviewed_by_id=test_user.id,
            boxes={"box1_std_rated_supplies": "999999999999999.9999"},  # type: ignore[dict-item]  # the raw string tender is the exhibit
            override_reason="the at-bound control for the P323 family",
        )
        assert reviewed.status == "REVIEWED"
        assert reviewed.box1_std_rated_supplies == Decimal(
            "999999999999999.9999"
        )

    def test_a4_the_parse_control_reruns_green(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The pre-existing gate re-run: "abc" answers the typed
        parse refusal (the P206 plain-value message) — the extension
        changes nothing here."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box1_std_rated_supplies": "abc"},  # type: ignore[dict-item]  # the raw string tender is the exhibit
                override_reason="the parse control for the P323 family",
            )
        assert "abc" in str(err.value)
        ret.refresh_from_db()
        assert ret.status == "COMPUTED"

    def test_a5_the_finite_control_reruns_green(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The pre-existing gate re-run: "Infinity" parses cleanly
        out of Decimal() and the finite pair refuses it (the P16/BE-M2
        class) — the extension changes nothing here."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box1_std_rated_supplies": "Infinity"},  # type: ignore[dict-item]  # the raw string tender is the exhibit
                override_reason="the finite control for the P323 family",
            )
        assert "finite" in str(err.value)
        ret.refresh_from_db()
        assert ret.status == "COMPUTED"
