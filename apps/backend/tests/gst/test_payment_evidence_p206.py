"""P206 (audit 2026-12-13 report 4: R8-M2 + R8-L1) — the payment
evidence pair: the operator's ``payment_date`` is PERSISTED and the
DETAIL read finally carries the payment block.

R8-M2's measured truth: ``pay_return``'s signature reads
``payment_date: date`` and the view validates it, but the service
never used it — ``paid_at = dj_tz.now()`` (return_service L2756) — a
payment declared for 2026-11-15 read back ``2026-12-14T04:09:47+08``;
the existing test only asserted ``paid_at is not None`` so the discard
was invisible to the suite.

R8-L1's measured truth: ``GSTReturnDetailSerializer`` defines
``get_payment`` (the amount/reference/date triple) but ``Meta.fields``
carries neither ``payment`` nor ``paid_at`` — the computed evidence is
dropped from the DETAIL response while the LIST carries it.
"""

from datetime import date
from decimal import Decimal

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_return(test_organisation: Organisation) -> GSTReturn:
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


class TestThePaymentDatePersistenceP206:
    def test_the_declared_payment_date_is_persisted(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """RED for R8-M2: the operator's declared settlement date IS
        ``paid_at`` — exact equality, the deliberately-different date
        (audit 4's own repro: declared 2026-11-15, read back
        today)."""
        row = GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 11, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P206-A",
        )
        row.refresh_from_db()
        assert row.paid_at is not None
        # the org-timezone convention (audit 4's own recommended fix):
        # the declared date reads back as the LOCAL date — the instant
        # is midnight Singapore, and localtime() restores the operator's
        # declared calendar date (the UTC-instant `.date()` alone shows
        # 2026-11-14 for a 2026-11-15 Singapore declaration).
        assert dj_tz.localtime(row.paid_at).date() == date(2026, 11, 15), (
            "the declared settlement date is the evidence — never "
            "the write clock (the pre-P206 shape discarded it for "
            "dj_tz.now())"
        )

    def test_updated_at_stays_the_write_clock(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """The write-clock doctrine survives: ``updated_at`` is the
        write instant (>= the payment date, a genuinely different
        stamp — the row's own clock), while ``paid_at`` carries the
        operator's declared date."""
        before = dj_tz.now()
        row = GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2020, 1, 2),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P206-B",
        )
        row.refresh_from_db()
        assert dj_tz.localtime(row.paid_at).date() == date(2020, 1, 2)
        # the DB trigger's own clock (the transaction's now(), a few ms
        # of clock offset from Python's) — the invariant that MATTERS:
        # updated_at is TODAY's write instant, never the declared
        # payment date (the pre-P206 shape wrote 2020-01-02 here).
        assert abs((row.updated_at - before).total_seconds()) < 60
        assert dj_tz.localtime(row.updated_at).date() != date(2020, 1, 2), (
            "updated_at is the write instant — the row's own clock, "
            "never the declared payment date"
        )


class TestTheDetailPaymentReadP206:
    def test_the_detail_carries_the_payment_block(
        self, filed_return: GSTReturn, test_user: AppUser
    ) -> None:
        """RED for R8-L1: the DETAIL read carries the payment triple
        (amount/reference/date) and ``paid_at`` — the serializer's own
        ``get_payment`` finally rides ``Meta.fields``."""
        GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 11, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-P206-C",
        )
        filed_return.refresh_from_db()
        payload = GSTReturnDetailSerializer(filed_return).data
        assert payload["payment"] is not None, (
            "the detail read carries the payment evidence — the "
            "serializer defines get_payment but Meta.fields drops it"
        )
        assert payload["payment"]["payment_reference"] == "GIRO-P206-C"
        assert payload["paid_at"] is not None

    def test_the_unpaid_detail_renders_null(self, filed_return: GSTReturn) -> None:
        """The unpaid edge: the detail's ``payment`` is the documented
        quiet triple (every field null — the P149 contract) and
        ``paid_at`` is null; never a KeyError."""
        payload = GSTReturnDetailSerializer(filed_return).data
        assert payload["payment"]["paid_at"] is None
        assert payload["payment"]["payment_amount"] is None
        assert payload["payment"]["payment_reference"] is None
        assert payload["paid_at"] is None
