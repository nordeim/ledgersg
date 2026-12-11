"""Aged receivables / payables service (P8/R-5).

Per-contact rows bucketed by days past due (current / 1-30 / 31-60 /
61-90 / 90+), mirroring the dashboard service's document-type and status
semantics so the aged totals reconcile with the dashboard's outstanding
figures on the same books.
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import UUID

from django.db.models import F, Sum
from django.db.models.functions import Coalesce

from apps.core.models import InvoiceDocument

RECEIVABLE_TYPES = ["SALES_INVOICE", "SALES_DEBIT_NOTE"]
PAYABLE_TYPES = ["PURCHASE_INVOICE"]
OUTSTANDING_STATUSES = ["APPROVED", "PARTIALLY_PAID", "OVERDUE"]

ZERO = Decimal("0.0000")

# P47/BE-P47-M1: the netting type sets (the per-document allocation
# model, on the record in the P47 plan). A credit note's unapplied
# amount nets against ITS original invoice — the related_document
# pairing every credit note has carried since P14/H-4 — so the report's
# subledger reconciles with the ledger basis (an approved CN posts
# Cr AR / Dr AP immediately, P11/C-1; before the netting, the control
# account and the subledger permanently disagreed by every approved
# CN's unapplied amount).
# P158 (audit 1's L-08): the buyer's PURCHASE_DEBIT_NOTE joins the
# payable netting set (the IRAS "Invoicing Customers" confirmation: a
# debit note is issued "to a supplier from whom credit is due" and
# "must show the same details required for credit notes") and LEAVES
# the face-value payable set — the buyer's unapplied PDN nets against
# its original bill exactly like a PCN. The SELLER's SALES_DEBIT_NOTE
# keeps its additive face-value seat in RECEIVABLE_TYPES.
RECEIVABLE_NETTING_TYPES = ["SALES_CREDIT_NOTE"]
PAYABLE_NETTING_TYPES = ["PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE"]


def _netting_map(
    org_id: UUID, netting_types: list[str], as_at: date
) -> dict[UUID | None, Decimal]:
    """Map related_document_id -> the total unapplied credit that nets
    against it: the org's non-DRAFT/non-VOID credit notes of the types,
    with unapplied (total_incl - amount_paid) > 0, issued on or before
    the as-at date (a CN issued after the statement date did not reduce
    the receivable at that date — the P9/D-1 historical bound applied to
    the netting side)."""
    netting = (
        InvoiceDocument.objects.filter(
            org_id=org_id,
            document_type__in=netting_types,
            status__in=["APPROVED", "PARTIALLY_PAID", "OVERDUE", "PAID"],
            related_document_id__isnull=False,
            issue_date__lte=as_at,
        )
        .annotate(unapplied=F("total_incl") - Coalesce(F("amount_paid"), ZERO))
        .filter(unapplied__gt=0)
        .values("related_document_id")
        .annotate(total_unapplied=Sum("unapplied"))
    )
    netting_map: dict[UUID | None, Decimal] = {
        row["related_document_id"]: row["total_unapplied"] for row in netting
    }
    return netting_map


def _bucket(days_past_due: int) -> str:
    if days_past_due <= 0:
        return "current"
    if days_past_due <= 30:
        return "d1_30"
    if days_past_due <= 60:
        return "d31_60"
    if days_past_due <= 90:
        return "d61_90"
    return "d90_plus"


BUCKETS = ["current", "d1_30", "d31_60", "d61_90", "d90_plus"]


def get_aged_report(org_id: UUID, report_type: str, as_at: date) -> dict[str, Any]:
    """Return per-contact aged rows + totals for receivables or payables.

    Semantics mirror DashboardService.query_outstanding_receivables /
    query_outstanding_payables: document type sets, APPROVED/PARTIALLY_PAID/
    OVERDUE statuses, outstanding = total_incl - amount_paid > 0, and the
    P47 netting (the shipped allocation model): each approved credit
    note's unapplied amount nets against ITS original invoice, in the
    original's own bucket, floored at 0 per invoice. Debit notes count at
    face value (the sales side); the buyer's PDN nets (P158). A credit
    note whose unapplied exceeds its original's outstanding (the
    fully-paid-original case) nets it to 0 and no lower
    — the refund-owed residual is registered (INFO-47-1).
    """
    doc_types = RECEIVABLE_TYPES if report_type == "receivables" else PAYABLE_TYPES
    netting_types = (
        RECEIVABLE_NETTING_TYPES
        if report_type == "receivables"
        else PAYABLE_NETTING_TYPES
    )
    netting = _netting_map(org_id, netting_types, as_at)

    docs = (
        InvoiceDocument.objects.filter(
            org_id=org_id,
            document_type__in=doc_types,
            status__in=OUTSTANDING_STATUSES,
        )
        .filter(amount_paid__lt=F("total_incl"))
        # P9/D-1: the statement is "as at" a date — a document issued after
        # that date did not exist for the report's reader and must not
        # appear (status/amount_paid stay current-state; the issue-date
        # bound removes the impossible history).
        .filter(issue_date__lte=as_at)
        .select_related("contact")
    )

    rows_by_contact: dict[UUID, dict[str, Any]] = {}
    for doc in docs:
        outstanding = (doc.total_incl or ZERO) - (doc.amount_paid or ZERO)
        # P47/BE-P47-M1: net the credit notes correcting THIS invoice
        # (per-document, the original's own bucket, floored at 0).
        outstanding -= netting.get(doc.id, ZERO)
        if outstanding <= 0:
            continue
        days_past_due = (as_at - doc.due_date).days
        bucket = _bucket(days_past_due)

        row = rows_by_contact.setdefault(
            doc.contact_id,
            {
                "contact_id": str(doc.contact_id),
                "contact_name": doc.contact.name,
                "document_count": 0,
                "outstanding_total": ZERO,
                **dict.fromkeys(BUCKETS, ZERO),
            },
        )
        row["document_count"] += 1
        row["outstanding_total"] += outstanding
        row[bucket] += outstanding

    results = sorted(rows_by_contact.values(), key=lambda r: r["contact_name"].lower())

    totals: dict[str, Any] = {
        "outstanding_total": ZERO,
        "document_count": 0,
        **dict.fromkeys(BUCKETS, ZERO),
    }
    for row in results:
        totals["outstanding_total"] += row["outstanding_total"]
        totals["document_count"] += row["document_count"]
        for b in BUCKETS:
            totals[b] += row[b]

    def _fmt(value: Decimal) -> str:
        return str(value.quantize(Decimal("0.0000"), rounding=ROUND_HALF_UP))

    for row in results:
        row["outstanding_total"] = _fmt(row["outstanding_total"])
        for b in BUCKETS:
            row[b] = _fmt(row[b])
    totals = {k: (_fmt(v) if k != "document_count" else v) for k, v in totals.items()}

    return {
        "type": report_type,
        "as_at": as_at.isoformat(),
        "results": results,
        "totals": totals,
    }
