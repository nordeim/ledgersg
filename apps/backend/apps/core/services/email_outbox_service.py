"""P197 — the generic email-outbox dispatcher (the standing register's
own row, executed with the verified-email gates wave).

The outbox contract (docs/REMEDIATION_PLAN_2026-12-12_P197.md §1):

``core.email_outbox`` is the durable TRANSPORT evidence every outbound
email kind shares. Before this rung the six send sites called
``EmailMessage(...).send()`` with NO delivery record — a failed send
was lost silently. The P186 ``gst.reminder_delivery`` stays the
filing-reminder BUSINESS evidence (the dedup triple); this service is
the SEND lifecycle itself.

The ceremony (the P186 doctrine generalized):

- **queue** — ``queue_email`` writes the PENDING row in the caller's
  own transaction (the transactional-outbox doctrine: a rolled-back
  business event leaves no phantom delivery row);
- **dispatch-at-queue-time** — the send sites call
  ``send_via_outbox`` (queue + best-effort dispatch of that one row).
  The transport failure NEVER raises (the availability doctrine: a
  send failure must never fail the business request — the row stays
  PENDING for the command's drain). The transport is UNCHANGED:
  Django's ``EMAIL_BACKEND`` (console in dev — the e2e log channel
  survives byte-identically; locmem in tests);
- **the claim** — ``FOR UPDATE SKIP LOCKED``: two concurrent workers
  never double-claim (the arbiter is the row lock, not a UNIQUE —
  each row is its own delivery);
- **the lease** — the 15-minute crashed-worker lease: an expired
  UNSTAMPED claim is re-claimable (the half-sent ceremony is
  retried); a STAMPED row is NEVER re-claimed (the evidence is
  final);
- **the bounded retry** — a failed send increments ``attempts`` +
  records ``last_error`` and stays PENDING under the cap
  (``RETRY_CAP``); AT the cap the row reads the terminal FAILED and
  never dispatches again (the operator's surfaced failure);
- **the command** — ``manage.py dispatch_email_outbox`` (the P185
  ``mfa_reseal_devices`` shape: dry-run by default, ``--commit`` to
  write) drains PENDING rows across the auth-namespace pass + the
  per-org windows (the reminder sweep's own RLS-respecting shape —
  the NULL-GUC worker sees ZERO org rows under the §17b policy, so
  the org pass rides ``tenant_context``).

The INVOICE kind is dispatch-exempt: the invoice email is a
multi-part send with a regenerated PDF attachment — the task owns
its own send + stamp (the row is the evidence, never the generic
transport's payload). The claim query excludes it.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import uuid

from django.core.mail import EmailMessage
from django.db import connection
from django.utils import timezone

from apps.core.models import EmailOutbox

logger = logging.getLogger(__name__)

#: The 15-minute crashed-worker lease (the P186 constant).
CLAIM_LEASE_MINUTES = 15
#: The bounded retry cap — at 3 the row reads the terminal FAILED.
RETRY_CAP = 3
#: The drain batch bound (the P185 command's own default).
DISPATCH_BATCH = 100


def queue_email(
    kind: str,
    recipient_email: str,
    subject: str,
    body: str,
    *,
    user: Any = None,
    org: Any = None,
) -> EmailOutbox:
    """Write the PENDING transport row in the caller's own transaction.

    The RLS posture: the auth kinds (verification, reset, breach
    alert) ride the NULL-namespace rows (org_id NULL — the honest
    pre-org shape); the org-scoped kinds (invitation, filing reminder,
    invoice) carry their org and MUST be queued inside the org's
    tenant window (the §17b INSERT policy).
    """
    return EmailOutbox.objects.create(
        kind=kind,
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        user=user,
        org=org,
        status=EmailOutbox.STATUS_PENDING,
    )


def _transport_send(row: EmailOutbox) -> None:
    """The transport itself — the standing ``EMAIL_BACKEND`` (console in
    dev, locmem in tests). One seam, mockable for the retry rows."""
    from django.conf import settings as django_settings

    message = EmailMessage(
        subject=row.subject,
        body=row.body,
        from_email=django_settings.DEFAULT_FROM_EMAIL,
        to=[row.recipient_email],
    )
    message.send()


def _claim_rows(limit: int) -> list[uuid.UUID]:
    """Claim up to ``limit`` dispatchable rows — the P186
    claim/lease shape on the generic table.

    Dispatchable = PENDING AND (never claimed OR the lease expired) AND
    not the dispatch-exempt INVOICE kind. The ``FOR UPDATE SKIP
    LOCKED`` sub-select is the concurrent-worker arbiter: a second
    worker mid-flight never claims the same row.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE core.email_outbox
               SET claimed_at = now(),
                   claim_expires_at = now() + (%s * interval '1 minute')
             WHERE id IN (
                SELECT id FROM core.email_outbox
                 WHERE status = 'PENDING'
                   AND kind <> 'INVOICE'
                   AND (claim_expires_at IS NULL OR claim_expires_at < now())
                 ORDER BY created_at, id
                 FOR UPDATE SKIP LOCKED
                 LIMIT %s
             )
            RETURNING id
            """,
            [CLAIM_LEASE_MINUTES, limit],
        )
        return [r[0] for r in cursor.fetchall()]


def _stamp_sent(row: EmailOutbox) -> None:
    """The delivery evidence stamp — the P186 finality: a stamped row
    is never re-claimed (the claim query's status='PENDING' gate)."""
    EmailOutbox.objects.filter(pk=row.pk).update(
        status=EmailOutbox.STATUS_SENT,
        sent_at=timezone.now(),
        last_error=None,
    )


def _record_failure(row: EmailOutbox, exc: BaseException) -> bool:
    """The bounded retry bookkeeping. Returns True when the row moved
    to the terminal FAILED (the caller's accounting key)."""
    attempts = row.attempts + 1
    terminal = attempts >= RETRY_CAP
    EmailOutbox.objects.filter(pk=row.pk).update(
        attempts=attempts,
        last_error=str(exc)[:2000],
        status=EmailOutbox.STATUS_FAILED if terminal else EmailOutbox.STATUS_PENDING,
    )
    return terminal


def dispatch_pending(limit: int = DISPATCH_BATCH) -> dict[str, int]:
    """One claim/stamp pass over the dispatchable rows (the caller's
    RLS namespace scopes the claim — the command's passes cover both
    namespaces; the send sites dispatch their own row directly).

    Returns the counts for the log: ``claimed`` / ``sent`` /
    ``failed`` (the retry rows) / ``terminal`` (the rows that moved to
    FAILED this pass).
    """
    claimed = _claim_rows(limit)
    sent = 0
    failed = 0
    terminal = 0
    for row_id in claimed:
        row = EmailOutbox.objects.get(pk=row_id)
        try:
            _transport_send(row)
        except Exception as exc:  # noqa: BLE001 — the per-row isolation (the P186 sweep's own doctrine)
            if _record_failure(row, exc):
                terminal += 1
            else:
                failed += 1
            logger.warning(
                "email outbox dispatch FAILED for row=%s kind=%s recipient=%s "
                "(attempts=%d): %s",
                row.pk,
                row.kind,
                row.recipient_email,
                row.attempts,
                exc,
            )
        else:
            _stamp_sent(row)
            sent += 1
    counts = {
        "claimed": len(claimed),
        "sent": sent,
        "failed": failed,
        "terminal": terminal,
    }
    if claimed:
        logger.info(
            "email outbox dispatch pass: %d claimed, %d sent, %d failed, "
            "%d terminal",
            len(claimed),
            sent,
            failed,
            terminal,
        )
    return counts


def send_via_outbox(
    kind: str,
    recipient_email: str,
    subject: str,
    body: str,
    *,
    user: Any = None,
    org: Any = None,
) -> EmailOutbox:
    """The send sites' seam: queue + best-effort dispatch of that one
    row, in the caller's own transaction + namespace.

    The availability doctrine: a transport failure NEVER raises — the
    row stays PENDING and the command's drain retries it. The queue
    write itself rides the caller's transaction (a rolled-back
    business event leaves no phantom row).
    """
    row = queue_email(
        kind,
        recipient_email,
        subject,
        body,
        user=user,
        org=org,
    )
    try:
        _transport_send(row)
    except Exception as exc:  # noqa: BLE001 — registration delivery must never fail the business request (the P101 calm-delivery doctrine; the row is the retry record)
        _record_failure(row, exc)
        logger.warning(
            "email outbox send-at-queue-time FAILED for row=%s kind=%s "
            "recipient=%s: %s — the row stays PENDING for the drain",
            row.pk,
            row.kind,
            row.recipient_email,
            exc,
        )
    else:
        _stamp_sent(row)
    return row
