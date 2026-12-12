"""P176 / Leg B — audit 2's I-04: the filing-due reminder flow.

Audit 2's I-04 named the gap: "Late-filing penalties/interest are not
computed. Out of scope for the engine (IRAS assesses them), but a
due-date reminder + late-flag on the returns dashboard would be cheap
and high-value." P160 landed the late flag (the read half); the
master plan's own Celery row still reads "filing-due reminders (the
registered I-04 forward item — no reminder task exists yet)" — the
proactive half is entirely absent (validated: no reminder task,
endpoint or UI anywhere in the tree).

The contract this file pins (RED first, then GREEN) — the house task
pattern (the ack-SLA / breach-clock / turnover precedents):

- **The discovery**: ``core.list_organisation_ids(FALSE)`` (the
  P174/P175 all-orgs semantics — a deactivated org's statutory filing
  duty survives its operational state; the NULL-GUC worker's own ORM
  iteration sees zero orgs under the RLS SELECT policy).
- **The population**: unfiled statuses (DRAFT/COMPUTED/REVIEWED — the
  P11/M-11 visibility contract) whose ``days_until_due`` hits a
  MILESTONE day: D-14 (fortnight warning), D-3 (final warning) and
  D-1-overdue (the first overdue day) — the STATELESS dedup: a return
  is emailed at most three times, once per milestone, no stored stamp
  (the refusal-to-invent doctrine — the reminder only says "due /
  past due, unfiled"; IRAS assesses the penalties). A beat outage
  spanning a milestone day misses that day's email (the late flag and
  the dashboard banner remain the read surface — the sweep is the
  proactive half; disclosed, never silently assumed).
- **The recipients**: the org's filing-capable members
  (``UserOrganisation`` rows with ``role__can_file_gst=True`` — the
  Owner role seeds the flag TRUE; the schema's own privileged-class
  predicate at database_schema.sql:7109 uses the same flag).
- **The email**: the house ``EmailMessage`` shape — plain text, the
  subject names the period and the due date, no magic links (the
  operator logs in themselves).
- **The beat row**: the seeder's ``THE_TASKS`` gains
  ``gst-filing-reminder-sweep`` (daily) — the P81 row-gate shape.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
UNFILED_STATUSES = ("DRAFT", "COMPUTED", "REVIEWED")


def _member(org: Organisation, email: str, *, can_file_gst: bool) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P176 {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    role = Role.objects.create(
        org=org,
        # unique per org (the (org_id, name) unique constraint)
        name=f"{'Filer' if can_file_gst else 'Viewer'} {email.split('@')[0]}",
        can_file_gst=can_file_gst,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    return user


def _org(*, is_active: bool = True) -> Organisation:
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P176 Reminder Org {uuid.uuid4().hex[:6]}",
        legal_name="P176 Reminder Org Pte Ltd",
        uen=f"T176{uuid.uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=is_active,
    )


def _return(org: Organisation, *, due: date, status: str = "COMPUTED") -> GSTReturn:
    # P193 in-step re-aim: the v1.2.53 overlap backstop — each row in
    # the org gets its own 31-day band (shifted back 41 days per
    # existing row), so a test's D-3 + overdue + second-overdue rows
    # never overlap (the sweep only reads filing_due_date + status;
    # the window itself carries no contract here).
    band = 41 * GSTReturn.objects.filter(org=org).count()
    return GSTReturn.objects.create(
        org=org,
        period_start=due - timedelta(days=31 + band),
        period_end=due - timedelta(days=1 + band),
        filing_due_date=due,
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


class TestTheMilestoneSelection:
    def test_a_d14_milestone_sends_to_every_filing_capable_member(self) -> None:
        """The fortnight warning: one email per filing-capable member —
        the non-filer gets nothing (the reminder targets the people who
        can actually file)."""
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        filer_a = _member(org, "filer-a@p176.test", can_file_gst=True)
        filer_b = _member(org, "filer-b@p176.test", can_file_gst=True)
        _member(org, "viewer@p176.test", can_file_gst=False)
        _return(org, due=timezone.localdate() + timedelta(days=14))

        mail.outbox.clear()
        result = send_filing_due_reminders()

        recipients = {to for m in mail.outbox for to in m.to}
        assert recipients == {filer_a.email, filer_b.email}, (
            "every filing-capable member is reminded; nobody else"
        )
        assert result["reminded"] >= 1

    def test_the_email_names_the_period_and_the_due_date(self) -> None:
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        filer = _member(org, "subject@p176.test", can_file_gst=True)
        _return(org, due=timezone.localdate() + timedelta(days=14))

        mail.outbox.clear()
        send_filing_due_reminders()

        assert len(mail.outbox) >= 1
        message = mail.outbox[0]
        assert filer.email in message.to
        assert "GST" in message.subject
        assert "due" in message.subject.lower()
        # the body carries the period and the due date (the operator
        # must know WHICH return and WHEN without logging in)
        assert str(timezone.localdate() + timedelta(days=14)) in message.body

    def test_the_d3_and_first_overdue_milestones_send(self) -> None:
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        _member(org, "d3@p176.test", can_file_gst=True)
        _member(org, "overdue@p176.test", can_file_gst=True)
        _return(org, due=timezone.localdate() + timedelta(days=3))
        _return(org, due=timezone.localdate() - timedelta(days=1))

        mail.outbox.clear()
        result = send_filing_due_reminders()

        assert len(mail.outbox) >= 2, (
            "the D-3 final warning and the first overdue day both send"
        )
        assert result["reminded"] >= 2

    def test_a_non_milestone_day_sends_nothing(self) -> None:
        """The stateless dedup pin: D-13, D-2 and the SECOND overdue day
        are quiet — a return is emailed at most three times (D-14, D-3,
        first-overdue), no stored stamp needed."""
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        _member(org, "quiet@p176.test", can_file_gst=True)
        _return(org, due=timezone.localdate() + timedelta(days=13))
        _return(org, due=timezone.localdate() + timedelta(days=2))
        _return(org, due=timezone.localdate() - timedelta(days=2))
        _return(org, due=timezone.localdate() - timedelta(days=30))

        mail.outbox.clear()
        result = send_filing_due_reminders()

        assert len(mail.outbox) == 0, "no milestone day, no email"
        # P186 in-step: the sweep's return dict gains the outbox's own
        # counters (deduped / failed) — the beat log's additive keys
        assert result == {"orgs": 0, "reminded": 0, "deduped": 0, "failed": 0}

    def test_filed_and_amended_returns_are_excluded(self) -> None:
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        _member(org, "filed@p176.test", can_file_gst=True)
        _return(org, due=timezone.localdate() + timedelta(days=14), status="FILED")
        _return(org, due=timezone.localdate() - timedelta(days=1), status="AMENDED")

        mail.outbox.clear()
        send_filing_due_reminders()

        assert len(mail.outbox) == 0, (
            "a filed return is never reminded (the filing happened)"
        )


class TestTheScopeAndRecipients:
    def test_a_deactivated_orgs_milestone_still_sends(self) -> None:
        """The all-orgs FALSE pin (the P175 doctrine): a deactivation is
        an operational state, not a data freeze — the statutory filing
        duty survives it. The dispatch spy is the honest discriminating
        pin under the superuser connection (RLS is bypassed so the body
        queries do not discriminate, only the ITERATION does)."""
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org(is_active=False)
        _member(org, "inactive-org@p176.test", can_file_gst=True)
        _return(org, due=timezone.localdate() + timedelta(days=14))

        mail.outbox.clear()
        send_filing_due_reminders()

        assert len(mail.outbox) >= 1, (
            "a deactivated org's milestone return still reminds"
        )

    def test_the_discovery_rides_the_all_orgs_lister(self) -> None:
        """The source pin (the P175 source-row shape): the service's
        discovery carries ``list_organisation_ids(FALSE)`` — never the
        bare default (the active-only footgun F-4's call-site guard)."""
        from apps.gst.services import filing_reminder_service as svc

        src = Path(svc.__file__).read_text(encoding="utf-8")
        assert "list_organisation_ids(FALSE)" in src, (
            "the discovery must pass FALSE explicitly (the all-orgs "
            "semantics — the P174/P175 beat doctrine)"
        )
        assert "list_organisation_ids()" not in src, (
            "never the bare default (the active-only narrowing class)"
        )

    def test_an_org_with_no_filing_capable_member_sends_no_email(self) -> None:
        from django.core import mail

        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        _member(org, "no-filer@p176.test", can_file_gst=False)
        _return(org, due=timezone.localdate() + timedelta(days=14))

        mail.outbox.clear()
        result = send_filing_due_reminders()

        assert len(mail.outbox) == 0, "nobody to remind — no email"
        # the org still counts in the sweep (the beat log is the
        # observability surface for the unstaffed milestone)
        assert result["orgs"] >= 1

    def test_the_milestone_set_is_exactly_14_3_and_minus_1(self) -> None:
        """The doctrine pin: the milestone set is a frozenset constant
        (the P100 numbering doctrine — the domain rule named at the
        service, not buried in the query)."""
        from apps.gst.services.filing_reminder_service import REMINDER_MILESTONE_DAYS

        assert frozenset({14, 3, -1}) == REMINDER_MILESTONE_DAYS, (
            "D-14 (fortnight warning), D-3 (final warning), D-1-overdue "
            "(the first overdue day) — the stateless dedup's own shape"
        )


class TestTheTaskAndTheBeatRow:
    def test_the_task_delegates_to_the_service(self) -> None:
        """The P102 precedent: the task owns no business logic — the
        service owns the doctrine; the task is the beat-facing seam."""
        import apps.gst.tasks as tasks_module

        assert hasattr(tasks_module, "send_filing_due_reminders"), (
            "the Celery task exists (the beat-facing seam)"
        )
        src = Path(tasks_module.__file__).read_text(encoding="utf-8")
        assert "filing_reminder_service" in src, (
            "the task delegates to the service (never its own logic)"
        )

    def test_the_beat_seed_row_lands(self) -> None:
        """The P81 row-gate shape: the seeder's THE_TASKS carries the
        reminder sweep (daily cadence — the milestone days are only
        meaningful with a daily dispatch)."""
        text = (REPO_ROOT / "scripts" / "seed_beat_tasks.py").read_text(
            encoding="utf-8"
        )
        assert "gst-filing-reminder-sweep" in text, (
            "the seeded PeriodicTask row exists (the name)"
        )
        assert "apps.gst.tasks.send_filing_due_reminders" in text, (
            "the seeded row points at the task path"
        )

    def test_the_email_template_exists(self) -> None:
        template = (
            REPO_ROOT
            / "apps"
            / "backend"
            / "apps"
            / "core"
            / "templates"
            / "core"
            / "email"
            / "gst_filing_reminder_email.txt"
        )
        assert template.exists(), "the reminder email template must exist"
