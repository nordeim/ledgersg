"""P176 / audit 2's I-04 — the filing-due reminder flow (the service).

The proactive half of the P160 late-flag pair: a filer had a late FLAG
on the returns dashboard, but nobody was ever TOLD — the master plan's
own Celery row read "filing-due reminders (the registered I-04
forward item — no reminder task exists yet)". This service is that
flow, the house task pattern (the ack-SLA / breach-clock / turnover
precedents): a daily Celery sweep that emails the org's
filing-capable members when an unfiled return hits a MILESTONE day.

The doctrine (pinned by test_filing_due_reminders_p176.py):

- **Discovery** rides ``core.list_organisation_ids(FALSE)`` — the
  P174/P175 all-orgs semantics (a deactivated org's statutory filing
  duty survives its operational state) and the RLS seam (the
  NULL-GUC worker's own ORM iteration sees zero orgs under the
  SELECT policy; only the SECURITY DEFINER lister can see them). The
  body keeps its per-org ``tenant_context`` batches (the P174 shape).
- **The population**: unfiled statuses (DRAFT/COMPUTED/REVIEWED — the
  P11/M-11 visibility contract: a REVIEWED-but-unfiled return is
  exactly the one step before the statutory deadline) whose
  ``days_until_due`` is a milestone: D-14 (fortnight warning), D-3
  (final warning) and D-1-overdue (the first overdue day).
- **The stateless dedup**: a return is emailed at most three times,
  once per milestone, with NO stored stamp (the refusal-to-invent
  doctrine — IRAS assesses penalties; the reminder only says "due /
  past due, unfiled"). The honest miss-risk: a beat outage spanning a
  milestone day misses that day's email (the late flag and the
  dashboard banner remain the read surface; this sweep is the
  proactive half).
- **The recipients**: the org's filing-capable members —
  ``UserOrganisation`` rows with ``role__can_file_gst=True`` (the
  Owner role seeds the flag TRUE; the schema's own privileged-class
  predicate uses the same flag). An org with nobody filing-capable
  still counts in the sweep's log (the unstaffed milestone is itself
  an observable).
- **The email**: the house ``EmailMessage`` shape — plain text, the
  subject names the period and the due date, no magic links (the
  operator logs in themselves; reminder mail is never an
  authentication vector).
"""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from django.conf import settings as django_settings
from django.core.mail import EmailMessage
from django.db import connection
from django.template.loader import render_to_string
from django.utils import timezone

if TYPE_CHECKING:
    from uuid import UUID

    from apps.core.models import GSTReturn

logger = logging.getLogger("ledgersg.gst")

# The milestone days (the stateless dedup's own shape — a return is
# emailed at most three times): D-14 the fortnight warning, D-3 the
# final warning, D-1-overdue the first overdue day. A frozenset (the
# domain rule named at the service, the P100 numbering doctrine).
REMINDER_MILESTONE_DAYS: frozenset[int] = frozenset({14, 3, -1})

# The population the reminder targets (the P11/M-11 visibility
# contract — FILED/AMENDED are never reminded; a filed return is
# never late).
UNFILED_STATUSES = ("DRAFT", "COMPUTED", "REVIEWED")


def _milestone_returns(org_id: UUID) -> list[GSTReturn]:
    """The org's unfiled returns whose due date hits a milestone day."""
    from apps.core.models import GSTReturn

    today = timezone.localdate()
    due_dates = {today - timedelta(days=-d) for d in REMINDER_MILESTONE_DAYS}
    return list(
        GSTReturn.objects.filter(
            org_id=org_id,
            status__in=UNFILED_STATUSES,
            filing_due_date__in=due_dates,
        ).order_by("filing_due_date")
    )


def _filing_capable_emails(org_id: UUID) -> list[str]:
    """The org members whose role can file GST (the reminder's targets).

    P179 (audit report 2's M-04): the eligibility carries the
    ACCEPTED-membership conjunct — a pending member (an invitation
    not yet accepted) holds the role but cannot file; receiving the
    milestone metadata would misstate the org's filing capacity.
    """
    from apps.core.models import UserOrganisation

    return list(
        UserOrganisation.objects.filter(
            org_id=org_id,
            role__can_file_gst=True,
            accepted_at__isnull=False,
            user__is_active=True,
        )
        .exclude(user__email="")
        .values_list("user__email", flat=True)
    )


def _deliver_reminder(gst_return: GSTReturn, recipients: list[str]) -> None:
    """One email per milestone return (the house EmailMessage shape)."""
    today = timezone.localdate()
    overdue = gst_return.filing_due_date < today
    due_word = "is past due" if overdue else "is due"
    body = render_to_string(
        "core/email/gst_filing_reminder_email.txt",
        {
            "period": (
                f"{gst_return.period_start.strftime('%b %Y')} "
                f"({gst_return.period_start.isoformat()} to "
                f"{gst_return.period_end.isoformat()})"
            ),
            "filing_due_date": gst_return.filing_due_date.isoformat(),
            "due_word": due_word,
            "status": gst_return.status,
            "return_type": gst_return.return_type,
        },
    )
    message = EmailMessage(
        subject=(
            f"LedgerSG: GST {gst_return.return_type} return for "
            f"{gst_return.period_start.strftime('%b %Y')} "
            f"{due_word} {gst_return.filing_due_date.isoformat()}"
        ),
        body=body,
        from_email=django_settings.DEFAULT_FROM_EMAIL,
        to=recipients,
    )
    message.send()


def send_filing_due_reminders() -> dict[str, int]:
    """The daily filing-due reminder sweep (the beat-facing entry).

    Idempotent by the milestone-day arithmetic (a re-run on the same
    day re-sends the same milestone emails — the beat log's own
    re-run semantics; the dedup is the DAY, not a stored stamp).
    Returns the counts for the beat log: ``orgs`` (orgs with a
    milestone return — the unstaffed ones included, the observability
    surface) and ``reminded`` (milestone returns whose org has at
    least one filing-capable member).
    """
    from common.tenant_context import tenant_context

    # P174/P175: the discovery rides the SECURITY DEFINER
    # core.list_organisation_ids(FALSE) — the NULL-GUC worker's own
    # ORM iteration sees ZERO orgs under the RLS SELECT policy (how
    # the beat sweeps silently died in the app-role deployment shape);
    # FALSE is the all-orgs semantics (a deactivation is an
    # operational state, not a data freeze — the statutory filing
    # duty survives it). Never the bare default (the active-only
    # footgun).
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM core.list_organisation_ids(FALSE)")
        org_ids = [row[0] for row in cursor.fetchall()]

    orgs_with_milestones = 0
    reminded = 0
    for org_id in org_ids:
        # P177 (the cycle's live find): BOTH RLS-bound reads ride the
        # SAME tenant window — the P176 shape queried the recipients
        # OUTSIDE the with-block (set_config(..., true) is
        # transaction-scoped; the GUC reverts on commit), so under the
        # app-role serving role (DB_USER=ledgersg_app — the compose
        # stack) the user_organisation SELECT policy answered ZERO
        # rows and every org looked unstaffed: the sweep sent NOTHING.
        # The breach-clock sweep's own shape (the house pattern): all
        # RLS-bound reads inside the window. The recipient read stays
        # lazy (only when a milestone return exists — the
        # short-circuit preserves).
        with tenant_context(str(org_id)):
            milestone_returns = _milestone_returns(org_id)
            recipients = (
                _filing_capable_emails(org_id) if milestone_returns else []
            )
        if not milestone_returns:
            continue
        orgs_with_milestones += 1
        if not recipients:
            logger.warning(
                "[filing-reminder] org %s: %d milestone return(s) with NO "
                "filing-capable member — the unstaffed milestone (the "
                "beat log is the only surface)",
                org_id,
                len(milestone_returns),
            )
            continue
        for gst_return in milestone_returns:
            _deliver_reminder(gst_return, recipients)
            reminded += 1
        logger.info(
            "[filing-reminder] org %s: %d milestone return(s) reminded to "
            "%d filing-capable member(s)",
            org_id,
            len(milestone_returns),
            len(recipients),
        )
    logger.info(
        "[filing-reminder] sweep complete: %d milestone return(s) across %d "
        "org(s) (milestones %s)",
        reminded,
        orgs_with_milestones,
        sorted(REMINDER_MILESTONE_DAYS, reverse=True),
    )
    return {"orgs": orgs_with_milestones, "reminded": reminded}
