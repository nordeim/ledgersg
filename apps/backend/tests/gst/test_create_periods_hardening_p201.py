"""P201 (audits 2026-12-12_4 N-3 / _5 R5-L4 / _7 R4-N3 + _5 R5-L3 +
_7 R5-L1/L2) — ``create_return_periods``' three hardening seams:

D2 — the duplicate-window pre-check ignores ``return_type``: an F8/F7
     holding the identical window silently ``continue``d the F5 slot
     away (the F5 the caller asked for was never created, with no
     refusal and no row — the audit's "silent skip" shape). The fix:
     the pre-check filters ``return_type="F5"`` — only a SAME-TYPE row
     is the idempotent skip's jurisdiction.

D3 — the frequency echo-check's bypass: the binding only fired when
     the org's own value was one of MONTHLY/QUARTERLY — a legacy
     ``SEMI_ANNUAL`` (or any unknown) row SKIPPED the binding
     entirely, letting the caller's calendar go unvalidated. The fix:
     an unknown org frequency answers the typed
     ``filing_frequency_conflict`` naming the org's own value (the
     operator's remedy is the settings PATCH — IRAS assigns monthly
     or quarterly only).

D4 — the monthly anchor anchored BACKWARD: ``replace(day=1)`` turned
     a 15 March start into a period beginning 1 March — BEFORE the
     request — while the quarterly branch anchors FORWARD (the P158
     contract: "the first anchor at-or-after the start"). The fix:
     the monthly branch joins the forward contract (a mid-month start
     anchors to the NEXT month's day 1; a day-1 start is identity).
"""

from datetime import date

import pytest

from apps.core.models import GSTReturn, Organisation
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


class TestDuplicateWindowSkipP201:
    def test_an_f8_with_the_identical_window_no_longer_suppresses_the_f5(
        self, test_organisation: Organisation
    ) -> None:
        """RED for D2: the pre-fix pre-check saw the F8's identical
        window and silently skipped the requested F5 slot away."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        # a DRAFT F8 holding March 2026 (the live-F8 doctrine keeps it
        # non-blocking — the F5 the caller wants must still be created)
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F8",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="DRAFT",
        )
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1),
            periods=1,
        )
        assert len(created) == 1, (
            "the F8's identical window must not silently suppress the "
            "requested F5 (the audits' silent-skip shape)"
        )
        assert created[0].return_type == "F5"
        assert created[0].period_start == date(2026, 3, 1)
        assert created[0].period_end == date(2026, 3, 31)

    def test_a_same_type_row_still_skips_idempotently(
        self, test_organisation: Organisation
    ) -> None:
        """The idempotent-window contract holds: an existing F5 with
        the identical window is still the skip's jurisdiction."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="DRAFT",
        )
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1),
            periods=1,
        )
        assert created == []


class TestFrequencyEchoHardeningP201:
    def test_a_legacy_semi_annual_org_frequency_answers_the_typed_conflict(
        self, test_organisation: Organisation
    ) -> None:
        """RED for D3: the pre-fix tuple check skipped the binding for
        any value outside MONTHLY/QUARTERLY — the caller's calendar
        went unvalidated against the org's own pattern."""
        test_organisation.gst_filing_frequency = "SEMI_ANNUAL"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_return_periods(
                org_id=test_organisation.id,
                filing_frequency="MONTHLY",
                start_date=date(2026, 3, 1),
                periods=1,
            )
        assert raised.value.code == "filing_frequency_conflict"
        assert "SEMI_ANNUAL" in str(raised.value), (
            "the refusal names the org's own value — the operator's "
            "remedy is the settings PATCH"
        )

    def test_the_known_frequencies_still_bind_as_before(
        self, test_organisation: Organisation
    ) -> None:
        """The P193 pin holds: a QUARTERLY org still refuses a MONTHLY
        body with the same typed conflict."""
        test_organisation.gst_filing_frequency = "QUARTERLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_return_periods(
                org_id=test_organisation.id,
                filing_frequency="MONTHLY",
                start_date=date(2026, 3, 1),
                periods=1,
            )
        assert raised.value.code == "filing_frequency_conflict"


class TestMonthlyForwardAnchorP201:
    def test_a_mid_month_start_anchors_forward_not_backward(
        self, test_organisation: Organisation
    ) -> None:
        """RED for D4 (audit _7 R5-L2): a 15 March start must not
        generate a period beginning 1 March (before the request) —
        the P158 quarterly contract, mirrored on the monthly branch."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 3, 15),
            periods=1,
        )
        assert len(created) == 1
        assert created[0].period_start == date(2026, 4, 1), (
            "the monthly branch joins the forward-anchor contract — "
            "the pre-fix replace(day=1) walked the window BACKWARD"
        )
        assert created[0].period_end == date(2026, 4, 30)
        assert created[0].filing_due_date == date(2026, 5, 31)

    def test_a_day_one_start_stays_identity(self, test_organisation: Organisation) -> None:
        """The at-anchor identity: a 1 March start anchors 1 March
        (both branches answer the same for the at-anchor shape)."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1),
            periods=1,
        )
        assert created[0].period_start == date(2026, 3, 1)
        assert created[0].period_end == date(2026, 3, 31)

    def test_a_mid_december_start_anchors_to_january(self, test_organisation: Organisation) -> None:
        """The year boundary: a 15 December start anchors to the new
        year's January, not the closing December."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 12, 15),
            periods=1,
        )
        assert created[0].period_start == date(2027, 1, 1)
        assert created[0].period_end == date(2027, 1, 31)
