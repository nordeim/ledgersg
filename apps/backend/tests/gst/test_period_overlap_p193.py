"""
P193 (report 1's H-1 / report 2's H-02) — ONE accounting-period pattern
per registrant: F5 periods can never overlap, and the organisation's own
``gst_filing_frequency`` is the frequency.

The 2026-12-12 audits' live evidence: an org held a FILED monthly
October AND a DRAFT quarterly Q4 covering October (report 1); report 2
filed a January monthly F5 then had a quarterly 1 Jan–31 Mar F5 ACCEPTED
that recomputed the same S$750 of supplies — the same supplies can be
declared twice. IRAS assigns one accounting-period pattern per
registrant; the pre-fix service guarded only the exact
``(org, return_type, period_start, period_end)`` tuple and never
consulted the org's own frequency.

The three layers this module pins (the audit's own fix):
  (1) the FREQUENCY BINDING — create_return_periods derives the
      frequency from ``core.organisation.gst_filing_frequency``; a
      conflicting request body is the typed 400
      ``filing_frequency_conflict`` carrying the org's own value;
  (2) the OVERLAP REFUSAL — a create whose window overlaps an existing
      F5 of the org answers the typed 409 ``overlapping_period`` naming
      the conflicting return; generate_f5/file_return refuse when the
      return's window overlaps a FILED/AMENDED F5;
  (3) the DB BACKSTOP — the v1.2.53 trigger ``gst.enforce_gst_period_
      overlap()`` refuses a direct INSERT/UPDATE that overlaps
      (race-safe via the org-row FOR UPDATE; F5-vs-F5 only — F7s share
      the amended F5's window BY DESIGN, F8s are their own type).

The boundary doctrine: adjacency is NOT overlap — a period ending
30 Sep and one starting 1 Oct never conflict (the closed-interval
``start <= other.end AND end >= other.start`` predicate).
"""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime

import pytest
from django.db import DatabaseError, transaction
from django.utils import timezone
from rest_framework import status

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db


def _org(frequency: str = "quarterly") -> Organisation:
    """An org whose OWN frequency is explicit (the binding's source)."""
    uid = uuid.uuid4()
    return Organisation.objects.create(
        id=uid,
        name=f"Overlap Org {uid.hex[:6]}",
        uen=f"T{uid.hex[:9].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M{uid.hex[:8].upper()}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
        gst_filing_frequency=frequency,
    )


class TestFrequencyBindingP193:
    def test_frequency_taken_from_org(self) -> None:
        """The org's own frequency drives creation — a body matching it
        is accepted (the echo-check contract)."""
        org = _org("quarterly")
        created = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="QUARTERLY",
            start_date=date(2026, 1, 1), periods=1,
        )
        assert len(created) == 1
        assert created[0].period_start == date(2026, 1, 1)
        assert created[0].period_end == date(2026, 3, 31)

    def test_conflicting_body_frequency_is_the_typed_400(self) -> None:
        """RED for H-1: the body's QUARTERLY against the org's own
        MONTHLY pattern must refuse — the pre-fix service never
        consulted the org and would create the mixed calendar IRAS
        never assigns."""
        org = _org("monthly")
        with pytest.raises(Exception) as ei:
            GSTReturnService.create_return_periods(
                org_id=org.id, filing_frequency="QUARTERLY",
                start_date=date(2026, 1, 1), periods=1,
            )
        assert ei.value.code == "filing_frequency_conflict"
        assert ei.value.details.get("org_filing_frequency") == "monthly"

    def test_view_echo_check_endpoint(self, auth_client, test_organisation) -> None:
        """The API boundary carries the same binding: a conflicting body
        answers the typed 400 envelope."""
        test_organisation.gst_filing_frequency = "monthly"
        test_organisation.save(update_fields=["gst_filing_frequency"])

        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/",
            {
                "filing_frequency": "QUARTERLY",
                "start_date": "2026-01-01",
                "periods": 1,
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "filing_frequency_conflict"


class TestOverlapRefusalP193:
    def test_quarterly_then_monthly_is_refused(self) -> None:
        """RED for H-1/H-02: the audit's live shape — a Q4 window exists
        and a service create whose derived window falls INSIDE it must
        answer the typed 409 naming the conflict (the mixed-calendar
        direction the BINDING cannot pre-empt: same frequency, a
        start_date that lands inside the existing window)."""
        org = _org("quarterly")
        q4 = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 11, 15),
            period_end=date(2027, 1, 14),
            filing_due_date=date(2027, 2, 14),
            status="DRAFT",
        )
        # a Nov 15 pre-rung window (the non-canonical shape the audits'
        # live instance holds) + the service's Jan 1 QUARTERLY derivation
        # (Jan–Mar 2027) OVERLAPS it at Jan 1–14 — the create-level
        # refusal (the old mixed-calendar acceptance the audits
        # reproduced live)
        with pytest.raises(Exception) as ei, transaction.atomic():
            GSTReturnService.create_return_periods(
                org_id=org.id, filing_frequency="QUARTERLY",
                start_date=date(2027, 1, 1), periods=1,
            )
        assert ei.value.code == "overlapping_period"
        assert ei.value.details["conflicting_return_id"] == str(q4.id)

    def test_monthly_then_quarterly_is_refused(self) -> None:
        """The other direction (report 2's live proof): a FILED monthly
        window exists and a service create covering it must refuse —
        the same supplies can never compute into two F5s."""
        org = _org("monthly")
        jan = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 10),
            period_end=date(2026, 2, 10),
            filing_due_date=date(2026, 3, 10),
            status="FILED",
            filed_at=timezone.datetime(2026, 2, 12, tzinfo=UTC),
        )
        with pytest.raises(Exception) as ei, transaction.atomic():
            GSTReturnService.create_return_periods(
                org_id=org.id, filing_frequency="MONTHLY",
                start_date=date(2026, 1, 15), periods=1,
            )
        # the Jan 15 start derives the calendar-aligned Jan 1-31 window
        # — OVERLAPPING the FILED pre-rung Jan 10-Feb 10 row at Jan
        # 10-31; the exact-tuple skip does not fire (different windows)
        # and the overlap predicate refuses
        assert ei.value.code == "overlapping_period"
        assert ei.value.details["conflicting_return_id"] == str(jan.id)

    def test_boundary_adjacency_is_accepted(self) -> None:
        """The boundary doctrine: 30 Sep end + 1 Oct start is NOT an
        overlap (the closed-interval predicate)."""
        org = _org("monthly")
        created = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="MONTHLY",
            start_date=date(2026, 9, 1), periods=2,
        )
        assert len(created) == 2
        assert created[0].period_end == date(2026, 9, 30)
        assert created[1].period_start == date(2026, 10, 1)

    def test_exact_duplicate_still_skips_idempotently(self) -> None:
        """The P179 idempotent-window contract HOLDS: a re-run over an
        existing window creates nothing and refuses no one."""
        org = _org("monthly")
        first = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="MONTHLY",
            start_date=date(2026, 5, 1), periods=1,
        )
        second = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="MONTHLY",
            start_date=date(2026, 5, 1), periods=1,
        )
        assert len(first) == 1
        assert second == []

    def test_f8_window_is_exempt_from_the_f5_predicate(self) -> None:
        """F8s are their own return_type — an F8 spanning an F5's window
        is the designed shape (the final return covers the deregistration
        segment); the overlap predicate never bites across types."""
        org = _org("monthly")
        may = GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency="MONTHLY",
            start_date=date(2026, 5, 1), periods=1,
        )
        f8 = GSTReturn.objects.create(
            org=org,
            return_type="F8",
            period_start=date(2026, 5, 1),
            period_end=date(2026, 6, 15),
            filing_due_date=date(2026, 7, 14),
            status="DRAFT",
        )
        assert f8.period_start == may[0].period_start


class TestFiledOverlapGatesP193:
    def test_generate_f5_refused_when_overlapping_filed_period_exists(self) -> None:
        """RED for H-1: the audit's named regression — a return whose
        window overlaps a FILED sibling must refuse its own computation
        (the double-declaration window closes at generate, not at file).
        The pre-rung pair is constructed with the trigger TEMPORARILY
        disabled — the backstop would refuse its creation, and the
        service gate exists precisely for the pre-rung rows the audits'
        live instance already holds."""
        from django.db import connection

        org = _org("monthly")
        jan = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 10),
            period_end=date(2026, 2, 10),
            filing_due_date=date(2026, 3, 10),
            status="FILED",
            filed_at=timezone.datetime(2026, 2, 12, tzinfo=UTC),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                'ALTER TABLE gst."return" DISABLE TRIGGER '
                "trg_gst_return_period_overlap"
            )
        try:
            overlapping_draft = GSTReturn.objects.create(
                org=org,
                return_type="F5",
                period_start=date(2026, 1, 1),
                period_end=date(2026, 3, 31),
                filing_due_date=date(2026, 4, 30),
                status="DRAFT",
            )
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE gst."return" ENABLE TRIGGER '
                    "trg_gst_return_period_overlap"
                )

        with pytest.raises(Exception) as ei:
            GSTReturnService.generate_f5(org_id=org.id, return_id=overlapping_draft.id)
        assert ei.value.code == "overlapping_filed_period"
        assert ei.value.details["filed_return_id"] == str(jan.id)

    def test_file_refused_when_overlapping_filed_period_exists(self) -> None:
        """The file gate carries the same refusal (the audit's own
        named test: `test_file_refused_when_overlapping_filed_period_
        exists`). Same pre-rung construction as the generate row."""
        from django.db import connection

        org = _org("monthly")
        GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="FILED",
            filed_at=timezone.datetime(2026, 2, 10, tzinfo=UTC),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                'ALTER TABLE gst."return" DISABLE TRIGGER '
                "trg_gst_return_period_overlap"
            )
        try:
            feb_quarterly = GSTReturn.objects.create(
                org=org,
                return_type="F5",
                period_start=date(2026, 1, 1),
                period_end=date(2026, 3, 31),
                filing_due_date=date(2026, 4, 30),
                status="COMPUTED",
            )
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE gst."return" ENABLE TRIGGER '
                    "trg_gst_return_period_overlap"
                )

        with pytest.raises(Exception) as ei:
            GSTReturnService.file_return(
                org_id=org.id, return_id=feb_quarterly.id,
                filed_by_id=uuid.uuid4(),
                filing_reference="SWEEP-193",
            )
        assert ei.value.code == "overlapping_filed_period"


class TestTriggerBackstopP193:
    def test_direct_insert_overlap_is_refused_by_the_trigger(self) -> None:
        """The v1.2.53 backstop: a direct INSERT bypassing the service
        (the race window the service check leaves open, and any raw-SQL
        writer) is refused by the DB itself."""
        org = _org("monthly")
        GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="DRAFT",
        )
        with pytest.raises((DatabaseError, Exception)) as ei:
            GSTReturn.objects.create(
                org=org,
                return_type="F5",
                period_start=date(2026, 3, 15),
                period_end=date(2026, 4, 15),
                filing_due_date=date(2026, 5, 31),
                status="DRAFT",
            )
        assert "P193" in str(ei.value) or "overlap" in str(ei.value).lower()

    def test_direct_update_into_overlap_is_refused(self) -> None:
        """The trigger's UPDATE arm: widening a period into a sibling
        refuses at the DB (the failing save sits in its own savepoint
        so the refusal never poisons the surrounding block)."""
        org = _org("monthly")
        march = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="DRAFT",
        )
        april = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 4, 1),
            period_end=date(2026, 4, 30),
            filing_due_date=date(2026, 5, 31),
            status="DRAFT",
        )
        with pytest.raises((DatabaseError, Exception)), transaction.atomic():
            april.period_start = date(2026, 3, 15)
            april.save(update_fields=["period_start"])
        march.refresh_from_db()
        assert march.period_end == date(2026, 3, 31)

    def test_f7_sharing_the_f5_window_is_allowed(self) -> None:
        """The F7 exemption: the amendment return shares the amended
        F5's window BY DESIGN (the request_f7 flow's own contract) —
        the trigger never bites across types."""
        org = _org("quarterly")
        q1 = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 30),
            status="FILED",
            filed_at=timezone.make_aware(datetime(2026, 4, 15)),
        )
        f7 = GSTReturn.objects.create(
            org=org,
            return_type="F7",
            period_start=q1.period_start,
            period_end=q1.period_end,
            filing_due_date=date(2026, 5, 1),
            status="DRAFT",
        )
        assert f7.period_start == q1.period_start


class TestConcurrencySerializationP193:
    @pytest.mark.django_db(transaction=True)
    def test_org_row_lock_serializes_racing_creates(self) -> None:
        """The race the trigger's FOR UPDATE closes: two threads
        creating overlapping windows for the same org cannot both pass
        the pre-check (the second blocks on the org row until the
        first's row is visible, then the overlap predicate refuses)."""
        from concurrent.futures import ThreadPoolExecutor

        import django

        org = _org("monthly")
        django.setup()

        def create(seed: int):
            from django.db import close_old_connections

            close_old_connections()
            try:
                # the service runs under ATOMIC_REQUESTS in the request
                # path; a raw thread supplies its own transaction (the
                # org-row FOR UPDATE demands one)
                with transaction.atomic():
                    GSTReturnService.create_return_periods(
                        org_id=org.id, filing_frequency="MONTHLY",
                        start_date=date(2026, 7, 1), periods=1,
                    )
                return "created"
            except Exception as exc:  # noqa: BLE001 — the row's own contract
                return getattr(exc, "code", type(exc).__name__)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(create, range(2)))

        rows = GSTReturn.objects.filter(
            org=org, return_type="F5",
            period_start=date(2026, 7, 1),
        ).count()
        assert rows == 1, (
            f"exactly ONE July F5 may exist — got {rows} "
            f"(results: {results})"
        )
