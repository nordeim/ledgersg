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
- **The delivery outbox (P186 / audit 2's M-05)**: every send is
  claimed against ``gst.reminder_delivery`` — the durable
  ``(return_id, milestone_day, recipient_email)`` evidence row whose
  UNIQUE triple is the audit's own dedup key. Claim-first (INSERT …
  ON CONFLICT DO NOTHING), send, then stamp ``sent_at``; a same-day
  re-run or a post-failure retry dedupes what was already delivered
  (org A never re-sends when org B's retry re-enters). A 15-minute
  claim lease (``claim_expires_at``) recovers a crashed worker's
  half-sent ceremony; a stamped row is never re-claimed. The
  milestone key is the SET MEMBER (14 / 3 / -1), never the calendar
  date. IRAS assesses penalties; the reminder only says "due / past
  due, unfiled".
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

# P186 (audit 2's M-05): the crashed-worker claim lease. An expired
# UNSTAMPED claim is re-claimable (the half-sent ceremony is
# retried); a stamped row is NEVER re-claimable (the evidence is
# final). 15 minutes is 9x the sweep's own p95 — generous for a
# retry, short of the next day's run.
CLAIM_LEASE_MINUTES = 15


def _milestone_day_for(gst_return: GSTReturn) -> int | None:
    """The milestone SET MEMBER this return hits TODAY (14 / 3 / -1),
    or None — the arithmetic the selection and the outbox key share
    (P186: the milestone is the dedup key, never the calendar date)."""
    today = timezone.localdate()
    delta = (gst_return.filing_due_date - today).days
    return delta if delta in REMINDER_MILESTONE_DAYS else None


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


def _claim_delivery(
    gst_return: GSTReturn,
    milestone_day: int,
    recipient_email: str,
    *,
    force_lease_expired: bool = False,
) -> str:
    """Claim ONE (return, milestone, recipient) delivery against the
    outbox UNIQUE triple — the audit's own dedup key (P186 / M-05).

    The outcomes (the sweep's own vocabulary):

    - ``CLAIMED`` — the fresh INSERT won (this worker owns the
      delivery), or an expired UNSTAMPED lease was re-taken (the
      crashed worker's half-sent ceremony is retried);
    - ``DEDUPED`` — the triple exists STAMPED (or with a live claim
      made by the re-claim path): another worker / an earlier run
      already delivered — never a duplicate send;
    - ``LEASE_HELD`` — the triple exists unstamped with a live lease
      (a concurrent worker is mid-send — the lease will stamp or
      expire).

    The IntegrityError catch IS the ON CONFLICT DO NOTHING arm (the
    ORM cannot express it; the UNIQUE decides, no read window). The
    ``force_lease_expired`` seam is the TEST probe only (the
    expired-lease recovery row); production never passes it.
    """
    from django.db import IntegrityError, transaction

    from apps.core.models import ReminderDelivery

    now = timezone.now()
    expires = (
        now - timedelta(minutes=1)
        if force_lease_expired
        else now + timedelta(minutes=CLAIM_LEASE_MINUTES)
    )
    try:
        # the savepoint arm: the INSERT's IntegrityError must not
        # poison a caller's ambient transaction (the django_db /
        # ATOMIC_REQUESTS shape) — the inner atomic turns the failed
        # INSERT into a rolled-back savepoint the catch can proceed
        # from (the ON CONFLICT DO NOTHING semantics, ORM-expressed)
        with transaction.atomic():
            ReminderDelivery.objects.create(
                return_obj=gst_return,
                org_id=gst_return.org_id,
                milestone_day=milestone_day,
                recipient_email=recipient_email,
                claimed_at=now,
                claim_expires_at=expires,
            )
        return "CLAIMED"
    except IntegrityError:
        with transaction.atomic():
            # the triple exists: DEDUPED when stamped-or-live, the
            # expired lease is RE-CLAIMABLE (the crashed-worker
            # recovery — an atomic take-over UPDATE)
            updated = ReminderDelivery.objects.filter(
                return_obj=gst_return,
                milestone_day=milestone_day,
                recipient_email=recipient_email,
                sent_at=None,
                claim_expires_at__lt=now,
            ).update(
                claimed_at=now,
                claim_expires_at=now + timedelta(minutes=CLAIM_LEASE_MINUTES),
            )
            if updated == 1:
                return "CLAIMED"
            existing = ReminderDelivery.objects.filter(
                return_obj=gst_return,
                milestone_day=milestone_day,
                recipient_email=recipient_email,
            ).first()
            if existing is not None and existing.sent_at is not None:
                return "DEDUPED"
            return "LEASE_HELD"


def _deliver_reminder(gst_return: GSTReturn, recipients: list[str], milestone_day: int) -> None:
    """One email per milestone return (the house EmailMessage shape).

    P197: the send rides the generic outbox — the org-scoped transport
    row (the sweep calls this PER RECIPIENT inside the org's tenant
    window, so each row's org anchor is the return's own org; the
    ``gst.reminder_delivery`` triple stays the BUSINESS evidence).
    """
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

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
    email_outbox_service.send_via_outbox(
        EmailOutbox.KIND_FILING_REMINDER,
        recipients[0],
        (
            f"LedgerSG: GST {gst_return.return_type} return for "
            f"{gst_return.period_start.strftime('%b %Y')} "
            f"{due_word} {gst_return.filing_due_date.isoformat()}"
        ),
        body,
        org=gst_return.org,
    )


def _list_org_ids(active_only: bool = False) -> list[UUID]:
    """The sweep's org-discovery list (the SECURITY DEFINER lister).

    P262: the lister returns SETOF uuid with NO ORDER BY — heap-scan
    order, non-deterministic in a large table. The sweep must be
    order-independent (a failing org never aborts the orgs after
    it); the seam exists as the named helper so the order-
    independence rows can force an adversarial order (the test
    probe; production never passes a non-default).
    """
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM core.list_organisation_ids(FALSE)")
        return [row[0] for row in cursor.fetchall()]


def send_filing_due_reminders() -> dict[str, int]:
    """The daily filing-due reminder sweep (the beat-facing entry).

    P186 (audit 2's M-05): idempotent by the DELIVERY OUTBOX — every
    send is claimed against the durable
    ``(return_id, milestone_day, recipient_email)`` row whose UNIQUE
    triple dedupes re-runs and retries (the pre-P186 "the dedup is
    the DAY" arithmetic re-sent every earlier success on a re-run or
    a post-failure retry — the audit's own finding). The claim-first
    order means a crashed worker leaves an unstamped lease the next
    run re-takes; a STAMPED row is never re-delivered.

    Returns the counts for the beat log: ``orgs`` (orgs with a
    milestone return — the unstaffed ones included, the observability
    surface), ``reminded`` (milestone returns whose org has at least
    one filing-capable member AND delivered at least one new claim),
    ``deduped`` (claim attempts refused by the outbox — re-runs and
    already-delivered recipients) and ``failed`` (send errors — the
    retry re-enters, the succeeded orgs dedupe).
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
    org_ids = _list_org_ids()

    orgs_with_milestones = 0
    reminded = 0
    deduped = 0
    failed = 0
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
            # P186: the outbox claims are RLS-bound writes too — the
            # same window the reads ride (the INSERT/UPDATE policies
            # admit org_id = current_org_id() rows only)
            claims: list[tuple[GSTReturn, str]] = []
            for gst_return in milestone_returns:
                milestone_day = _milestone_day_for(gst_return)
                if milestone_day is None:
                    continue  # a raced status move between the two reads
                for recipient in recipients:
                    outcome = _claim_delivery(gst_return, milestone_day, recipient)
                    if outcome == "CLAIMED":
                        claims.append((gst_return, recipient))
                    elif outcome == "DEDUPED":
                        deduped += 1
                    # LEASE_HELD: a concurrent worker is mid-send —
                    # neither deduped (nothing delivered yet) nor
                    # re-claimed; the lease will stamp or expire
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
        delivered_here = 0
        for gst_return, recipient in claims:
            try:
                _deliver_reminder(gst_return, [recipient], _milestone_day_for(gst_return) or 0)
                _stamp_delivery(gst_return, recipient)
                delivered_here += 1
                reminded += 1
            except Exception:  # noqa: BLE001 — the per-org isolation
                # P262: the sweep KEEPS ITERATING — the failure is
                # counted + logged (the exception stack rides the beat
                # log), the claim stays unstamped (the 15-minute lease
                # recovers it on the next run), and no org's processing
                # is aborted by another org's failure. The pre-P262
                # `raise` killed the whole sweep mid-loop: the org
                # lister's heap-scan order is unsorted, so a failing
                # org B swept FIRST meant org A was never swept at all —
                # the "per-org isolation" was only ever order-luck (the
                # session-528 full-suite flake's own mechanism).
                failed += 1
                logger.exception(
                    "[filing-reminder] org %s: delivery FAILED for return "
                    "%s to %s — the claim stays unstamped (the lease "
                    "recovers it on the next run; the sweep continues)",
                    org_id,
                    gst_return.id,
                    recipient,
                )
        logger.info(
            "[filing-reminder] org %s: %d milestone return(s) reminded to "
            "%d filing-capable member(s)",
            org_id,
            len(milestone_returns),
            len(recipients),
        )
    logger.info(
        "[filing-reminder] sweep complete: %d milestone return(s) across %d "
        "org(s), %d deduped, %d failed (milestones %s)",
        reminded,
        orgs_with_milestones,
        deduped,
        failed,
        sorted(REMINDER_MILESTONE_DAYS, reverse=True),
    )
    return {
        "orgs": orgs_with_milestones,
        "reminded": reminded,
        "deduped": deduped,
        "failed": failed,
    }


def _stamp_delivery(gst_return: GSTReturn, recipient_email: str) -> None:
    """Stamp the delivery evidence on the claimed row (P186: the
    send's own committed proof — a stamped row is never re-claimed)."""
    from apps.core.models import ReminderDelivery

    ReminderDelivery.objects.filter(
        return_obj=gst_return,
        recipient_email=recipient_email,
        sent_at=None,
    ).update(sent_at=timezone.now())
