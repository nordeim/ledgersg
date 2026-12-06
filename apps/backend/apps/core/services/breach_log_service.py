"""P104/B — the PDPA breach-notification log service.

The s26 record surface's service seam (schema v1.2.13, §21 P104a):
``log_breach`` mints the OPEN record at discovery + the
``PDPA_BREACH_LOGGED`` audit row; ``assess_breach`` stamps the s26B
outcome and the two notification-duty stamps (a CHANGED outcome
supersedes and re-audits ``PDPA_BREACH_UPDATED`` — the P103
ack-ingest doctrine); ``list_breaches`` is the org-scoped newest-first
read.

The honest scope (the plan's own boundary): the platform records the
operator's assessment — it does NOT detect breaches. The DPO web
console is registered forward (the P103 ack-ingest precedent: the
operator/API surface first, pytest-pinned).
"""

import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from django.db import transaction

from apps.core.models import AuditEventLog, Organisation, PdpaBreachLog
from common.exceptions import ResourceNotFound

logger = logging.getLogger("ledgersg.pdpa")

# the s26 duty constants (domain rules, not knobs — the P100 numbering
# doctrine; the significant-scale test is the PDPA s26B statutory floor)
PDPC_SIGNIFICANT_SCALE = 500


def _emit_breach_audit(
    *,
    user_id: UUID | None,
    action: str,
    breach: PdpaBreachLog,
    old_data: dict | None = None,
) -> None:
    """The P96 service-level emission discipline: append-only through the
    SECURITY DEFINER writer (the org derived from the whitelisted entity
    row — core.pdpa_breach_log carries org_id on its own row), an
    emission failure logged — never raised into the caller."""
    try:
        AuditEventLog.emit(
            user_id=user_id,
            action=action,
            entity_schema="core",
            entity_table="pdpa_breach_log",
            entity_id=breach.id,
            old_data=old_data,
            new_data={
                "status": breach.status,
                "breach_class": breach.breach_class,
                "affected_count": breach.affected_count,
                "assessment_outcome": breach.assessment_outcome,
            },
        )
    except Exception:  # noqa: BLE001 — the emission contract: log, never raise
        logger.exception(
            "breach-log audit emission failed for %s on core.pdpa_breach_log %s",
            action,
            breach.id,
        )


def log_breach(org_id: UUID | str, *, actor_user, payload: dict[str, Any]) -> PdpaBreachLog:
    """Mint the OPEN breach record at discovery (the s26A clock).

    The payload is the create serializer's validated data:
    ``discovered_at`` / ``breach_class`` / ``affected_count`` /
    ``description`` (+ the optional ``containment_action``).
    """
    org = Organisation.objects.get(id=org_id)
    with transaction.atomic():
        breach = PdpaBreachLog.objects.create(
            org=org,
            reported_by=actor_user,
            discovered_at=payload["discovered_at"],
            breach_class=payload["breach_class"],
            affected_count=payload["affected_count"],
            description=payload["description"],
            containment_action=payload.get("containment_action", ""),
            status="OPEN",
        )
        _emit_breach_audit(user_id=actor_user.id, action="PDPA_BREACH_LOGGED", breach=breach)
    return breach


def assess_breach(
    org_id: UUID | str,
    breach_id: UUID | str,
    *,
    actor_user,
    assessment_outcome: str,
    pdpc_notified_at: datetime | None = None,
    individuals_notified_at: datetime | None = None,
) -> PdpaBreachLog:
    """Stamp the s26B assessment on an OPEN/ASSESSED record.

    A CHANGED outcome supersedes and re-audits (the P103 ack-ingest
    doctrine); the status moves to ASSESSED (a notifiable assessment
    stays on the record — the assessment record is KEPT either way).
    The duty stamps are optional per outcome (NOT_NOTIFIABLE carries
    neither; NOTIFIABLE_PDPC may carry the PDPC stamp; the
    individuals-included outcome may carry both).
    """
    try:
        breach = PdpaBreachLog.objects.select_related("org").get(id=breach_id, org_id=org_id)
    except PdpaBreachLog.DoesNotExist as exc:
        raise ResourceNotFound(f"Breach log {breach_id} not found in this organisation") from exc

    old = {
        "status": breach.status,
        "assessment_outcome": breach.assessment_outcome,
        "pdpc_notified_at": str(breach.pdpc_notified_at) if breach.pdpc_notified_at else None,
        "individuals_notified_at": (
            str(breach.individuals_notified_at) if breach.individuals_notified_at else None
        ),
    }
    with transaction.atomic():
        breach.assessment_outcome = assessment_outcome
        if pdpc_notified_at is not None:
            breach.pdpc_notified_at = pdpc_notified_at
        if individuals_notified_at is not None:
            breach.individuals_notified_at = individuals_notified_at
        breach.status = "ASSESSED"
        breach.save(
            update_fields=[
                "assessment_outcome",
                "pdpc_notified_at",
                "individuals_notified_at",
                "status",
                "updated_at",
            ]
        )
        _emit_breach_audit(
            user_id=actor_user.id,
            action="PDPA_BREACH_UPDATED",
            breach=breach,
            old_data=old,
        )
    return breach


def list_breaches(org_id: UUID | str):
    """The org-scoped newest-first read (the roster precedent)."""
    return PdpaBreachLog.objects.filter(org_id=org_id).order_by("-created_at")
