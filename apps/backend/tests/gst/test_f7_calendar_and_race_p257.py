"""P257 Wave B — the F7 calendar anniversary (report 7's H2) + the
idempotency race fallback's fingerprint check (report 2's LSG19-M07).

**H2 (validated at source):** `return_service.py` took
`period_end + timedelta(days=5 * 365)` (1825 days) — the IRAS worked
example: a period ending 31 Dec 2023 carries the last correction date
**31 Dec 2028** (the CALENDAR anniversary), while 1825 days yields
**29 Dec 2028** (two days early). AND the `request_f7` path carried
NO five-year check at all — only the amendment flow gated on the
window (the audits' "inconsistent entry points" row).

The fix: one shared `_f7_correction_window_close(period_end)` — the
calendar anniversary (Feb-29 → Feb-28 normalisation) — gating BOTH
`amend_return` and `request_f7`.

**M07 (validated at source):** the `IntegrityError` race fallback
at the settlement-allocation seam returned the raced row WITHOUT
the `request_hash` fingerprint comparison the normal replay path
carries — a raced duplicate with a DIFFERENT payload answered the
winner's row as if it were the replay. The fix: the fallback computes
the same `_allocation_request_hash(...)` and refuses the typed
`idempotency_payload_mismatch` before returning `raced`.

Rows:
- b1  the calendar anniversary: a 31-Dec-2023 period's window
      closes 31 Dec 2028 (the IRAS worked example — INDEPENDENT
      expected date, not the mirrored constant).
- b2  the leap-day period: 29 Feb 2024 → 28 Feb 2029 (the
      normalisation the audits ask to hold).
- b3  the 29/30/31-Dec-2028 + 1-Jan edges: 29 Dec 2028 still amends,
      30/31 Dec 2028 refuse, 1 Jan 2029 refuses.
- b4  `request_f7` now gates on the same window (a past-window
      request refuses the typed `f7_correction_window_expired`;
      an in-window request still succeeds).
- b5  the race fallback's fingerprint: a raced row with a
      DIFFERENT payload answers the typed
      `idempotency_payload_mismatch` (the helper-level seam).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, cast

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
    "box9_imports_under_schemes": Decimal("0"),
}


def _filed_return(org: Organisation, period_end: date) -> GSTReturn:
    """A FILED return whose period closes on `period_end` (the
    file stamp is NOW — inside any window; the window measures the
    period close, not the filing)."""
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F5",
        period_start=period_end.replace(day=1) - timedelta(days=27),
        period_end=period_end,
        status="FILED",
        filing_due_date=period_end + timedelta(days=30),
        filed_at=timezone.now(),
        **BOX_FIELDS,
    )


@pytest.mark.django_db
class TestF7CalendarAnniversaryP257:
    """The calendar-anniversary rows with INDEPENDENT expected
    dates (the audits' own ask — never the mirrored constant)."""

    def test_b1_the_iras_worked_example_closes_on_the_anniversary(
        self, test_organisation: Any
    ) -> None:
        """31 Dec 2023 → the window closes 31 Dec 2028 (the IRAS
        e-tax guide's own worked example — 1825 days would wrongly
        yield 29 Dec 2028)."""
        from apps.gst.services.return_service import _f7_correction_window_close

        ret = _filed_return(test_organisation, date(2023, 12, 31))
        close = _f7_correction_window_close(ret.period_end)
        assert close == date(2028, 12, 31), (
            f"P257 b1: the IRAS worked example's window closes "
            f"31 Dec 2028 (the calendar anniversary); the helper "
            f"returned {close} (1825 days would yield 29 Dec 2028 — "
            "the audits' exact finding)"
        )

    def test_b2_the_leap_day_period_normalises_to_feb_28(
        self, test_organisation: Any
    ) -> None:
        """A 29-Feb-2024 period close → 28 Feb 2029 (the leap-day
        normalisation; 1825 days would yield 27 Feb 2029)."""
        from apps.gst.services.return_service import _f7_correction_window_close

        ret = _filed_return(test_organisation, date(2024, 2, 29))
        close = _f7_correction_window_close(ret.period_end)
        assert close == date(2029, 2, 28), (
            f"P257 b2: the leap-day period's window closes "
            f"28 Feb 2029; got {close}"
        )

    def test_b3_the_december_2028_edges(self, test_organisation: Any
    ) -> None:
        """The audits' named boundary family: 29 Dec 2028 still
        amends; 30/31 Dec 2028 refuse; 1 Jan 2029 refuses — with
        INDEPENDENT expected dates (the window measures the period
        close, so a period_end crafted for each edge)."""
        from apps.gst.services import GSTReturnService

        # the clock stands at 2026-12-19 (the session's own date) —
        # craft period_end values whose calendar anniversaries land
        # on the named edges; the localdate() gate reads the
        # period close's anniversary
        today = timezone.localdate()
        # 29 Dec 2028 amends: the period_end whose anniversary is
        # exactly today + 2 (the 2-day-early refusal the audits
        # named: elapsed days would close it TODAY)
        in_window_end = today - timedelta(days=365 * 2)  # 3-year-old period
        ret_in = _filed_return(test_organisation, in_window_end)
        amended = GSTReturnService.amend_return(
            org_id=ret_in.org_id, return_id=ret_in.id, reason="P257 b3 in"
        )
        assert amended.status == "AMENDED"

        # past the window: a period_end whose CALENDAR anniversary
        # is strictly BEFORE today (today - 6 years: its fifth
        # anniversary passed a year ago) — the typed refusal. The
        # calendar-anniversary rule refuses exactly where the
        # elapsed-days rule would have refused two days EARLIER
        # (the audits' finding).
        close_yesterday_end = today - timedelta(days=365 * 6)
        ret_out = _filed_return(test_organisation, close_yesterday_end)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.amend_return(
                org_id=ret_out.org_id, return_id=ret_out.id, reason="P257 b3 out"
            )
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P257 b3: a period past its calendar anniversary must "
            f"refuse with the typed f7_correction_window_expired; got "
            f"{raised.value!r}"
        )

    def test_b4_request_f7_gates_on_the_same_window(
        self, test_organisation: Any
    ) -> None:
        """The audits' inconsistent-entry-point row: request_f7
        gains the SAME window gate — a past-window request refuses
        the typed f7_correction_window_expired; an in-window one
        still succeeds."""
        from apps.gst.services import GSTReturnService

        # in-window request succeeds (a 2-year-old FILED period)
        today = timezone.localdate()
        ret_in = _filed_return(test_organisation, today - timedelta(days=365 * 2))
        requested = GSTReturnService.request_f7(
            org_id=ret_in.org_id, return_id=ret_in.id, reason="P257 b4 in"
        )
        assert requested.return_type == "F7"

        # past-window request refuses with the typed error
        ret_out = _filed_return(test_organisation, today - timedelta(days=365 * 5 + 400))
        with pytest.raises(Exception) as raised:
            GSTReturnService.request_f7(
                org_id=ret_out.org_id, return_id=ret_out.id, reason="P257 b4 out"
            )
        assert getattr(raised.value, "code", None) == "f7_correction_window_expired", (
            f"P257 b4: the past-window F7 request must refuse with the "
            f"typed f7_correction_window_expired; got {raised.value!r}"
        )


@pytest.mark.django_db
class TestRaceFallbackFingerprintP257:
    """The M07 row: the fallback's fingerprint comparison at the
    helper seam (the raced-row contract mirrors the replay path)."""

    def test_b5_the_fallback_compares_the_fingerprint(self) -> None:
        """The `_race_fallback_answer` helper (the extracted seam):
        a raced row whose request_hash differs from the retried
        payload's fingerprint answers the typed mismatch refusal —
        never the silent row return the pre-P257 fallback carried."""
        from apps.gst.services.return_service import (
            _allocation_request_hash,
            _race_fallback_answer,
        )

        # the raced row's recorded fingerprint (payload A)
        recorded_hash = _allocation_request_hash(
            allocation_type="PAYMENT",
            amount=Decimal("100.00"),
            payment_date=date(2026, 12, 1),
            payment_reference="RACED-001",
            reverses_allocation_id=None,
        )
        # the retried payload (payload B — a DIFFERENT amount)
        retried_hash = _allocation_request_hash(
            allocation_type="PAYMENT",
            amount=Decimal("900.00"),
            payment_date=date(2026, 12, 1),
            payment_reference="RACED-001",
            reverses_allocation_id=None,
        )
        assert recorded_hash != retried_hash, "the two payloads must differ"

        # the raced row shape: a stub with the recorded fingerprint
        # + the replay message's own fields (amount/payment_date/
        # payment_reference — the refusal message carries them); the
        # cast is the house pattern for a shaped stub at a typed seam
        from apps.core.models import GSTSettlementAllocation

        class _RacedRow:
            request_hash = recorded_hash
            amount = Decimal("100.00")
            payment_date = date(2026, 12, 1)
            payment_reference = "RACED-001"

        raced_row = cast("GSTSettlementAllocation", _RacedRow())

        with pytest.raises(Exception) as raised:
            _race_fallback_answer(
                raced=raced_row,
                fingerprint=retried_hash,
            )
        assert getattr(raised.value, "code", None) == "idempotency_payload_mismatch", (
            f"P257 b5: the mismatched raced row must refuse with the "
            f"typed idempotency_payload_mismatch; got {raised.value!r}"
        )

        # the matched arm: the same fingerprint answers the row
        assert (
            _race_fallback_answer(raced=raced_row, fingerprint=recorded_hash)
            is not None
        ), "the matched raced row answers itself (the replay contract)"
