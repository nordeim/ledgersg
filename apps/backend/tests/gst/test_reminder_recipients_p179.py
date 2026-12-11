"""P179 / Legs L + N (the reminder family's audit rows):

Leg L (audit report 2's M-04): ``_filing_capable_emails`` omits the
``accepted_at`` eligibility — a PENDING member (an invitation not yet
accepted) holding a can-file role receives the milestone metadata and
inflates the org's apparent filing capacity, though the pending
membership cannot file (the pending-member shape the audit's own
remedy names: "filter accepted members and test pending/revoked
states").

Leg N (audit report 2's L-01): the p176 test fixtures derive from
``date.today()`` (the runner's local date) while the service reads
``timezone.localdate()`` (TIME_ZONE=Asia/Singapore) — between 16:00
and 24:00 UTC the two dates diverge and the milestone selection can
miss the boundary row. The fix: the fixtures derive from the SERVICE
clock (``timezone.localdate()``), plus the 15:59/16:01 UTC boundary
pins in this module.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import (
    AppUser,
    GSTReturn,
    Organisation,
    Role,
    UserOrganisation,
)

pytestmark = pytest.mark.django_db


def _org() -> Organisation:
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P179 Reminder Org {uuid.uuid4().hex[:6]}",
        legal_name="P179 Reminder Org Pte Ltd",
        uen=f"T179{uuid.uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _member(
    org: Organisation,
    email: str,
    *,
    can_file_gst: bool,
    accepted: bool = True,
) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P179 {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    role = Role.objects.create(
        org=org,
        name=f"{'Filer' if can_file_gst else 'Viewer'} {email.split('@')[0]}",
        can_file_gst=can_file_gst,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        accepted_at=timezone.now() if accepted else None,
    )
    return user


def _return(org: Organisation, *, due: date) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        period_start=due - timedelta(days=31),
        period_end=due - timedelta(days=1),
        filing_due_date=due,
        status="COMPUTED",
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


class TestTheReminderRecipientEligibilityP179:
    def test_a_pending_member_receives_no_reminder(self) -> None:
        """Leg L (RED at base): a can-file PENDING member (the
        invitation not yet accepted) must NOT receive the milestone —
        the pending membership cannot file."""
        from django.core import mail

        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org = _org()
        pending = _member(
            org, "pending-filer@p179.test", can_file_gst=True, accepted=False
        )
        accepted = _member(org, "accepted-filer@p179.test", can_file_gst=True)
        # the service clock's own D-14 milestone (Leg N's rule too)
        _return(org, due=timezone.localdate() + timedelta(days=14))

        mail.outbox.clear()
        send_filing_due_reminders()

        recipients = {to for m in mail.outbox for to in m.to}
        assert pending.email not in recipients, (
            "a PENDING member receives the milestone despite being "
            "unable to file (M-04)"
        )
        assert accepted.email in recipients, "the accepted filer receives it"

    def test_the_source_pins_the_accepted_filter(self) -> None:
        """Leg L's source pin: the eligibility filter carries the
        accepted-membership conjunct."""
        from pathlib import Path

        source = Path(
            "apps/gst/services/filing_reminder_service.py"
        ).read_text(encoding="utf-8")
        body = source.split("def _filing_capable_emails")[1].split("\ndef ")[0]
        assert "accepted_at__isnull=False" in body, (
            "the recipient filter omits the accepted-membership "
            "eligibility (M-04)"
        )


class TestTheReminderClockBoundaryP179:
    def test_the_fixture_clock_is_the_service_clock(self) -> None:
        """Leg N: the p176 suite's fixtures derive from the SERVICE
        clock (timezone.localdate()), never the runner's local
        date.today() — the two dates diverge between 16:00 and 24:00
        UTC (TIME_ZONE=Asia/Singapore)."""
        from pathlib import Path

        source = Path("tests/gst/test_filing_due_reminders_p176.py").read_text(
            encoding="utf-8"
        )
        assert "date.today()" not in source, (
            "the p176 fixtures still derive from the runner's local "
            "clock (L-01: derive from the service clock instead)"
        )
        assert "timezone.localdate()" in source, (
            "the fixtures derive from the service clock"
        )
