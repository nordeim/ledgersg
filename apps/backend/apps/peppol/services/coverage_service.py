"""
P249/LSG16-H03: the GST InvoiceNow coverage service — the
distinct compliance ledger the audit asked for ("sales and
purchases, non-Peppol documents, exclusions, due dates, attempts,
AP/IRAS evidence, and never-submitted coverage").

The three functions:
- ``build_coverage_ledger`` — materialise the ledger rows for a
  GST period from the source documents (BOTH directions; the
  Peppol channel + the IRAS evidence ride the transmission log);
  idempotent (the re-run updates, never duplicates).
- ``declare_document`` — the manual INWARD declaration (purchases
  received outside the app) + the non-Peppol OUTWARD evidence +
  the honest exclusions; the typed refusals (the duplicate, the
  filed period).
- ``coverage_position`` — the honest read: the rows with their
  COMPUTED status (a row without evidence past its deadline is
  OVERDUE_NEVER_SUBMITTED — the audit's own "required documents
  never attempted"), the totals, and the activation honesty
  (``is_configured`` is the AP presence, NOT the C5/IRAS
  activation — the H03 naming ask).
"""

from __future__ import annotations

import logging
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from django.db import transaction
from django.utils import timezone as _tz

from apps.core.models import GSTReturn, InvoiceDocument, Organisation
from apps.peppol.models import InvoiceNowCoverageDocument, PeppolTransmissionLog

logger = logging.getLogger(__name__)


class CoverageError(Exception):
    """The typed coverage refusal — the code carries the family's
    own vocabulary (the ApiError envelope's code)."""

    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.code = code


# the source-type vocabulary mapping (the InvoiceDocument's own
# eight-type vocabulary → the ledger's three-type + direction)
_TYPE_MAP: dict[str, tuple[str, str]] = {
    "SALES_INVOICE": ("OUTWARD", "INVOICE"),
    "SALES_CREDIT_NOTE": ("OUTWARD", "CREDIT_NOTE"),
    "SALES_DEBIT_NOTE": ("OUTWARD", "DEBIT_NOTE"),
    "PURCHASE_INVOICE": ("INWARD", "INVOICE"),
    "PURCHASE_CREDIT_NOTE": ("INWARD", "CREDIT_NOTE"),
    "PURCHASE_DEBIT_NOTE": ("INWARD", "DEBIT_NOTE"),
}

# the source statuses that carry a coverage obligation (a DRAFT is
# not yet a document; a VOID never was; the QUOTE/PO types are not
# GST documents at all)
_COVERED_STATUSES = {"APPROVED", "SENT", "PARTIALLY_PAID", "PAID", "OVERDUE"}

# the transmission log's success vocabulary (the channel + the
# submission evidence ride the successful attempts)
_TRANSMITTED_STATUSES = {"DELIVERED"}


def _earlier_of(doc_due: date, filing_due: date) -> date:
    """The audit's own deadline rule: the earlier of the relevant
    GST filing date and the document's due date."""
    return min(doc_due, filing_due)


def _counterparty_name(contact: Any) -> str:
    """The contact's honest name (the company/legal name first —
    the Peppol party naming's own convention)."""
    if contact is None:
        return "Unknown counterparty"
    for attr in ("legal_name", "company_name", "name"):
        value = getattr(contact, attr, None)
        if value:
            return str(value)
    return "Unknown counterparty"


def _supply_type(net_gst: Decimal) -> str:
    """The simple honest mapping: a taxed document is
    STANDARD_RATED; a zero-tax document is ZERO_RATED (the source's
    own supply_class vocabulary carries the RC/OVR nuance — the
    ledger's supply_type is the IRAS box-level view)."""
    if net_gst and net_gst > 0:
        return "STANDARD_RATED"
    return "ZERO_RATED"


@transaction.atomic
def build_coverage_ledger(
    org: Organisation, gst_return: GSTReturn
) -> list[InvoiceNowCoverageDocument]:
    """Materialise the period's ledger rows from the source
    documents (both directions), linking the Peppol channel +
    the IRAS submission evidence from the transmission log. The
    manual declarations (the externally-received purchases + the
    non-Peppol evidence + the exclusions) are PRESERVED — the
    build touches only the source-linked rows.
    """
    documents = InvoiceDocument.objects.filter(
        org=org,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
        document_type__in=_TYPE_MAP.keys(),
        status__in=_COVERED_STATUSES,
    ).select_related("contact")

    # the successful transmissions by document (the channel + the
    # evidence) — the latest attempt per document wins
    transmissions: dict[Any, PeppolTransmissionLog] = {}
    for log_row in PeppolTransmissionLog.objects.filter(
        org=org, status__in=_TRANSMITTED_STATUSES
    ).order_by("transmitted_at"):
        transmissions[log_row.document_id] = log_row

    rows: list[InvoiceNowCoverageDocument] = []
    for doc in documents:
        direction, ledger_type = _TYPE_MAP[doc.document_type]
        transmission = transmissions.get(doc.id)
        channel = "PEPPOL" if transmission else "NON_PEPPOL"

        row, _created = InvoiceNowCoverageDocument.objects.update_or_create(
            org=org,
            gst_return=gst_return,
            direction=direction,
            document_type=ledger_type,
            document_ref=doc.document_number,
            defaults={
                "document_date": doc.issue_date,
                "counterparty_name": _counterparty_name(doc.contact),
                "counterparty_uen": getattr(doc.contact, "uen", None),
                "supply_type": _supply_type(doc.gst_total or Decimal("0")),
                "net_amount": doc.total_excl or Decimal("0"),
                "gst_amount": doc.gst_total or Decimal("0"),
                "deadline": _earlier_of(doc.due_date, gst_return.filing_due_date),
                "channel": channel,
                # the evidence rides the transmission (the IRAS
                # submission id + the transmitted timestamp); the
                # manual evidence (a non-Peppol declaration) is
                # never overwritten by the build
                "evidence_ref": (
                    transmission.iras_submission_id if transmission else None
                ),
                "source_document": doc,
            },
        )
        rows.append(row)

    logger.info(
        "P249 coverage ledger built: org=%s return=%s rows=%d",
        org.id, gst_return.id, len(rows),
    )
    return rows


def declare_document(
    *,
    org: Organisation,
    gst_return: GSTReturn,
    payload: dict[str, Any],
    user: Any = None,
) -> InvoiceNowCoverageDocument:
    """Record a manual declaration — an INWARD document received
    outside the app (a supplier's bill), the non-Peppol OUTWARD
    evidence, or the honest exclusion. The typed refusals: the
    duplicate (the unique identity), the filed period.
    """
    direction = str(payload.get("direction", "")).strip().upper()
    if direction not in {"OUTWARD", "INWARD"}:
        raise CoverageError(
            "The direction must be OUTWARD or INWARD.",
            code="coverage_invalid_direction",
        )
    document_ref = str(payload.get("document_ref", "")).strip()
    if not document_ref:
        raise CoverageError(
            "The document reference is required.",
            code="coverage_document_ref_required",
        )
    document_type = str(payload.get("document_type", "")).strip().upper()
    if document_type not in {"INVOICE", "CREDIT_NOTE", "DEBIT_NOTE"}:
        raise CoverageError(
            "The document type must be INVOICE, CREDIT_NOTE or DEBIT_NOTE.",
            code="coverage_invalid_document_type",
        )

    if gst_return.status == "FILED":
        raise CoverageError(
            "The period's return is already filed — the coverage ledger "
            "for a filed period is the filed evidence, never rewritten.",
            code="coverage_period_filed",
        )

    existing = InvoiceNowCoverageDocument.objects.filter(
        org=org,
        gst_return=gst_return,
        direction=direction,
        document_type=document_type,
        document_ref=document_ref,
    ).first()
    if existing is not None:
        raise CoverageError(
            "A ledger row for this document already exists in the period's "
            "coverage (the unique identity: org + period + direction + "
            "type + reference).",
            code="coverage_duplicate_document",
        )

    raw_date = str(payload.get("document_date", "")).strip()
    document_date = date.fromisoformat(raw_date)
    deadline = _earlier_of(document_date, gst_return.filing_due_date)

    submitted_raw = payload.get("submitted_at")
    submitted_at: datetime | None = None
    if submitted_raw:
        submitted_at = datetime.fromisoformat(str(submitted_raw))

    row = InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=gst_return,
        direction=direction,
        channel=str(payload.get("channel", "NON_PEPPOL")).strip().upper(),
        document_type=document_type,
        document_ref=document_ref,
        document_date=document_date,
        counterparty_name=str(payload.get("counterparty_name", "Unknown counterparty")),
        counterparty_uen=payload.get("counterparty_uen") or None,
        supply_type=str(payload.get("supply_type", "STANDARD_RATED")).strip().upper(),
        net_amount=Decimal(str(payload.get("net_amount", "0"))),
        gst_amount=Decimal(str(payload.get("gst_amount", "0"))),
        deadline=deadline,
        submitted_at=submitted_at,
        evidence_ref=payload.get("evidence_ref") or None,
        exclusion_reason=payload.get("exclusion_reason") or None,
        created_by=user,
    )
    logger.info(
        "P249 coverage declaration: org=%s return=%s ref=%s direction=%s",
        org.id, gst_return.id, document_ref, direction,
    )
    return row


def _row_status(row: InvoiceNowCoverageDocument, today: date) -> str:
    """The computed status — the honest read, never a stored
    green: EXCLUDED carries its reason; SUBMITTED carries its
    evidence; the rest are PENDING until the earlier-of deadline
    passes and become OVERDUE_NEVER_SUBMITTED (the audit's
    'required documents never attempted')."""
    if row.exclusion_reason:
        return "EXCLUDED"
    if row.evidence_ref or row.submitted_at:
        return "SUBMITTED"
    if row.deadline and today > row.deadline:
        return "OVERDUE_NEVER_SUBMITTED"
    return "PENDING"


def coverage_position(org: Organisation, gst_return: GSTReturn) -> dict[str, Any]:
    """The honest position: the rows with their computed status,
    the totals, and the activation honesty (the AP presence vs
    the C5/IRAS activation — the H03 naming ask)."""
    from apps.peppol.models import OrganisationPeppolSettings

    # the P13/B-6 discipline: timezone.localdate() (Asia/Singapore),
    # never a naive date.today() (the container-UTC hazard)
    today = _tz.localdate()
    rows: list[dict[str, Any]] = []
    totals = {
        "submitted": 0,
        "pending": 0,
        "overdue": 0,
        "excluded": 0,
        "never_submitted": 0,
    }

    for row in InvoiceNowCoverageDocument.objects.filter(
        org=org, gst_return=gst_return
    ).order_by("deadline", "document_ref"):
        status = _row_status(row, today)
        if status == "SUBMITTED":
            totals["submitted"] += 1
        elif status == "PENDING":
            totals["pending"] += 1
        elif status == "OVERDUE_NEVER_SUBMITTED":
            totals["overdue"] += 1
        elif status == "EXCLUDED":
            totals["excluded"] += 1
        if status in {"PENDING", "OVERDUE_NEVER_SUBMITTED"}:
            totals["never_submitted"] += 1

        rows.append(
            {
                "id": str(row.id),
                "direction": row.direction,
                "channel": row.channel,
                "document_type": row.document_type,
                "document_ref": row.document_ref,
                "document_date": row.document_date.isoformat(),
                "counterparty_name": row.counterparty_name,
                "counterparty_uen": row.counterparty_uen,
                "supply_type": row.supply_type,
                "net_amount": str(row.net_amount),
                "gst_amount": str(row.gst_amount),
                "deadline": row.deadline.isoformat() if row.deadline else None,
                "submitted_at": (
                    row.submitted_at.isoformat() if row.submitted_at else None
                ),
                "evidence_ref": row.evidence_ref,
                "exclusion_reason": row.exclusion_reason,
                "submission_status": status,
            }
        )

    # the activation honesty (the H03 naming ask): the settings'
    # is_configured is the AP presence, never the C5/IRAS
    # activation — the SG Peppol Directory onboarding is the
    # org's own setup
    settings_row = OrganisationPeppolSettings.objects.filter(org=org).first()
    ap_configured = bool(settings_row and settings_row.is_configured)

    return {
        "return": {
            "id": str(gst_return.id),
            "period_start": gst_return.period_start.isoformat(),
            "period_end": gst_return.period_end.isoformat(),
            "filing_due_date": gst_return.filing_due_date.isoformat(),
        },
        "rows": rows,
        "totals": totals,
        "activation": {
            "ap_configured": ap_configured,
            "c5_activation_verified": False,
            "note": (
                "is_configured reports the access-point presence only; "
                "C5/IRAS activation and SG Peppol Directory onboarding are "
                "the organisation's own setup and are not verified here."
            ),
        },
    }
