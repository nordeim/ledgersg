"""P102/M-03 — the PDPA housekeeping tasks.

The retention purge (the first enforced purpose-expiry row of
docs/PDPA_RETENTION_MATRIX.md): the P101 capability token rows
(``core.password_reset_token`` + ``core.email_verification_token``)
retained forever pre-P102 — records-not-rows for LIVE rows, but nothing
ever swept the dead ones. ``purge_expired_pdpa_tokens`` runs daily
through Celery beat (seeded by scripts/seed_beat_tasks.py) and deletes
rows expired more than ``PURGE_GRACE_DAYS`` past — a service constant
(the domain rule, the P100 numbering doctrine), 30 days: long enough
for any operational look-back on a token that expired unclaimed, short
enough that the privacy hygiene is real.

The DELETE itself runs through the SECURITY DEFINER function
``core.purge_expired_pdpa_tokens`` (the §19 append_event precedent):
the runtime role can never DELETE capability rows directly — the token
tables carry no DELETE policy by design.
"""

from __future__ import annotations

import logging

from celery import shared_task
from django.db import connection
from django.utils import timezone as django_timezone

logger = logging.getLogger("ledgersg.pdpa")

# The purpose-expiry grace window (docs/PDPA_RETENTION_MATRIX.md row 1):
# a capability row expired more than this many days past is purged.
PURGE_GRACE_DAYS = 30


@shared_task
def purge_expired_pdpa_tokens() -> int:
    """Purge capability-token rows past the retention grace window.

    Idempotent by construction (a re-run deletes nothing new). Returns
    the deleted-row count for the beat log.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.purge_expired_pdpa_tokens(%s)",
            [PURGE_GRACE_DAYS],
        )
        deleted = int(cursor.fetchone()[0])
    if deleted:
        logger.info(
            "PDPA token purge: %d capability rows past the %d-day grace window",
            deleted,
            PURGE_GRACE_DAYS,
        )
    return deleted


@shared_task
def sweep_breach_clocks() -> dict[str, int]:
    """P107 (audit 1's M-07): the breach-clock alert producer (daily).

    The PDPA s26D notification clock's proactive alert (the
    peppol-ack-sla-sweep precedent verbatim): every notifiable breach
    left UNNOTIFIED past its statutory deadline (pdpc_due_at) is
    counted per org and logged — the beat log IS the alert surface,
    so the operator does not need to poll the breach console to learn
    a notification duty has already lapsed. Seeded by
    scripts/seed_beat_tasks.py as the pdpa-breach-clock-sweep
    PeriodicTask (daily).
    """
    from django.db import connection

    from apps.core.models import PdpaBreachLog
    from common.tenant_context import tenant_context

    now = django_timezone.now()
    orgs_with_overdue = 0
    total_overdue = 0
    # P174: the discovery rides the SECURITY DEFINER
    # core.list_overdue_breach_org_ids() -- the NULL-GUC worker's own
    # query on the RLS-scoped breach log returns ZERO org ids (how the
    # statutory s26D alert silently died in the app-role deployment
    # shape); the body keeps its per-org tenant_context batches.
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM core.list_overdue_breach_org_ids()")
        overdue_org_ids = [row[0] for row in cursor.fetchall()]
    for org_id in overdue_org_ids:
        with tenant_context(str(org_id)):
            overdue = PdpaBreachLog.objects.filter(
                org_id=org_id,
                assessment_outcome__in=("NOTIFIABLE_PDPC", "NOTIFIABLE_PDPC_INDIVIDUALS"),
                pdpc_notified_at__isnull=True,
                pdpc_due_at__lt=now,
            ).count()
            if overdue:
                orgs_with_overdue += 1
                total_overdue += overdue
                logger.warning(
                    "[breach-clock] org %s: %d notifiable breach(es) PAST the "
                    "s26D deadline unnotified — the breach console carries them",
                    org_id,
                    overdue,
                )
    logger.info(
        "[breach-clock] sweep complete: %d overdue unnotified breach(es) across %d org(s)",
        total_overdue,
        orgs_with_overdue,
    )
    return {"orgs": orgs_with_overdue, "clock_overdue": total_overdue}


@shared_task
def sweep_breach_corpus() -> dict[str, int]:  # the sibling pair's own accepted class (zero growth)
    """P137/H-02 (the second leg): the breach-corpus alert sweep (daily).

    The login-path screen's catch-up: every not-yet-alerted user whose
    email hits the configured corpus gets the alert trio (the
    security-alert email + the BREACH_ALERT audit row + the once-stamp
    — the same trio screen_login lands synchronously). The once-stamp
    dedups; the missing-corpus posture returns the quiet zero (the
    availability doctrine). Seeded by scripts/seed_beat_tasks.py as
    the breach-corpus-sweep PeriodicTask (daily).
    """
    from apps.core.services import breach_screening_service

    result = breach_screening_service.sweep_corpus()
    if result["alerted"]:
        logger.info(
            "[breach-corpus] sweep alerted %d not-yet-alerted user(s)",
            result["alerted"],
        )
    return result
