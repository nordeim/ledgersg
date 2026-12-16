"""P201 (audits 2026-12-12_6 LSG-M-02 / _3 N-5 / _4 N-3-adjacent) — the
F5↔FILED-F8 cross-type overlap guard: an F5 candidate refuses when a
FILED/AMENDED **F8** covers the same window.

The audits' measured truth: all three layers scope the P193 overlap
sibling predicate to ``return_type="F5"`` — the service's
``_refuse_overlapping_filed_p193`` (file-time + amend-time), the
create-side predicate, and the DB trigger
``gst.enforce_gst_period_overlap``. The project's own control test
(``test_f8_segment_rederivation_p196.py`` — the FILED control) files
an F5 over a FILED F8's segment and the F5 filing SUCCEEDS: the
Feb–Apr segment is already declared in the statutory F8 (the record
never mutates), so the F5 double-declares the same supplies. The
P196 plan's line-34 prose ("the P193 overlap gate … already refuses
an F5 that would overlap a FILED F8") is contradicted by the very
test it cites — the doc rider corrects it.

The contract (this module's rows + the v1.2.58 rung):

- an F5 CREATE over a FILED/AMENDED F8 window → typed 409
  ``overlapping_filed_period`` naming the F8;
- an F5 COMPUTE+FILE over a FILED F8 window → the same refusal (the
  pre-fix path files cleanly — the P196 control's own shape);
- F7 stays exempt (the amendment contract: an F7 over its FILED F5
  files — the P153 file-trail doctrine);
- adjacency is not overlap (an F5 starting at the F8's
  ``period_end + 1`` creates);
- a LIVE (DRAFT) F8 never blocks F5 creation (the P196 re-derivation
  doctrine) — and the F5 filing still re-derives the live F8's segment;
- the direct-SQL INSERT over a FILED F8 meets the trigger's
  ``check_violation`` (the v1.2.58 rung — CREATE OR REPLACE only: the
  census HOLDS at 42/141).
"""

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.db import IntegrityError, connection
from django.utils import timezone as dj_timezone

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import DuplicateResource

pytestmark = pytest.mark.django_db


@pytest.fixture
def jan_filed(test_organisation: Organisation) -> GSTReturn:
    """A FILED F5 for Jan 2026 (the p195/p196 fixture shape) — the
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


def _dereg(org: Organisation, dereg: date) -> None:
    org.gst_dereg_date = dereg
    org.save(update_fields=["gst_dereg_date"])


def _filed_f8(
    test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
) -> GSTReturn:
    """A FILED F8 covering Feb 1 → Apr 30 (the segment after the FILED
    Jan F5, dereg Apr 30) — the statutory record the guard defends."""
    _dereg(test_organisation, date(2026, 4, 30))
    f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
    assert f8.period_start == date(2026, 2, 1)
    assert f8.period_end == date(2026, 4, 30)
    f8.status = "FILED"
    f8.computed_at = dj_timezone.now()
    f8.filed_at = dj_timezone.now()
    f8.filed_by_id = test_user.id
    f8.save(update_fields=["status", "computed_at", "filed_at", "filed_by_id"])
    return f8


def _make_computed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(end.year, end.month, 28),
        status="COMPUTED",
        computed_at=dj_timezone.now(),
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


class TestF5OverFiledF8P201:
    def test_f5_create_over_filed_f8_refused(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """RED: the create-side predicate extends across types — a
        monthly F5 for March (inside the FILED F8's Feb–Apr segment)
        meets the typed 409, never a silent double-declaration slot."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        _filed_f8(test_organisation, test_user, jan_filed)
        with pytest.raises(DuplicateResource) as raised:
            GSTReturnService.create_return_periods(
                org_id=test_organisation.id,
                filing_frequency="MONTHLY",
                start_date=date(2026, 3, 1),
                periods=1,
            )
        assert raised.value.code == "overlapping_period"
        assert "F8" in str(raised.value), "the refusal names the F8"

    def test_f5_file_over_filed_f8_refused(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """RED (the P196 control's own shape): an F5 filing inside the
        FILED F8's segment meets the file-time refusal — the statutory
        F8's segment stays the record (the pre-fix path filed cleanly).

        The pre-rung-legacy shape the FILE-TIME backstop exists for: the
        F5 predates the F8's filing (created while the org was live,
        its window running PAST the dereg date — the outstanding gate
        never blocked it), the F8 then files over the same supplies,
        and the stale F5's filing is the double-declaration moment."""
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        # 1. the stale F5 first (period_end beyond the coming dereg
        #    date — the outstanding-returns bound never names it)
        f5 = _make_computed_f5(test_organisation, date(2026, 4, 1), date(2026, 5, 15))
        # 2. the deregistration + the F8 (segment Feb 1 → Apr 30) files
        f8 = _filed_f8(test_organisation, test_user, jan_filed)
        assert f8.status == "FILED"
        # 3. the stale F5's filing — the typed refusal, never a
        #    silently-double-declared receipt
        with pytest.raises(DuplicateResource) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=f5.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P201-F8",
            )
        assert raised.value.code == "overlapping_filed_period"
        assert "F8" in str(raised.value), "the refusal names the F8"

    def test_f7_over_its_filed_f5_still_files(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """The amendment contract pin: an F7 sharing its FILED F5's
        window files (the P153 file-trail doctrine — F7s stay exempt
        from the cross-type guard)."""
        f7 = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F7",
            period_start=jan_filed.period_start,
            period_end=jan_filed.period_end,
            # P231 in-step: the request-expiry gate consults the F7's
            # own filing_due_date (day-14 files, day-15 refuses) — the
            # fixture's frozen 2026-02-28 date is now an EXPIRED
            # request; the overlap-exemption pin keeps a CURRENT
            # request window (the P231 rung's own doctrine).
            filing_due_date=dj_timezone.localdate() + timedelta(days=14),
            status="COMPUTED",
            computed_at=dj_timezone.now(),
            legacy_fallback_rows=0,
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=f7.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P201-F7",
        )
        assert filed.status == "FILED", "the F7 amendment contract holds"

    def test_adjacent_window_still_creates(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """The closed-interval boundary: an F5 starting the day AFTER
        the FILED F8's end (May 1) creates — adjacency is not overlap
        (the P193 predicate convention, held across types)."""
        f8 = _filed_f8(test_organisation, test_user, jan_filed)
        test_organisation.gst_filing_frequency = "MONTHLY"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        created = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 5, 1),
            periods=1,
        )
        assert len(created) == 1
        assert created[0].period_start == date(2026, 5, 1)
        assert created[0].period_end == date(2026, 5, 31)
        f8.refresh_from_db()
        assert f8.period_end == date(2026, 4, 30)

    def test_live_f8_does_not_block_f5_create_or_file(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """The P196 doctrine pin: a LIVE (DRAFT) F8 never blocks the F5
        (the re-derivation owns the segment) — and the F5's filing
        still re-derives the live F8's start."""
        _dereg(test_organisation, date(2026, 4, 30))
        f8 = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert f8.status == "DRAFT"
        f5 = _make_computed_f5(test_organisation, date(2026, 4, 1), date(2026, 4, 10))
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=f5.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P201-LIVE",
        )
        assert filed.status == "FILED"
        f8.refresh_from_db()
        assert f8.period_start == date(2026, 4, 11), (
            "the live F8's segment re-derived past the newly-filed F5"
        )

    def test_direct_sql_insert_over_filed_f8_meets_the_trigger(
        self, test_organisation: Organisation, test_user: AppUser, jan_filed: GSTReturn
    ) -> None:
        """The rung gate: the DB backstop refuses the F5 INSERT over a
        FILED F8 (the v1.2.58 CREATE OR REPLACE — direct SQL never
        bypasses the statutory predicate)."""
        _filed_f8(test_organisation, test_user, jan_filed)
        with pytest.raises(IntegrityError), connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO gst."return"
                    (id, org_id, return_type, period_start, period_end,
                     filing_due_date, status, created_at, updated_at)
                VALUES (%s, %s, 'F5', %s, %s, %s, 'DRAFT', now(), now())
                """,
                [
                    uuid.uuid4(),
                    test_organisation.id,
                    date(2026, 3, 1),
                    date(2026, 3, 31),
                    date(2026, 4, 28),
                ],
            )
