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
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

from django.db import IntegrityError, connection, transaction
from django.utils import timezone as _tz

from apps.core.models import GSTReturn, InvoiceDocument, Organisation
from apps.peppol.models import InvoiceNowCoverageDocument, PeppolTransmissionLog

if TYPE_CHECKING:
    from uuid import UUID

logger = logging.getLogger(__name__)

# P275 Wave A (the two-way model's BUILD side, schema rung v1.2.91):
# the build version stamp — re-aimed with every schema rung (the
# version-drift disclosure: "materialised at vX, the schema is vY").
SCHEMA_BUILD_VERSION = "1.2.97"


def _norm_digest_value(value: Any) -> str:
    """The digest's normalisation: Decimals quantised to 4 places (the
    NUMERIC(19,4) contract), dates/datetimes ISO, None -> the empty
    string, text stripped (the writer's own cleaning)."""
    from decimal import Decimal, InvalidOperation

    if value is None:
        return ""
    if isinstance(value, Decimal):
        from decimal import ROUND_HALF_UP

        return str(value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    text = str(value).strip()
    try:
        return str(Decimal(text).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError):
        return text


def _coverage_content_checksum(
    *,
    direction: str,
    document_type: str,
    document_ref: str,
    document_date: date,
    counterparty_name: str | None,
    counterparty_uen: str | None,
    supply_type: str,
    net_amount: Any,
    gst_amount: Any,
    deadline: date,
) -> str:
    """P275 Wave A: the stable 16-hex truncated SHA-256 over the row's
    own materialised content fields — the P270 comparison basis,
    hashed. The canonical field order is the CONTRACT (never reorder);
    the attempt-dependent fields (channel/evidence_ref/exclusion_reason)
    are deliberately ABSENT (they ride the transmissions, not the
    source's content — the P270 doctrine verbatim)."""
    import hashlib

    basis = "|".join(
        _norm_digest_value(v)
        for v in (
            direction,
            document_type,
            document_ref,
            document_date,
            counterparty_name,
            counterparty_uen,
            supply_type,
            net_amount,
            gst_amount,
            deadline,
        )
    )
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]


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

# P264/A02: the channel identity comes from ANY attempt — a FAILED,
# REJECTED, PENDING or TRANSMITTING row is still a Peppol send (the
# pre-P264 shape read those documents as NON_PEPPOL, understating
# Peppol coverage and hiding failed submissions from the coverage
# read). The statutory EVIDENCE still rides DELIVERED-only
# (_TRANSMITTED_STATUSES above) — a failed attempt is a send without
# a submission reference.


def _coverage_deadline(gst_return: GSTReturn, doc_due: date | None) -> date:
    """P263 (the audits' GST-01/AUDIT-H03/GST-02(r15) statutory
    pair): the submission deadline is the earlier of the return's
    ACTUAL filing date and its FILING DUE date (the IRAS rule the
    primary guidance states). Pre-filing (no filed_at) the
    provisional deadline is the FILING DUE date — the statutory
    outer bound — never the document's own payment term (the
    pre-P263 shape stored min(doc.due_date, filing_due_date): a
    customer payment term is not an arm of the rule, and a Nov-dated
    invoice read overdue against a Jan filing deadline). The
    document-due parameter stays in the signature for the
    manual-declaration path's provenance; the ledger re-materialises
    both at the F5 compute seam AND at the filing seam (the P263
    file_return rebuild — an early filing collapses the stored
    deadlines to min(filed_at, filing_due_date) the moment the
    return files)."""
    filed = (
        # P274 (the eight reports' convergent UTC-truncation finding —
        # GST-03/LSG26-H04/R16-H05/LSG27-H06/rep7-M03/AUD-H03): the
        # SINGAPORE CIVIL DATE of the aware filing timestamp, never
        # the UTC ``.date()`` — a 2026-12-21 00:04 SGT filing
        # (2026-12-20 16:04 UTC) read the prior day, collapsing the
        # earlier-of deadline one day early and marking every
        # unsubmitted row OVERDUE on the filing day itself. The
        # ``coverage_position`` idiom's own basis (``_tz.localdate()``)
        # — ONE consistent basis for every deadline reader.
        _tz.localdate(gst_return.filed_at)
        if gst_return.filed_at is not None
        else None
    )
    if filed is not None:
        return min(filed, gst_return.filing_due_date)
    return gst_return.filing_due_date


def _earlier_of(doc_due: date | None, filing_due: date) -> date:
    """Retained for the manual-declaration path's own provenance
    reads: a NULL document due date falls back to the filing due
    date — the pre-fix shape raised ``TypeError: '<' not supported
    between 'NoneType' and 'datetime.date'`` on every NULL-due
    document (the SQL column allows it). P263: the coverage deadline
    itself no longer rides the document's payment term."""
    if doc_due is None:
        return filing_due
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


def _is_reverse_charge_line(line: Any) -> bool:
    """P330 (the 2026-12-29 audit reports' H-04 / H-03 member): the
    tax code's OWN reverse-charge identity — ``is_reverse_charge`` —
    never rate inference (the RS code carries rate > 0 and the generic
    scan read it as a STANDARD_RATED component)."""
    tax_code = getattr(line, "tax_code", None)
    return bool(getattr(tax_code, "is_reverse_charge", False))


def _eligible_net_amount(doc: Any) -> Decimal:
    """P330 (reports 2/4/5's BCRS amount row): the coverage net EXCLUDES
    the refundable BCRS deposit lines — a pass-through is never supply
    value (the P285 fix removed the deposit from the CLASSIFICATION
    scan only; the persisted ``net_amount`` kept ``doc.total_excl`` and
    an SR 1,500 invoice with a 10.00 deposit read 1,510). Deposit-free
    documents keep their total exactly (the checksum basis is stable
    for them; only the inflated rows read stale — and the rebuild
    heals)."""
    total = getattr(doc, "total_excl", None) or Decimal("0")
    lines = list(doc.lines.all()) if hasattr(doc, "lines") else []
    deposit = sum(
        (
            getattr(line, "line_amount", None) or Decimal("0")
            for line in lines
            if getattr(line, "is_bcrs_deposit", False)
        ),
        Decimal("0"),
    )
    return total - deposit


def _coverage_gst_amount(doc: Any, supply_type: str) -> Decimal:
    """P330: the coverage ledger's GST basis honours the schema's own
    doctrine — ``ck_coverage_gst_only_standard`` admits GST on the
    STANDARD_RATED and MIXED_REVIEW_REQUIRED classes only. A document
    the scan excludes (the reverse-charge bill carries its RC output
    tax on the DOCUMENT; the coverage row records the InvoiceNow
    SCOPE, never the tax) persists ``gst_amount = 0`` like every other
    OUT_OF_SCOPE row."""
    if supply_type == "OUT_OF_SCOPE":
        return Decimal("0")
    return getattr(doc, "gst_total", None) or Decimal("0")


def _component_amounts(
    doc: Any, *, lines: list[Any] | None = None
) -> dict[str, tuple[Decimal, Decimal]]:
    """P281 (report 2's LSG26-M03 FIRST fix shape): the per-family
    component sums, derived by the SAME identity-driven scan
    ``_supply_type`` dispatches on — the composition is preserved
    (a MIXED row carries its full evidence for the operator's
    resolution; the P280 marker's own disclosure basis).

    The mapping (the coverage vocabulary's own families):
    ``ZR``/``ZP``/``ME`` (or any GST-charged code at rate 0) → the
    ZERO_RATED component; the ``ES`` family → the EXEMPT component;
    ``OS``/``OP``/``NA`` → the OUT_OF_SCOPE component; a taxed code
    (rate > 0, the line's own rate SNAPSHOT) → the STANDARD_RATED
    component. The aggregate GST (positive, no SR line evidence) is
    the SR component's own evidence (the P280 doctrine — the
    composition agrees with the verdict by construction); a document
    whose lines disagree with its own totals keeps the LINE evidence
    (the scan's own truth — the invoicing family's own consistency
    guards the totals elsewhere).
    """
    components: dict[str, tuple[Decimal, Decimal]] = {}
    # P331/C2: the caller's pre-evaluated line list when it has one
    # (``_supply_type`` evaluates the line set ONCE and hands it to
    # every arm); the direct callers' contract is unchanged.
    if lines is None:
        lines = list(doc.lines.all()) if hasattr(doc, "lines") else []
    for line in lines:
        # P285/B3 (reports 4 F-H06, 6 M02): a BCRS deposit line is a
        # GST-exempt statutory pass-through (the Beverage Container
        # Recovery Scheme — the F5 engine's own exclusion at
        # calculation_service seams) — it contributes NO component
        # family, so an ordinary SR invoice with a deposit line
        # classifies STANDARD_RATED, never MIXED_REVIEW_REQUIRED.
        if getattr(line, "is_bcrs_deposit", False):
            continue
        # P330 (the 2026-12-29 audit reports' H-04): a reverse-charge
        # line is a STATUTORY exclusion — IRAS: "Invoice data for the
        # following transactions need not be submitted to IRAS: …
        # Reverse charge transactions". It contributes no component
        # family (the pre-P330 scan read the RS code's rate > 0 as a
        # STANDARD_RATED component — the false-overdue exhibit).
        if _is_reverse_charge_line(line):
            continue
        tax_code = getattr(line, "tax_code", None)
        if tax_code is None:
            continue  # a line with no code: no family evidence
        code = str(getattr(tax_code, "code", "") or "").strip().upper()
        # P264/N-07: the line's own rate SNAPSHOT wins over the
        # code's CURRENT rate (the versioned-code hazard).
        snapshot_rate = getattr(line, "tax_rate", None)
        rate = (
            snapshot_rate
            if snapshot_rate is not None
            else (getattr(tax_code, "rate", None) or Decimal("0"))
        )
        charged = bool(getattr(tax_code, "is_gst_charged", True))
        if code in {"OS", "OP", "NA"}:
            family = "OS"
        elif code in {"ZR", "ZP", "ME"}:
            family = "ZR"
        elif code in {"ES", "ES33", "ESN33", "EP"}:
            family = "ES"
        elif rate and rate > 0:
            family = "SR"
        elif charged:
            family = "ZR"
        else:
            family = "ES"
        net, gst = components.get(family, (Decimal("0"), Decimal("0")))
        components[family] = (
            net + (getattr(line, "line_amount", None) or Decimal("0")),
            gst + (getattr(line, "gst_amount", None) or Decimal("0")),
        )
    net_gst = doc.gst_total or Decimal("0")
    has_reverse_charge = any(_is_reverse_charge_line(line) for line in lines)
    if net_gst and net_gst > 0 and "SR" not in components and not has_reverse_charge:
        # the charged GST is the SR component's own evidence (P330: a
        # document carrying reverse charge is NOT — its GST is the RC
        # output tax, never a standard-rated supply)
        components["SR"] = (
            getattr(doc, "total_excl", None) or Decimal("0"), net_gst
        )
    return components


def _supply_type(doc: Any) -> str:
    """P263 (the audits' GST-02/AUDIT-H02/GST-03(r15) family): the
    DOCUMENT-level classification dispatched on the tax code's OWN
    identity — never amount/rate inference. The pre-P263 shapes
    collapsed zero-tax documents both directions: the pre-P257
    amount-only read labelled every zero-tax document ZERO_RATED
    (an exempt supply read zero-rated); the P257 line-level read
    inverted the defect — a Zero-Rated line (``is_gst_charged=True``,
    ``rate=0``) never cleared ``exempt_all`` so every pure ZR export
    read ``EXEMPT`` (the reports' live exhibit INV-00002), and OS/OP
    codes collapsed into ``EXEMPT`` beside it.

    The mapping (the DB coverage vocabulary's own four labels):
    - a taxed document (gst_total > 0) → ``STANDARD_RATED``;
    - per-line families by code identity:
      ``ZR``/``ZP``/``ME`` (or any GST-charged code at rate 0) →
      the ZERO_RATED component; the ``ES`` family
      (``ES``/``ES33``/``ESN33``/``EP``, not charged, rate 0) → the
      EXEMPT component; ``OS``/``OP`` → the OUT_OF_SCOPE component;
    - P280 (R2's LSG26-M03): the classification never invents
      certainty — 2+ distinct component families read
      ``MIXED_REVIEW_REQUIRED`` (the composition is preserved AS a
      review verdict, the operator resolves the ambiguity); ONE
      family carries its own label (the pure documents);
    - the supply_class OVR family (IMPORTED_SERVICE / IMPORTED_LVG /
      REMOTE_SERVICE / LVG) → ``ZERO_RATED`` (the IRAS
      out-of-scope-but-reported family);
    - absent evidence (zero tax, no usable line codes, no identity
      class) → ``UNKNOWN_REVIEW_REQUIRED`` — never a confident
      zero-rated assertion (the position excludes the review rows
      from the compliant/overdue denominators until resolved).
    """
    # P281 (the unification): ONE scan, both consumers — the verdict
    # derives from the same per-family component set the composition
    # preserves (the P280 doctrine unchanged: 2+ families → the
    # MIXED_REVIEW_REQUIRED marker; the aggregate GST is the SR
    # component's own evidence inside _component_amounts)
    # P331/C2: ONE evaluation of the line set, shared by the component,
    # the RC and the BCRS arms (the pre-P331 shape read it four times —
    # cache-served under the prefetch, but a second source per arm).
    lines_all = list(doc.lines.all()) if hasattr(doc, "lines") else []
    families = set(_component_amounts(doc, lines=lines_all))
    # P330: a reverse-charge line is a statutory exclusion, not a
    # component family — but it IS a distinct classification, so an RC
    # line beside another family reads MIXED_REVIEW_REQUIRED (the
    # operator resolves the composition; the P280 doctrine) while a
    # pure-RC document falls through to the OUT_OF_SCOPE arm below
    if any(_is_reverse_charge_line(line) for line in lines_all):
        families.add("RC")
    if len(families) > 1:
        return "MIXED_REVIEW_REQUIRED"
    if "SR" in families:
        return "STANDARD_RATED"
    if "ZR" in families:
        return "ZERO_RATED"
    if "ES" in families:
        return "EXEMPT"
    if "OS" in families:
        return "OUT_OF_SCOPE"
    # lines exist but none carried a tax code: absent evidence
    # (falls through to the UNKNOWN verdict below)

    # P285/B3: a deposit-only document — every line a BCRS deposit
    # pass-through, no component family at all — is the statutory
    # OUT_OF_SCOPE shape (the F5 engine's own exemption; never a
    # confident supply label, never the unknown-review marker over
    # a statutory exemption).
    if hasattr(doc, "lines"):
        lines = lines_all
        if lines and all(
            getattr(line, "is_bcrs_deposit", False) for line in lines
        ):
            return "OUT_OF_SCOPE"

    # P330 (the 2026-12-29 audit reports' H-04): a pure reverse-charge
    # document (every non-deposit line an RC line) is the statutory
    # OUT_OF_SCOPE shape — IRAS excludes reverse-charge transactions
    # from the InvoiceNow Requirement; the row carries the basis below
    # and never enters the pending/overdue denominators. An RC line
    # beside another family stays MIXED_REVIEW_REQUIRED (the operator
    # resolves — the P280 doctrine).
    if hasattr(doc, "lines"):
        lines = lines_all
        substantive = [
            line for line in lines
            if not getattr(line, "is_bcrs_deposit", False)
        ]
        if substantive and all(_is_reverse_charge_line(line) for line in substantive):
            return "OUT_OF_SCOPE"

    # the supply_class OVR quartet (the IDENTITY family — never
    # inference, never UNKNOWN)
    supply_class = getattr(doc, "supply_class", "STANDARD") or "STANDARD"
    if supply_class in {"IMPORTED_SERVICE", "IMPORTED_LVG", "REMOTE_SERVICE", "LVG"}:
        return "ZERO_RATED"

    # P280: absent evidence → the explicit unknown (never a confident
    # zero-rated assertion — the report's "use UNKNOWN_REVIEW_REQUIRED
    # for absent evidence")
    return "UNKNOWN_REVIEW_REQUIRED"


def _automatic_exclusion_reason(doc: Any) -> str | None:
    """P274 (the eight reports' convergent top finding — R1-HIGH-01 /
    GST-01 / R16-H01 / LSG27-H02 / rep7-H01 / AUD-H01): the
    statutory exclusion basis an AUTOMATIC out-of-scope row carries,
    derived from the document's own tax-code identity. The
    v1.2.88 ``ck_coverage_exclusion_has_reason`` CHECK refuses an
    OUT_OF_SCOPE row without a non-empty reason — the pre-P274 build
    supplied none, so an approved OS/OP document crashed the F5
    compute with SQLSTATE 23514 (HTTP 500 for the whole return,
    verified live by four of the eight reports). The CHECK stays
    untouched; the build states its basis. The MANUAL path's own
    operator reason is NEVER overwritten (the build never touches
    manual rows — the P264 doctrine)."""
    codes: list[str] = []
    lines = list(doc.lines.all()) if hasattr(doc, "lines") else []
    for line in lines:
        tax_code = getattr(line, "tax_code", None)
        if tax_code is None:
            continue
        code = str(getattr(tax_code, "code", "") or "").strip().upper()
        if code in {"OS", "OP", "NA"}:
            codes.append(code)
    if codes:
        seen = sorted(set(codes))
        return (
            "Out-of-scope supply — source tax code "
            f"{'/'.join(seen)} (auto-classified; no InvoiceNow "
            "submission required)"
        )
    # P330: the reverse-charge basis — IRAS's InvoiceNow Requirement
    # page: invoice data for reverse-charge transactions need not be
    # submitted (the row's own statement of the statutory exclusion)
    if any(_is_reverse_charge_line(line) for line in lines):
        return (
            "Reverse charge transaction — IRAS excludes reverse charge "
            "transactions from the InvoiceNow Requirement (invoice data "
            "need not be submitted; auto-classified)"
        )
    # no explicit code evidence (the supply_class fallback arm): the
    # generic statutory basis, still the build's own statement
    return (
        "Out-of-scope supply — auto-classified from the document's "
        "own figures; no InvoiceNow submission required"
    )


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
    # P265 (N-08, the P264 register's tax-point row): the membership
    # basis is the return's OWN computation gate —
    # COALESCE(tax_point_date, document_date), the IRAS earlier-of
    # rule (calculation_service.py:335's COALESCE; the same
    # period_basis idiom the staleness gate uses at
    # return_service.py:2240-2253). Pre-P265 this filter read
    # issue_date alone, so a payment that moved a document's tax
    # point INTO the period left it missing here while the F5 boxes
    # carried it (and the inverse arm overcounted) — the ledger must
    # mirror the return it reconciles against, never a second basis.
    from django.db.models import Q

    period_basis = Q(
        tax_point_date__gte=gst_return.period_start,
        tax_point_date__lte=gst_return.period_end,
    ) | Q(
        tax_point_date__isnull=True,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
    )
    documents = (
        InvoiceDocument.objects.filter(
            period_basis,
            org=org,
            document_type__in=_TYPE_MAP.keys(),
            status__in=_COVERED_STATUSES,
        )
        .select_related("contact")
        # P263 (the audits' PERF-01 row): the lines + their tax codes
        # ride ONE prefetch — the per-document lazy loads were an
        # N+1 family on every compute (a line + a tax-code query per
        # document inside the return's compute transaction)
        .prefetch_related("lines__tax_code")
    )

    # the successful transmissions by document (the channel + the
    # evidence) — the latest attempt per document wins.
    # P263 (the audits' PERF-01 row): the scan is SCOPED to the
    # period's own document ids (the pre-P263 shape read the org's
    # ENTIRE transmission history on every rebuild)
    period_doc_ids = list(documents.values_list("id", flat=True))
    transmissions: dict[Any, PeppolTransmissionLog] = {}
    # P264/A02: the CHANNEL identity rides ANY attempt (scoped to the
    # period's own documents — the same PERF-01 boundary)
    attempted: set[Any] = set()
    if period_doc_ids:
        attempted = set(
            PeppolTransmissionLog.objects.filter(
                org=org, document_id__in=period_doc_ids
            ).values_list("document_id", flat=True)
        )
        for log_row in PeppolTransmissionLog.objects.filter(
            org=org,
            document_id__in=period_doc_ids,
            status__in=_TRANSMITTED_STATUSES,
        ).order_by("transmitted_at"):
            transmissions[log_row.document_id] = log_row

    # the existing coverage rows in ONE read (the pre-P263 shape
    # ran a per-document lookup inside the loop — the N+1 class the
    # audits' PERF-01 row named)
    # P279: only the EFFECTIVE rows — a superseded manual row is the
    # preserved chain, never the position (the successor owns the key)
    existing_rows = {
        (row.direction, row.document_type, row.document_ref): row
        for row in InvoiceNowCoverageDocument.objects.filter(
            org=org, gst_return=gst_return, declaration_status="ACTIVE"
        )
    }

    rows: list[InvoiceNowCoverageDocument] = []
    # P275 Wave B: the batched materialisation's collectors.
    to_create: list[InvoiceNowCoverageDocument] = []
    to_update: list[InvoiceNowCoverageDocument] = []
    update_fields: set[str] = set()
    for doc in documents:
        direction, ledger_type = _TYPE_MAP[doc.document_type]
        transmission = transmissions.get(doc.id)
        # P264/A02: the channel identity comes from ANY attempt (the
        # attempted set); the statutory evidence rides the DELIVERED
        # transmission above — a FAILED attempt keeps channel PEPPOL
        # with evidence_ref None (the honest split: a send without a
        # submission reference).
        channel = "PEPPOL" if doc.id in attempted else "NON_PEPPOL"

        # P264/A04/A07+N-10 (the v1.2.88 rung's is_manual): a manual
        # declaration OWNS its identity — the build never touches a
        # manual row (the pre-P264 shape overwrote every field except
        # evidence_ref through the update_or_create defaults; the
        # P256 partial guard). The explicit column is the discriminator,
        # never source_document_id (that FK is ON DELETE SET NULL).
        existing = existing_rows.get(
            (direction, ledger_type, doc.document_number)
        )
        if existing is not None and existing.is_manual:
            logger.info(
                "P264 coverage build preserved manual declaration: "
                "org=%s return=%s ref=%s",
                org.id,
                gst_return.id,
                doc.document_number,
            )
            rows.append(existing)
            continue

        # P256 (the audits' preservation finding): a manual row that
        # already carries evidence keeps it — the build's
        # update_or_create defaults would otherwise overwrite a
        # non-null evidence_ref with None on every rebuild (the
        # c6 row). The transmission evidence only lands on rows the
        # build itself owns (the None-valued ones).
        preserved_evidence = existing.evidence_ref if existing and existing.evidence_ref else None
        evidence_ref: str | None
        # P276 Wave B (the timeliness basis): the evidence-bearing row
        # carries its timestamp too — a DELIVERED transmission's
        # transmitted_at IS the submission time (the source row's
        # submitted_at was never stamped pre-P276, so every source
        # row would have read TIMING_UNKNOWN under the new
        # vocabulary; the timestamp rides the SAME ownership doctrine
        # as the evidence itself: the build stamps only rows it owns,
        # a preserved evidence's timestamp is preserved with it).
        submitted_stamp: datetime | None = existing.submitted_at if existing else None
        if preserved_evidence is not None:
            evidence_ref = preserved_evidence
        elif transmission is not None:
            evidence_ref = transmission.iras_submission_id
            if submitted_stamp is None:
                submitted_stamp = transmission.transmitted_at
        else:
            evidence_ref = None

        # P275 Wave A: the desired field set, computed ONCE — the same
        # defaults the pre-P275 update_or_create carried, plus the
        # persisted content identity (the digest over the P270
        # comparison basis + the build version stamp).
        supply_type = _supply_type(doc)
        # P281: the component composition rides the same desired/diff
        # machinery — the per-family sums the scan already computed
        # (the manual rows never reach here — the P264/A04 guard
        # skips them above)
        components = _component_amounts(doc)
        desired = {
            "document_date": doc.issue_date,
            "counterparty_name": _counterparty_name(doc.contact),
            "counterparty_uen": getattr(doc.contact, "uen", None),
            "supply_type": supply_type,
            "net_amount": _eligible_net_amount(doc),
            "gst_amount": _coverage_gst_amount(doc, supply_type),
            "deadline": _coverage_deadline(gst_return, doc.due_date),
            "channel": channel,
            # the evidence rides the transmission (the IRAS
            # submission id + the transmitted timestamp); the
            # manual evidence (a non-Peppol declaration) is
            # never overwritten by the build (the preserved_evidence
            # branch above)
            "evidence_ref": evidence_ref,
            "submitted_at": submitted_stamp,
            # P274: the automatic OUT_OF_SCOPE row carries its
            # statutory exclusion basis — the CHECK's own demand,
            # never a fabricated blank (the OS/OP F5-500 family)
            "exclusion_reason": (
                _automatic_exclusion_reason(doc)
                if supply_type == "OUT_OF_SCOPE"
                else None
            ),
            "source_document": doc,
            "content_checksum": _coverage_content_checksum(
                direction=direction,
                document_type=ledger_type,
                document_ref=doc.document_number,
                document_date=doc.issue_date,
                counterparty_name=_counterparty_name(doc.contact),
                counterparty_uen=getattr(doc.contact, "uen", None),
                supply_type=supply_type,
                net_amount=_eligible_net_amount(doc),
                gst_amount=_coverage_gst_amount(doc, supply_type),
                deadline=_coverage_deadline(gst_return, doc.due_date),
            ),
            "build_version": SCHEMA_BUILD_VERSION,
            # P281: the composition (NULL = the family absent)
            "component_sr_net": components.get("SR", (None, None))[0],
            "component_sr_gst": components.get("SR", (None, None))[1],
            "component_zr_net": components.get("ZR", (None, None))[0],
            "component_zr_gst": components.get("ZR", (None, None))[1],
            "component_es_net": components.get("ES", (None, None))[0],
            "component_es_gst": components.get("ES", (None, None))[1],
            "component_os_net": components.get("OS", (None, None))[0],
            "component_os_gst": components.get("OS", (None, None))[1],
        }
        if existing is None:
            row = InvoiceNowCoverageDocument(
                org=org,
                gst_return=gst_return,
                direction=direction,
                document_type=ledger_type,
                document_ref=doc.document_number,
                **desired,
            )
            to_create.append(row)
            rows.append(row)
        else:
            # P275 Wave B: the per-row diff against the persisted
            # row — an UNCHANGED row issues NO write at all (the
            # checksum is the content skip test; channel/evidence/
            # exclusion ride their own comparison). The changed rows
            # collect for ONE bulk UPDATE (the write shape is
            # CONSTANT in the document count — the pre-P275 loop
            # issued one SELECT + one INSERT/UPDATE per document).
            changed: list[str] = []
            for field, value in desired.items():
                if getattr(existing, field) != value:
                    setattr(existing, field, value)
                    changed.append(field)
            if changed:
                existing.updated_at = _tz.now()
                to_update.append(existing)
                update_fields.update(changed)
                update_fields.add("updated_at")
            rows.append(existing)

    # P275 Wave B: the batched apply — ONE bulk INSERT for the new
    # rows + ONE bulk UPDATE for the changed ones. The observable
    # behavior is the loop's own (the manual-row skip + the preserved
    # evidence rode the decisions above).
    if to_create:
        InvoiceNowCoverageDocument.objects.bulk_create(to_create)
    if to_update:
        InvoiceNowCoverageDocument.objects.bulk_update(
            to_update, sorted(update_fields)
        )

    # P275 Wave C (the register's resolved deletion policy): a stale
    # SOURCE-LINKED row — its source left the period basis (voided,
    # tax-point moved, or deleted outright) — is the build's own
    # materialisation gone stale, NOT evidence: the build DELETES it
    # (the ledger mirrors the return it reconciles against). MANUAL
    # rows are never touched (the append-only doctrine). The P268
    # read keeps its between-builds disclosure role (the drift
    # window between a source change and the next rebuild is exactly
    # when extra_source_rows speaks).
    expected_doc_ids = {doc.id for doc in documents}
    InvoiceNowCoverageDocument.objects.filter(
        org=org, gst_return=gst_return, is_manual=False
    ).exclude(source_document_id__in=expected_doc_ids).delete()

    logger.info(
        "P249 coverage ledger built: org=%s return=%s rows=%d",
        org.id,
        gst_return.id,
        len(rows),
    )
    return rows


def count_unmaterialised_source_documents(org: Organisation, gst_return: GSTReturn) -> int:
    """P256 (the audits' H03 wiring row, the read-side half): the
    count of the period's covered source documents that have NO
    ledger row. The GET — a P144 read-only span — cannot write, so
    the read reports the staleness honestly instead: a period whose
    approved documents lack ledger rows is never presented as a
    clean all-clear (the ``missing_source_rows`` figure + the
    ``ledger_stale`` activation flag). The rows themselves are
    materialised by the WRITE seams (the F5 compute —
    ``generate_f5`` — and this module's build when invoked
    operationally).

    P268 (the N-08 read-side twin): the membership filter is the
    build's OWN ``period_basis`` Q idiom — ``tax_point_date`` in the
    period, OR tax-point-NULL + ``issue_date`` in the period —
    verbatim from ``build_coverage_ledger`` (the P265 doctrine: the
    read audits the SAME set the build materialises, never a second
    basis; the pre-P268 shape filtered ``issue_date`` alone, so a
    moved-out document read FALSE-STALE on a freshly-built ledger
    and a moved-in one read FALSE-CLEAN — the exact class the wave's
    RED rows pin).

    P269 (the identity arm of the same family): the membership is
    the build's OWN identity — the (direction, ledger_type, ref)
    triple of ``uq_invoicenow_coverage_document`` — never the bare
    ref. The DB enforces source-document uniqueness only per (org,
    document_type, document_number), so two documents of DIFFERENT
    types legitimately share a number; the pre-P269 read let one
    identity's row satisfy another identity's membership (the
    cross-type and cross-direction FALSE-CLEAN arms the P269 RED
    rows pin)."""
    from django.db.models import Q

    period_basis = Q(
        tax_point_date__gte=gst_return.period_start,
        tax_point_date__lte=gst_return.period_end,
    ) | Q(
        tax_point_date__isnull=True,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
    )
    # P269 (the identity arm of the P268 read family): the ledger
    # row's identity is the build's OWN (direction, ledger_type, ref)
    # triple — the ``uq_invoicenow_coverage_document`` unique
    # constraint — and the DB enforces source-document uniqueness
    # only per (org, document_type, document_number), so two
    # documents of DIFFERENT types legitimately share a number. The
    # pre-P269 membership tested the BARE ref: a built invoice's
    # ref satisfied a missing credit note's membership (the
    # cross-type false-clean) and an OUTWARD manual declaration
    # satisfied a missing INWARD purchase (the cross-direction arm).
    # The read audits the SAME identity the build materialises.
    #
    # P285/B5 (reports 4 F-M04 / 6 M04): the membership set counts
    # ACTIVE declarations only — a SUPERSEDED row no longer satisfies
    # a source document (the constructible exhibit: the re-pointed
    # correction chain leaves the mis-pointed identity with only a
    # dead row; the pre-fix read let the dead row satisfy the source
    # — the false-clean over an uncovered document).
    documents = InvoiceDocument.objects.filter(
        period_basis,
        org=org,
        document_type__in=_TYPE_MAP.keys(),
        status__in=_COVERED_STATUSES,
    ).values_list("document_type", "document_number")
    existing_identities = set(
        InvoiceNowCoverageDocument.objects.filter(
            org=org,
            gst_return=gst_return,
            declaration_status="ACTIVE",
        ).values_list(
            "direction", "document_type", "document_ref"
        )
    )
    return sum(
        1
        for doc_type, number in documents
        if (_TYPE_MAP[doc_type][0], _TYPE_MAP[doc_type][1], number)
        not in existing_identities
    )


def count_extra_source_documents(org: Organisation, gst_return: GSTReturn) -> int:
    """P268 (audit report 12's LSG23-M03, the read-side slice of the
    registered two-way reconciliation): the count of SOURCE-LINKED
    ledger rows whose source document no longer belongs to the
    build's set — the over-complete side the one-sided
    ``missing_source_rows`` read never saw (the audit: "a stale or
    over-complete ledger can read missing_source_rows=0").

    The extras, in the honest order the build itself defines:
    - a row whose source document was DELETED (the ON DELETE SET
      NULL FK fired — ``is_manual=False`` with a NULL source);
    - a row whose source document VOIDED out of
      ``_COVERED_STATUSES``;
    - a row whose source document's tax point moved the document
      OUT of the period basis (the build would not re-materialise
      it).

    The MANUAL declarations (``is_manual=True``) are never extras —
    the build preserves them BY DESIGN (the P256/P264 preservation
    doctrine); a manual row carries no source expectation. NO
    build change and NO deletion policy ride this read (the full
    reconciliation model — checksums, version stamps, batch upserts
    — stays REGISTERED; this is the honest-visibility half)."""
    from django.db.models import Q

    period_basis = Q(
        tax_point_date__gte=gst_return.period_start,
        tax_point_date__lte=gst_return.period_end,
    ) | Q(
        tax_point_date__isnull=True,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
    )
    expected_ids = set(
        InvoiceDocument.objects.filter(
            period_basis,
            org=org,
            document_type__in=_TYPE_MAP.keys(),
            status__in=_COVERED_STATUSES,
        ).values_list("id", flat=True)
    )
    rows = InvoiceNowCoverageDocument.objects.filter(
        org=org,
        gst_return=gst_return,
        is_manual=False,
    ).select_related("source_document")
    extras = 0
    for row in rows:
        source = row.source_document
        if source is None or source.id not in expected_ids:
            extras += 1
    return extras


def count_stale_source_documents(org: Organisation, gst_return: GSTReturn) -> int:
    """P270 (the content arm of the P268/P269 read family): the
    count of SOURCE-LINKED ledger rows whose materialised content no
    longer matches what the build would materialise from the source
    document's CURRENT content — the read-side content slice of the
    registered two-way reconciliation model (the build's own
    ``update_or_create`` defaults are the comparison basis; NO build
    change, NO schema rung, NO deletion policy rides this read).

    The pre-P270 silence, demonstrated live at ``755b4c71``: after
    the build, a source document's AMOUNTS edit reads
    ``missing=0 extra=0`` while the row carries the stale net/gst;
    an ISSUE-DATE edit (still inside the period basis) reads the
    same silence with the stale ``document_date``; a NUMBER edit
    answers ``missing=1`` (the new identity — the P269 read, honest)
    while the OLD source-linked row stays invisible to every read —
    the GET presented a false all-clear over drifted content, the
    exact gap the P269 registered-models baseline table named ("only
    at the IDENTITY grain, never the content grain").

    The comparison basis — the build's OWN ``update_or_create``
    defaults, recomputed from the source's current content:
    the identity triple (``direction``/``document_type`` vs
    ``_TYPE_MAP``, ``document_ref`` vs ``document_number``) and the
    stable content fields (``document_date``, ``counterparty_name``,
    ``counterparty_uen``, ``supply_type``, ``net_amount``,
    ``gst_amount``, ``deadline``). The attempt-dependent fields
    (``channel``, ``evidence_ref`` — the preserved-evidence
    doctrine) are NEVER compared: they ride the transmissions, not
    the source's content.

    The MANUAL declarations (``is_manual=True``) are never stale —
    a manual declaration OWNS its identity and its content is the
    operator's own assertion (the P256/P264 preservation doctrine).
    Rows whose source LEFT the build's set (deleted, voided,
    basis-moved) are the EXTRAS read's rows, never stale — the clean
    split: ``count_extra_source_documents`` owns the left-the-set
    side, this read owns the in-set content drift."""
    from django.db.models import Q

    period_basis = Q(
        tax_point_date__gte=gst_return.period_start,
        tax_point_date__lte=gst_return.period_end,
    ) | Q(
        tax_point_date__isnull=True,
        issue_date__gte=gst_return.period_start,
        issue_date__lte=gst_return.period_end,
    )
    # the build's own basis set — the same expected_ids idiom the
    # extras read uses (the P265/P268 doctrine: the read audits the
    # SAME set the build materialises, never a second basis)
    expected_ids = set(
        InvoiceDocument.objects.filter(
            period_basis,
            org=org,
            document_type__in=_TYPE_MAP.keys(),
            status__in=_COVERED_STATUSES,
        ).values_list("id", flat=True)
    )
    rows = (
        InvoiceNowCoverageDocument.objects.filter(
            org=org,
            gst_return=gst_return,
            is_manual=False,
            source_document__isnull=False,
        )
        # the PERF-01 N+1 discipline: the source, its contact, and
        # its lines' tax codes ride two prefetches — never a query
        # per row (the supply-type recomputation reads the lines)
        .select_related("source_document__contact")
        .prefetch_related("source_document__lines__tax_code")
    )
    stale = 0
    for row in rows:
        doc = row.source_document
        if doc is None:
            # the isnull=False filter guarantees this never fires at
            # runtime; the explicit check narrows the FK's Optional
            # type (a deleted source is the extras read's row — the
            # ON DELETE SET NULL arm the P268 read owns)
            continue
        if doc.id not in expected_ids:
            # the left-the-set rows are the extras read's rows —
            # the P268 split holds (never both, never neither)
            continue
        direction, ledger_type = _TYPE_MAP[doc.document_type]
        # P275 Wave A (the checksum fast path): the recomputed digest
        # over the SAME fields the field comparison compares — a
        # matching stored digest means the row is NOT stale with no
        # field-by-field work. A NULL or differing digest falls
        # through to the field comparison (the AUTHORITY — the
        # persisted digest is the cached basis, never a new rule;
        # the observable semantics are unchanged).
        recomputed = _coverage_content_checksum(
            direction=direction,
            document_type=ledger_type,
            document_ref=doc.document_number,
            document_date=doc.issue_date,
            counterparty_name=_counterparty_name(doc.contact),
            counterparty_uen=getattr(doc.contact, "uen", None),
            supply_type=_supply_type(doc),
            net_amount=_eligible_net_amount(doc),
            gst_amount=_coverage_gst_amount(doc, _supply_type(doc)),
            deadline=_coverage_deadline(gst_return, doc.due_date),
        )
        if (
            row.content_checksum is not None
            and row.content_checksum == recomputed
            and row.direction == direction
            and row.document_type == ledger_type
            and row.document_ref == doc.document_number
        ):
            continue  # the cached basis answers: not stale
        if (
            row.direction != direction
            or row.document_type != ledger_type
            or row.document_ref != doc.document_number
            or row.document_date != doc.issue_date
            or row.counterparty_name != _counterparty_name(doc.contact)
            or row.counterparty_uen != getattr(doc.contact, "uen", None)
            or row.supply_type != _supply_type(doc)
            or row.net_amount != (_eligible_net_amount(doc))
            or row.gst_amount != _coverage_gst_amount(doc, _supply_type(doc))
            or row.deadline != _coverage_deadline(gst_return, doc.due_date)
        ):
            stale += 1
    return stale


def declare_document(
    *,
    org: Organisation,
    gst_return: GSTReturn,
    payload: dict[str, Any],
    user: Any = None,
    supersedes: InvoiceNowCoverageDocument | None = None,
) -> InvoiceNowCoverageDocument:
    """Record a manual declaration — an INWARD document received
    outside the app (a supplier's bill), the non-Peppol OUTWARD
    evidence, or the honest exclusion. The typed refusals: the
    duplicate (the unique identity), the filed period.

    P279: ``supersedes`` carries the controlled-correction chain FK
    (the successor row's own create; the INSERT arm is free — the
    manual-evidence guard only guards UPDATE/DELETE).
    """
    direction = str(payload.get("direction", "")).strip().upper()
    if direction not in {"OUTWARD", "INWARD"}:
        raise CoverageError(
            "The direction must be OUTWARD or INWARD.",
            code="coverage_invalid_direction",
        )
    # P264/N-02: the bounded fields — the columns are bounded
    # (schema: document_ref VARCHAR(50), counterparty_name 200,
    # counterparty_uen 20, evidence_ref 100) and an over-long value
    # previously reached PostgreSQL and answered DataError → 500 (the
    # same untyped-500 class P256 closed for dates and decimals).
    def _bounded(field: str, limit: int, *, default: str | None = None) -> str | None:
        # P272 (the write seam's evidence honesty): a JSON null VALUE
        # takes the ABSENT key's semantics — never ``str(None)`` = the
        # literal string "None" (the pre-P272 coercion fabricated
        # statutory evidence (SUBMITTED over "None"), fabricated an
        # exclusion reason (EXCLUDED over "None" — the P264/A06
        # non-empty check bypassed), and keyed a row on the ref "None").
        raw_value = payload.get(field, default if default is not None else "")
        if raw_value is None:
            return None
        raw = str(raw_value).strip()
        if not raw:
            return None
        if len(raw) > limit:
            raise CoverageError(
                f"The {field} must be at most {limit} characters.",
                code=f"coverage_{field}_too_long",
            )
        return raw

    document_ref = _bounded("document_ref", 50)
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

    if gst_return.status in {"FILED", "AMENDED", "EXPIRED"}:
        # P256 (the audits' M02 row): the immutable family, not only
        # FILED — an AMENDED period's evidence and an EXPIRED
        # tombstone's rows are equally never rewritten by a manual
        # declaration.
        raise CoverageError(
            "The period's return is already filed — the coverage ledger "
            "for a filed period is the filed evidence, never rewritten.",
            code="coverage_period_filed",
        )

    # P279: only an EFFECTIVE (ACTIVE) row blocks — the partial
    # unique's own semantics (a superseded chain's key no longer
    # holds; the successor owns the identity)
    existing = InvoiceNowCoverageDocument.objects.filter(
        org=org,
        gst_return=gst_return,
        direction=direction,
        document_type=document_type,
        document_ref=document_ref,
        declaration_status="ACTIVE",
    ).first()
    if existing is not None:
        raise CoverageError(
            "A ledger row for this document already exists in the period's "
            "coverage (the unique identity: org + period + direction + "
            "type + reference).",
            code="coverage_duplicate_document",
        )

    # P256 (the audits' M02/GST-05 rows): the typed parsing family —
    # the raw ``date.fromisoformat`` / ``Decimal(str(...))`` /
    # ``datetime.fromisoformat`` calls raised untyped ValueError /
    # InvalidOperation and answered HTTP 500 on malformed input. Each
    # conversion is now a CoverageError with its own code, so the view
    # renders the house 400 envelope.
    raw_date = str(payload.get("document_date", "")).strip()
    try:
        document_date = date.fromisoformat(raw_date)
    except (TypeError, ValueError):
        raise CoverageError(
            "The document_date must be an ISO date (YYYY-MM-DD).",
            code="coverage_invalid_document_date",
        ) from None
    # P256 (the audits' period-membership ask): the declared document
    # must belong to the return's own window — a date outside the
    # period attributes the document to a return whose supplies it
    # never carried.
    if not (gst_return.period_start <= document_date <= gst_return.period_end):
        raise CoverageError(
            "The document_date is outside the return's period "
            f"({gst_return.period_start.isoformat()} to "
            f"{gst_return.period_end.isoformat()}) — a coverage "
            "declaration must belong to the period it covers.",
            code="coverage_document_outside_period",
        )
    deadline = _coverage_deadline(gst_return, document_date)

    submitted_raw = payload.get("submitted_at")
    submitted_at: datetime | None = None
    if submitted_raw:
        try:
            submitted_at = datetime.fromisoformat(str(submitted_raw))
        except (TypeError, ValueError):
            raise CoverageError(
                "The submitted_at must be an ISO datetime.",
                code="coverage_invalid_submitted_at",
            ) from None
        # P264 (the naive-submitted_at rider): USE_TZ is True — a
        # naive value is a RuntimeWarning the suite's warning
        # filter never surfaced (pytest.ini's dead filterwarnings,
        # N-09). The API contract requires the offset: a Singapore
        # operator's 10:00 is not UTC 10:00.
        if _tz.is_naive(submitted_at):
            raise CoverageError(
                "The submitted_at must carry a timezone offset "
                "(e.g. 2026-12-19T10:00:00+08:00).",
                code="coverage_submitted_at_naive",
            )

    def _amount(field: str) -> Decimal:
        raw = payload.get(field, "0")
        try:
            value = Decimal(str(raw))
        except (ArithmeticError, TypeError, ValueError):
            raise CoverageError(
                f"The {field} must be a decimal number.",
                code="coverage_invalid_amount",
            ) from None
        if not value.is_finite():
            raise CoverageError(
                f"The {field} must be a finite decimal number.",
                code="coverage_invalid_amount",
            )
        # P274 (R1-MED-03): the NUMERIC(19,4) column's own contract —
        # an oversized or over-precise value reached PostgreSQL and
        # answered DataError → HTTP 500 (the create's except clause
        # catches IntegrityError only). The typed refusal keeps the
        # 400 envelope family.
        if abs(value) >= Decimal("1000000000000000"):
            raise CoverageError(
                f"The {field} must be less than 10^15 (the ledger's own "
                "NUMERIC(19,4) magnitude bound).",
                code="coverage_invalid_amount",
            )
        exponent = value.as_tuple().exponent
        if isinstance(exponent, int) and -exponent > 4:
            raise CoverageError(
                f"The {field} must carry at most 4 decimal places (the "
                "ledger's own NUMERIC(19,4) precision).",
                code="coverage_invalid_amount",
            )
        return value

    net_amount = _amount("net_amount")
    gst_amount = _amount("gst_amount")

    channel = str(payload.get("channel", "NON_PEPPOL")).strip().upper()
    # P263 (the audits' API-01 row): the ledger's own vocabulary is
    # the DB CHECK's — PEPPOL/NON_PEPPOL. The pre-P263 service also
    # accepted OTHER (which the DB CHECK refuses at INSERT: the
    # 500-class crash on an otherwise-valid declaration).
    if channel not in {"PEPPOL", "NON_PEPPOL"}:
        raise CoverageError(
            "The channel must be PEPPOL or NON_PEPPOL (the coverage "
            "ledger's own vocabulary — an OTHER channel value was "
            "never storable).",
            code="coverage_invalid_channel",
        )
    supply_type = str(payload.get("supply_type", "STANDARD_RATED")).strip().upper()
    if supply_type not in {
        "STANDARD_RATED",
        "ZERO_RATED",
        "EXEMPT",
        "OUT_OF_SCOPE",
    }:
        raise CoverageError(
            "The supply_type must be STANDARD_RATED, ZERO_RATED, EXEMPT or OUT_OF_SCOPE.",
            code="coverage_invalid_supply_type",
        )

    # P264/A06+N-03: the invariants the schema's own table comment
    # already promises ("An exclusion without a reason never lands" —
    # nothing enforced it until now).
    exclusion_reason = _bounded("exclusion_reason", 500)
    if supply_type == "OUT_OF_SCOPE" and not exclusion_reason:
        raise CoverageError(
            "An OUT_OF_SCOPE declaration requires a non-empty "
            "exclusion_reason.",
            code="coverage_exclusion_reason_required",
        )

    # P264/A06: only a standard-rated supply carries GST.
    if supply_type != "STANDARD_RATED" and gst_amount != Decimal("0"):
        raise CoverageError(
            "GST amount must be zero for a non-standard-rated supply.",
            code="coverage_gst_not_allowed",
        )

    # P264/A06: net and GST carry the same sign — a credit note
    # legitimately negatives BOTH; opposite signs are always an error.
    if net_amount * gst_amount < 0:
        raise CoverageError(
            "net_amount and gst_amount must carry the same sign.",
            code="coverage_amount_sign_mismatch",
        )

    # P264/A03: the pre-check above is a TOCTOU window — the unique
    # constraint protects the data; the losing concurrent request
    # must get the SAME typed refusal the pre-check answers, never an
    # IntegrityError → HTTP 500. The savepoint is mandatory: without
    # it the error poisons the enclosing ATOMIC_REQUESTS transaction
    # and every later query in the request raises
    # TransactionManagementError.
    try:
        with transaction.atomic():
            row = InvoiceNowCoverageDocument.objects.create(
                org=org,
                gst_return=gst_return,
                direction=direction,
                channel=channel,
                document_type=document_type,
                document_ref=document_ref,
                document_date=document_date,
                supersedes_declaration=supersedes,
                counterparty_name=(
                    _bounded("counterparty_name", 200) or "Unknown counterparty"
                ),
                counterparty_uen=_bounded("counterparty_uen", 20),
                supply_type=supply_type,
                net_amount=net_amount,
                gst_amount=gst_amount,
                deadline=deadline,
                submitted_at=submitted_at,
                evidence_ref=_bounded("evidence_ref", 100),
                exclusion_reason=exclusion_reason,
                created_by=user,
                # P264 (the v1.2.88 rung's provenance stamp): the
                # manual path's OWN marker — the build never sets it,
                # and the coverage_guard_manual_evidence trigger
                # makes the row's UPDATE/DELETE refuse at the DB
                # (append-only evidence).
                is_manual=True,
                # P275 Wave A: the manual writer stamps the SAME
                # content-identity contract as the source build (the
                # digest over the P270 comparison basis + the build
                # version).
                content_checksum=_coverage_content_checksum(
                    direction=direction,
                    document_type=document_type,
                    document_ref=document_ref,
                    document_date=document_date,
                    counterparty_name=(
                        _bounded("counterparty_name", 200) or "Unknown counterparty"
                    ),
                    counterparty_uen=_bounded("counterparty_uen", 20),
                    supply_type=supply_type,
                    net_amount=net_amount,
                    gst_amount=gst_amount,
                    deadline=deadline,
                ),
                build_version=SCHEMA_BUILD_VERSION,
            )
    except IntegrityError as exc:
        diag = getattr(getattr(exc, "__cause__", None), "diag", None)
        constraint = getattr(diag, "constraint_name", None)
        if constraint == "uq_invoicenow_coverage_document":
            raise CoverageError(
                "A ledger row for this document already exists in the "
                "period's coverage (the unique identity: org + period + "
                "direction + type + reference).",
                code="coverage_duplicate_document",
            ) from exc
        # any other integrity violation is a domain rule, surfaced typed
        raise CoverageError(
            "The declaration violates a coverage-ledger integrity rule.",
            code="coverage_declaration_invalid",
        ) from exc
    logger.info(
        "P249 coverage declaration: org=%s return=%s ref=%s direction=%s",
        org.id,
        gst_return.id,
        document_ref,
        direction,
    )
    return row


def _row_status(
    row: InvoiceNowCoverageDocument,
    today: date,
    effective_deadline: date | None = None,
) -> str:
    """The computed status — the honest read, never a stored
    green: EXCLUDED carries its reason; SUBMITTED carries its
    EVIDENCE (the AP/IRAS reference — P263: a bare ``submitted_at``
    timestamp is a DECLARATION, the operator's own assertion of
    intent, never a statutory submission — the audits' H05/GST-03
    exhibit stored SUBMITTED with evidence_ref null); the rest are
    PENDING until the earlier-of deadline passes and become
    OVERDUE_NEVER_SUBMITTED (the audit's 'required documents never
    attempted').

    P274 (the stale-manual-deadline family — GST-02/R16-H05(H)/
    LSG27-H07/rep7-H03/AUD-H04): ``effective_deadline`` is the
    CALLER's projected arm — ``coverage_position`` derives a MANUAL
    row's effective deadline from the return's own earlier-of rule
    (the stored row stays immutable; the read projects). Absent, the
    row's own stored deadline stands (the source rows' arm — the
    build re-materialises them at the filing seam)."""
    deadline = effective_deadline if effective_deadline is not None else row.deadline
    if row.exclusion_reason:
        return "EXCLUDED"
    if row.evidence_ref:
        # P276 Wave B (report 7's LSG27-M04): the timeliness
        # dimensions — the evidence's PRESENCE and its TIMELINESS are
        # independent facts. No timestamp → TIMING_UNKNOWN (the honest
        # unknown, never a fabricated "now"); a timestamp on a civil
        # date past the deadline → LATE_SUBMITTED (the pre-P276 shape
        # read every evidence-bearing row SUBMITTED — the finding's
        # own exhibit). The comparison basis is the projected
        # effective deadline (the P274 doctrine) + the civil-date
        # idiom (localdate, never the UTC .date() trap). A disclosure
        # member, never a gate: the F5 filing gate reads the
        # evidence's PRESENCE (the P273 doctrine), never its
        # timeliness — IRAS assesses the penalties; the ledger
        # discloses the facts.
        if row.submitted_at is None:
            return "TIMING_UNKNOWN"
        if deadline is not None and _tz.localdate(row.submitted_at) > deadline:
            return "LATE_SUBMITTED"
        return "SUBMITTED"
    if row.submitted_at:
        return "DECLARED"
    if deadline and today > deadline:
        return "OVERDUE_NEVER_SUBMITTED"
    return "PENDING"


def supersede_declaration(
    *,
    org: Organisation,
    declaration_id: UUID,
    payload: dict[str, Any],
    user: Any = None,
    sid: str | None = None,
) -> InvoiceNowCoverageDocument:
    """P279 (report 2's LSG26-H06, the v1.2.93 rung): the manual
    declaration's CONTROLLED CORRECTION — the audited answer to the
    "no acceptable correction workflow" finding. The immutable
    original keeps its evidence (append-only, the chain survives for
    the five-year retention); the SUCCESSOR row carries the corrected
    content and points back (``supersedes_declaration_id``); the
    original only moves its terminal state (ACTIVE → SUPERSEDED,
    once — the guard trigger's one-shot carve). The audit-critical
    correction transaction: the flip, the successor and the audit row
    land ATOMICALLY — a correction that cannot be audited does not
    happen.

    The successor's fields validate through ``declare_document``'s
    OWN path (the same typed refusals, the same bounded fields — no
    second basis), so a correction can never smuggle content the
    create seam would refuse.

    P280 (the P279 register's step-up rider): the correction joins
    the deliberate statutory acts — ``require_step_up`` with the
    coverage correction's OWN scope (a fresh, sid-bound window; the
    typed ``MfaStepUpRequired`` 403 on a stale or absent one).

    P285/B4 (reports 4 F-M03 / 6 M03): the correction race. The
    original is now read INSIDE the transaction under a FOR UPDATE
    row lock (the P231 locked-read doctrine): two
    concurrent corrections of the same declaration used to both
    read ACTIVE OUTSIDE the transaction, both attempt the terminal
    flip, and the loser surfaced the guard trigger's RAISE as an
    HTTP 500 instead of the typed one-shot refusal. The row lock
    serialises the competitors — the loser re-reads SUPERSEDED under
    the lock and refuses typed. The correction's audit row also
    lands at the critical tier (the P279 doctrine): a correction
    that cannot be audited does not happen.
    """
    if user is not None:
        from apps.core.services import mfa_service

        mfa_service.require_step_up(
            user.id, scope="coverage_correction", sid=sid
        )
    reason = str(payload.get("supersession_reason", "") or "").strip()
    if not reason:
        raise CoverageError(
            "A supersession requires a non-empty reason (the "
            "accountability trail).",
            code="coverage_supersession_reason_required",
        )

    with transaction.atomic():
        # (0) P285/B4: the LOCKED read — inside the transaction, under
        # select_for_update. The pre-P285 shape read the original
        # BEFORE the transaction opened with no lock, so a concurrent
        # correction could pass every check on a row its competitor
        # had already flipped (the guard trigger's RAISE surfaced as
        # an HTTP 500, never the typed refusal). The lock serialises
        # the competitors; the loser re-reads SUPERSEDED here and
        # refuses typed below.
        try:
            original = (
                InvoiceNowCoverageDocument.objects.select_for_update()
                .get(
                    org=org, id=declaration_id
                )
            )
        except InvoiceNowCoverageDocument.DoesNotExist as exc:
            raise CoverageError(
                "The declaration was not found.",
                code="coverage_declaration_not_found",
            ) from exc
        if not original.is_manual:
            raise CoverageError(
                "Only a manual declaration can be superseded — the "
                "source-linked rows are the build's own materialisation "
                "(correct the source document, then rebuild).",
                code="coverage_not_a_manual_declaration",
            )
        if original.declaration_status == "SUPERSEDED":
            raise CoverageError(
                "The declaration is already superseded — the chain is "
                "terminal (the five-year evidence); a further correction "
                "supersedes the SUCCESSOR, never the original.",
                code="coverage_already_superseded",
            )
        if original.gst_return.status in {"FILED", "AMENDED", "EXPIRED"}:
            raise CoverageError(
                "The period's return is already filed — the coverage "
                "ledger is the filed record (correct through the "
                "amendment workflow, not the declaration seam).",
                code="coverage_filed_period",
            )
        # (1) the original's terminal flip — the guard trigger's
        # one-shot carve (the raw UPDATE rides the same transaction;
        # a refused flip rolls the whole correction back)
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE gst.invoicenow_coverage_document
                SET declaration_status = 'SUPERSEDED',
                    supersession_reason = %s,
                    superseded_at = now(),
                    superseded_by_id = %s::uuid
                WHERE id = %s::uuid
                """,
                [reason, str(user.id) if user is not None else None,
                 str(original.id)],
            )
        # (2) the successor — declare_document's OWN validation
        # (the duplicate gate now finds the original already
        # SUPERSEDED: the partial unique keys only ACTIVE rows)
        successor = declare_document(
            org=org,
            gst_return=original.gst_return,
            payload=payload,
            user=user,
            supersedes=original,
        )
        # (3) the audit-critical correction row (the VOID word —
        # the vocabulary's own; the old_data carries the original's
        # identity + content, the new_data the reason + the successor).
        # P285/B4: ``critical=True`` — the correction is a deliberate
        # statutory act; an emission that cannot land rolls the whole
        # correction back (a correction that cannot be audited does
        # not happen).
        from apps.core.models import AuditEventLog

        AuditEventLog.emit(
            user_id=user.id if user is not None else None,
            action="VOID",
            critical=True,
            entity_schema="gst",
            entity_table="invoicenow_coverage_document",
            entity_id=original.id,
            old_data={
                "operation": "COVERAGE_DECLARATION_SUPERSEDED",
                "document_ref": original.document_ref,
                "counterparty_name": original.counterparty_name,
                "net_amount": str(original.net_amount),
                "gst_amount": str(original.gst_amount),
            },
            new_data={
                "supersession_reason": reason,
                "superseded_by_id": str(user.id) if user else None,
                "successor_declaration_id": str(successor.id),
                "successor_document_ref": successor.document_ref,
            },
        )
    logger.info(
        "P279 coverage supersession: org=%s original=%s successor=%s",
        org.id, original.id, successor.id,
    )
    return successor


def submit_manual_evidence(
    *,
    org: Organisation,
    gst_return: GSTReturn,
    direction: str,
    document_type: str,
    document_ref: str,
    evidence_ref: str,
    submitted_at: datetime | None,
    user: Any = None,
) -> InvoiceNowCoverageDocument:
    """P275 Wave D (the registered UPGRADE seam's service half): a
    DECLARED manual row — declared without its evidence reference —
    gains the IRAS submission evidence exactly ONCE. The lifecycle
    completes: the row reads SUBMITTED at the position read. The
    typed refusals mirror declare_document's own family: the already-
    submitted row (the one-shot doctrine), the filed period (the
    immutable family), the non-manual row (the build owns those).

    The DB half is the v1.2.91 rung's guarded carve-out —
    gst.coverage_guard_manual_evidence permits a manual row's
    evidence_ref/submitted_at fill from NULL exactly once, every
    other column frozen (defense in depth, the allocation trigger's
    own pattern).

    P285/B5 (reports 4 F-M04 / 6 M04): the ACTIVE filter. The row
    selection used to be an unordered ``.first()`` across the WHOLE
    correction chain — a corrected declaration (original SUPERSEDED,
    successor ACTIVE) could land its evidence on the dead original,
    never the chain's live head. The selection now filters
    ``declaration_status="ACTIVE"`` and orders by creation (the
    chain's live head — at most one ACTIVE row per identity exists,
    the partial unique key's own guarantee): the evidence lands on
    the row the position read actually counts.
    """
    direction = str(direction or "").strip().upper()
    if direction not in {"OUTWARD", "INWARD"}:
        raise CoverageError(
            "The direction must be OUTWARD or INWARD.",
            code="coverage_invalid_direction",
        )
    document_type = str(document_type or "").strip().upper()
    if document_type not in {"INVOICE", "CREDIT_NOTE", "DEBIT_NOTE"}:
        raise CoverageError(
            "The document type must be INVOICE, CREDIT_NOTE or DEBIT_NOTE.",
            code="coverage_invalid_document_type",
        )
    document_ref = str(document_ref or "").strip()
    if not document_ref:
        raise CoverageError(
            "The document reference is required.",
            code="coverage_document_ref_required",
        )
    evidence_ref = str(evidence_ref or "").strip()
    if not evidence_ref:
        raise CoverageError(
            "The evidence reference is required — the upgrade is the "
            "evidence fill (an empty reference would fabricate a "
            "submission with no substance).",
            code="coverage_evidence_required",
        )
    if len(evidence_ref) > 100:
        raise CoverageError(
            "The evidence_ref must be at most 100 characters.",
            code="coverage_evidence_ref_too_long",
        )
    if submitted_at is not None and not isinstance(submitted_at, datetime):
        raise CoverageError(
            "The submitted_at must be an ISO datetime.",
            code="coverage_invalid_submitted_at",
        )
    if gst_return.status in {"FILED", "AMENDED", "EXPIRED"}:
        raise CoverageError(
            "The period's return is already filed — the coverage ledger "
            "for a filed period is the filed evidence, never rewritten.",
            code="coverage_period_filed",
        )
    # P285/B5: the chain's LIVE head — ACTIVE rows only, ordered by
    # creation (an unordered .first() across the whole chain could
    # return the dead SUPERSEDED original: the evidence landed on a
    # row no read ever counts; the partial unique key guarantees at
    # most ONE ACTIVE row per identity, the order is determinism
    # belt-and-braces)
    row = (
        InvoiceNowCoverageDocument.objects.filter(
            org=org,
            gst_return=gst_return,
            direction=direction,
            document_type=document_type,
            document_ref=document_ref,
            declaration_status="ACTIVE",
        )
        .order_by("-created_at")
        .first()
    )
    if row is None:
        raise CoverageError(
            "No coverage row carries this document in the period's "
            "coverage (the unique identity: org + period + direction + "
            "type + reference).",
            code="coverage_document_not_found",
        )
    if not row.is_manual:
        raise CoverageError(
            "The row is a source-linked materialisation — the build "
            "owns its evidence (the transmission), never an upgrade.",
            code="coverage_not_a_manual_declaration",
        )
    if row.evidence_ref:
        raise CoverageError(
            "The declaration already carries its evidence — the "
            "upgrade is one-shot (the append-only doctrine's own "
            "carve).",
            code="coverage_evidence_already_submitted",
        )
    row.evidence_ref = evidence_ref
    if submitted_at is not None:
        row.submitted_at = submitted_at
    row.save(update_fields=["evidence_ref", "submitted_at", "updated_at"])
    logger.info(
        "P275 manual evidence upgraded: org=%s return=%s ref=%s by=%s",
        org.id,
        gst_return.id,
        document_ref,
        getattr(user, "id", None),
    )
    return row


DEFAULT_ROW_LIMIT = 200
"""P330 (the 2026-12-29 audit reports' M-02): the service-level default
window for ``coverage_position`` — an omitted ``limit`` over a period
larger than this returns the first page AND the window disclosure (the
view's envelope), never an unbounded materialisation and never a silent
truncation. A period within the default answers unwindowed (the
P312/D10 byte-identical contract). Explicit limits keep the
``MAX_PAGE_LIMIT`` ceiling ``parse_limit_offset`` already enforces."""


def _status_and_effective(
    row: Any, today: date, gst_return: GSTReturn
) -> tuple[str, date | None]:
    """One row's computed (status, effective deadline) — the single
    implementation both the page rows and the totals scan read (the
    pre-P330 shape computed status inline inside the one loop)."""
    # P274 (the read-side projection, the P273 register's own
    # disposition): a MANUAL row's stored deadline is its
    # declaration-time provisional — immutable by the append-only
    # trigger, CORRECT by projection at read time. The effective
    # deadline is the return's own earlier-of arm once the return
    # has filed (an early filing collapses the automatic rows at
    # the filing seam; the manual rows' projection agrees here);
    # pre-filing it equals the stored deadline (the filing due
    # date — the P263 rule at declaration time). Source rows keep
    # their stored deadline (the build's own materialisation).
    effective = (
        _coverage_deadline(gst_return, row.deadline)
        if row.is_manual
        else row.deadline
    )
    # P280 (R2's LSG26-M03): the classification review verdict
    # pre-empts the submission status — a row whose supply class
    # is under review reads REVIEW_REQUIRED (visible, never
    # silently green, never counted overdue), and the position's
    # compliant/overdue denominators exclude it until the source
    # evidence is resolved (the rebuild re-classifies)
    if row.supply_type in {"MIXED_REVIEW_REQUIRED", "UNKNOWN_REVIEW_REQUIRED"}:
        return "REVIEW_REQUIRED", effective
    return _row_status(row, today, effective), effective


def _empty_totals() -> dict[str, int]:
    return {
        "submitted": 0,
        "declared": 0,
        "pending": 0,
        "overdue": 0,
        "excluded": 0,
        "never_submitted": 0,
        # P285/B2 (reports 2 GST-03, 4 F-H04, 6 H08): the evidenced
        # timeliness DISCLOSURE counters — LATE and TIMING_UNKNOWN
        # ride `submitted` (an evidenced submission is a submission;
        # the all-zero-totals-over-evidenced-rows exhibit was the
        # finding), and these two counters keep the honesty beside
        # it (the row badges already carry the distinction).
        "late_submitted": 0,
        "timing_unknown": 0,
        # P280 (R2's LSG26-M03): the review rows' OWN bucket — a row
        # whose classification is under review never counts toward
        # the compliant/overdue denominators until resolved
        "review_required": 0,
    }


def _count_status(totals: dict[str, int], status: str) -> None:
    """Fold ONE row's status into the totals (the P271 disjoint-bucket
    vocabulary; the P249 r5 never-ATTEMPTED doctrine)."""
    if status == "REVIEW_REQUIRED":
        totals["review_required"] += 1
        return
    if status in {"SUBMITTED", "LATE_SUBMITTED", "TIMING_UNKNOWN"}:
        # P285/B2: every EVIDENCED row counts as submitted —
        # LATE_SUBMITTED and TIMING_UNKNOWN used to fall into
        # NO bucket (two evidenced declarations read an
        # all-zero totals dict; the dialog rendered
        # "SUBMITTED 0" over them). The additive disclosure
        # counters keep the timeliness honesty beside it.
        totals["submitted"] += 1
        if status == "LATE_SUBMITTED":
            totals["late_submitted"] += 1
        elif status == "TIMING_UNKNOWN":
            totals["timing_unknown"] += 1
    elif status == "DECLARED":
        # P271 (the totals-grain arm of the P249→P270 read
        # family): a submitted_at WITHOUT evidence_ref — the
        # operator's own assertion of intent — has its OWN bucket
        # (the all-zero-totals exhibit); never_submitted keeps the
        # P249 r5 never-ATTEMPTED doctrine (PENDING + OVERDUE only —
        # a declaration IS an attempt assertion).
        totals["declared"] += 1
    elif status == "PENDING":
        totals["pending"] += 1
    elif status == "OVERDUE_NEVER_SUBMITTED":
        totals["overdue"] += 1
    elif status == "EXCLUDED":
        totals["excluded"] += 1
    if status in {"PENDING", "OVERDUE_NEVER_SUBMITTED"}:
        totals["never_submitted"] += 1


def coverage_position(
    org: Organisation,
    gst_return: GSTReturn,
    *,
    limit: int | None = None,
    offset: int = 0,
) -> dict[str, Any]:
    """The honest position: the rows with their computed status,
    the totals, and the activation honesty (the AP presence vs
    the C5/IRAS activation — the H03 naming ask).

    P271: the totals carry the FULL status vocabulary — the five
    DISJOINT buckets (submitted / declared / pending / overdue /
    excluded) count every row exactly once, and never_submitted
    (the P249 r5 never-ATTEMPTED doctrine: PENDING + OVERDUE)
    reports the IRAS gap figure beside them.

    P330 (the 2026-12-29 audit reports' M-02): the read is BOUNDED —
    the totals scan the period over a lightweight ``values()``
    projection (never a full ORM materialisation), and the ``rows``
    list is an SQL window (``LIMIT``/``OFFSET``) of ``limit`` rows
    (the ``DEFAULT_ROW_LIMIT`` when omitted). An omitted limit over a
    period inside the default answers unwindowed — byte-identical to
    the pre-P330 shape; over a larger period the page carries
    ``windowed``/``row_count`` so the view discloses the envelope
    (never a silent truncation)."""
    from apps.peppol.models import OrganisationPeppolSettings

    # the P13/B-6 discipline: timezone.localdate() (Asia/Singapore),
    # never a naive date.today() (the container-UTC hazard)
    today = _tz.localdate()
    totals = _empty_totals()

    # P279: only the EFFECTIVE rows — the superseded chain never
    # counts toward the position (the report's "position reads must
    # use only the effective successor")
    # P333 (Wave F1): the order is TOTAL — (deadline, document_ref) alone
    # is not unique across directions/types, so the LIMIT/OFFSET window
    # held an arbitrary order among tied rows (a row could answer on two
    # pages, or on none). direction + document_type complete the
    # ACTIVE-row identity (uq_invoicenow_coverage_document); id is the
    # belt-and-braces final key.
    effective_rows = InvoiceNowCoverageDocument.objects.filter(
        org=org, gst_return=gst_return, declaration_status="ACTIVE"
    ).order_by("deadline", "document_ref", "direction", "document_type", "id")
    row_count = effective_rows.count()
    windowed = limit is not None or row_count > DEFAULT_ROW_LIMIT
    window = limit if limit is not None else DEFAULT_ROW_LIMIT

    # the totals: the WHOLE period, over the lightweight projection
    for values in effective_rows.values(
        "supply_type", "is_manual", "deadline", "exclusion_reason",
        "evidence_ref", "submitted_at",
    ):
        status, _effective = _status_and_effective(
            SimpleNamespace(**values), today, gst_return
        )
        _count_status(totals, status)

    page_rows = (
        list(effective_rows[offset : offset + window]) if windowed
        else list(effective_rows)
    )

    rows: list[dict[str, Any]] = []
    for row in page_rows:
        status, effective = _status_and_effective(row, today, gst_return)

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
                # P281: the composition disclosure (the review row's
                # own resolution evidence — the per-family list)
                "components": [
                    {
                        "family": _family,
                        "net": str(
                            getattr(
                                row, f"component_{_family.lower()}_net"
                            )
                        ),
                        "gst": str(
                            getattr(
                                row, f"component_{_family.lower()}_gst"
                            )
                        ),
                    }
                    for _family in ("SR", "ZR", "ES", "OS")
                    if getattr(
                        row, f"component_{_family.lower()}_net"
                    ) is not None
                ],
                "net_amount": str(row.net_amount),
                "gst_amount": str(row.gst_amount),
                "deadline": row.deadline.isoformat() if row.deadline else None,
                # P274: the projected effective deadline (the manual
                # row's own provenance disclosure — the API guide
                # states the projection's rule; the stored member
                # above stays the immutable declaration-time record)
                "effective_deadline": effective.isoformat() if effective else None,
                "submitted_at": (row.submitted_at.isoformat() if row.submitted_at else None),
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
            # P273 (the filed-period pre-disclosure): the additive
            # status member — the write seam's UI arm gates the
            # declaration form on the immutable family (FILED/
            # AMENDED/EXPIRED — the family the POST refuses with
            # coverage_period_filed) BEFORE the operator types, never
            # learning the rule from the refusal at submit. The typed
            # refusal stays the backend's own guard — this disclosure
            # is additive, never a bypass.
            "status": gst_return.status,
            "period_start": gst_return.period_start.isoformat(),
            "period_end": gst_return.period_end.isoformat(),
            "filing_due_date": gst_return.filing_due_date.isoformat(),
        },
        "rows": rows,
        "totals": totals,
        # P330: the window disclosure — present exactly when the rows
        # list is (or may be) a page; the view's envelope rides it
        **(
            {"windowed": True, "row_count": row_count, "limit": window, "offset": offset}
            if windowed
            else {}
        ),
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
