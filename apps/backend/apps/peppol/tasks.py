"""
Celery Tasks for InvoiceNow/Peppol async transmission.

Provides async task execution for Peppol invoice transmission,
enabling non-blocking approval workflows and retry logic.
"""

import logging
from typing import Any

from celery import shared_task
from django.utils import timezone

# Configure module logger
logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def transmit_peppol_invoice_task(
    self: Any, transmission_log_id: str, org_id: str
) -> dict[str, Any]:
    """
    Async task to transmit invoice via Peppol.

    Called when an invoice is approved and auto-transmit is enabled.
    Executes the transmission workflow asynchronously with retry support.

    Args:
        transmission_log_id: UUID of the transmission log entry
        org_id: UUID of the organization

    Returns:
        Dict with transmission result:
        {
            "success": bool,
            "message_id": str or None,
            "status": str,
            "error": str or None
        }

    Raises:
        self.retry: On retryable errors (network, timeout, rate limit)

    Example:
        # Queue for async execution
        task = transmit_peppol_invoice_task.delay(
            "550e8400-e29b-41d4-a716-446655440000",
            "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
        )

        # Get result
        result = task.get(timeout=30)
    """
    from apps.peppol.services.transmission_service import TransmissionService

    logger.info(
        f"Starting Peppol transmission task for log {transmission_log_id}, "
        f"attempt {self.request.retries + 1}"
    )

    try:
        # P17/BE-H3: a Celery worker has no middleware — the RLS tenant GUC
        # is NULL there, so the transmission-log queries inside the service
        # see zero rows and the task retries to death while the API already
        # answered. Open the org's tenant context for the whole execution
        # (dev/test eager mode runs inside the request transaction where the
        # middleware already set it — a same-value no-op).
        from common.tenant_context import tenant_context

        with tenant_context(org_id):
            # Execute transmission against the pre-created log (P5/C-2: the old
            # call passed the LOG id to transmit_invoice(), which expects an
            # INVOICE id — the auto-transmit path could never succeed).
            service = TransmissionService()
            log = service.execute_transmission_for_log(transmission_log_id)

        # Prepare result
        result = {
            "success": log.status == "DELIVERED",
            "message_id": str(log.peppol_message_id) if log.peppol_message_id else None,
            "status": log.status,
            "error": log.error_message if log.status == "FAILED" else None,
        }

        if log.status == "DELIVERED":
            logger.info(f"Peppol transmission successful: message_id={log.peppol_message_id}")
        elif log.status == "FAILED":
            logger.error(f"Peppol transmission failed: {log.error_code} - {log.error_message}")

            # Determine if retryable
            retryable_errors = ["TIMEOUT", "NETWORK_ERROR", "RATE_LIMITED"]
            if log.error_code in retryable_errors and self.request.retries < self.max_retries:
                countdown = 60 * (2**self.request.retries)  # Exponential backoff
                logger.info(f"Retrying transmission in {countdown} seconds")
                raise self.retry(countdown=countdown)

        return result

    except Exception as exc:  # noqa: BLE001 — the task's terminal catch: every failure retries with backoff (the FAILED/RETRY state machine)
        logger.exception(f"Peppol transmission task failed: {exc}")

        # Retry on exception
        if self.request.retries < self.max_retries:
            countdown = 60 * (2**self.request.retries)
            logger.info(f"Retrying due to exception in {countdown} seconds")
            raise self.retry(exc=exc, countdown=countdown) from exc

        # Max retries exceeded
        return {"success": False, "message_id": None, "status": "FAILED", "error": str(exc)}


@shared_task(bind=True, max_retries=3)
def retry_failed_transmission_task(
    self: Any, transmission_log_id: str, org_id: str
) -> dict[str, Any]:
    """
    Async task to retry a failed Peppol transmission.

    Manually triggered for failed transmissions. Increments attempt
    counter and re-executes the transmission workflow.

    P18/BE-M1: the org is a REQUIRED argument (the transmit task's
    pattern) — a Celery worker has no middleware, the strict
    `org_id = core.current_org_id()` policies on
    gst.peppol_transmission_log block a NULL-GUC worker from resolving
    the org FROM the log row (it sees 0 rows), so the caller must hand
    it over explicitly and the body opens the RLS tenant context
    (P17/BE-H3 helper).

    Args:
        transmission_log_id: UUID of the failed transmission log
        org_id: UUID of the owning organisation (the RLS tenant)

    Returns:
        Dict with retry result

    Raises:
        self.retry: On retryable errors
        ValueError: If max retries exceeded

    Example:
        # Retry a failed transmission
        task = retry_failed_transmission_task.delay(
            "550e8400-e29b-41d4-a716-446655440000",
            "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
        )
    """
    from apps.peppol.services.transmission_service import TransmissionService
    from common.tenant_context import tenant_context

    logger.info(
        f"Retrying Peppol transmission {transmission_log_id}, attempt {self.request.retries + 1}"
    )

    try:
        with tenant_context(org_id):
            service = TransmissionService()
            log = service.retry_transmission(transmission_log_id)

        result = {
            "success": log.status == "DELIVERED",
            "message_id": str(log.peppol_message_id) if log.peppol_message_id else None,
            "status": log.status,
            "attempt_number": log.attempt_number,
            "error": log.error_message if log.status == "FAILED" else None,
        }

        if log.status == "DELIVERED":
            logger.info(f"Retry successful: message_id={log.peppol_message_id}")
        elif log.status == "FAILED":
            logger.error(f"Retry failed: {log.error_message}")

            # Retry if applicable
            retryable_errors = ["TIMEOUT", "NETWORK_ERROR", "RATE_LIMITED"]
            if log.error_code in retryable_errors and self.request.retries < self.max_retries:
                countdown = 60 * (2**self.request.retries)
                raise self.retry(countdown=countdown)

        return result

    except ValueError as e:
        # Non-retryable error (log missing / max retries exceeded) — the
        # permanent-failure classification (P18/BE-L3): a deleted log is
        # never going to appear by retrying.
        logger.error(f"Retry not possible: {e}")
        return {"success": False, "message_id": None, "status": "FAILED", "error": str(e)}

    except Exception as exc:  # noqa: BLE001 — the task's terminal catch: every failure retries with backoff (the FAILED/RETRY state machine)
        logger.exception(f"Retry task failed: {exc}")

        if self.request.retries < self.max_retries:
            countdown = 60 * (2**self.request.retries)
            raise self.retry(exc=exc, countdown=countdown) from exc

        return {"success": False, "message_id": None, "status": "FAILED", "error": str(exc)}


@shared_task
def check_transmission_status_task(
    message_id: str, org_id: str
) -> dict[str, Any] | None:
    """
    Check status of an in-flight Peppol transmission.

    Polls the Access Point for the current status of a message and updates
    the matching PeppolTransmissionLog with the result. Used for status
    monitoring and notifications.

    P18/BE-M1: the org is a REQUIRED argument — the log LOOKUP itself is
    RLS-scoped (strict `org_id = core.current_org_id()` policies), so a
    NULL-GUC worker cannot even find the row to learn its org; the body
    opens the RLS tenant context (P17/BE-H3 helper) for the lookup and
    the status write.

    P19/BE-M5: the WHOLE body runs inside the tenant context — the
    P18 wrap closed after the lookup, leaving the adapter lookup (an
    OrganisationPeppolSettings query under the same strict policies)
    and the log.save() (an RLS-scoped UPDATE that matches 0 rows on a
    real worker) outside; the delivery-status write silently never
    landed.

    Args:
        message_id: Peppol message ID from transmission
        org_id: UUID of the owning organisation (the RLS tenant)

    Returns:
        Dict with status information or None if no log matches the message id:
        {
            "message_id": str,
            "status": str,
            "delivered_at": str or None,
            "error": str or None
        }

    Example:
        # Check status (org_id is required — the RLS tenant)
        result = check_transmission_status_task.delay(
            str(message_id), str(org.id)
        ).get()
    """
    from apps.peppol.models import PeppolTransmissionLog
    from apps.peppol.services.transmission_service import TransmissionService
    from common.tenant_context import tenant_context

    logger.info(f"Checking status for Peppol message {message_id}")

    with tenant_context(org_id):
        log = (
            PeppolTransmissionLog.objects.filter(peppol_message_id=message_id)
            .order_by("-response_at", "-transmitted_at", "-id")
            .first()
        )
        if log is None:
            logger.warning(f"No transmission log found for message {message_id}")
            return None

        try:
            service = TransmissionService()
            adapter = service.get_adapter_for_org(str(log.org_id))
            result = adapter.check_status(message_id)
        except Exception as exc:  # noqa: BLE001 — the status probe must answer with the log's current status whatever failed (an observability call, never a crash)
            logger.exception(f"Status check for message {message_id} failed: {exc}")
            return {
                "message_id": message_id,
                "status": log.status,
                "delivered_at": None,
                "error": str(exc),
            }

        if result.success:
            log.status = "DELIVERED"
            log.error_code = ""
            log.error_message = ""
        else:
            log.status = result.status.value
            log.error_code = result.error_code or ""
            log.error_message = result.error_message or ""
        log.response_at = timezone.now()
        log.save()

    return {
        "message_id": message_id,
        "status": log.status,
        "delivered_at": log.response_at.isoformat() if log.response_at else None,
        "error": log.error_message or None,
    }


@shared_task
def sweep_transmitting_logs_task() -> dict[str, int]:
    """P81 (audit F-02): the housekeeping backstop poll.

    The transmission service dispatches a per-message
    check_transmission_status_task at +60s after every AP acceptance,
    but a lost/missed ETA (broker restart, worker recycle) would leave
    a log TRANSMITTING forever. This sweep — seeded by
    scripts/seed_beat_tasks.py as the peppol-status-poll-sweep
    PeriodicTask (every 15 minutes) — re-dispatches the status check
    for every in-flight log whose AP message id is known. DELIVERED
    remains reachable only through a confirmed status check.
    """
    from apps.peppol.models import PeppolTransmissionLog
    from common.tenant_context import tenant_context

    dispatched = 0
    # every distinct in-flight (message id, org) pair — the logs are
    # RLS-scoped per org, so each check runs inside its own tenant
    # context (the check task opens it itself; we only collect pairs).
    pairs = (
        PeppolTransmissionLog.objects.filter(
            status="TRANSMITTING",
        )
        .exclude(peppol_message_id__isnull=True)
        .values_list("peppol_message_id", "org_id")
        .distinct()[:200]
    )
    for message_id, org_id in list(pairs):
        # the NULL-GUC read: the sweep runs on a worker with no request
        # tenant; the rows are visible because celery workers connect
        # as the app role under the P17 doctrine's worker context.
        with tenant_context(str(org_id)):
            check_transmission_status_task.delay(str(message_id), str(org_id))
            dispatched += 1
    logger.info(f"[sweep-transmitting] dispatched {dispatched} status checks")
    return {"dispatched": dispatched}


@shared_task
def mark_overdue_documents_task() -> dict[str, int]:
    """P81 (audit F-10): the OVERDUE state machine branch's producer.

    The document model's STATUS_TRANSITIONS define APPROVED -> OVERDUE,
    and the dashboard computes overdue dynamically, but no task ever
    MARKED a document OVERDUE — a dead state-machine branch (verified
    in the audit). This sweep — seeded as the peppol-overdue-sweep
    PeriodicTask (daily) — marks APPROVED documents whose due date has
    passed as OVERDUE, org by org (RLS tenant context per batch).
    """
    from datetime import timedelta

    from apps.core.models import InvoiceDocument
    from apps.core.models.organisation import Organisation
    from common.tenant_context import tenant_context

    marked = 0
    horizon = timezone.now() - timedelta(days=1)
    for org in Organisation.objects.iterator():
        with tenant_context(str(org.id)):
            qs = InvoiceDocument.objects.filter(
                status="APPROVED",
                # P119 (audit L-01): the Singapore date, never the UTC
                # date — between 00:00 and 08:00 SGT the UTC date is
                # yesterday and the sweep would leave a due document
                # unmarked for eight hours (the P84 date-line doctrine).
                due_date__lt=timezone.localdate(),
            )
            for doc in qs.iterator():
                doc.status = "OVERDUE"
                doc.save(update_fields=["status", "updated_at"])
                marked += 1
    logger.info(f"[mark-overdue] marked {marked} documents OVERDUE (since {horizon.date()})")
    return {"marked": marked}


@shared_task
def cleanup_old_transmission_logs_task(days: int = 90, org_id: str | None = None) -> int:
    """
    Clean up stale in-flight transmission logs.

    Retention-safe cleanup (P5/C-2): DELIVERED and REJECTED logs are the
    delivery evidence for IRAS's 5-year record-retention requirement
    (database_schema.sql: "IRAS requires 5-year record retention") and are
    NEVER deleted here. Only non-final logs (PENDING / TRANSMITTING /
    FAILED) older than the horizon are removed — stale in-flight rows with
    no audit value that would otherwise accumulate forever.

    P18/BE-M1 contract: the transmission logs are RLS-scoped
    (`org_id = core.current_org_id()`), so this task runs EITHER
    per-org (pass org_id — the body opens the RLS tenant context) or as
    a privileged maintenance runtime (the migration/ops role, e.g. a
    cron under `ledgersg`). Called with no org_id under the RLS-bound
    app role it would see zero rows and silently "succeed" — so the
    unscoped call now refuses loudly (WARNING + 0) instead.

    Args:
        days: Age (in days) beyond which stale non-final logs are removed
            (default: 90)
        org_id: optional organisation UUID — the RLS tenant for a
            per-org dispatch (the documented app-role path)

    Returns:
        Number of stale logs deleted

    Example:
        # Per-org cleanup (the app-role path)
        deleted_count = cleanup_old_transmission_logs_task.delay(90, str(org.id)).get()
    """
    from datetime import timedelta

    from apps.peppol.models import PeppolTransmissionLog
    from common.tenant_context import tenant_context

    if org_id is None:
        logger.warning(
            "cleanup_old_transmission_logs_task called WITHOUT an org_id: "
            "the transmission logs are RLS-scoped, so under the app role "
            "(ledgersg_app) this deletes nothing. Dispatch per-org "
            "(org_id=...) or run as the privileged maintenance role."
        )
        return 0

    cutoff_date = timezone.now() - timedelta(days=days)

    with tenant_context(org_id):
        stale_logs = PeppolTransmissionLog.objects.filter(
            transmitted_at__lt=cutoff_date,
            status__in=["PENDING", "TRANSMITTING", "FAILED"],
        )

        count = stale_logs.count()
        stale_logs.delete()

    logger.info(f"Cleaned up {count} stale non-final transmission logs")

    return count


@shared_task
def sweep_ack_overdue() -> dict[str, int]:
    """P103/M-08: the ack-SLA alert producer (the daily sweep).

    The IRAS acknowledgment reconciliation's alert half: every DELIVERED
    transmission left un-acked past the 3-day SLA is counted per org and
    logged — the beat log IS the SLA alert surface (the exception queue
    is the read surface; this sweep is the proactive alert so the
    operator does not need to poll the queue to learn a submission
    never reconciled). Seeded by scripts/seed_beat_tasks.py as the
    peppol-ack-sla-sweep PeriodicTask (daily).
    """
    from datetime import timedelta

    from apps.core.models.organisation import Organisation
    from apps.peppol.models import PeppolTransmissionLog
    from apps.peppol.services.acknowledgement_service import ACK_SLA_DAYS
    from common.tenant_context import tenant_context

    sla_floor = timezone.now() - timedelta(days=ACK_SLA_DAYS)
    orgs_with_overdue = 0
    total_overdue = 0
    for org in Organisation.objects.iterator():
        with tenant_context(str(org.id)):
            overdue = PeppolTransmissionLog.objects.filter(
                status="DELIVERED",
                mlr_received_at__isnull=True,
                transmitted_at__lt=sla_floor,
            ).count()
            if overdue:
                orgs_with_overdue += 1
                total_overdue += overdue
                logger.warning(
                    "[ack-sla] org %s: %d transmission(s) un-acked past the "
                    "%d-day SLA — the exception queue carries them",
                    org.id,
                    overdue,
                    ACK_SLA_DAYS,
                )
    logger.info(
        "[ack-sla] sweep complete: %d ack-overdue transmission(s) across %d org(s)",
        total_overdue,
        orgs_with_overdue,
    )
    return {"orgs": orgs_with_overdue, "ack_overdue": total_overdue}
