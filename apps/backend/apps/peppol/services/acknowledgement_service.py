"""P103/M-08 — the IRAS/MLR acknowledgment reconciliation.

The independent audit's M-08 ("IRAS acknowledgment reconciliation not
evidenced"): the InvoiceNow lifecycle existed (transmit → retry → the
+60s status check → the 15-minute sweep), but the MLR/IRAS fields on
gst.peppol_transmission_log were written by no code path, no ack
ingestion existed, no reconciliation surface, no SLA alert.

The service seam (the operational half of the mandate):

- **``ingest_ack``** — the acknowledgment lands: the reference is
  EXACTLY ONE of ``peppol_message_id`` or ``iras_submission_id``; the
  decision (ACCEPTED/REJECTED) stamps ``mlr_status`` /
  ``mlr_received_at`` / ``response_at`` (+ ``iras_submission_id`` when
  the ack carries one — the column's first writer), transitions the
  log (ACCEPTED → DELIVERED, REJECTED → REJECTED), and emits the
  ``PEPPOL_ACK`` audit row on the log's own org-bearing entity. The
  re-ingest is IDEMPOTENT-CALM: the same decision returns the same
  200 (``idempotent: true``) with no second audit row; a CHANGED
  decision supersedes (a second row — the lifecycle is real).
- **``exception_queue``** — the live-derived reconciliation surface:
  ``ACK_OVERDUE`` (DELIVERED, un-acked, older than the 3-day SLA),
  ``STUCK_TRANSMITTING`` (in-flight past 24h), ``REJECTED_UNACTIONED``
  (an AP-level reject with no ack row). Read-derived — no state
  column, no DDL.
"""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from django.utils import timezone

if TYPE_CHECKING:
    from django.db.models import QuerySet

from apps.core.models.audit_event_log import AuditEventLog
from apps.peppol.models import PeppolTransmissionLog
from common.exceptions import ResourceNotFound, ValidationError

if TYPE_CHECKING:  # pragma: no cover — the import-sort doctrine
    from uuid import UUID

logger = logging.getLogger("ledgersg.peppol")

# The SLA floors (P103/M-08 — service constants, deliberately NOT env
# knobs: the InvoiceNow delivery SLA is a statutory posture, the stuck
# floor the sweep's own housekeeping horizon; the .env.example sweep
# measures them as constants).
ACK_SLA_DAYS = 3
STUCK_TRANSMITTING_HOURS = 24

_DECISIONS = {"ACCEPTED", "REJECTED"}


class AcknowledgementService:
    """The IRAS acknowledgment reconciliation seam."""

    @staticmethod
    def ingest_ack(
        org_id: UUID,
        *,
        decision: str,
        user_id: UUID | None,
        peppol_message_id: str | None = None,
        iras_submission_id: str | None = None,
        mlr_status: str = "",
        reason: str = "",
    ) -> dict[str, Any]:
        """Reconcile one transmission with its IRAS/MLR acknowledgment.

        The calm contract: the unknown reference is the 404
        ``ack_not_found`` (no enumeration of what was transmitted);
        the same-decision re-ingest is the same 200 (idempotent) — the
        acknowledgment the operator's relay already posted lands once.
        """
        if decision not in _DECISIONS:
            raise ValidationError(f"unsupported ack decision: {decision}", code="invalid_decision")
        if not peppol_message_id and not iras_submission_id:
            raise ValidationError(
                "exactly one of peppol_message_id or iras_submission_id is required",
                code="ack_reference_conflict",
            )

        # Both keys may ride the same payload (the relay posts the AP
        # message id + the IRAS reference that came back on the ack) —
        # the message id is the lookup key, the iras reference the stamp.
        # They resolve to DIFFERENT logs = the true conflict (a
        # cross-wired reference pair the operator must not reconcile).
        log_by_message = (
            PeppolTransmissionLog.objects.filter(
                org_id=org_id, peppol_message_id=peppol_message_id
            ).first()
            if peppol_message_id
            else None
        )
        log_by_iras = (
            PeppolTransmissionLog.objects.filter(
                org_id=org_id, iras_submission_id=iras_submission_id
            ).first()
            if iras_submission_id
            else None
        )
        if log_by_message and log_by_iras and log_by_message.id != log_by_iras.id:
            raise ValidationError(
                "the ack's references resolve to different transmissions",
                code="ack_reference_conflict",
            )
        log = log_by_message or log_by_iras
        if log is None:
            raise ResourceNotFound(
                "no transmission matches the ack reference", code="ack_not_found"
            )

        stamped_mlr = mlr_status or decision
        already = (
            log.mlr_received_at is not None
            and log.mlr_status == stamped_mlr
            and log.iras_submission_id == (iras_submission_id or log.iras_submission_id)
        )
        if already:
            return {
                "log_id": str(log.id),
                "document_id": str(log.document_id),
                "status": log.status,
                "decision": decision,
                "mlr_status": log.mlr_status,
                "mlr_received_at": log.mlr_received_at.isoformat() if log.mlr_received_at else None,
                "iras_submission_id": log.iras_submission_id,
                "reconciled": True,
                "idempotent": True,
            }

        now = timezone.now()
        log.mlr_status = stamped_mlr
        log.mlr_received_at = now
        log.response_at = now
        if iras_submission_id:
            log.iras_submission_id = iras_submission_id
        log.status = "DELIVERED" if decision == "ACCEPTED" else "REJECTED"
        if reason:
            log.error_message = reason
        log.save()

        _emit_peppol_ack(
            user_id=user_id,
            log=log,
            decision=decision,
            reason=reason,
        )
        return {
            "log_id": str(log.id),
            "document_id": str(log.document_id),
            "status": log.status,
            "decision": decision,
            "mlr_status": log.mlr_status,
            "mlr_received_at": log.mlr_received_at.isoformat(),
            "iras_submission_id": log.iras_submission_id,
            "reconciled": True,
            "idempotent": False,
        }

    @staticmethod
    def exception_queue(org_id: UUID) -> dict[str, Any]:
        """The unreconciled set — the operator's exception queue.

        Three classes, live-derived (no state column):
        ``ACK_OVERDUE`` (DELIVERED, no ack, past the 3-day SLA),
        ``STUCK_TRANSMITTING`` (in-flight past 24h),
        ``REJECTED_UNACTIONED`` (an AP reject with no ack row). The
        reconciled row (an ack ingested) leaves the queue.
        """
        sla_floor = timezone.now() - timedelta(days=ACK_SLA_DAYS)
        stuck_floor = timezone.now() - timedelta(hours=STUCK_TRANSMITTING_HOURS)
        qs = PeppolTransmissionLog.objects.filter(org_id=org_id)
        ack_overdue = qs.filter(
            status="DELIVERED", mlr_received_at__isnull=True, transmitted_at__lt=sla_floor
        )
        stuck = qs.filter(status="TRANSMITTING", transmitted_at__lt=stuck_floor)
        rejected_unactioned = qs.filter(status="REJECTED", mlr_received_at__isnull=True)

        now = timezone.now()

        def _entries(rows: QuerySet[PeppolTransmissionLog], kind: str) -> list[dict[str, Any]]:
            entries = []
            for log in rows.order_by("transmitted_at", "id"):
                age = now - log.transmitted_at
                entries.append(
                    {
                        "log_id": str(log.id),
                        "document_id": str(log.document_id),
                        "exception_type": kind,
                        "status": log.status,
                        "transmitted_at": log.transmitted_at.isoformat()
                        if log.transmitted_at
                        else None,
                        "age_days": round(max(age.days, 0), 2),
                        "mlr_received_at": log.mlr_received_at.isoformat()
                        if log.mlr_received_at
                        else None,
                        "attempt_number": log.attempt_number,
                    }
                )
            return entries

        results = [
            *_entries(ack_overdue, "ACK_OVERDUE"),
            *_entries(stuck, "STUCK_TRANSMITTING"),
            *_entries(rejected_unactioned, "REJECTED_UNACTIONED"),
        ]
        return {
            "results": results,
            "count": len(results),
            "ack_sla_days": ACK_SLA_DAYS,
            "stuck_transmitting_hours": STUCK_TRANSMITTING_HOURS,
            "classes": {
                "ACK_OVERDUE": ack_overdue.count(),
                "STUCK_TRANSMITTING": stuck.count(),
                "REJECTED_UNACTIONED": rejected_unactioned.count(),
            },
        }


def _emit_peppol_ack(
    *, user_id: UUID | None, log: PeppolTransmissionLog, decision: str, reason: str
) -> None:
    """The P96 service-level emission discipline: append-only through the
    SECURITY DEFINER writer (the org derived from the whitelisted entity
    row — the transmission log itself), an emission failure logged —
    never raised into the caller."""
    try:
        AuditEventLog.emit(
            user_id=user_id,
            action="PEPPOL_ACK",
            entity_schema="gst",
            entity_table="peppol_transmission_log",
            entity_id=log.id,
            new_data={
                "decision": decision,
                "mlr_status": log.mlr_status,
                "iras_submission_id": log.iras_submission_id or "",
                "reason": reason or "",
            },
        )
    except Exception:  # noqa: BLE001 — the emission contract: log, never raise
        logger.exception("PEPPOL_ACK audit emission failed for log %s (%s)", log.id, decision)
