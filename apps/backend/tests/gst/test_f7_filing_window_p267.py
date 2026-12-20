"""P267 — the F7 filing-seam window gate (R11 GST-04's technical
core, the register's last technical row).

**The finding (validated at source this session):** the five-year
correction window (``_f7_correction_window_close`` — the P257
calendar-anniversary helper) gates BOTH creation seams —
``amend_return`` (:2761) and ``request_f7`` (:2854) — but NOT
``file_return``. The file seam's only F7-specific gate is the
request's own 14-day expiry. The audits' exact scenario reproduces:
an F7 requested inside the window (say, 4y11m after the period
close) sits COMPUTED while the fifth anniversary passes; the filing
is accepted — the internal workflow's availability implying an
ordinary correction is still timely when IRAS would refuse it.

**The audits' own fix ask (report 11, GST-04):** "check both limits
at submission" — the request's own 14-day expiry (already gated at
the seam) + the five-year correction window (the missing twin).

**The scope decision (this wave's own):** the re-gate adds NO
exception policy — the audit's "obtain tax-owner confirmation before
changing exception policy" clause governs the documented-IRAS-
exception seam (extensions beyond the statutory horizon), which this
wave does NOT invent. The gate enforces the horizon already encoded
at the creation seams, F7-ONLY by construction (an ordinary late F5
keeps its filed_late disclosure family — the 14-day gate's own
doctrine; F5/F8 statutory due dates are NOT correction windows).

**The fixture doctrine:** the direct-ORM F7 with a past-window
period_end + a FUTURE filing_due_date IS the audits' scenario — the
request was mintable when the window was open (the request seam saw
the in-window date; the period_end never moves), the window has
since closed, and the 14-day request expiry is NOT the refusal in
play. The boundary rows re-use the REAL service path
(request_f7 → computed → file) so both seams see the same day.

Rows:
- a1  the audits' exact scenario: an F7 past its five-year window
      with a live 14-day request window refuses at the FILE seam
      with the typed ``f7_correction_window_expired``.
- a2  the boundary day: filing ON the anniversary ACCEPTS (the
      inclusive-boundary doctrine the creation seams carry) — the
      real service path, both gates read the same date.
- a3  the day-after row: the anniversary + 1 day refuses.
- a4  the leap-day period: a 29-Feb-2020 close normalises to
      28 Feb 2025 (the P257 b2 rule, an INDEPENDENT expected date)
      and refuses at the seam (today is past 2025-02-28).
- a5  the F5 control: an ordinary >5-year-old COMPUTED F5 still
      FILES (the filed_late disclosure family owns lateness; the
      gate is F7-only by construction).
- a6  the extension independence: a past-window F7 whose
      filing_due_date was EXTENDED into the future (the
      extend-f7-deadline seam's effect) still refuses — the 14-day
      extension never moves the statutory horizon.
- a7  the inverse control: an IN-WINDOW F7 past its own 14-day
      request expiry still refuses ``f7_request_expired`` (both
      limits enforced at the seam, each naming its own truth).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

BOX_FIELDS = {
    "box1_std_rated_supplies": Decimal("0"),
    "box2_zero_rated_supplies": Decimal("0"),
    "box3_exempt_supplies": Decimal("0"),
    "box4_total_supplies": Decimal("0"),
    "box5_total_taxable_purchases": Decimal("0"),
    "box6_output_tax": Decimal("0"),
    "box7_input_tax_claimable": Decimal("0"),
    "box8_net_gst": Decimal("0"),
}


def _filed_f5(org: Organisation, period_end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the period row is the substrate)."""
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F5",
        period_start=period_end - timedelta(days=29),
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=28),
        status="FILED",
        filed_at=timezone.now(),
        filing_declaration={"amendments": []},
        **BOX_FIELDS,
    )


def _computed_f7(
    org: Organisation,
    source: GSTReturn,
    period_end: date,
    due: date | None = None,
) -> GSTReturn:
    """A COMPUTED F7 for the period (direct ORM — the audits'
    scenario: the request was mintable when the window was open; the
    period_end is immutable; `due` defaults INSIDE the 14-day request
    window so the refusal under test is never the expiry gate)."""
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F7",
        period_start=source.period_start,
        period_end=period_end,
        filing_due_date=due if due is not None else timezone.localdate() + timedelta(days=5),
        status="COMPUTED",
        computed_at=timezone.now(),
        source_return_id=source.id,
        **BOX_FIELDS,
    )


def _file(org: Organisation, row: GSTReturn, actor: Any) -> GSTReturn:
    from apps.gst.services import GSTReturnService

    return GSTReturnService.file_return(
        org_id=org.id,
        return_id=row.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P267-F7W",
    )


def _anniversary(period_end: date) -> date:
    """The five-year calendar anniversary (the 29-Feb → 28-Feb
    normalisation, computed independently of the helper under test —
    the P257 doctrine: never the mirrored constant)."""
    try:
        return period_end.replace(year=period_end.year + 5)
    except ValueError:
        return period_end.replace(year=period_end.year + 5, month=2, day=28)


class TestF7FilingWindowP267:
    def test_a1_the_audits_scenario_refuses_past_window_at_the_file_seam(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """An F7 whose period closed >5 years ago, with a LIVE
        14-day request window, refuses the filing with the typed
        ``f7_correction_window_expired`` — the missing twin of the
        creation seams' gate."""
        today = timezone.localdate()
        past_window = today - timedelta(days=365 * 5 + 30)
        source = _filed_f5(test_organisation, past_window)
        f7 = _computed_f7(test_organisation, source, past_window)
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f7, test_user)
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P267 a1: a past-window F7 filing must refuse with the typed "
            f"f7_correction_window_expired; got {raised.value!r}"
        )

    def test_a2_the_boundary_day_files_on_the_anniversary(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The REAL service path: a source whose fifth anniversary is
        TODAY requests (the request seam accepts — the window closes
        tomorrow), computes, and FILES on the boundary day — the
        inclusive-boundary doctrine both creation seams carry."""
        from apps.gst.services import GSTReturnService

        today = timezone.localdate()
        boundary_end = _anniversary_back(today)
        source = _filed_f5(test_organisation, boundary_end)
        requested = GSTReturnService.request_f7(
            org_id=source.org_id, return_id=source.id, reason="P267 a2 boundary"
        )
        assert requested.return_type == "F7"
        requested.status = "COMPUTED"
        requested.computed_at = timezone.now()
        requested.save(update_fields=["status", "computed_at"])
        filed = _file(test_organisation, requested, test_user)
        assert filed.status == "FILED", (
            f"P267 a2: filing ON the anniversary must accept; got {filed.status}"
        )

    def test_a3_the_day_after_the_anniversary_refuses(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The anniversary + 1 day: the window is closed — the typed
        refusal (the boundary-day row's twin; the doctrine's other
        edge)."""
        today = timezone.localdate()
        day_after = _anniversary_back(today) - timedelta(days=1)
        source = _filed_f5(test_organisation, day_after)
        f7 = _computed_f7(test_organisation, source, day_after)
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f7, test_user)
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P267 a3: the day-after-anniversary filing must refuse with "
            f"the typed f7_correction_window_expired; got {raised.value!r}"
        )

    def test_a4_the_leap_day_period_normalises_and_refuses(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """A 29-Feb-2020 period close: the window closed 28 Feb 2025
        (the leap-day normalisation — an INDEPENDENT expected date,
        the P257 b2 doctrine) and today is past it — the typed
        refusal."""
        from apps.gst.services.return_service import _f7_correction_window_close

        source = _filed_f5(test_organisation, date(2020, 2, 29))
        assert _f7_correction_window_close(date(2020, 2, 29)) == date(2025, 2, 28), (
            "P267 a4 (precondition): the 29-Feb-2020 close's window is "
            "28 Feb 2025 (the normalisation)"
        )
        f7 = _computed_f7(test_organisation, source, date(2020, 2, 29))
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f7, test_user)
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P267 a4: the leap-day period past its normalised close must "
            f"refuse with the typed f7_correction_window_expired; got "
            f"{raised.value!r}"
        )

    def test_a5_the_f5_control_files_late_with_its_own_family(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """An ordinary COMPUTED F5 on a >5-year-old period still FILES
        — F5 lateness owns its filed_late disclosure family; the
        correction window is an F7-only construction (the 14-day
        gate's own doctrine)."""
        today = timezone.localdate()
        old_end = today - timedelta(days=365 * 6)
        f5 = GSTReturn.objects.create(
            id=uuid.uuid4(),
            org=test_organisation,
            return_type="F5",
            period_start=old_end - timedelta(days=29),
            period_end=old_end,
            filing_due_date=old_end + timedelta(days=28),
            status="COMPUTED",
            computed_at=timezone.now(),
            **BOX_FIELDS,
        )
        filed = _file(test_organisation, f5, test_user)
        assert filed.status == "FILED", (
            f"P267 a5: an ordinary late F5 files with its filed_late "
            f"family (the window gate is F7-only); got {filed.status}"
        )

    def test_a6_the_extension_never_moves_the_horizon(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """A past-window F7 whose 14-day request window was EXTENDED
        (the extend-f7-deadline seam's effect — a due date in the
        future) still refuses: the request's own lifetime and the
        statutory horizon are independent limits (the audits' 'check
        BOTH limits at submission')."""
        today = timezone.localdate()
        past_window = today - timedelta(days=365 * 5 + 400)
        source = _filed_f5(test_organisation, past_window)
        f7 = _computed_f7(
            test_organisation,
            source,
            past_window,
            due=today + timedelta(days=30),  # the extended deadline
        )
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f7, test_user)
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P267 a6: the extended request window must never move the "
            f"statutory horizon; got {raised.value!r}"
        )

    def test_a7_the_inverse_control_the_expired_request_still_refuses(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """An IN-WINDOW F7 past its own 14-day request expiry still
        refuses ``f7_request_expired`` — both limits enforced at the
        seam, each naming its own truth (the pre-existing gate's
        control row; the pair documents the independence)."""
        today = timezone.localdate()
        in_window = today - timedelta(days=365 * 2)
        source = _filed_f5(test_organisation, in_window)
        f7 = _computed_f7(
            test_organisation,
            source,
            in_window,
            due=today - timedelta(days=1),  # the request expired
        )
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f7, test_user)
        assert getattr(raised.value, "code", None) == "f7_request_expired", (
            f"P267 a7: the expired-request control must keep its own typed "
            f"f7_request_expired; got {raised.value!r}"
        )


def _anniversary_back(today: date) -> date:
    """The period_end whose five-year calendar anniversary IS today
    (the 29-Feb normalisation lands on 28 Feb — the boundary row's
    own edge; computed independently of the helper under test)."""
    try:
        return today.replace(year=today.year - 5)
    except ValueError:
        return today.replace(year=today.year - 5, month=2, day=28)
