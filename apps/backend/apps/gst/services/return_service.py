"""
GST Return service for LedgerSG.

Handles GST return periods and F5 form generation.

Status vocabulary (matches gst.return CHECK constraint):
    DRAFT -> COMPUTED -> REVIEWED -> FILED -> AMENDED

Field names follow the model exactly (filing_due_date, iras_confirmation,
box5_total_taxable_purchases, box6_output_tax, box7_input_tax_claimable).
"""

import hashlib
import json
import logging
from calendar import monthrange
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import UUID

from django.db import connection, models, transaction
from django.db.models.functions import Coalesce
from django.db.utils import IntegrityError
from django.utils import timezone

# P274 (the measured-journal doctrine): the settlement read's cash-
# account identification — the bank accounts' own GL accounts
from apps.core.models import BankAccount as _BankAccount
from apps.core.models import (
    GSTReturn,
    GSTSettlementAllocation,
    Organisation,
    RetainedAsset,
)
from apps.gst.services.calculation_service import GSTCalculationService
from common.exceptions import (
    DuplicateResource,
    ImmutabilityError,
    ResourceNotFound,
    ValidationError,
)

# Box fields on GSTReturn that a filer may override (H-12 allow-list).
# Derived boxes (4, 8, 18, 20) are recomputed server-side and never accepted.
# P99/A11: the four MANUAL boxes of the current IRAS F5 form's Boxes 16-21
# join the allow-list (16/17/19/21 — captured at filing with override
# evidence); the derived pair (18 = box8, 20 = box18 + box19) stays out —
# a filer-supplied derived value is refused exactly like box4/box8.
OVERRIDABLE_BOX_FIELDS = frozenset(
    {
        "box1_std_rated_supplies",
        "box2_zero_rated_supplies",
        "box3_exempt_supplies",
        "box5_total_taxable_purchases",
        "box6_output_tax",
        "box7_input_tax_claimable",
        "box9_imports_under_schemes",
        "box10_tourist_refund",
        "box11_bad_debt_relief",
        "box12_pre_reg_input_tax",
        "box13_total_revenue",
        "box14_reverse_charge_supplies",
        "box15_electronic_marketplace",
        "box16_lvg_marketplace",
        "box17_lvg_own_supply",
        "box19_deferred_import_gst",
        "box21_imports_under_scheme",
    }
)

# P179 (audit report 2's H-01, the IRAS primary-source re-verification):
# the F5 negative-box rule is Box-13-ONLY — the IRAS "Completing
# GST returns" guidance: "If a credit note or reversal results in a
# negative amount, enter a minus (-) sign before the figure. However,
# negative amounts are not allowed in Box 13 (Revenue)." The P146
# premise ("IRAS accepts no negative value box") was over-broad: it
# refused every negative VALUE box, so a valid credit-note-heavy
# period could not be filed as computed. The hard refusal narrows to
# Box 13 alone (the IRAS single exception — the same boundary the
# v1.2.51 chk_box13_nonnegative DB rung pins); every other box may
# carry a negative amount (the minus-sign allowance, with the
# credit-note evidence the override trail captures).
NON_NEGATIVE_BOX_FIELDS = frozenset({"box13_total_revenue"})

# P151 (H-02+M-02): the canonical 21-box key list, form order — the
# declaration's `boxes` and `computed_snapshot` shapes (both keyed by
# these, sorted canonically for the hash).
F5_DECLARATION_BOX_KEYS = (
    "box1_std_rated_supplies",
    "box2_zero_rated_supplies",
    "box3_exempt_supplies",
    "box4_total_supplies",
    "box5_total_taxable_purchases",
    "box6_output_tax",
    "box7_input_tax_claimable",
    "box8_net_gst",
    "box9_imports_under_schemes",
    "box10_tourist_refund",
    "box11_bad_debt_relief",
    "box12_pre_reg_input_tax",
    "box13_total_revenue",
    "box14_reverse_charge_supplies",
    "box15_electronic_marketplace",
    "box16_lvg_marketplace",
    "box17_lvg_own_supply",
    "box18_net_gst_copy",
    "box19_deferred_import_gst",
    "box20_total_tax",
    "box21_imports_under_scheme",
)

# P337 (the P336 review's L3): PostgreSQL's unique-violation SQLSTATE —
# the ONLY integrity failure the pay seam's ledger create may swallow.
_UNIQUE_VIOLATION_SQLSTATE = "23505"


def _is_unique_violation(exc: IntegrityError) -> bool:
    """P337 (L3): whether an ``IntegrityError`` is the duplicate-key
    class — the idempotent-skip signal the pay seam's ledger create
    reads.

    The SQLSTATE rides the CHAINED DB error (Django's wrapper carries
    neither ``pgcode`` nor ``sqlstate`` itself): psycopg 3 names it
    ``sqlstate`` on the cause and leaves ``pgcode`` None, older
    drivers/drivers of another family expose ``pgcode`` — both are
    read. An error that chains nothing (no DB error behind it) is
    NEVER the duplicate: fail-closed, the caller re-raises it."""
    cause = exc.__cause__
    return (
        getattr(cause, "sqlstate", None) == _UNIQUE_VIOLATION_SQLSTATE
        or getattr(cause, "pgcode", None) == _UNIQUE_VIOLATION_SQLSTATE
    )


def _next_month(year: int, month: int) -> tuple[int, int]:
    """P243: the missing-period walk's month step (January wraps)."""
    if month == 12:
        return year + 1, 1
    return year, month + 1


def _allocation_request_hash(
    *,
    allocation_type: str,
    amount: Decimal,
    payment_date: date,
    payment_reference: str,
    reverses_allocation_id: UUID | None,
) -> str:
    """P243 (v1.2.82): the idempotency PAYLOAD FINGERPRINT — the
    sha256 of the canonicalised mutable request fields. An identical
    replay answers the original row; a CHANGED payload answers the
    typed 400 ``idempotency_payload_mismatch`` (ValidationError maps
    to HTTP 400, the P252 prose alignment; the five 2026-12-18
    audit reports' M04 rows — a caller that retries with a corrected
    amount/reference must never receive the stale row's success).
    """
    import hashlib

    canonical = "|".join(
        [
            str(allocation_type),
            f"{amount:.4f}",
            payment_date.isoformat(),
            payment_reference.strip(),
            str(reverses_allocation_id) if reverses_allocation_id else "",
        ]
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _derive_igds_boxes(gst_return: GSTReturn, org_id: UUID) -> bool:
    """P201 (audits 2026-12-12_4 N-1 / _5 R5-H1 / _7 R5-H1): the ONE
    IGDS gate for the 18/20 pair — the same derivation at every seam
    (compute-initial, the P193 residual-apportionment restore, and the
    ``file_return`` statutory boundary).

    The pre-P201 shape gated the pair ONLY at the compute seams;
    ``file_return`` re-derived ``box18 = box8`` and ``box20 = 18 + 19``
    UNCONDITIONALLY — a non-IGDS org's zeroed pair re-leaked at the
    statutory boundary and the immutable FILED receipt (the
    declaration's ``boxes``) baked the IGDS section into the general
    filer's fifteen-box form (the audits' live shape: Box 18 = S$58.50
    with ``igds_section=not_applicable``).

    The arms: IGDS → the identity (18 = Box 8; 20 = 18 + 19 — a filed
    box19 override flows into Box 20, the P99/A11 contract); non-IGDS →
    the all-zero blank the DB CHECKs accept (chk_box18_net /
    chk_box20_total hold: 0 = 0 + 0). Returns the org's
    ``igds_approved`` flag so the caller can refuse the degenerate
    residual (a non-IGDS row carrying a box19 the CHECKs would then
    reject with an IntegrityError) with a typed ValidationError instead.
    """
    igds_approved = (
        Organisation.objects.filter(id=org_id).values_list("igds_approved", flat=True).first()
        or False
    )
    if igds_approved:
        gst_return.box18_net_gst_copy = gst_return.box8_net_gst
        gst_return.box20_total_tax = (
            gst_return.box18_net_gst_copy + gst_return.box19_deferred_import_gst
        )
    else:
        gst_return.box18_net_gst_copy = Decimal("0.0000")
        gst_return.box20_total_tax = Decimal("0.0000")
    return igds_approved


def _refuse_overlapping_filed_p193(org_id: UUID, gst_return: GSTReturn) -> None:
    """P193 (report 1's H-1 / report 2's H-02): the double-declaration
    gate shared by generate_f5 and file_return — an F5 whose window
    overlaps an already-FILED/AMENDED sibling of the same org refuses
    the typed 409 ``overlapping_filed_period`` naming the filed record.

    P201 (audits 2026-12-12_6 LSG-M-02 / _3 N-5): the sibling set
    extends ACROSS TYPES — a FILED/AMENDED **F8** covers its segment
    too (the final return declares the deregistration window's
    supplies; the statutory record never mutates), so an F5 over it
    double-declares exactly like an F5-vs-F5 overlap. The pre-P201
    shape scoped the predicate to F5 siblings only (the "F8s are
    their own type" doctrine missed the FILED-F8 side) — the P196
    control filed an F5 over a FILED F8 cleanly. F7s stay exempt
    (the amendment contract — the P153 file-trail doctrine), and a
    LIVE (DRAFT/COMPUTED/REVIEWED) F8 is the re-derivation's
    jurisdiction (the P196 doctrine), never this gate's."""
    if gst_return.return_type != "F5":
        return
    from django.db.models import Q

    overlapping = (
        GSTReturn.objects.filter(
            (
                Q(return_type="F5") & Q(status__in=("FILED", "AMENDED"))
                | (Q(return_type="F8") & Q(status__in=("FILED", "AMENDED")))
            ),
            org_id=org_id,
            period_start__lte=gst_return.period_end,
            period_end__gte=gst_return.period_start,
        )
        .exclude(id=gst_return.id)
        .order_by("period_start")
        .first()
    )
    if overlapping is not None:
        raise DuplicateResource(
            f"This return's window ({gst_return.period_start} to "
            f"{gst_return.period_end}) overlaps the FILED "
            f"{overlapping.return_type} covering "
            f"{overlapping.period_start} to {overlapping.period_end} — "
            "the same supplies are already declared in a filed return; "
            "re-computing or filing here would double-declare them. One "
            "accounting-period pattern per registrant.",
            code="overlapping_filed_period",
            details={
                "filed_return_id": str(overlapping.id),
                "filed_period_start": overlapping.period_start.isoformat(),
                "filed_period_end": overlapping.period_end.isoformat(),
                "filed_status": overlapping.status,
            },
        )


def _f7_request_date_expired(gst_return: GSTReturn) -> bool:
    """P333 (Wave E2): the ONE F7 request-expiry predicate, shared by the
    file, compute and review seams (the pre-P333 shape carried the date
    logic inline at two file_seam sites only — an F7 past its
    ``filing_due_date`` could still be computed and reviewed, and the
    operator met the refusal only at the file seam). IRAS deletes an F7
    request not submitted within 14 days: filing ON the due date is
    inside the window, the day after is not. F5/F8 statutory due dates
    are NOT request expiries (a late F5 files with its late evidence)."""
    return gst_return.return_type == "F7" and timezone.localdate() > gst_return.filing_due_date


def _refuse_expired_f7_request(gst_return: GSTReturn) -> None:
    """The typed refusal riding ``_f7_request_date_expired`` — the same
    code (``f7_request_expired``) and remedy copy at every seam."""
    if not _f7_request_date_expired(gst_return):
        return
    raise ValidationError(
        f"The F7 request expired on {gst_return.filing_due_date} — "
        "IRAS deletes an F7 request not submitted within 14 days "
        "of the request. Request a fresh F7 for the period (the "
        "expired request is retired and a successor with a new "
        "window mints — the P232 retirement), or record the "
        "IRAS officer's extended deadline first "
        "(POST /api/v1/{org_id}/gst/returns/{id}/"
        "extend-f7-deadline/ — the extension seam's own "
        "evidence trail).",
        code="f7_request_expired",
    )


def _filed_at_iso(source_row: GSTReturn) -> str | None:
    """P163: the Optional filed_at's narrow — a None stays None (the
    amendment path's passthrough), a real timestamp renders ISO."""
    filed_at = getattr(source_row, "filed_at", None)
    return filed_at.isoformat() if filed_at is not None else None


def _box_is_negative(gst_return: GSTReturn, field: str) -> bool:
    """P163 (the typing slice): the Optional-Decimal box narrow — the
    None boxes pass (not negative); only a real negative Decimal flags."""
    box_value = getattr(gst_return, field, None)
    return isinstance(box_value, Decimal) and box_value < 0


def _validate_override_box_value(box_name: str, value: object) -> Decimal:
    """P319/A (r3's M-01, the full segregation shape): the SHARED
    per-box tender validation — the same gates the file-time override
    lane carries (the H-12 allow-list, the Decimal parse with the
    plain-value message, the finite gate, the Box-13 IRAS single
    exception), lifted out so the review seam's own figures write
    (the store-overrides-pre-review leg) validates identically. The
    caller applies the returned Decimal."""
    if box_name not in OVERRIDABLE_BOX_FIELDS:
        raise ValidationError(
            f"Invalid box name '{box_name}'. Only F5 box fields may be overridden."
        )
    try:
        box_value = Decimal(str(value))
    except (TypeError, ValueError, ArithmeticError) as exc:
        # P206 (audit 2026-12-13 report 2's R9-L7): the plain value
        # (never the Python repr — the ``Decimal('-5')`` noise the
        # audit caught in the operator-facing message).
        raise ValidationError(f"Invalid value for '{box_name}': {value!s}") from exc
    # P16/BE-M2: NaN/Infinity parse cleanly out of Decimal() and
    # PostgreSQL numeric accepts both — without this gate a
    # non-finite value could reach the statutory record.
    if not box_value.is_finite():
        raise ValidationError(
            f"Invalid value for '{box_name}': {value!s} — "
            "box values must be finite numbers"
        )
    # P323 (the wave's own A row — the P274 class on the box lanes,
    # live-verified before the fix: box1="1e15" rode these gates and
    # answered DataError → HTTP 500; box1="1.00001" SILENTLY ROUNDED
    # at the write while the response + the notes' delta trail echoed
    # the un-rounded figure — the certified-vs-stored divergence, and
    # the divergence derived a filing loop the re-review could never
    # close). The two bounds every one of the 21 box columns carries
    # (NUMERIC(19,4): 15 integer digits + 4 decimal places), the same
    # as-tuple arithmetic the coverage service's _amount gate uses —
    # the at-bound value 999999999999999.9999 stays legal.
    if abs(box_value) >= Decimal("1000000000000000"):
        raise ValidationError(
            f"Invalid value for '{box_name}': {value!s} — "
            "box values must be less than 10^15 (the column's own "
            "NUMERIC(19,4) magnitude bound)."
        )
    exponent = box_value.as_tuple().exponent
    if isinstance(exponent, int) and -exponent > 4:
        raise ValidationError(
            f"Invalid value for '{box_name}': {value!s} — "
            "box values carry at most 4 decimal places (the column's "
            "own NUMERIC(19,4) precision bound)."
        )
    # P146 (F-04) + P179 (audit report 2's H-01): a negative tender on
    # BOX 13 is refused at ENTRY — the IRAS single exception.
    if box_value < 0 and box_name in NON_NEGATIVE_BOX_FIELDS:
        raise ValidationError(
            f"Invalid value for '{box_name}': {value!s} — "
            "IRAS does not allow negative amounts in Box 13 "
            "(Revenue); enter a minus sign only where the "
            "figure is genuinely negative elsewhere.",
            code="negative_box_value",
        )
    return box_value


def _declaration_value(box_value: Decimal | None) -> str | None:
    """The declaration's canonical value form: the exact 4dp string —
    the hash's input must be deterministic (never Decimal's repr
    quirks)."""
    # P163 (the typing slice): the Optional in/out contract — the
    # None passthrough is the amendment path's honest shape.
    return str(box_value) if box_value is not None else None


def _sr_rate_at(org_id: UUID, as_of: date) -> Decimal:
    """P319/E2 (r3's I-03): the standard-rate in force for the org at
    the given tax point — derived from the SR tax code the platform
    itself seeds (the effective-dated rate history: org-scoped rows
    win over system rows; the seeded rows are the source of truth).
    The 9% literal remains only the no-code-in-force fallback (an
    org with no SR row still computes the statutory default)."""
    from apps.gst.services.tax_code_service import TaxCodeService

    sr = TaxCodeService.get_tax_code_by_code(org_id, "SR", as_of=as_of)
    if sr is not None and sr.rate is not None:
        return sr.rate
    return Decimal("0.09")


def _one_calendar_month_later(d: date) -> date:
    """P195 (report 2's M-07): one calendar month after ``d``, the day
    preserved, clamped to the target month's length (30 Apr → 30 May;
    31 Jan → 28 Feb; 14 Nov → 14 Dec).

    The IRAS F8 rule is "within one month from the end of the
    prescribed accounting period stated on the return" — the F8's
    period end is the deregistration date, which can be mid-month,
    and IRAS's own liquidation example maps 14 Nov to 14 Dec (not the
    following month's end). The F5's month-end convention stays the
    F5's: its periods are calendar-aligned so the two readings
    coincide there."""
    year, month = d.year, d.month + 1
    if month > 12:
        month, year = 1, year + 1
    day = min(d.day, monthrange(year, month)[1])
    return date(year, month, day)


def _outstanding_f5s(org_id: UUID, dereg_date: date) -> list[GSTReturn]:
    """P195 (report 2's M-07): the org's UNFILED F5s whose periods
    fall inside the registration's life (DRAFT/COMPUTED/REVIEWED with
    period_end <= the deregistration date) — the statutory business
    that must be filed before the final return completes the record
    (IRAS Cancelling GST Registration: "File all outstanding GST
    returns"). A future-dated DRAFT beyond the deregistration date is
    NOT outstanding for the F8's purposes — the bound excludes it."""
    return list(
        GSTReturn.objects.filter(
            org_id=org_id,
            return_type="F5",
            status__in=("DRAFT", "COMPUTED", "REVIEWED"),
            period_end__lte=dereg_date,
        ).order_by("period_end")
    )


def _rederive_f8_segment_if_stale(org_id: UUID, filed_f5: GSTReturn) -> None:
    """P196 (the P195-registered edge): the F8's segment follows the
    FILED record — a post-creation F5 filing inside a live F8's window
    re-derives the F8's period_start with the SAME bounded formula the
    creation used.

    Runs INSIDE the F5's ``file_return`` transaction, after the F5's
    own gates passed and its FILED transition saved. The F8 row is
    locked (``select_for_update`` — lock order: the F5 first (the
    filing row), the F8 second; the F8's own filing locks only the
    F8, so no cycle). The match: a DRAFT/COMPUTED/REVIEWED F8 whose
    segment window contains the filed F5's ``period_end`` (the
    bounded-set doctrine caps the F5's own period_end at the
    deregistration date, which IS the F8's period_end).

    The shape: ``period_start = filed_f5.period_end + 1 day``; the
    degenerate tail (the newly-filed F5 ends ON the deregistration
    date — the whole remaining segment covered) reuses the F5's own
    ``period_start``, the creation clamp mirrored exactly. A REVIEWED
    F8 re-enters COMPUTED with the reviewer stamps cleared in the SAME
    single save (the M-10 doctrine — "the review stamps die with the
    mutation that invalidated them"; one UPDATE, one evidence row).
    FILED/AMENDED F8s are NEVER touched — the statutory record never
    mutates. The notes land the timestamped evidence line;
    ``trg_audit_gst_return`` lands the UPDATE row (never a silent
    write)."""
    live_f8s = list(
        GSTReturn.objects.select_for_update()
        .filter(
            org_id=org_id,
            return_type="F8",
            status__in=("DRAFT", "COMPUTED", "REVIEWED"),
            period_start__lte=filed_f5.period_end,
            period_end__gte=filed_f5.period_end,
        )
        .order_by("period_start")
    )
    for f8 in live_f8s:
        new_start = filed_f5.period_end + timedelta(days=1)
        if new_start >= f8.period_end:
            # the degenerate tail — the creation clamp mirrored: the
            # newly-filed F5 IS the bounded set's latest row, so its
            # own period_start is the clamp the creation formula reads.
            # P233/Z2b: the >= (was >) — an F5 ending dereg − 1 day
            # derives new_start == f8.period_end (a one-day segment
            # chk_return_dates refuses); the pre-P233 shape saved the
            # degenerate pair and the F5's OWN filing transaction died
            # as an unhandled 500. The clamp reuses the F5's start;
            # when that equals the F8's current start the boundary
            # continue below skips the save entirely (no mutation, no
            # crash — the honest no-op).
            new_start = filed_f5.period_start
        if new_start == f8.period_start:
            continue  # the boundary: the F5 ends at the segment's eve

        timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
        evidence_line = (
            f"[{timestamp}] F8 segment re-derived after the F5 filing "
            f"{filed_f5.period_start} → {filed_f5.period_end} (IRAS ack on "
            f"file): the registration segment {new_start} → "
            f"{f8.period_end} — the final return covers only the tail "
            "after the last FILED record."
        )
        # the M-10 doctrine inline (one save, one evidence row): a
        # REVIEWED F8's certified window just changed — the stamps die
        # with the window they certified
        if f8.status == "REVIEWED":
            f8.status = "COMPUTED"
            f8.reviewed_at = None
            f8.reviewed_by_id = None
        f8.period_start = new_start
        f8.notes = f"{f8.notes}\n{evidence_line}" if f8.notes else evidence_line
        f8.save(
            update_fields=[
                "period_start",
                "notes",
                "status",
                "reviewed_at",
                "reviewed_by_id",
                "updated_at",
            ]
        )


# Allowed transitions per the DB CHECK set (H-14).
# P145 (audit 1's H-02): DRAFT dropped — a never-computed return
# must not be fileable (the all-zeros shell class); the FILED
# transition requires figures that were actually computed.
FILEABLE_STATUSES = frozenset({"COMPUTED", "REVIEWED"})


def _org_can_file_count(org_id: UUID) -> int:
    """P154 (audit 1's M-07): the org's accepted members whose role
    carries ``can_file_gst`` — the segregation gate's census (the
    P150 ``_holds_privileged_role`` query shape, org-scoped)."""
    from apps.core.models import UserOrganisation

    return UserOrganisation.objects.filter(
        org_id=org_id,
        accepted_at__isnull=False,
        role__can_file_gst=True,
    ).count()


# ---------------------------------------------------------------------------
# P189 (audit 2's M-08): the F8 final-return checklist — the READ
# surface, assembled from the return's own declaration + the
# schedule. Five items, each {item, done, detail}; the block carries
# never_blocks_filing: True (the reg-28/P111 disclosure doctrine: the
# checklist is the operator's pre-flight view, NEVER a gate — the
# F8's filing path is untouched).
# ---------------------------------------------------------------------------

FINAL_RETURN_CHECKLIST_ITEMS = (
    "schedule_entered",
    "total_declared",
    "omv_threshold_tested",
    "going_concern_declared",
    "box1_box6_routed",
)


def build_final_return_checklist(gst_return: GSTReturn) -> dict[str, Any]:
    """Assemble the five checklist rows for an F8 (None for every
    other return type — the F8-only read surface). One schedule
    query; the declared total rides the declaration when present,
    else the claimed-or-acquired conjunct sum (P195/H-06)."""
    if gst_return.return_type != "F8":
        return {"items": [], "never_blocks_filing": True}  # pragma: no cover — the F8-only seam

    schedule = list(RetainedAsset.objects.filter(return_obj_id=gst_return.id))
    # P195/H-06: the threshold class is the CONJUNCT — input-tax-claimed
    # OR acquired-as-going-concern (IRAS "Cancelling GST
    # Registration": "assets on which input tax has been claimed; and
    # any assets which were obtained by you as part of the business
    # assets transferred to you as a going concern"). The never-
    # claimed, never-acquired class stays outside (the P189
    # mixed-histories doctrine).
    threshold_sum = sum(
        (
            a.open_market_value
            for a in schedule
            if a.input_tax_claimed or a.acquired_as_going_concern
        ),
        Decimal("0"),
    )
    declaration = gst_return.retained_asset_declaration or {}
    stated_total = (
        Decimal(str(declaration.get("retained_assets_total_omv", "0")))
        if declaration
        else Decimal("0")
    )
    none_declared = bool(declaration.get("retained_assets_none", False))
    exception_declared = bool(declaration.get("going_concern_exception", False))
    declared_present = bool(declaration)
    # the test rides the DECLARED total when present, else the
    # claimed-or-acquired conjunct sum (P195/H-06)
    effective_total = stated_total if declared_present else threshold_sum
    # a filed F8's boxes are the evidence of the routing; a DRAFT
    # F8's zero boxes honestly read as not-yet-routed.
    # P195 (report 2's L-01-r2): the item's own name is
    # box1_box6_routed — BOTH boxes must carry figures (the pre-fix
    # shape read routed on Box 1 alone: output tax unrecorded but the
    # item claimed complete).
    box1_filed = gst_return.box1_std_rated_supplies or Decimal("0")
    box6_filed = gst_return.box6_output_tax or Decimal("0")
    routed = bool(gst_return.status in ("FILED", "AMENDED") and box1_filed > 0 and box6_filed > 0)
    # the reconciliation observation (the read surface, never a gate):
    # the filed figures beside the 9% standard-rate computation on the
    # threshold class; a divergent Box 6 is the mixed-rate/override
    # history the P14 evidence trail documents
    if routed:
        expected_std_rate = (box1_filed * Decimal("0.09")).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP
        )
        routed_detail = (
            f"the retained-asset supply carries Box 1 S${box1_filed} + "
            f"Box 6 S${box6_filed} on the FILED record — Box 6 "
        )
        if box6_filed == expected_std_rate:
            routed_detail += (
                f"matches the 9% standard-rate computation on Box 1 (S${expected_std_rate})"
            )
        else:
            routed_detail += (
                f"differs from the 9% standard-rate computation on Box 1 "
                f"(S${expected_std_rate}) — the mixed-rate history the "
                "operator's own box override with the override-reason "
                "trail documents (the P14 evidence doctrine)"
            )
    elif gst_return.status in ("FILED", "AMENDED"):
        if box1_filed > 0:
            routed_detail = (
                "Box 1 carries a routed supply but Box 6 is ZERO — the "
                "output tax is unrecorded: route the GST via Box 6 at "
                "filing (the operator's own box override with the "
                "override-reason trail)"
            )
        elif box6_filed > 0:
            routed_detail = (
                "Box 6 carries output tax but Box 1 is ZERO — the supply "
                "value is unrecorded: route the value via Box 1 at "
                "filing (the operator's own box override with the "
                "override-reason trail)"
            )
        else:
            routed_detail = (
                "route the retained-asset supply via Box 1 (value) "
                "with the GST in Box 6 at filing (the operator's own box "
                "override with the override-reason trail)"
            )
    else:
        # P238 (ADR-P238): the non-filed rows split — a COMPUTED or
        # REVIEWED F8 whose qualifying schedule routes reads the
        # auto-include evidence (the compute carried the deemed
        # supply; the review verifies it), never the stale manual-
        # override instruction; the fresh pre-compute rows (DRAFT, or
        # an exception/none/under-threshold shape) keep the P189
        # copy. The done FLAG stays FILED-only above (the evidence
        # doctrine — the routed flag lights on the statutory record).
        if (
            gst_return.status in ("COMPUTED", "REVIEWED")
            and not none_declared
            and not exception_declared
            and threshold_sum > Decimal("10000")
        ):
            _deemed_tax_p238 = (threshold_sum * Decimal("0.09")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            routed_detail = (
                "the compute routed the deemed supply into the boxes — "
                f"Box 1 carries the qualifying OMV S${threshold_sum} and "
                f"Box 6 the 9% output tax S${_deemed_tax_p238} "
                "(P238 auto-include): verify the figures at review — "
                "the FILED record is the routing evidence"
            )
        else:
            routed_detail = (
                "route the retained-asset supply via Box 1 (value) "
                "with the GST in Box 6 at filing (the operator's own box "
                "override with the override-reason trail)"
            )

    def _item(item: str, done: bool, detail: str) -> dict[str, Any]:
        return {"item": item, "done": done, "detail": detail}

    items = [
        _item(
            "schedule_entered",
            bool(schedule) or none_declared,
            (
                f"{len(schedule)} asset row(s) on the schedule"
                + (
                    " — the explicit 'no retained assets' declaration is on file"
                    if none_declared and not schedule
                    else ""
                )
            ),
        ),
        _item(
            "total_declared",
            declared_present,
            (
                "the declared total is on file "
                f"(S${stated_total}, the claimed-or-acquired class sum "
                f"S${threshold_sum})"
                if declared_present
                else "no final-return declarations yet (POST /gst/returns/{id}/declare-final/)"
            ),
        ),
        _item(
            "omv_threshold_tested",
            bool(schedule) or declared_present,
            (
                (
                    f"the input-tax-claimed or acquired-as-going-concern "
                    f"open market value S${effective_total} "
                    + (
                        "exceeds $10,000 — output tax is due on the whole "
                        "value: route the supply via Box 1 (value) with the "
                        "GST in Box 6 (the operator's own override at "
                        "filing, the P111 doctrine)"
                        if effective_total > Decimal("10000")
                        else "does not exceed the $10,000 threshold — no "
                        "output tax due on the retained assets"
                    )
                    + (
                        " (the DECLARED total — the schedule's claimed-or-"
                        f"acquired class sum is S${threshold_sum})"
                        if declared_present
                        else " (the schedule's claimed-or-acquired class sum)"
                    )
                )
                if (schedule or declared_present)
                else "enter the schedule or declare, and the threshold test reads here"
            ),
        ),
        _item(
            "going_concern_declared",
            exception_declared or bool(schedule) or declared_present,
            (
                "the going-concern exception IS declared (the whole "
                "business transferred to a GST-registered person)"
                if exception_declared
                else (
                    "the going-concern exception is NOT declared"
                    + (
                        " — every schedule row is transfer-flagged; declare "
                        "the exception if the whole business left"
                        if schedule and all(a.going_concern_transfer for a in schedule)
                        else ""
                    )
                    if schedule
                    else " — tick the exception at declare-final if the whole business left"
                )
            ),
        ),
        _item(
            "box1_box6_routed",
            routed,
            routed_detail,
        ),
    ]
    return {"items": items, "never_blocks_filing": True}


def _integrity_error_is_retained_asset_duplicate(exc: Exception) -> bool:
    """P219: only the DDL's own UNIQUE(return_id, description) violation
    (SQLSTATE 23505 + ``uq_retained_asset_description``) is the
    duplicate-description fact; every other integrity violation is a
    different fact and must surface the honest typed refusal (the
    ``_integrity_error_is_uen_unique`` precedent, applied verbatim)."""
    cause = getattr(exc, "__cause__", None) or exc
    sqlstate = getattr(cause, "sqlstate", None) or getattr(cause, "pgcode", "") or ""
    constraint = getattr(getattr(cause, "diag", None), "constraint_name", None) or ""
    # the pair: the DDL's own name (uq_retained_asset_description) AND the
    # ORM-migration's live name (retained_asset_return_id_description_key)
    # — the test DB (built by migrations) and the canonical schema
    # database disagree on the name; both are the SAME declared
    # UNIQUE(return_id, description).
    return sqlstate == "23505" and constraint in (
        "",
        "uq_retained_asset_description",
        "retained_asset_return_id_description_key",
    )


def _integrity_error_is_f8_period_race(exc: Exception) -> bool:
    """P234: only the DDL's own UNIQUE-per-period violation (SQLSTATE
    23505 + ``uq_gst_return_f5_f8_period``) is the concurrent-create
    race; every other integrity violation is a different fact and
    must surface the honest typed refusal (the P219 doctrine, applied
    to the create-f8 seam)."""
    cause = getattr(exc, "__cause__", None) or exc
    sqlstate = getattr(cause, "sqlstate", None) or getattr(cause, "pgcode", "") or ""
    constraint = getattr(getattr(cause, "diag", None), "constraint_name", None) or ""
    return sqlstate == "23505" and constraint in (
        "",
        "uq_gst_return_f5_f8_period",
    )


def _violation_text(exc: Exception) -> str:
    """The diagnostic-safe violation text for the honest refusal (the
    constraint's own name — never the row values, never a secret)."""
    cause = getattr(exc, "__cause__", None) or exc
    constraint = getattr(getattr(cause, "diag", None), "constraint_name", None) or ""
    return constraint or str(cause)[:120]


# P244: the IRAS correction window — a filed return stays correctable
# (the amendment flow + the F7 disclosure) for five years from its
# period close.
F7_CORRECTION_WINDOW_YEARS = 5


def _race_fallback_answer(
    raced: GSTSettlementAllocation, fingerprint: str
) -> GSTSettlementAllocation:
    """P257 (report 2's LSG19-M07): the idempotency race fallback's
    FINGERPRINT check — the pre-P257 catch returned the raced row
    unconditionally, so a raced duplicate with a DIFFERENT payload
    answered the winner's row as if it were the replay (the normal
    replay path has carried the typed refusal since P243). The
    fallback now computes the same comparison: a mismatch answers
    the typed ``idempotency_payload_mismatch``; a match answers the
    row (the duplicate-retry contract)."""
    if raced.request_hash is not None and raced.request_hash != fingerprint:
        raise ValidationError(
            "This idempotency key was already used with a "
            "DIFFERENT payload — a retry must repeat the "
            f"original request verbatim (recorded: "
            f"{raced.amount}, "
            f"{raced.payment_date}, "
            f"'{raced.payment_reference}').",
            code="idempotency_payload_mismatch",
        )
    return raced


def _f7_correction_window_close(period_end: date) -> date:
    """P257 (report 7's H2): the five-year correction window closes on
    the period close's CALENDAR anniversary — the IRAS e-tax guide's
    own worked example: a period ending 31 Dec 2023 carries the last
    correction date 31 Dec 2028. The pre-P257 shape added 1825 ELAPSED
    days (yielding 29 Dec 2028 — two days early; the audits' finding).
    A 29-Feb period close normalises to 28 Feb in the anniversary year
    (the leap-day rule; 2024-02-29 → 2029-02-28). Shared by
    amend_return AND request_f7 (the one-calendar-policy the audits
    asked for — the request path carried NO window gate pre-P257)."""
    try:
        return period_end.replace(year=period_end.year + F7_CORRECTION_WINDOW_YEARS)
    except ValueError:  # the 29-Feb close in a non-leap anniversary year
        return period_end.replace(
            year=period_end.year + F7_CORRECTION_WINDOW_YEARS, month=2, day=28
        )


class GSTReturnService:
    """Service class for GST return operations."""

    @staticmethod
    def current_prescribed_period(
        filing_frequency: str | None,
        prescribed_offset_months: int | None,
        today: date | None = None,
    ) -> tuple[date, date, date]:
        """P226 (LSG10-M06, the 2026-12-16 report 2): the org's CURRENT
        prescribed period — the single source of truth for every
        "current GST period / filing due date" consumer (the dashboard
        previously hard-coded calendar quarters + a day-30 due date,
        wrong for every monthly filer, every staggered-quarter
        registrant and every 31-day due month).

        The arithmetic mirrors ``create_return_periods``'s own anchors
        (P111/P158):

        * MONTHLY — the calendar month containing ``today``; the due
          date is the LAST day of the following month (IRAS: "the
          return is due 1 month after the end of your accounting
          period").
        * QUARTERLY — the window anchored where
          ``(m − offset) mod 3 == 0`` (absolute months; offset None =
          calendar-aligned); the due date is the last day of the month
          after period end.

        Args:
            filing_frequency: the org's ``gst_filing_frequency``
                (MONTHLY/QUARTERLY; anything else degrades to the
                calendar-quarter shape — the legacy default).
            prescribed_offset_months: the org's
                ``gst_prescribed_offset_months`` (None/0-11).
            today: the anchor date (defaults to the SGT date line).

        Returns:
            (period_start, period_end, filing_due_date).
        """
        if today is None:
            today = timezone.localdate()
        frequency = (filing_frequency or "").strip().upper()
        if frequency == "MONTHLY":
            period_start = today.replace(day=1)
            period_end = today.replace(day=monthrange(today.year, today.month)[1])
        else:
            # QUARTERLY (the legacy default for any unknown value — the
            # create-path's own degradation shape). NOTE the direction:
            # the CURRENT period's anchor is the LAST anchor at-or-
            # BEFORE today (today sits INSIDE the window) — the inverse
            # of create_return_periods' forward anchor (which generates
            # the NEXT window from a start date).
            m = today.year * 12 + (today.month - 1)
            offset = prescribed_offset_months
            back = (m - offset) % 3 if offset is not None else m % 3
            period_start_m = m - back
            period_start = date(period_start_m // 12, (period_start_m % 12) + 1, 1)
            period_end_m = period_start_m + 2
            period_end = date(
                period_end_m // 12,
                (period_end_m % 12) + 1,
                monthrange(period_end_m // 12, (period_end_m % 12) + 1)[1],
            )
        # the due date: the last day of the month following period end
        due_m = (period_end.year * 12 + (period_end.month - 1)) + 1
        due_year, due_month = due_m // 12, (due_m % 12) + 1
        filing_due_date = date(due_year, due_month, monthrange(due_year, due_month)[1])
        return period_start, period_end, filing_due_date

    @staticmethod
    def last_ended_prescribed_period(
        filing_frequency: str | None,
        prescribed_offset_months: int | None,
        today: date | None = None,
    ) -> tuple[date, date, date]:
        """P227 (V6, this session's fresh-eyes audit): the most recent
        prescribed period whose end date is BEFORE ``today`` — the
        filing ACTUALLY upcoming (its due date is the deadline the
        dashboard's filing-deadline alert watches; the CURRENT
        period's due date is always >= 28 days out, so keying the
        alert on it made the 14-day window mathematically
        unreachable — dead logic both pre- and post-P226).

        The arithmetic is ``current_prescribed_period``'s own anchor
        shifted back ONE period (MONTHLY: one calendar month;
        QUARTERLY: one anchor window) — the same single source of
        truth, the other direction.

        Returns:
            (period_start, period_end, filing_due_date) of the last
            ENDED period.
        """
        start, _end, _due = GSTReturnService.current_prescribed_period(
            filing_frequency, prescribed_offset_months, today
        )
        frequency = (filing_frequency or "").strip().upper()
        step = 1 if frequency == "MONTHLY" else 3
        # shift the START back one period, then re-derive the window
        # end (the last day of the period's final month) through the
        # same month arithmetic
        back_m = (start.year * 12 + (start.month - 1)) - step
        period_start = date(back_m // 12, (back_m % 12) + 1, 1)
        period_end_m = back_m + step - 1
        period_end = date(
            period_end_m // 12,
            (period_end_m % 12) + 1,
            monthrange(period_end_m // 12, (period_end_m % 12) + 1)[1],
        )
        due_m = (period_end.year * 12 + (period_end.month - 1)) + 1
        due_year, due_month = due_m // 12, (due_m % 12) + 1
        filing_due_date = date(due_year, due_month, monthrange(due_year, due_month)[1])
        return period_start, period_end, filing_due_date

    @staticmethod
    def list_returns(
        org_id: UUID, status: str | None = None, year: int | None = None
    ) -> models.QuerySet[GSTReturn]:
        """
        List GST returns for an organisation.

        P196 (audit 2's L-02): the LAZY queryset, ordered
        ``-period_start, id`` — the deterministic total order the
        pagination contract demands (Postgres tie order is not stable
        across executions; a page boundary must never skip or
        duplicate a row). The pre-P196 materialization
        (``list(queryset.order_by("-period_start"))``) fetched every
        row of the org on every reports-page load — the audit's
        unbounded-listing finding. The VIEW owns the paging (the
        contacts-shape: ``parse_limit_offset`` → the queryset slice
        renders SQL LIMIT/OFFSET, ``page_envelope`` carries the SQL
        COUNT as the TOTAL) — the service stays the single filter
        seam.

        Args:
            org_id: Organisation ID
            status: Filter by status
            year: Filter by calendar year

        Returns:
            Lazy QuerySet of GSTReturn (newest period_start first,
            the id tiebreak; the caller slices/pages)
        """
        queryset = GSTReturn.objects.filter(org_id=org_id)

        if status:
            queryset = queryset.filter(status=status)

        if year:
            queryset = queryset.filter(period_start__year=year)

        return queryset.order_by("-period_start", "id")

    @staticmethod
    def get_return(org_id: UUID, return_id: UUID) -> GSTReturn:
        """
        Get GST return by ID.

        Args:
            org_id: Organisation ID
            return_id: GST return ID

        Returns:
            GSTReturn instance
        """
        try:
            return GSTReturn.objects.get(id=return_id, org_id=org_id)
        except GSTReturn.DoesNotExist as exc:
            raise ResourceNotFound(f"GST return {return_id} not found") from exc

    @staticmethod
    def create_return_periods(
        org_id: UUID, filing_frequency: str, start_date: date, periods: int = 12
    ) -> list[GSTReturn]:
        """
        Create GST return periods for an organisation.

        P179 (audit report 1's AUD-11 — the window semantics, documented):
        ``periods`` counts the SLOTS examined from ``start_date``, not the
        rows created — a re-run over an org that already holds some of the
        window's periods SKIPS the existing ones (the idempotent-window
        contract: the same call twice creates the missing tail, never a
        duplicate). Callers wanting N NEW periods must advance
        ``start_date`` past the existing horizon.

        Args:
            org_id: Organisation ID
            filing_frequency: 'MONTHLY' or 'QUARTERLY'
            start_date: First period start date
            periods: Number of period slots to walk from start_date

        Returns:
            List of created GSTReturn instances
        """
        if filing_frequency not in ["MONTHLY", "QUARTERLY"]:
            raise ValidationError("Filing frequency must be MONTHLY or QUARTERLY")

        # P111 (R1-M-08): the prescribed accounting period offset — the
        # IRAS-assigned quarter anchor (NULL = calendar-aligned, the
        # unchanged default; 0-11 = the registrant's anchor month-1).
        # QUARTERLY periods anchor on (month - 1 - offset) mod 3 == 0;
        # MONTHLY is offset-free (IRAS assigns monthly filers calendar
        # months — the offset rides the quarterly shape only).
        org = Organisation.objects.select_for_update().get(id=org_id)
        offset = org.gst_prescribed_offset_months

        # P193 (report 1's H-1 / report 2's H-02): THE FREQUENCY
        # BINDING — IRAS assigns ONE accounting-period pattern per
        # registrant; the org's own ``gst_filing_frequency`` is that
        # pattern and the request body's frequency is an ECHO-CHECK,
        # never an independent source. A conflicting body is the typed
        # 400 ``filing_frequency_conflict`` carrying the org's own
        # value (the pre-fix service never consulted the org: an org
        # could hold monthly AND quarterly calendars — the audits'
        # live double-declaration shape). The select_for_update()
        # above is ALSO the overlap serialization point: concurrent
        # creates for one org queue on the org row, so the second
        # worker's overlap predicate sees the first's committed rows
        # (the trigger's FOR UPDATE below mirrors the same lock).
        org_frequency = (org.gst_filing_frequency or "").strip().upper()
        # P201 (audits 2026-12-12_5 R5-L3 / _7 R5-L1): the binding
        # never skipped silently — the pre-fix tuple check let a
        # legacy/unknown org value (SEMI_ANNUAL, any drift) bypass
        # the echo-check entirely, validating the caller's calendar
        # against nothing. An org value outside the IRAS patterns
        # answers the SAME typed conflict naming the org's own value
        # (the operator's remedy is the settings PATCH — IRAS assigns
        # monthly or quarterly only).
        if org_frequency not in ("MONTHLY", "QUARTERLY"):
            raise ValidationError(
                "The organisation's own GST filing frequency is "
                f"'{org.gst_filing_frequency}' — an unknown value outside "
                "IRAS's accounting-period patterns (MONTHLY, QUARTERLY); "
                "the requested calendar cannot be validated against it. "
                "Fix the organisation's frequency (the settings PATCH "
                "surface) first.",
                code="filing_frequency_conflict",
                details={
                    "org_filing_frequency": org.gst_filing_frequency,
                    "requested_frequency": filing_frequency,
                },
            )
        if filing_frequency != org_frequency:
            raise ValidationError(
                "The organisation's own GST filing frequency is "
                f"'{org.gst_filing_frequency}' — IRAS assigns one "
                "accounting-period pattern per registrant; a "
                f"'{filing_frequency}' calendar cannot be mixed with it.",
                code="filing_frequency_conflict",
                details={
                    "org_filing_frequency": org.gst_filing_frequency,
                    "requested_frequency": filing_frequency,
                },
            )

        # P333 (Wave A1): the WHOLE slot walk is ONE atomic unit. The
        # pre-P333 loop created each period straight into the request
        # transaction with no enclosing block, so a typed refusal at
        # slot N (the overlap → DuplicateResource → 409 below) left
        # slots 1..N-1 written — and because wrap_response turns the
        # refusal into a normal 409 Response, ATOMIC_REQUESTS COMMITTED
        # the partial calendar (the live shape: a 3-slot create whose
        # third slot overlapped a FILED window answered 409 with two
        # DRAFT periods persisted). The block is a savepoint under the
        # request transaction: every exception leaving it rolls back
        # every period the walk created; the per-create savepoint below
        # (P19/BE-M4) stays the IntegrityError race lane's own boundary.
        with transaction.atomic():
            created = []
            current_date = start_date

            for _ in range(periods):
                if filing_frequency == "MONTHLY":
                    # P201 (audit _7 R5-L2): the monthly branch joins the
                    # P158 FORWARD-anchor contract — the pre-fix
                    # ``replace(day=1)`` anchored BACKWARD (a 15 March
                    # start generated a period beginning 1 March, BEFORE
                    # the request) while the quarterly branch anchored
                    # forward. Two branches, now one answer: the first
                    # anchor at-or-after the start (a day-1 start is the
                    # identity; a mid-month start anchors to the NEXT
                    # month's day 1).
                    if current_date.day != 1:
                        if current_date.month == 12:
                            current_date = date(current_date.year + 1, 1, 1)
                        else:
                            current_date = date(current_date.year, current_date.month + 1, 1)
                    # Monthly period
                    period_start = current_date.replace(day=1)
                    last_day = monthrange(current_date.year, current_date.month)[1]
                    period_end = current_date.replace(day=last_day)

                    # Due date is last day of following month
                    if current_date.month == 12:
                        due_date = date(current_date.year + 1, 1, 31)
                    else:
                        due_date = date(current_date.year, current_date.month + 1, 1)
                        last_day_next = monthrange(due_date.year, due_date.month)[1]
                        due_date = due_date.replace(day=last_day_next)

                    # Move to next month
                    if current_date.month == 12:
                        current_date = date(current_date.year + 1, 1, 1)
                    else:
                        current_date = date(current_date.year, current_date.month + 1, 1)

                else:  # QUARTERLY
                    # P111 (R1-M-08): the prescribed-period arithmetic. The
                    # pre-P111 shape snapped every org to calendar quarters
                    # (Jan–Mar/…) — a Dec–Feb registrant could not be
                    # modelled. With the offset, a period STARTS on the
                    # first month m (>= the start month) whose
                    # (m - offset) mod 3 == 0, counted in absolute months
                    # (year*12 + month-1); the period runs 3 calendar
                    # months and the due date lands 1 month after its end
                    # (IRAS: "your return is due 1 month after the end of
                    # your accounting period").
                    m = current_date.year * 12 + (current_date.month - 1)
                    if offset is None:
                        # P158 (audit 1's L-04): the calendar-aligned branch
                        # joins the offset branch's FORWARD anchor — the
                        # P111 contract ("the first anchor at-or-after the
                        # start month") is THE contract for BOTH branches.
                        # The pre-P158 floor `(m // 3) * 3` anchored
                        # BACKWARD: a 10 Feb start generated a period
                        # beginning 1 Jan — BEFORE the request — while the
                        # same start with an offset anchored forward. Two
                        # branches, two answers; now one (the at-anchor
                        # start is identity under both shapes, so the
                        # P111 pins hold byte-for-byte).
                        steps = m % 3
                        period_start_m = m if steps == 0 else m + (3 - steps)
                    else:
                        steps = (m - offset) % 3  # months until the next anchor
                        period_start_m = m if steps == 0 else m + (3 - steps)
                    period_start_year = period_start_m // 12
                    period_start_month = (period_start_m % 12) + 1
                    period_start = date(period_start_year, period_start_month, 1)

                    period_end_m = period_start_m + 2
                    period_end_year = period_end_m // 12
                    period_end_month = (period_end_m % 12) + 1
                    last_day = monthrange(period_end_year, period_end_month)[1]
                    period_end = date(period_end_year, period_end_month, last_day)

                    # Due date is last day of the month following period end
                    due_m = period_end_m + 1
                    due_year = due_m // 12
                    due_month = (due_m % 12) + 1
                    last_day_due = monthrange(due_year, due_month)[1]
                    due_date = date(due_year, due_month, last_day_due)

                    # Move to the next quarter's anchor month
                    current_date = date(due_year, due_month, 1)

                # Check if period already exists
                # P201 (audits 2026-12-12_4 N-3 / _5 R5-L4): the pre-check
                # is SAME-TYPE only — an F8/F7 holding the identical
                # window used to silently ``continue`` the requested F5
                # slot away (no refusal, no row; the audits' silent-skip
                # shape). Only an existing F5 is the idempotent skip's
                # jurisdiction; an F8's window never suppresses an F5.
                if GSTReturn.objects.filter(
                    org_id=org_id,
                    return_type="F5",
                    period_start=period_start,
                    period_end=period_end,
                ).exists():
                    continue

                # P193 (report 1's H-1 / report 2's H-02): THE OVERLAP
                # REFUSAL — one accounting-period pattern per registrant
                # means an F5 window can never overlap another F5 window
                # of the same org (the pre-fix exact-tuple guard let a
                # monthly October live INSIDE a quarterly Q4: the same
                # supplies computed into two returns — report 2 reproduced
                # the double-declaration live). The closed-interval
                # predicate: start <= other.end AND end >= other.start
                # (adjacency — 30 Sep end + 1 Oct start — is NOT overlap).
                # F5-vs-F5 plus the P201 cross-type arm: a FILED/AMENDED
                # **F8** covers its segment too, so a new F5 window inside
                # it double-declares (F7s share the amended return's
                # window BY DESIGN; a LIVE F8 re-derives instead — the
                # P196 doctrine). The org-row FOR UPDATE above serialises
                # racing creates; the v1.2.58 trigger is the direct-SQL
                # backstop.
                from django.db.models import Q

                overlapping = (
                    GSTReturn.objects.filter(
                        (
                            Q(return_type="F5")
                            | (Q(return_type="F8") & Q(status__in=("FILED", "AMENDED")))
                        ),
                        org_id=org_id,
                        period_start__lte=period_end,
                        period_end__gte=period_start,
                    )
                    # the exact-duplicate window stays the idempotent
                    # skip's jurisdiction (the P179 window contract: the
                    # exists() pre-check above, the UNIQUE constraint, and
                    # the IntegrityError catch below own it) — the overlap
                    # predicate refuses PARTIAL overlaps only, so the race
                    # loser (exists pre-check misses a concurrent commit)
                    # still lands in the IntegrityError catch, never here.
                    # (The exact-window-over-FILED-F8 shape lands in the
                    # IntegrityError catch via the trigger — never created.)
                    .exclude(period_start=period_start, period_end=period_end)
                    .order_by("period_start")
                    .first()
                )
                if overlapping is not None:
                    raise DuplicateResource(
                        f"A previously filed {overlapping.return_type} already covers "
                        f"{overlapping.period_start} to "
                        f"{overlapping.period_end} — the requested window "
                        f"{period_start} to {period_end} overlaps it. One "
                        "accounting-period pattern per registrant: the same "
                        "supplies can never be declared in two filed returns.",
                        code="overlapping_period",
                        details={
                            "conflicting_return_id": str(overlapping.id),
                            "conflicting_period_start": overlapping.period_start.isoformat(),
                            "conflicting_period_end": overlapping.period_end.isoformat(),
                            "requested_period_start": period_start.isoformat(),
                            "requested_period_end": period_end.isoformat(),
                        },
                    )

                try:
                    # P19/BE-M4: the create runs in its own savepoint — the
                    # P18 catch without one poisoned the surrounding
                    # ATOMIC_REQUESTS transaction (an aborted transaction
                    # makes the NEXT loop query raise
                    # TransactionManagementError → the untyped 500 the fix
                    # claimed to prevent).
                    with transaction.atomic():
                        gst_return = GSTReturn.objects.create(
                            org_id=org_id,
                            period_start=period_start,
                            period_end=period_end,
                            filing_due_date=due_date,
                            status="DRAFT",
                        )
                except IntegrityError as exc:
                    # P18/BE-L4: a concurrent create won the UNIQUE(org, type,
                    # period_start, period_end) race between our .exists()
                    # pre-check and this insert — the period exists; treat it
                    # as created-by-the-other-worker and skip cleanly.
                    #
                    # P206 (audit 2026-12-13 report 4's R8-M3): the swallow
                    # NARROWS to that exact race alone — the pre-P206 shape
                    # caught EVERY IntegrityError, so the P201 overlap
                    # trigger's ``check_violation`` (the exact-window-over-
                    # FILED-F8 shape the pre-check deliberately routes here)
                    # died in the same silent ``continue`` and the API
                    # answered ``201 Created 0 return periods`` — the
                    # statutory refusal encoded in the trigger never
                    # surfaced (one error byte, zero). Every NON-unique
                    # violation now re-raises through the typed mapping:
                    # the trigger's own message (the GST-P201 signature)
                    # rides ``overlapping_period``; anything else is the
                    # honest ``period_create_refused`` with the constraint's
                    # text in details.
                    cause = exc.__cause__ or exc
                    sqlstate = (
                        getattr(cause, "sqlstate", None) or getattr(exc, "pgcode", None) or ""
                    )
                    message = str(cause) or str(exc)
                    if sqlstate == "23505":
                        continue
                    if "GST-P201" in message:
                        # the trigger's refusal — two shapes. The EXACT-window
                        # F5 sibling (an any-status duplicate of the window
                        # being inserted) is the idempotent skip's own
                        # jurisdiction: the trigger raises BEFORE the INSERT,
                        # so the UNIQUE(org, type, window) race the P18/BE-L4
                        # catch exists for actually surfaces HERE (the
                        # 23514 trigger path, never a 23505 — the constraint
                        # never evaluates). Every OTHER trigger refusal (a
                        # partial overlap, an F8 segment) is the typed
                        # ``overlapping_period`` the audits' R8-M3 demands —
                        # never the silent 201/0-periods skip.
                        exact_sibling = GSTReturn.objects.filter(
                            org_id=org_id,
                            return_type="F5",
                            period_start=period_start,
                            period_end=period_end,
                        ).first()
                        if exact_sibling is not None:
                            continue
                        raise ValidationError(
                            "The requested period overlaps an existing "
                            "return window of this organisation — one "
                            "accounting-period pattern per registrant: "
                            "the same supplies can never be declared in two "
                            "returns. " + message[:400],
                            code="overlapping_period",
                        ) from exc
                    raise ValidationError(
                        "The period-create failed a database integrity "
                        "constraint and was refused (never silently "
                        "skipped): " + message[:400],
                        code="period_create_refused",
                        details={"sqlstate": sqlstate},
                    ) from exc
                created.append(gst_return)

        return created

    @staticmethod
    def generate_f5(org_id: UUID, return_id: UUID, force_recalculate: bool = False) -> GSTReturn:
        """
        Generate/update F5 form for a GST return period.

        Args:
            org_id: Organisation ID
            return_id: GST return ID
            force_recalculate: Force recalculation even if already calculated

        Returns:
            Updated GSTReturn instance
        """
        # P18/BE-H1: lock the return row for the whole recompute — the
        # pre-P18 shape (plain get_return + status gate + unconditional
        # save) was a TOCTOU against the locked file_return()/amend_return():
        # a concurrent filing could commit FILED between the gate and the
        # save, and the recompute would then regress the statutory record
        # to COMPUTED while filed_at stayed populated (the P14/C-2
        # regression shape, reopened through a race).
        with transaction.atomic():
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            # P193 (report 1's H-1 / report 2's H-02): the double-
            # declaration gate at COMPUTE — a pre-rung F5 whose window
            # overlaps an already-FILED/AMENDED sibling (the shape the
            # create-side binding now prevents, but a return created
            # before the rung — or a sibling filed after a legal
            # co-existence — can still reach this seam) must never
            # recompute the same supplies a FILED return already
            # declared. The same F5-vs-F5 scope as the create gate;
            # the row itself is excluded.
            _refuse_overlapping_filed_p193(org_id, gst_return)

            # P14/C-2: FILED/AMENDED returns are the statutory record of what
            # was submitted to IRAS — they are immutable. `force_recalculate`
            # may only refresh a pre-filing state (DRAFT/COMPUTED/REVIEWED);
            # the pre-P14 guard's `and not force_recalculate` let force bypass
            # EVERY status, regressing a FILED return to COMPUTED while
            # filed_at stayed populated. Corrections go through the amendment
            # flow (P153's honest semantics: AMENDED is the status MARKER;
            # the revised figures ride the F7 proposal flow), never a
            # silent recompute of the filed row.
            # P233/Z1: EXPIRED joins the immutable family — the P232
            # tombstone (the IRAS deleted-request semantics) must never
            # resurrect through this seam: the force branch previously
            # un-died the row to COMPUTED (with a successor minted, the
            # resurrection UPDATE violated uq_gst_return_f7_active → the
            # unhandled-500 class; without one, force-compute → extend →
            # file walked the whole un-death chain). The successor F7 is
            # the period's live request; a fresh request is the operator's
            # path after a retirement.
            if gst_return.status == "EXPIRED":
                # P234/Y1: the tombstone's refusal is its OWN copy —
                # the FILED/AMENDED message's "Use the amendment flow"
                # is a dead end on a tombstone row (request_f7 refuses
                # non-FILED/AMENDED sources), and the tombstone was
                # never filed in the first place.
                raise ValidationError(
                    "Cannot recalculate F5 for status 'EXPIRED' — the "
                    "IRAS request was deleted (expired) and this row is "
                    "a retired tombstone, immutable and never a live "
                    "request: it never recomputes, never extends, never "
                    "files. The successor F7 (minted at the retirement) "
                    "is the period's live request; if none was minted, "
                    "request a fresh F7 on the period's FILED/AMENDED "
                    "record (the request-f7 seam — the FILED/AMENDED "
                    "source, never the tombstone).",
                    code="return_expired_immutable",
                )
            if gst_return.status in ("FILED", "AMENDED"):
                # P333 (Wave E1): the typed 409 the API guide documents
                # for this route — the untyped ValidationError answered
                # 400 ``validation_error`` while ImmutabilityError (409)
                # sat unused. The message keeps its honest remedy copy.
                raise ImmutabilityError(
                    f"Cannot recalculate F5 for status '{gst_return.status}': the "
                    "filed return is the statutory record and is immutable. "
                    "Use the amendment flow to correct it.",
                    code="return_filed_immutable",
                )

            # P333 (Wave E2): the expiry truth precedes the compute remedy
            # for every unfiled status (the file seam's P237/W11 order) —
            # an F7 past its request window never recomputes.
            _refuse_expired_f7_request(gst_return)

            # Only recalculate if in DRAFT status or forced
            if gst_return.status not in ("DRAFT", "COMPUTED") and not force_recalculate:
                raise ValidationError(
                    f"Cannot recalculate F5 for status '{gst_return.status}'. "
                    "Use force_recalculate=true to override."
                )

            # Get box amounts
            boxes = GSTCalculationService.get_f5_box_amounts(
                org_id=org_id,
                period_start=gst_return.period_start.isoformat(),
                period_end=gst_return.period_end.isoformat(),
            )

            # Explicit field assignment to the REAL model columns (C-01d: the
            # old code wrote phantom attributes that save() silently discarded).
            gst_return.box1_std_rated_supplies = Decimal(boxes["box1"])
            gst_return.box2_zero_rated_supplies = Decimal(boxes["box2"])
            gst_return.box3_exempt_supplies = Decimal(boxes["box3"])
            gst_return.box4_total_supplies = Decimal(boxes["box4"])
            gst_return.box5_total_taxable_purchases = Decimal(boxes["box5"])
            gst_return.box6_output_tax = Decimal(boxes["box6"])
            gst_return.box7_input_tax_claimable = Decimal(boxes["box7"])
            gst_return.box8_net_gst = Decimal(boxes["box8"])
            gst_return.box13_total_revenue = Decimal(boxes["box13"])
            # P183 (ADR-P183): the disclosed reconciliation pair rides
            # the row (the P120 legacy_fallback_rows precedent — the
            # disclosure survives the review/file lifecycle). Box 13
            # itself is the GL figure; the document-sum basis + the
            # variance are the honest reconciliation.
            gst_return.box13_document_basis = Decimal(boxes["box13_document_basis"])
            gst_return.box13_gl_variance = Decimal(boxes["box13_gl_variance"])
            # P228 (W1): the OOS figure persists (the compute's own
            # accumulation — the payload key always existed; the P227
            # read-time derivation could not distinguish a legacy
            # pre-P183 row from a computed pure-OS one, so it claimed
            # legacy rows' ENTIRE revenue as out-of-scope).
            gst_return.box13_out_of_scope = Decimal(boxes["box13_out_of_scope"])
            gst_return.box14_reverse_charge_supplies = Decimal(boxes["box14"])

            # P99/A11 + P111/D (R1-M-08): the derived pair of the F5's
            # IGDS section — box18 restates the net GST per box8 and
            # box20 adds the deferred import GST (box19 has no computed
            # source; it is filed with evidence). Written here, not left
            # to the column default, or the chk_box18_net /
            # chk_box20_total identities bite at COMPUTED.
            # P111 (v1.2.19): the IGDS GATE — Boxes 18-21 are the IGDS
            # section of the F5 (the e-Tax Guide's Appendix D: an IGDS
            # business declares "the value of goods imported under IGDS
            # and the deferred import GST payable in the IGDS Section of
            # your GST returns"); the general filer's form "has fifteen
            # boxes that you must fill". A NON-IGDS org's return leaves
            # 18/19/20/21 at their zero defaults (the identities hold:
            # 0 = 0 + 0); the REVIEWED-gated box override remains the
            # honest escape hatch for an operator who insists.
            # P201: the ONE shared derivation (the same helper serves
            # the compute-final restore and the file seam below — the
            # audits' R5-H1 residual: the pair may never re-leak at a
            # seam the compute gates do not cover).
            _derive_igds_boxes(gst_return, org_id)

            # P109 (v1.2.17): the partial-exemption apportionment — the
            # standard method applied at the return level (IRAS e-Tax
            # Guide "GST: Partial Exemption and Input Tax Recovery":
            # the residual input-tax pool apportioned by taxable/total
            # supplies, the WHOLE-percent rate per para 7.2; the reg-28
            # De Minimis flag per para 3.2, disclosure only). The raw
            # get_f5_box_amounts keeps Box 7 claimable-only (a residual
            # code is is_claimable = FALSE — fail-closed); THIS is where
            # the stored workings land and the claimable Box 7 grows by
            # the apportioned portion, under the same row lock (the P18
            # TOCTOU discipline).
            residual = Decimal(boxes.get("residual_input_tax", "0.00"))
            # P145 (audit 1's H-01, the executed probe: 50%→67%, De
            # Minimis False→True): the RC value stays in Box 1 (the
            # IRAS box rule) but is EXCLUDED from the apportionment
            # formula's taxable supplies and the De Minimis basis
            # (IRAS "GST: Partial Exemption and Input Tax Recovery"
            # (6th ed.), N1 under the formula: RC imported
            # services/LVG "should be excluded from the numerator
            # and denominator of the apportionment formula"; the RC
            # guide (2nd ed.), fn to §4.1.4: the De Minimis taxable
            # supplies "shall exclude the value of imported services
            # subject to reverse charge"). The marketplace overlays
            # (Boxes 15/16 — manual-only today, computed 0 at this
            # seam) ride the same exclusion for future-proofing.
            rc_value = gst_return.box14_reverse_charge_supplies or Decimal("0")
            marketplace_value = (gst_return.box15_electronic_marketplace or Decimal("0")) + (
                gst_return.box16_lvg_marketplace or Decimal("0")
            )
            taxable = (
                gst_return.box1_std_rated_supplies
                - rc_value
                - marketplace_value
                + (gst_return.box2_zero_rated_supplies or Decimal("0"))
            )
            exempt = gst_return.box3_exempt_supplies or Decimal("0")
            # P156 (v1.2.42, audit 1's M-09): the COMPLETED standard
            # method — the Regulation 35 Test (IRAS e-Tax Guide "GST:
            # Partial Exemption and Input Tax Recovery" (9th ed.),
            # para 6.2: the NON-reg-33 exempt supplies do not exceed
            # 5% of the period's taxable + exempt total, the fn-4 basis
            # = the P145 N1-excluded taxable) selects the formula
            # branch (para 7.1(d)(i)/(ii)):
            #   satisfied → numerator = taxable + regulation 33 exempt
            #               (paras 4.1-4.2: reg-33 input tax is treated
            #               as incurred in the making of TAXABLE
            #               supplies — the reg-33 value rides the
            #               numerator; note N2 keeps it in the
            #               denominator too)
            #   failed    → numerator = taxable alone
            # and the operator's reg 29(3) incidental-exempt declaration
            # leaves the DENOMINATOR in BOTH branches (the formula's
            # N2/N3) — never the numerator. compute_apportionment's own
            # contract is UNCHANGED (the whole-percent half-up + the
            # fail-closed total<=0 rule); only the basis construction
            # moves.
            exempt_reg33 = Decimal(boxes.get("exempt_reg33", "0.00"))
            exempt_non_reg33 = exempt - exempt_reg33
            incidental = gst_return.exempt_incidental_supplies or Decimal("0")
            reg35_basis = taxable + exempt
            reg35_satisfied = reg35_basis > 0 and exempt_non_reg33 <= Decimal("0.05") * reg35_basis
            if reg35_satisfied:
                numerator_basis = taxable + exempt_reg33
                exempt_basis = exempt - incidental - exempt_reg33
            else:
                numerator_basis = taxable
                exempt_basis = exempt - incidental
            rate, apportioned = GSTCalculationService.compute_apportionment(
                taxable=numerator_basis, exempt=exempt_basis, residual=residual
            )
            gst_return.residual_input_tax = residual
            gst_return.apportionment_rate = rate
            gst_return.apportioned_input_tax = apportioned
            gst_return.exempt_reg33_supplies = exempt_reg33
            gst_return.reg35_test_satisfied = reg35_satisfied
            # P319/C (r3's M-02): the ZERO-BASIS lane disclosed at
            # compute time (the Box-13/legacy-fallback log pattern) —
            # residual input tax with NO supplies apportioned nothing
            # (rate None); the operator must decide (the serializer's
            # warnings list carries the same disclosure).
            if rate is None and residual > 0:
                logging.getLogger(__name__).warning(
                    "[f5-compute] residual input tax %s in period %s..%s has "
                    "NO attribution basis (no supplies) — nothing was "
                    "apportioned into Box 7; the operator must decide (a "
                    "tax-approved longer-period rate rides the box-override "
                    "lane with workings)",
                    residual,
                    gst_return.period_start,
                    gst_return.period_end,
                )
            # P120 (audit 2 H-02): the FX-fallback disclosure — the
            # count persists on the row (the serializer surfaces it)
            # and a non-zero count WARNs: the period's SGD figures ride
            # legacy unstamped rows read via the transaction-currency
            # fallback (audit 2: "make the fallback loud").
            # P183 (ADR-P183): a non-zero Box-13 variance WARNs (the
            # P120 pattern's shape) — the filer sees the divergence
            # between the P&L basis and the document-sum basis BEFORE
            # filing (the serializer surfaces it; the F5 panel notes
            # it).
            if Decimal(boxes["box13_gl_variance"]) != 0:
                logging.getLogger(__name__).warning(
                    "[f5-compute] Box 13 GL variance %s in period %s..%s — "
                    "the P&L basis (%s) diverges from the document-sum basis "
                    "(%s); review the reconciliation before filing",
                    boxes["box13_gl_variance"],
                    gst_return.period_start,
                    gst_return.period_end,
                    boxes["box13"],
                    boxes["box13_document_basis"],
                )
            fallback_rows = int(boxes.get("legacy_fallback_rows", 0) or 0)
            gst_return.legacy_fallback_rows = fallback_rows
            if fallback_rows:
                logging.getLogger(__name__).warning(
                    "[f5-compute] %s legacy fallback row(s) in period %s..%s — "
                    "unstamped base amounts read via the transaction-currency "
                    "fallback; the SGD statutory boxes may be misstated "
                    "(re-stamp the rows or file with care)",
                    fallback_rows,
                    gst_return.period_start,
                    gst_return.period_end,
                )
            if apportioned:
                # Box 7 grows by the apportioned residual; the derived
                # identities (box8, and the 18/20 pair above) recompute
                # AFTER the addition — the DB CHECKs enforce them at
                # COMPUTED.
                gst_return.box7_input_tax_claimable += apportioned
                gst_return.box8_net_gst = (
                    gst_return.box6_output_tax - gst_return.box7_input_tax_claimable
                )
                # P193 (report 2's H-03): the IGDS gate rides the FINAL
                # derivation too — the pre-fix block restored 18 = Box 8
                # and 20 = 18+19 UNCONDITIONALLY, un-zeroing the pair the
                # igds_approved gate above had set for the general filer
                # (the audit's live shape: a non-IGDS org under residual
                # apportionment showed Box 18 = S$58.50 while its own
                # payload said igds_section=not_applicable). The SQL twin
                # (gst.compute_f5_return) carries the same predicate in
                # the v1.2.53 rider.
                # P201: the shared helper replaces the local-flag shape
                # (the zero arm is idempotent — a non-IGDS row the
                # initial seam already zeroed re-zeroes harmlessly).
                _derive_igds_boxes(gst_return, org_id)
            gst_return.de_minimis_satisfied = GSTCalculationService.compute_de_minimis(
                exempt=exempt,
                taxable=taxable,
                period_start=gst_return.period_start,
                period_end=gst_return.period_end,
            )

            # P238 / ADR-P238 (M04-deeper — LSG13-M01's recommended
            # fix, the COMPUTE half; the P237 wave landed the file-time
            # half): the F8's qualifying retained-asset deemed supply
            # derives into the statutory boxes AT COMPUTE — retiring
            # the P189 schedule contract's P111 freeze ("the platform
            # never computes the output tax on the schedule") for the
            # QUALIFYING class alone. The derivation mirrors the P237
            # file gate exactly (the same conjunct class — the P195/H-06
            # input-tax-claimed OR acquired-as-going-concern rows; the
            # same > S$10,000 EXCEEDS test; the same exception and
            # explicit-none skip; the same cents-quantized ROUND_HALF_UP
            # output tax — the reports' own S$900.00 on the
            # S$10,000.01 case). Placement: AFTER the apportionment —
            # the deemed supply rides Boxes 1/6 directly per the IRAS
            # box rule (the asset value in Box 1, the GST in Box 6),
            # and the reg-28/para-7.2 bases above stay on the
            # trading-period figures. Double-count is closed by
            # construction: every recompute re-reads the base boxes
            # fresh from get_f5_box_amounts (the documents — the
            # schedule is never a document source) and re-adds the
            # deemed supply exactly once. The FILED/AMENDED rows never
            # reach here (the status gates above refuse every
            # recompute); _rederive_f8_segment_if_stale moves windows
            # only — the operator recomputes after the boundary moves
            # and the live declaration state re-reads here (an
            # exception declared after the compute drops the deemed
            # supply on the recompute).
            if gst_return.return_type == "F8":
                _decl = gst_return.retained_asset_declaration or {}
                if not _decl.get("retained_assets_none") and not _decl.get(
                    "going_concern_exception"
                ):
                    _qualifying = sum(
                        (
                            a.open_market_value
                            for a in RetainedAsset.objects.filter(return_obj_id=gst_return.id)
                            if a.input_tax_claimed or a.acquired_as_going_concern
                        ),
                        Decimal("0"),
                    )
                    if _qualifying > Decimal("10000"):
                        # P319/E2 (r3's I-03): the rate derives from
                        # the SR code in force at the tax point (the
                        # seeded rate history is the platform's own
                        # source of truth; the 9% literal is only the
                        # no-code fallback inside _sr_rate_at).
                        _deemed_tax = (
                            _qualifying
                            * _sr_rate_at(org_id, gst_return.period_end)
                        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                        gst_return.box1_std_rated_supplies += _qualifying
                        gst_return.box6_output_tax += _deemed_tax
                        # the derived identities re-derive under the
                        # same row lock (chk_box4_total / chk_box8_net
                        # hold at COMPUTED; the 18/20 pair re-runs the
                        # shared IGDS gate — the P201 one-derivation
                        # doctrine).
                        gst_return.box4_total_supplies = (
                            gst_return.box1_std_rated_supplies
                            + (gst_return.box2_zero_rated_supplies or Decimal("0"))
                            + (gst_return.box3_exempt_supplies or Decimal("0"))
                        )
                        gst_return.box8_net_gst = (
                            gst_return.box6_output_tax - gst_return.box7_input_tax_claimable
                        )
                        _derive_igds_boxes(gst_return, org_id)

            gst_return.status = "COMPUTED"
            gst_return.computed_at = timezone.now()
            # P324/N-2 (r5's own headline evidence gap): the immutable
            # compute-time snapshot — the full 21-box form + the
            # apportionment block, frozen AT THE COMPUTE before any
            # review lane writes the row. The filing declaration's
            # computed_baseline/overrides/hash build from THIS (never
            # the row the review already overwrote — the pre-fix
            # declaration recorded REVIEWED figures as "computed" and
            # hashed the wrong baseline). The force-recompute path
            # re-freezes the fresh word under the same row lock.
            def _snap_value(box_value: Decimal | None) -> str | None:
                """The snapshot's canonical 4dp string — the compute's
                in-memory Decimals carry the arithmetic's own exponent
                (2dp sums), the declaration form is the exact 4dp string
                (the hash's determinism — the _declaration_value shape
                normalised BEFORE persistence)."""
                if box_value is None:
                    return None
                return str(
                    box_value.quantize(
                        Decimal("0.0001"), rounding=ROUND_HALF_UP
                    )
                )

            gst_return.computed_boxes_snapshot = {
                "boxes": {
                    box_name: _snap_value(getattr(gst_return, box_name, None))
                    for box_name in F5_DECLARATION_BOX_KEYS
                },
                "apportionment": {
                    "residual_input_tax": _snap_value(
                        gst_return.residual_input_tax or Decimal("0")
                    ),
                    "apportioned_input_tax": _snap_value(
                        gst_return.apportioned_input_tax or Decimal("0")
                    ),
                    "apportionment_rate": (
                        gst_return.apportionment_rate
                        if gst_return.apportionment_rate is not None
                        else None
                    ),
                },
                "computed_at": gst_return.computed_at.isoformat(),
            }
            # P158 (audit 1's L-04): the review stamps die with the
            # status they certify. The force path regresses a REVIEWED
            # row to COMPUTED; the pre-P158 shape left the stale
            # reviewed_at/reviewed_by_id behind — a review of figures
            # the recompute just replaced, contradicting the
            # segregation gate's own comment ("a COMPUTED return
            # carries no reviewer stamps"). The clear is a regression
            # cleanup under the same row lock, never an inventing
            # write: a row with NULL stamps stays NULL.
            gst_return.reviewed_at = None
            gst_return.reviewed_by_id = None
            gst_return.review_evidence = None
            gst_return.save()

            # P256 (the 2026-12-19 audits' H03 wiring row): the F5
            # compute materialises the period's InvoiceNow coverage
            # ledger — ``build_coverage_ledger`` had NO production
            # caller (the audits' live ``rows=0`` over a period full of
            # approved documents). The build is idempotent
            # (update_or_create), preserves the manual declarations'
            # evidence, and runs inside this compute transaction so
            # the coverage rows and the computed boxes are one atomic
            # unit. A build failure refuses the compute (the coverage
            # ledger is a statutory surface — never silently stale).
            try:
                from apps.peppol.services.coverage_service import (
                    build_coverage_ledger,
                )

                build_coverage_ledger(Organisation.objects.get(id=org_id), gst_return)
            except Exception as coverage_exc:  # noqa: BLE001 — logged, re-raised: the compute must not silently pass with a stale statutory ledger
                logging.getLogger(__name__).error(
                    "coverage ledger build failed at compute: org=%s return=%s: %s",
                    org_id,
                    gst_return.id,
                    coverage_exc,
                )
                raise

        return gst_return

    @staticmethod
    def declare_incidental_exempt(
        *,
        org_id: UUID,
        return_id: UUID,
        value: Decimal,
        reason: str,
        actor_id: UUID | None = None,
    ) -> GSTReturn:
        """P336/B3 (the 2026-12-31_1 report's GST-06): the declaration is
        a read-modify-write on the return row — the row is taken FOR
        UPDATE inside ONE atomic block (two concurrent declarations can
        no longer both read the pre-declaration pool and both land)."""
        with transaction.atomic():
            return GSTReturnService._declare_incidental_exempt_locked(
                org_id=org_id,
                return_id=return_id,
                value=value,
                reason=reason,
                actor_id=actor_id,
            )

    @staticmethod
    def _declare_incidental_exempt_locked(
        *,
        org_id: UUID,
        return_id: UUID,
        value: Decimal,
        reason: str,
        actor_id: UUID | None = None,
    ) -> GSTReturn:
        """P156/Leg A (audit 1's M-09 (c)) — the reg 29(3)
        incidental-exempt declaration (schema rung v1.2.42).

        IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
        Recovery" (9th ed.), para 9: the operator SELF-ASSESSES the
        conditions (para 9.1: a predominantly-taxable business; not a
        separate business — ≤ 4 occurrences of the same nature over
        a longer period, minimal resources; para 9.3: no Comptroller
        approval needed within the conditions) and the declared
        value leaves the apportionment DENOMINATOR (the formula's
        N2/N3 — never the numerator; note N2: regulation 33 exempt
        supplies are NOT deductible, so the bound is the period's
        NON-reg-33 exempt pool).

        The declaration is an operator determination the app can
        never invent: value 0 clears, a value above the pool refuses
        with the typed ``incidental_exceeds_exempt``, the FILED/
        AMENDED statutory record refuses with
        ``return_filed_immutable``. The reason (>= 10 chars, the
        override-reason convention) rides the row's notes (the P111
        F7-request note pattern) and the DB trigger
        ``trg_audit_gst_return`` lands the evidence row on the
        column's UPDATE. A declared value requires the recompute
        (generate_f5's force path) to move the ratio — the response's
        own message says so.
        """
        gst_return = (
            GSTReturn.objects.select_for_update().filter(org_id=org_id, id=return_id).first()
        )
        if gst_return is None:
            raise ResourceNotFound(f"GST return {return_id} not found.")
        if gst_return.status == "EXPIRED":
            # P235/W2: the tombstone never takes a reg 29(3)
            # declaration — the P233 terminality doctrine at the
            # declaration seam (the window previously refused only
            # FILED/AMENDED, so a computed-then-expired F7 with a
            # live pool admitted the exempt_incidental_supplies
            # write + a post-retirement notes append). The pool
            # copy's "Declare after computing" is ALSO a dead path
            # on a tombstone (generate_f5 refuses EXPIRED
            # post-P233) — the branch fires BEFORE the pool check.
            raise ValidationError(
                "Cannot declare on the 'EXPIRED' return — the IRAS "
                "request was deleted (expired) and this row is a "
                "retired tombstone: the reg 29(3) declaration rides "
                "a live request, never a retired one. The successor "
                "F7 (minted at the retirement) is the period's live "
                "request — declare on it after computing; if none "
                "was minted, request a fresh F7 on the period's "
                "FILED/AMENDED record.",
                code="return_expired_undeclarable",
            )
        if gst_return.status in ("FILED", "AMENDED"):
            raise ValidationError(
                f"Cannot declare on the '{gst_return.status}' return — the "
                "filed return is the statutory record and is immutable. "
                "The reg 29(3) declaration must precede the filing.",
                code="return_filed_immutable",
            )
        box3 = gst_return.box3_exempt_supplies or Decimal("0")
        reg33 = gst_return.exempt_reg33_supplies or Decimal("0")
        pool = box3 - reg33
        if pool <= 0 or value > pool:
            raise ValidationError(
                f"The declared incidental value ({value}) cannot exceed the "
                "period's NON-regulation-33 exempt supplies "
                f"(Box 3 {box3} − the regulation-33 figure {reg33} = "
                f"{pool}) — the formula's N2 note: regulation 33 exempt "
                "supplies are never deductible, and there is nothing to "
                "deduct without exempt supplies. Declare after computing, "
                "and never above the pool.",
                code="incidental_exceeds_exempt",
            )
        gst_return.exempt_incidental_supplies = value
        timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
        note = (
            f"[{timestamp}] reg 29(3) incidental-exempt declaration: S${value} — {reason.strip()}"
        )
        gst_return.notes = f"{gst_return.notes}\n{note}" if gst_return.notes else note
        gst_return.save(update_fields=["exempt_incidental_supplies", "notes"])
        return gst_return

    @staticmethod
    def review_return(
        org_id: UUID,
        return_id: UUID,
        reviewed_by_id: UUID,
        boxes: dict[str, Decimal] | None = None,
        override_reason: str | None = None,
    ) -> GSTReturn:
        """
        Mark a computed return as reviewed (COMPUTED -> REVIEWED).

        P319/A (r3's M-01, the full segregation shape — the
        store-overrides-pre-review leg): the optional ``boxes`` payload
        lets the REVIEWER supply the FINAL figures under the review
        transaction — the corrected computed boxes and the manual
        sections (9-12/15-21) — so the review stamps certify the
        figures that will file. The file-time divergence refusal
        (``reviewed_boxes_divergent``) is the matching gate. A plain
        review (no boxes) stays a plain review.
        """
        # P18/BE-H1: same TOCTOU shape as generate_f5 — the COMPUTED gate
        # + save must hold the row lock, else a concurrent file_return()
        # commit lands between them and the review save overwrites FILED.
        # P319/A: the box-NAME validation rides the same early lane the
        # file seam's own H-12 gate rides (an unknown key surfaces before
        # the row lock, whether or not a reason is present).
        if boxes:
            for box_name in boxes:
                if box_name not in OVERRIDABLE_BOX_FIELDS:
                    raise ValidationError(
                        f"Invalid box name '{box_name}'. Only F5 box fields may be overridden."
                    )
        reason = (override_reason or "").strip()
        if boxes and len(reason) < 10:
            raise ValidationError(
                "Reviewing with revised box figures requires an "
                "override_reason (at least 10 characters) — the evidence "
                "trail for figures that differ from the computed subledger."
            )
        with transaction.atomic():
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            if gst_return.status != "COMPUTED":
                raise ValidationError(
                    f"Cannot review return with status '{gst_return.status}'. "
                    "Only COMPUTED returns can be reviewed."
                )

            # P333 (Wave E2): a COMPUTED F7 past its request window never
            # reviews — the same typed refusal the file seam carries (the
            # pre-P333 shape certified figures IRAS would refuse to receive).
            _refuse_expired_f7_request(gst_return)

            if boxes:
                # snapshot the computed values BEFORE the reviewer's
                # figures apply — the delta trail needs what the
                # subledger said (the P14/H-05b shape, mirrored).
                computed_snapshot = {
                    box_name: getattr(gst_return, box_name, None) for box_name in boxes
                }
                for box_name, value in (boxes or {}).items():
                    box_value = _validate_override_box_value(box_name, value)
                    setattr(gst_return, box_name, box_value)
                # the derived identities re-derive under the review's own
                # write (the DB CHECKs enforce them at the UPDATE — the
                # same four the file lane recomputes).
                gst_return.box4_total_supplies = (
                    gst_return.box1_std_rated_supplies
                    + gst_return.box2_zero_rated_supplies
                    + gst_return.box3_exempt_supplies
                )
                gst_return.box8_net_gst = (
                    gst_return.box6_output_tax - gst_return.box7_input_tax_claimable
                )
                _igds_approved = _derive_igds_boxes(gst_return, org_id)
                # P201's own gate, on the review seam now: a non-IGDS
                # org's box19/box21 figures refuse the IGDS-only section
                # (the file lane's identical typed refusal — the p206
                # family's own exhibit, at the reviewer's write).
                if not _igds_approved and (
                    (gst_return.box19_deferred_import_gst or Decimal("0")) != Decimal("0")
                    or (gst_return.box21_imports_under_scheme or Decimal("0")) != Decimal("0")
                ):
                    raise ValidationError(
                        "Boxes 18-21 are the IGDS-only section of the F5 "
                        "return — this organisation is not IGDS-approved, so "
                        "a nonzero Box 19 (deferred import GST) or Box 21 "
                        "(imports under scheme) cannot be reviewed into the "
                        "figures. File the MES figures in Box 9 (total "
                        "taxable purchases — the operator's own channel), "
                        "or obtain IGDS approval for the organisation "
                        "before this section is used.",
                        code="igds_section_requires_approval",
                    )
                # the P146/P179 negative gate on the as-reviewed figures
                negative_boxes = [
                    field
                    for field in NON_NEGATIVE_BOX_FIELDS
                    if _box_is_negative(gst_return, field)
                ]
                if negative_boxes:
                    raise ValidationError(
                        f"Net negative box value(s): {', '.join(sorted(negative_boxes))}. "
                        "IRAS does not allow negative amounts in Box 13 (Revenue) — "
                        "every other box accepts a minus sign where the figure is "
                        "genuinely negative (the credit-note shape); restate Box 13 "
                        "from the P&L revenue basis instead of reviewing it negative.",
                        code="negative_box_value",
                    )
                # the evidence trail (the P14 shape, on the review's own
                # write): the reason + the computed-vs-reviewed deltas.
                deltas = []
                for box_name, reviewed_value in boxes.items():
                    computed_value = computed_snapshot.get(box_name)
                    if (
                        computed_value is not None
                        and Decimal(str(reviewed_value)) != computed_value
                    ):
                        deltas.append(
                            f"{box_name}: computed={computed_value} "
                            f"reviewed={Decimal(str(reviewed_value))}"
                        )
                trail = f"REVIEWED FIGURES: {reason}\n" + (
                    "\n".join(deltas) if deltas else "no material deltas vs computed"
                )
                gst_return.notes = (
                    f"{gst_return.notes}\n{trail}" if gst_return.notes else trail
                )
                # P324/N-2 (r5's demanded shape): the structured
                # review evidence — the per-box records ({box,
                # computed, reviewed, reviewer, reason, at}) the
                # filing declaration's overrides array builds from
                # (never only the free-text notes line). The records
                # carry the full evidence: who reviewed, why, when,
                # and the computed-vs-reviewed pair per box.
                review_stamp = timezone.now()
                review_records = []
                for box_name, reviewed_value in boxes.items():
                    computed_value = computed_snapshot.get(box_name)
                    review_records.append(
                        {
                            "box": box_name,
                            "computed": _declaration_value(computed_value),
                            "reviewed": _declaration_value(
                                Decimal(str(reviewed_value))
                            ),
                            "reviewer": str(reviewed_by_id),
                            "reason": reason,
                            "at": review_stamp.isoformat(),
                        }
                    )
                gst_return.review_evidence = {
                    "reviewed_by": str(reviewed_by_id),
                    "reviewed_at": review_stamp.isoformat(),
                    "overrides": review_records,
                }

            gst_return.status = "REVIEWED"
            gst_return.reviewed_at = timezone.now()
            gst_return.reviewed_by_id = reviewed_by_id
            gst_return.save()

        return gst_return

    @staticmethod
    def file_return(
        org_id: UUID,
        return_id: UUID,
        filed_by_id: UUID,
        filing_reference: str | None = None,
        boxes: dict[str, Decimal] | None = None,
        override_reason: str | None = None,
        actor_sid: str | None = None,
        residual_acknowledged: bool = False,
    ) -> GSTReturn:
        """
        File a GST return.

        Args:
            org_id: Organisation ID
            return_id: GST return ID
            filed_by_id: User ID who filed
            filing_reference: IRAS filing reference number
            boxes: Optional override box amounts (allow-listed)
            override_reason: REQUIRED with boxes (P14/H-05b) — the evidence
                trail; persisted into notes together with the
                computed-vs-filed deltas
            residual_acknowledged: P325/L-3 (r5's register row): the
                filer's attestation for the zero-basis residual state —
                a return with residual input tax and NO attribution
                basis (rate None) refuses without it (the typed
                ``residual_input_tax_unacknowledged`` gate) and
                carries it on the declaration with it.

        Returns:
            Filed GSTReturn instance
        """
        # P179 (audit report 1's AUD-10): a PROVIDED-but-blank reference
        # refuses typed at the service boundary — P176 closed the API
        # serializer's hole, but ``iras_confirmation = filing_reference
        # or ""`` still let a CLI/Celery/shell caller file a statutory
        # record with an empty myTax acknowledgement. The ``None``
        # default stays the P176 registered doctrine's internal-caller
        # contract (the corpus constructs filings directly); a blank
        # STRING is never legitimate evidence.
        if filing_reference is not None and not filing_reference.strip():
            raise ValidationError(
                "filing_reference may not be blank — IRAS e-filing always "
                "yields an acknowledgement reference; record it (the "
                "statutory evidence the P151 declaration promises).",
                code="filing_reference_blank",
            )
        # P243 (ADR-4, the 2026-12-18 audits' M06/M07 rows): the UEN
        # statutory-use gate — the org-level require_verified_uen_filing
        # knob (the P208 four-eyes precedent). Knob ON: a PENDING or
        # effectively-EXPIRED claim refuses typed; VERIFIED and LEGACY
        # (the pre-rung bridge) proceed; knob OFF (the default) keeps
        # the demo/sandbox posture.
        from apps.core.services.org_policy_service import (
            require_verified_uen_enabled,
        )

        if require_verified_uen_enabled(org_id):
            from apps.core.services import uen_claim_service

            org_row = Organisation.objects.filter(id=org_id).first()
            if org_row is not None:
                position = uen_claim_service.get_uen_claim_position(org_row)
                if position["claim_status"] in ("PENDING", "EXPIRED"):
                    raise ValidationError(
                        "The organisation's UEN reservation is "
                        f"{position['claim_status']} — an unverified "
                        "reservation cannot reach the statutory filing "
                        "workflow (require_verified_uen_filing is on). "
                        "Have an operator verify the claim "
                        "(uen_claim_admin --verify) or turn the policy "
                        "off.",
                        code="uen_claim_unverified",
                    )

        # P14/H-05b: box NAMES are validated first (the H-12 allow-list is
        # the older contract — an unknown key must surface as an invalid-box
        # error even when the request also lacks an override reason), then
        # overrides without a real reason are refused — the filed figures
        # may legitimately diverge from the computed subledger (bad-debt
        # relief, tourist refunds, pre-registration claims), but never
        # without an evidence trail.
        if boxes:
            for box_name in boxes:
                if box_name not in OVERRIDABLE_BOX_FIELDS:
                    raise ValidationError(
                        f"Invalid box name '{box_name}'. Only F5 box fields may be overridden."
                    )
        override_reason = (override_reason or "").strip()
        if boxes and len(override_reason) < 10:
            raise ValidationError(
                "Filing with box overrides requires an override_reason "
                "(at least 10 characters) — the evidence trail for figures "
                "that differ from the computed subledger."
            )

        # P108 (R2-H-01c): the review gate. Filing with a `boxes` payload
        # — the filer WRITING figures the subledger did not compute,
        # whether they diverge from computed boxes (1-8/13/14) or fill
        # the manual-only ones (9-12/15-21) with no computed counterpart
        # at all — must pass the human review transition first. The
        # pre-P108 seam: a mis-stated return could be filed straight
        # from COMPUTED, figures presented as computed. The audit's own
        # remedy ("cross-validate manual boxes or mark
        # DRAFT-until-reviewed") — the REVIEWED status is the gate that
        # already existed unrouted-for-overrides. Enforced under the row
        # lock below (one source of truth, no TOCTOU against a
        # concurrent review).

        with transaction.atomic():
            # P16/BE-L3: lock the return row — concurrent file/amend on the
            # same return interleaved (FILED->AMENDED->FILED re-ordering,
            # notes lost-update).
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            # P193 (report 1's H-1 / report 2's H-02): the double-
            # declaration gate at FILE — the statutory mutation must
            # refuse the same overlap the compute gate refuses (the
            # audit's own named regression: file_refused_when_
            # overlapping_filed_period_exists).
            _refuse_overlapping_filed_p193(org_id, gst_return)

            # P325/L-3 (r5's register row, the P319/C warning's own
            # filing-seam half): the zero-basis residual state —
            # residual input tax exists with NO attribution basis
            # (compute_apportionment's fail-closed total<=0 lane, rate
            # None) — must never file silently un-attributed (the
            # audit's "not blocked or acknowledged"). The filer's own
            # attestation is the acknowledged lane (never a hard
            # block — the statutory act proceeds with it): the typed
            # refusal names the state and the same remedy copy the
            # serializer warning carries; WITH the flag the filing
            # proceeds and the declaration records who attested, when.
            # Quiet when the residual is zero or a real rate exists
            # (the warning pair's own quiet conditions mirrored).
            if (
                (gst_return.residual_input_tax or Decimal("0")) > 0
                and gst_return.apportionment_rate is None
                and not residual_acknowledged
            ):
                raise ValidationError(
                    "Residual input tax S$"
                    f"{gst_return.residual_input_tax} has no attribution "
                    "basis this period (no supplies — nothing was "
                    "apportioned into Box 7). Acknowledge the "
                    "un-attributed residual to file (residual_acknowledged "
                    "= true — the filer's attestation on the declaration), "
                    "or apply a tax-approved longer-period rate via the "
                    "box override with workings (the same evidence-trail "
                    "lane the review warning names), or let the residual "
                    "wait for a period with supplies — never a silent "
                    "filing of the no-basis state.",
                    code="residual_input_tax_unacknowledged",
                )

            # P195 (report 2's M-07): the F8 finalization gate — the
            # final return cannot complete the registration's record
            # while unfiled F5s remain inside the registration's life
            # (IRAS Cancelling GST Registration: "File all outstanding
            # GST returns"). F8-CONDITIONAL: an F5's own filing is
            # untouched. Under the row lock with the P193 gate (no
            # TOCTOU). An org with gst_dereg_date cleared has no bound
            # to enforce — the gate skips (the row's own period_end
            # still governs the P145 gates below).
            if gst_return.return_type == "F8":
                org_dereg = (
                    Organisation.objects.filter(id=org_id)
                    .values_list("gst_dereg_date", flat=True)
                    .first()
                )
                if org_dereg is not None:
                    outstanding = _outstanding_f5s(org_id, org_dereg)
                    if outstanding:
                        first = outstanding[0]
                        raise ValidationError(
                            f"Cannot file the F8 final return while "
                            f"{len(outstanding)} GST return(s) remain "
                            f"unfiled — e.g. the F5 for {first.period_start} "
                            f"→ {first.period_end} (status "
                            f"'{first.status}'). File all outstanding GST "
                            "returns first (IRAS Cancelling GST "
                            "Registration).",
                            code="outstanding_returns_unfiled",
                        )
                # P232 (LSG9-M04 — the filing-completeness gate): the
                # retained-asset declaration must be RESOLVED before
                # the F8 files — the explicit zero/exception
                # declaration or the complete schedule's stated total
                # (declare_final_return's own cross-checks). A NULL
                # declaration is an UNRESOLVED one (the audit's
                # acceptance line: "unresolved declarations cannot
                # file"); the schedule-mutation staleness closure
                # (add/remove_retained_asset) voids a stale
                # declaration back to NULL — the re-declare is the
                # remedy.
                if gst_return.retained_asset_declaration is None:
                    raise ValidationError(
                        "Cannot file the F8 final return without the "
                        "retained-asset declaration — declare the "
                        "explicit zero ('no retained assets'), the "
                        "going-concern exception, or the schedule's "
                        "stated total first (POST "
                        "returns/{id}/declare-final/): IRAS requires "
                        "output tax on qualifying retained assets "
                        "above S$10,000 in Boxes 1 and 6, and the "
                        "declaration is the completeness evidence.",
                        code="retained_assets_undeclared",
                    )
                # P237/M04 (LSG13-M01 / LSG15-M05 — the
                # audit-recommended minimum): the exact-box gate. The
                # declaration's presence was the only retained-asset
                # blocker; a qualifying claimed-or-acquired OMV
                # exceeding S$10,000 (IRAS: output tax is due on the
                # WHOLE value) could file with Boxes 1/6 both zero.
                # The gate derives the qualifying conjunct sum from
                # the SCHEDULE (the declaration's own cross-check
                # already pins it equal — P195/H-06), and when the
                # sum EXCEEDS the threshold and neither the
                # explicit-none nor the going-concern exception
                # declaration stands, Box 1 must carry at least the
                # qualifying OMV and Box 6 at least the 9% output
                # tax quantized to CENTS (the filing-presentation
                # precision — the reports' own S$900.00 on the
                # S$10,000.01 case). Over-statement stays fileable
                # (the period's own supplies ride the same boxes);
                # the gate rejects MISSING/UNDERSTATED only. The
                # auto-include compute + the cross-cancellation
                # straddle family stay REGISTERED (their own wave).
                _decl = gst_return.retained_asset_declaration or {}
                if not _decl.get("retained_assets_none") and not _decl.get(
                    "going_concern_exception"
                ):
                    _qualifying = sum(
                        (
                            a.open_market_value
                            for a in RetainedAsset.objects.filter(return_obj_id=gst_return.id)
                            if a.input_tax_claimed or a.acquired_as_going_concern
                        ),
                        Decimal("0"),
                    )
                    if _qualifying > Decimal("10000"):
                        # P319/E2 (r3's I-03): the gate's expected tax
                        # derives the same rate the compute derives (the
                        # SR code in force at the return's tax point).
                        _expected_tax = (
                            _qualifying
                            * _sr_rate_at(org_id, gst_return.period_end)
                        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

                        # the EFFECTIVE as-filed figures: a tendered
                        # reviewed override (applied at the FILED
                        # mutation BELOW — Decimal(str(v)), the same
                        # coercion) wins over the row's current
                        # figure; an unparseable tendered value falls
                        # back to the row figure and the mutation's
                        # own typed parse error refuses it moments
                        # later (the gate never crashes first).
                        def _effective(box_name: str, row_value: Decimal | None) -> Decimal:
                            tendered = (boxes or {}).get(box_name)
                            if tendered is None:
                                return row_value or Decimal("0")
                            try:
                                return Decimal(str(tendered))
                            except (TypeError, ValueError, ArithmeticError):
                                return row_value or Decimal("0")

                        _box1 = _effective(
                            "box1_std_rated_supplies",
                            gst_return.box1_std_rated_supplies,
                        )
                        _box6 = _effective("box6_output_tax", gst_return.box6_output_tax)
                        if _box1 < _qualifying or _box6 < _expected_tax:
                            raise ValidationError(
                                "The F8 final return cannot file with "
                                "incomplete retained-asset boxes — the "
                                f"qualifying claimed-or-acquired OMV "
                                f"S${_qualifying} exceeds S$10,000 and "
                                "IRAS requires output tax on the whole "
                                f"value: route the supply via Box 1 (at "
                                f"least S${_qualifying}) with the GST in "
                                f"Box 6 (at least S${_expected_tax} at "
                                "the standard rate in force at the tax "
                                "point) — file with reviewed box figures "
                                "carrying the deemed supply. The "
                                "going-concern exception (the whole "
                                "business transferred to a GST-registered "
                                "person) and the explicit-none declaration "
                                "are the exception paths.",
                                code="retained_asset_boxes_incomplete",
                            )

            # P137/H-02 (the second leg): the step-up gate — the MFA-enabled
            # filer needs a fresh 5-minute re-verification window (the
            # GitHub-sudo pattern) before the FILED mutation; the non-MFA
            # actor is untouched (the opt-in zero-regression contract).
            # AFTER the row lock (no TOCTOU against the status reads below),
            # BEFORE the FILED mutation.
            from apps.core.services import mfa_service

            mfa_service.require_step_up(filed_by_id, scope="filing", sid=actor_sid)

            # P237/M07 (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09
            # — the filing-governance secure default): under the
            # strict deployment profile (``REQUIRE_FILING_MFA`` —
            # production defaults ON, the dev/testing profiles keep
            # the P150 grandfather doctrine) a factor-less
            # PRIVILEGED filer is refused even inside the enrolment
            # grace — statutory filing waits for the factor. The
            # factor-holding filer is untouched (the step-up window
            # above governs); the unprivileged tier is untouched
            # (the opt-in contract). The sole-filer break-glass
            # record stays REGISTERED (its own wave).
            from django.conf import settings as dj_settings

            if dj_settings.REQUIRE_FILING_MFA and (
                mfa_service.filing_actor_is_factorless_privileged(filed_by_id)
            ):
                raise ValidationError(
                    "Multi-factor authentication is required before "
                    "filing — this deployment refuses a factor-less "
                    "privileged filer (the enrolment grace does not "
                    "carry statutory filing). Enrol a second factor "
                    "first (POST /api/v1/auth/mfa/ — TOTP or a "
                    "passkey), verify it, and re-file with the fresh "
                    "step-up window.",
                    code="filing_mfa_required",
                )

            if gst_return.status not in FILEABLE_STATUSES:
                # P201 (audit _7 R5-L4): the copy branches on status —
                # a FILED/AMENDED record's honest remedy is the F7
                # amendment flow, never "compute the return first"
                # (the pre-fix copy was nonsense for an already-filed
                # statutory record).
                if gst_return.status in ("FILED", "AMENDED"):
                    raise ValidationError(
                        f"Cannot file return with status '{gst_return.status}' — "
                        "the statutory record is already filed and never "
                        "re-files. Corrections go through the amendment "
                        "flow: request an F7 for this period (POST /api/v1/"
                        "{org_id}/gst/returns/{id}/request-f7/) and file "
                        "the correction as its own record.",
                        code="return_already_filed",
                    )
                if gst_return.status == "EXPIRED":
                    # P234/Y2: the tombstone never files, and the
                    # generic branch's "compute the return first" is a
                    # dead path post-P233 (generate_f5 refuses EXPIRED)
                    # — the exact remedy-chain residue class the P233
                    # Z1 finding condemned, on this seam.
                    raise ValidationError(
                        "Cannot file return with status 'EXPIRED' — the "
                        "IRAS request was deleted (expired) and this row "
                        "is a retired tombstone: the tombstone never "
                        "files. The successor F7 (minted at the "
                        "retirement) is the period's live request — file "
                        "the correction as its own record; if none was "
                        "minted, request a fresh F7 on the period's "
                        "FILED/AMENDED record (POST /api/v1/{org_id}/gst/"
                        "returns/{id}/request-f7/ — the FILED/AMENDED "
                        "source, never the tombstone).",
                        code="return_expired_unfileable",
                    )
                # P237/W11 (the standing register's stale-DRAFT-F7 gate
                # order): the F7-expiry gate rides HERE — after the
                # FILED/AMENDED and EXPIRED branches (their remedies are
                # the honest answers for those statuses), BEFORE the
                # generic compute-first raise. The pre-P237 order put
                # the expiry gate one block deeper, so a DRAFT F7 past
                # its window answered "compute the return first" — the
                # operator computed a request IRAS had already deleted
                # and only then met the expiry refusal. The expiry
                # truth precedes the compute remedy for every unfiled
                # status (DRAFT/COMPUTED/REVIEWED alike).
                # The gate itself is P231 (b1 — LSG9-M03). IRAS:
                # "submit your GST F7 within 14 days" of the request —
                # the request is DELETED if the F7 is not submitted in
                # the window (an IRAS officer may provide a different
                # deadline — the auditor exception rides the EXTENSION
                # seam before filing, never a filing-time parameter:
                # the deadline is a property of the request, and the
                # person extending it is not the filer). Filing ON the
                # due date is inside the window; the day after refuses.
                # F5/F8 statutory due dates are NOT request expiries
                # (a late F5 files with its late evidence — the
                # filed_late disclosure family) — the gate is F7-only
                # by construction.
                _refuse_expired_f7_request(gst_return)
                raise ValidationError(
                    f"Cannot file return with status '{gst_return.status}' — "
                    "compute the return first (POST /api/v1/{org_id}/gst/"
                    "returns/{id}/ — the generation seam — transitions it "
                    "to COMPUTED; a never-computed return cannot be "
                    "filed)."
                )

            # P237/W11 (the fileable-status half): a COMPUTED/REVIEWED
            # stale F7 refuses HERE (the pre-P237 placement of the
            # gate — kept for the fileable statuses; the DRAFT half
            # rides inside the status block above, before the generic
            # compute-first raise, so the expiry truth precedes the
            # compute remedy on every unfiled status).
            # P333 (Wave E2): the shared predicate/refusal (the one date
            # logic for the file, compute and review seams).
            _refuse_expired_f7_request(gst_return)

            # P267 (the audits' GST-04, report 11 — "check both limits
            # at submission"): the five-year correction window gates
            # BOTH creation seams (amend_return, request_f7 — the P257
            # calendar-anniversary helper) but never the FILE seam: an
            # F7 requested inside the window could sit COMPUTED while
            # the fifth anniversary passed, and the filing was
            # accepted — the internal workflow's availability implying
            # an ordinary correction was still timely when IRAS would
            # refuse it. The gate is the creation seams' own twin, at
            # the only non-test mutation to FILED. F7-ONLY by
            # construction (an ordinary late F5 keeps its filed_late
            # disclosure family — the 14-day gate's own doctrine;
            # F5/F8 statutory due dates are NOT correction windows).
            # The boundary day accepts (the inclusive-boundary doctrine
            # the creation seams carry); the 14-day extension seam
            # moves only the request's own lifetime, never this
            # horizon. NO exception policy is invented here — the
            # documented-IRAS-exception seam beyond the statutory
            # horizon stays the tax-owner's registered decision.
            if gst_return.return_type == "F7" and gst_return.period_end is not None:
                window_close = _f7_correction_window_close(gst_return.period_end)
                if timezone.localdate() > window_close:
                    raise ValidationError(
                        "This F7 cannot be filed: the period closed "
                        f"{gst_return.period_end.isoformat()} and the "
                        "five-year correction window closed "
                        f"{window_close.isoformat()} — IRAS does not "
                        "accept corrections beyond five years from the "
                        "period close (the request was mintable inside "
                        "the window; the filing is not).",
                        code="f7_correction_window_expired",
                    )

            # P154 (audit 1's M-07): the segregation-of-duties gate —
            # the reviewer and the filer must be different people when
            # the org has a second accepted filing-capable member: the
            # control the audit trail advertises (a human review before
            # filer-written figures) cannot be self-approved. The
            # single-filer org exception is EXPLICIT: a one-person org
            # cannot conjure a second filer — the filing proceeds
            # (the documented exception, this code + the API guide row).
            # The gate fires only on the REVIEWED path — a COMPUTED
            # return carries no reviewer stamps (the P108 override gate
            # owns the filer-written-figures class).
            #
            # P208 (audit 2's R9-M2): the four-eyes toggle — the
            # org-level maker-checker knob (require_four_eyes_filing,
            # the P157 policy registry's own key). Knob ON: the
            # reviewer==filer refusal fires REGARDLESS of the member
            # census — the strict mode; the single-user org must bring
            # a second filing-capable member (or the org manager turns
            # the knob off — the toggle IS the documented single-user
            # fallback). Knob off/absent: the P154 count-based gate
            # keeps its own doctrine, unchanged.
            #
            # P241/M07-deeper (ADR-P241, LSG11-M05 / LSG13-M05 /
            # LSG14-M02 / LSG15-M09): the sole-filer break-glass
            # carve-out — the SOLE-FILER strict-knob shape ALONE. When
            # the knob is ON, reviewer==filer, and the org's
            # filing-capable census < 2 (the org CANNOT produce a
            # second filer), an ACTIVE core.filing_break_glass record
            # lets the filing PROCEED — the explicit, time-limited,
            # expiring, audited, operator-reviewed emergency grant the
            # four reports demanded ("require an explicit time-limited
            # sole-filer break-glass record with expiry and
            # independent review"), replacing the standing knob-off
            # downgrade as the per-incident remedy. The filing emits
            # its critical FILING_BREAK_GLASS_USED row at the FILED
            # mutation (the statutory record names its break-glass
            # evidence). The census is re-read HERE — a record created
            # as the sole filer never survives a second member
            # joining; the count gate and every MFA refusal are NEVER
            # break-glass-able (the record substitutes no credential).
            from apps.core.services.org_policy_service import (
                four_eyes_filing_enabled,
            )

            _four_eyes = four_eyes_filing_enabled(org_id)
            _can_file_census = _org_can_file_count(org_id)
            _reviewer_is_filer = (
                gst_return.reviewed_by_id is not None and gst_return.reviewed_by_id == filed_by_id
            )
            _break_glass_used: object | None = None
            if _reviewer_is_filer and (_four_eyes or _can_file_census >= 2):
                if _four_eyes and _can_file_census < 2:
                    from apps.core.services import (
                        filing_break_glass_service,
                    )

                    _break_glass_used = filing_break_glass_service.active_break_glass(org_id)
                if _break_glass_used is None:
                    raise ValidationError(
                        "The reviewer and the filer must be different "
                        "people "
                        + (
                            "(four-eyes filing is ENFORCED for this "
                            "organisation — the require_four_eyes_filing "
                            "policy is on; the sole filer must either add "
                            "a second filing-capable member, record the "
                            "explicit sole-filer break-glass (POST "
                            "/api/v1/{org_id}/filing-break-glass/ — the "
                            "time-limited, audited, operator-reviewed "
                            "emergency record), or the org manager turns "
                            "the policy off): this return was reviewed by "
                            "the filing member."
                            if _four_eyes and _can_file_census < 2
                            else "(four-eyes filing is ENFORCED for this "
                            "organisation — the require_four_eyes_filing "
                            "policy is on): this return was reviewed by "
                            "the filing member, and the organisation has "
                            "other filing-capable members. Have a "
                            "different member with filing rights file "
                            "this return, or have them review it."
                            if _four_eyes
                            else "(segregation of duties): this return "
                            "was reviewed by the filing member, and the "
                            "organisation has other filing-capable "
                            "members. Have a different member with "
                            "filing rights file this return, or have "
                            "them review it."
                        ),
                        code="reviewer_filer_same",
                    )

            # P208 (audit report 1's F-06): the Box-13 variance gate —
            # a COMPUTED return whose box13_gl_variance is nonzero
            # refuses the FILED transition with the typed
            # box13_variance_review_required: the P183 compute's own
            # warning ("review the reconciliation before filing")
            # becomes the gate it always claimed to be. The REVIEWED
            # transition IS the human attestation the warning demands
            # (a REVIEWED return still files); a zero-variance COMPUTED
            # return still files directly (the gate fires ONLY on the
            # nonzero divergence — the audit's own remedy shape:
            # "require REVIEWED when box13_gl_variance != 0").
            if (
                gst_return.status == "COMPUTED"
                and (gst_return.box13_gl_variance or Decimal("0")) != 0
            ):
                raise ValidationError(
                    "Box 13 (the P&L revenue basis) diverges from the "
                    f"document-sum basis by {gst_return.box13_gl_variance} "
                    "— the variance must be attested before the statutory "
                    "record files: pass the REVIEWED transition (the "
                    "review IS the attestation the compute's own warning "
                    "demands), or recompute after reconciling the GL "
                    "(the force recompute refreshes the variance under "
                    "the same lock).",
                    code="box13_variance_review_required",
                )

            # P145 (audit 1's H-02, gate 2): an OPEN period cannot be
            # filed — the books are still live and the DB period-lock
            # trigger would freeze them mid-flight. The SGT date-line
            # doctrine: timezone.localdate(), never date.today().
            if timezone.localdate() <= gst_return.period_end:
                first_fileable_day = gst_return.period_end + timedelta(days=1)
                raise ValidationError(
                    "Cannot file a return whose period is still open "
                    f"(period ends {gst_return.period_end}; the first "
                    f"fileable day is {first_fileable_day}). File after "
                    "the period has ended."
                )

            # P145 (audit 1's H-02, gate 3): the staleness gate — the
            # filed figures must match the books at filing time. Any
            # document whose TAX POINT (the computation's own
            # COALESCE(tax_point_date, document_date) basis) sits in
            # the period, written after computed_at (or any journal
            # entry dated in the period posted after it) makes the
            # computation stale; the remedy is the recompute
            # (generate_f5's force path refreshes computed_at under the
            # same lock discipline). The audit's own shape: "refuse
            # when any document/journal dated in the period is newer
            # than computed_at". (Journal entries are immutable — their
            # created_at IS the write stamp.)
            # P179 (audit report 1's AUD-05): the predicate moves to
            # the computation's OWN date basis — the pre-P179 shape
            # filtered on issue_date (document_date) alone, so a
            # payment allocation moving a later-dated invoice's tax
            # point INTO the period (the IRAS earlier-of rule) slipped
            # past the gate and the return filed with figures that
            # omitted that supply (Boxes 1/6 understated).
            if gst_return.computed_at is not None:
                from django.db.models import Q

                from apps.core.models import InvoiceDocument, JournalEntry

                period_basis = Q(
                    tax_point_date__range=(
                        gst_return.period_start,
                        gst_return.period_end,
                    )
                ) | Q(
                    tax_point_date__isnull=True,
                    issue_date__range=(
                        gst_return.period_start,
                        gst_return.period_end,
                    ),
                )
                stale_document = InvoiceDocument.objects.filter(
                    period_basis,
                    org_id=org_id,
                    updated_at__gt=gst_return.computed_at,
                ).exists()
                stale_journal = JournalEntry.objects.filter(
                    org_id=org_id,
                    entry_date__gte=gst_return.period_start,
                    entry_date__lte=gst_return.period_end,
                    created_at__gt=gst_return.computed_at,
                ).exists()
                if stale_document or stale_journal:
                    raise ValidationError(
                        "Cannot file a stale computation — the books changed "
                        "after the return was computed (a document or journal "
                        "entry dated in the period was written after "
                        f"{gst_return.computed_at:%Y-%m-%d %H:%M} UTC). "
                        "Recompute the return first (POST /api/v1/{org_id}/"
                        "gst/returns/{id}/?force=true — the generation "
                        "seam)."
                    )

            # P108 (R2-H-01c): the review gate, under the row lock —
            # filer-written figures (any `boxes` payload) require the
            # REVIEWED transition first. Plain filings of the computed
            # figures (no boxes) remain review-free.
            if boxes and gst_return.status != "REVIEWED":
                raise ValidationError(
                    f"Cannot file return with status '{gst_return.status}' and "
                    "box overrides — filer-written figures require the review "
                    "gate first (POST /gst/returns/{id}/review/ transitions "
                    "the return to REVIEWED; plain filings of the computed "
                    "figures need no review)."
                )

            # P319/A (r3's M-01, the full segregation shape — the
            # refuse-different-figures leg): a REVIEWED row's figures
            # are the figures the reviewer certified; a file-time box
            # tender that DIVERGES from them files figures the reviewer
            # never saw. The corrections route through the review seam
            # itself (review_return's own `boxes` payload — the
            # store-overrides-pre-review leg) or the force-recompute +
            # re-review loop. Identical tenders stay fileable (the
            # operator's box-by-box confirmation no-op).
            if boxes and gst_return.reviewed_at is not None:
                divergent_boxes = []
                for box_name, tendered_value in (boxes or {}).items():
                    try:
                        tendered = Decimal(str(tendered_value))
                    except (TypeError, ValueError, ArithmeticError):
                        # the tender's own parse refusal fires moments
                        # later in the apply loop — the divergence gate
                        # only judges parseable tenders.
                        continue
                    reviewed_value = getattr(gst_return, box_name, None)
                    if reviewed_value is None:
                        reviewed_value = Decimal("0")
                    if tendered != reviewed_value:
                        divergent_boxes.append(box_name)
                if divergent_boxes:
                    raise ValidationError(
                        "The return was reviewed with different figures — "
                        "the figures actually filed must be the figures the "
                        f"reviewer saw ({', '.join(sorted(divergent_boxes))} "
                        "diverge). This row is already REVIEWED and cannot "
                        "be re-reviewed — the honest remedies: file the "
                        "matching figures as-is (a confirming tender that "
                        "matches the reviewed figures still files, "
                        "box-by-box), or force-recompute the corrected books "
                        "(POST the generation seam with force_recalculate "
                        "— the row regresses to COMPUTED, the review stamps "
                        "clear, and the fresh figures can be reviewed "
                        "again).",
                        code="reviewed_boxes_divergent",
                    )

            # P125 (audit 2's H-02 "gating behind REVIEWED" leg): a
            # return whose computed figures ride legacy fallback data
            # (unstamped document lines — for FX documents the SGD
            # statutory boxes may be misstated) must pass the explicit
            # review transition before ANY filing, plain or
            # overridden. The P108 gate above covers filer-written
            # figures; this closes the plain path for fallback-riding
            # returns. The normal stamped case (count 0) is unchanged.
            # The gate is satisfable two ways: the review transition
            # (the human acknowledgment) or re-stamping the documents
            # and recomputing (the count shrinks to 0 and the plain
            # path reopens).
            if (gst_return.legacy_fallback_rows or 0) > 0 and gst_return.status != "REVIEWED":
                raise ValidationError(
                    f"Cannot file return with status "
                    f"'{gst_return.status}' — its computed figures ride "
                    f"{gst_return.legacy_fallback_rows} legacy fallback "
                    "row(s) (unstamped document lines; for FX documents "
                    "the SGD statutory boxes may be misstated). Review "
                    "the return first (POST /gst/returns/{id}/review/ "
                    "transitions it to REVIEWED) or re-stamp the "
                    "documents and recompute."
                )

            # P14/H-05b: snapshot the computed values BEFORE the overrides
            # apply — the delta trail needs what the subledger said.
            # P151/H-02: the declaration's snapshot is the FULL 21-box
            # form (the cryptographic proof covers the whole record, not
            # just the overridden boxes); the per-box delta trail keeps
            # the override-only view.
            computed_snapshot = {
                box_name: getattr(gst_return, box_name, None) for box_name in (boxes or {})
            }
            # P324/N-2 (r5's headline): the declaration's
            # computed_baseline is the COMPUTE'S OWN WORD — the
            # immutable persisted snapshot (frozen at generate_f5,
            # before any review lane wrote the row), NEVER the row
            # the review already overwrote (the pre-fix declaration
            # recorded REVIEWED figures as "computed" and hashed the
            # wrong baseline). A pre-v1.2.105 row (NULL snapshot —
            # no compute-time snapshot exists) falls back to the
            # row-at-filing read with the honest ``row_at_filing``
            # disclosure (the P151 NULL-declaration tolerance
            # doctrine — never a fabricated computed-at source).
            persisted_snapshot: dict[str, str | None] | None = None
            if isinstance(gst_return.computed_boxes_snapshot, dict):
                _snap_boxes = gst_return.computed_boxes_snapshot.get("boxes")
                if isinstance(_snap_boxes, dict):
                    persisted_snapshot = _snap_boxes
            if persisted_snapshot is not None:
                declaration_snapshot = {
                    box_name: persisted_snapshot.get(box_name)
                    for box_name in F5_DECLARATION_BOX_KEYS
                }
                snapshot_source = "computed_boxes_snapshot"
            else:
                declaration_snapshot = {
                    box_name: _declaration_value(getattr(gst_return, box_name, None))
                    for box_name in F5_DECLARATION_BOX_KEYS
                }
                snapshot_source = "row_at_filing"

            # Apply box overrides from a STRICT allow-list (H-12: the old
            # hasattr() check accepted org_id, id, status, filed_by... and
            # any other model attribute — a mass-assignment hole).
            # P319/A: the per-box gates ride the SHARED validation helper
            # (the review seam's own figures write validates identically).
            if boxes:
                for box_name, value in (boxes or {}).items():
                    box_value = _validate_override_box_value(box_name, value)
                    setattr(gst_return, box_name, box_value)

            # P325/D (this session's fresh-eyes find, the N-2 label
            # residual): the "computed"-LABELED per-box readers — the
            # notes' delta trail and the structured overrides' own
            # "computed" key — re-source from the SAME baseline the
            # declaration's computed_snapshot block uses (the persisted
            # snapshot; the in-row figure only on the legacy pre-rung
            # lane). The in-row pre-override figures (computed_snapshot)
            # stay the DIVERGENCE block's own word — that block's fields
            # are labeled "reviewed" and compare filed vs REVIEWED (the
            # P318/C contract — honest); only the "computed" label
            # re-sources.
            label_baseline: dict[str, Decimal | None] = {}
            for box_name in (boxes or {}):
                snap_value = (
                    persisted_snapshot.get(box_name)
                    if persisted_snapshot is not None
                    else None
                )
                if snap_value is not None:
                    try:
                        label_baseline[box_name] = Decimal(str(snap_value))
                    except (TypeError, ValueError, ArithmeticError):
                        label_baseline[box_name] = computed_snapshot.get(box_name)
                else:
                    label_baseline[box_name] = computed_snapshot.get(box_name)

            # P14/H-05b: persist the override evidence BEFORE the derived
            # boxes are recomputed — capture the computed-vs-filed deltas
            # while the computed values are still on the instance.
            override_trail = ""
            if boxes:
                deltas = []
                for box_name, filed_value in boxes.items():
                    computed_value = label_baseline.get(box_name)
                    if computed_value is not None and Decimal(str(filed_value)) != computed_value:
                        deltas.append(
                            f"{box_name}: computed={computed_value} "
                            f"filed={Decimal(str(filed_value))}"
                        )
                override_trail = f"OVERRIDE REASON: {override_reason}\n" + (
                    "\n".join(deltas) if deltas else "no material deltas vs computed"
                )

            # Derived boxes are ALWAYS recomputed server-side — the DB
            # CHECKs (chk_box4_total, chk_box8_net) enforce the identities.
            # P99/A11: the 18/20 pair joins them (chk_box18_net,
            # chk_box20_total) — a filed box19 override must flow into box20.
            gst_return.box4_total_supplies = (
                gst_return.box1_std_rated_supplies
                + gst_return.box2_zero_rated_supplies
                + gst_return.box3_exempt_supplies
            )
            gst_return.box8_net_gst = (
                gst_return.box6_output_tax - gst_return.box7_input_tax_claimable
            )
            # P201 (R5-H1): the statutory boundary joins the compute
            # gates — the shared derivation replaces the pre-fix
            # UNCONDITIONAL 18 = Box 8 + 20 = 18 + 19 that re-leaked the
            # IGDS pair into a non-IGDS org's immutable FILED receipt.
            igds_approved = _derive_igds_boxes(gst_return, org_id)
            # P206 (audits 2026-12-13: R1-F-01 / R2-R9-L3 / R4-R8-M1):
            # the IGDS-only section closes at the statutory boundary —
            # IRAS's F5 guidance reserves Boxes 18-21 for the IGDS
            # section (the Comptroller's approval carries
            # ``igds_approved``), and the MES figures belong to Box 9.
            # The pre-P206 escape hatch re-applied the identity arms
            # (18 = Box 8, 20 = 18 + 19) for a NON-IGDS org's REVIEWED
            # box19/box21 override — a fifteen-box filer's immutable
            # receipt carried the IGDS pair the docs refused ("the
            # typed ``igds_section_requires_approval`` refusal" the
            # CHANGELOG P201 row and the test docstrings claim — a code
            # that existed nowhere in ``apps/``; three independent
            # greps returned 0 hits). The refusal the docs promise is
            # the behaviour the code now delivers; the DB CHECKs stay
            # satisfied (the non-IGDS shape is the all-zero arm — no
            # schema change).
            if not igds_approved and (
                (gst_return.box19_deferred_import_gst or Decimal("0")) != Decimal("0")
                or (gst_return.box21_imports_under_scheme or Decimal("0")) != Decimal("0")
            ):
                raise ValidationError(
                    "Boxes 18-21 are the IGDS-only section of the F5 "
                    "return — this organisation is not IGDS-approved, so "
                    "a nonzero Box 19 (deferred import GST) or Box 21 "
                    "(imports under scheme) cannot be filed. File the MES "
                    "figures in Box 9 (total taxable purchases — the "
                    "operator's own channel), or obtain IGDS approval for "
                    "the organisation before filing this section.",
                    code="igds_section_requires_approval",
                )

            # Update status (H-14: 'FILED' is in the DB CHECK set; the old
            # code also wrote a phantom filing_reference column)
            # P146 (audit report _3's F-04) + P179 (audit report 2's
            # H-01, the IRAS primary-source re-verification): the
            # negative-box refusal at the STATUTORY BOUNDARY is
            # Box-13-ONLY — the IRAS "Completing GST returns" guidance:
            # "If a credit note or reversal results in a negative
            # amount, enter a minus (-) sign before the figure.
            # However, negative amounts are not allowed in Box 13
            # (Revenue)." Compute stays truthful; the filing boundary
            # refuses the single non-negative box (the v1.2.51
            # chk_box13_nonnegative rung is the DB mirror of this
            # gate); every other box may file negative (the
            # credit-note shape with the evidence trail).
            # P163: the model's box fields are Optional Decimals; the
            # arithmetic's claim explicit per branch.
            negative_boxes = [
                field for field in NON_NEGATIVE_BOX_FIELDS if _box_is_negative(gst_return, field)
            ]
            if negative_boxes:
                raise ValidationError(
                    f"Net negative box value(s): {', '.join(sorted(negative_boxes))}. "
                    "IRAS does not allow negative amounts in Box 13 (Revenue) — "
                    "every other box accepts a minus sign where the figure is "
                    "genuinely negative (the credit-note shape); restate Box 13 "
                    "from the P&L revenue basis instead of filing it negative.",
                    code="negative_box_value",
                )

            gst_return.status = "FILED"
            gst_return.filed_at = timezone.now()
            gst_return.filed_by_id = filed_by_id
            gst_return.iras_confirmation = filing_reference or ""

            if override_trail:
                gst_return.notes = (
                    f"{gst_return.notes}\n{override_trail}" if gst_return.notes else override_trail
                )

            # P151 (H-02 short-term + M-02): the structured filing
            # declaration — written ONCE at the FILED transition. The
            # 21 boxes as filed, the computed snapshot with its SHA-256
            # (sorted-key canonical JSON — the tamper-evidence anyone
            # can recompute), the structured overrides array ({box,
            # computed, filed, reason, filer, at} — the query surface),
            # the myTax confirmation, the empty amendments array. The
            # notes line above stays (display); this is the receipt.
            filed_at_stamp = timezone.now()
            structured_overrides: list[dict[str, object]] = []
            for box_name, filed_value in (boxes or {}).items():
                # P325/D: the record's "computed" key reads the SAME
                # re-sourced baseline (the persisted snapshot's word —
                # the N-2 label consistency the fresh-eyes find closed).
                computed_value = label_baseline.get(box_name)
                structured_overrides.append(
                    {
                        "box": box_name,
                        "computed": _declaration_value(computed_value),
                        "filed": _declaration_value(Decimal(str(filed_value))),
                        "reason": override_reason,
                        "filer": str(filed_by_id),
                        "at": filed_at_stamp.isoformat(),
                    }
                )
            # P324/N-2 (r5's second exhibit: ``overrides = []`` though
            # an override happened): the REVIEW-STAGE records ride the
            # same structured query surface — a review override is an
            # override, with the reviewer's own evidence (who, why,
            # when, the computed-vs-reviewed pair). The
            # ``stage`` discriminator separates the review-lane
            # records from the filer's own file-time tenders.
            review_evidence_records: list[dict[str, object]] = []
            if isinstance(gst_return.review_evidence, dict):
                for record in gst_return.review_evidence.get("overrides", []):
                    if not isinstance(record, dict):
                        continue
                    review_evidence_records.append(
                        {
                            "box": record.get("box"),
                            "computed": record.get("computed"),
                            "filed": record.get("reviewed"),
                            "reason": record.get("reason"),
                            "filer": record.get("reviewer"),
                            "at": record.get("at"),
                            "stage": "review",
                            "reviewer": record.get("reviewer"),
                        }
                    )
            structured_overrides.extend(review_evidence_records)
            declaration_boxes = {
                box_name: _declaration_value(getattr(gst_return, box_name, None))
                for box_name in F5_DECLARATION_BOX_KEYS
            }
            # P318/C (the 2026-12-27 audit report 3's M-01, validated
            # at source): the override lane's REVIEWED-vs-filed
            # divergence disclosure. r3's exhibit: the reviewer saw
            # Box 6 = 90.00; the filer filed 0.00 — the reviewer
            # never saw the figures actually filed. The refusal shape
            # (store overrides pre-review + attest-hash + refuse at
            # filing) is a product decision registered for the next
            # wave; THIS lane is the honest audit trail — the
            # declaration carries which boxes moved vs the REVIEWED
            # row's own figures, who reviewed, who filed (the
            # operator's only visibility on the divergence).
            override_divergence: dict[str, object] | None = None
            if boxes and gst_return.reviewed_at is not None:
                changed_boxes = []
                for box_name, filed_value in (boxes or {}).items():
                    # the REVIEWED figure is the row's PRE-OVERRIDE
                    # value (computed_snapshot — captured before the
                    # apply loop; the review certified THOSE figures,
                    # and by this point the instance already carries
                    # the override values)
                    reviewed_value = computed_snapshot.get(box_name)
                    if reviewed_value is not None and Decimal(
                        str(filed_value)
                    ) != reviewed_value:
                        changed_boxes.append(
                            {
                                "box": box_name,
                                "reviewed": _declaration_value(reviewed_value),
                                "filed": _declaration_value(
                                    Decimal(str(filed_value))
                                ),
                            }
                        )
                override_divergence = {
                    "diverged": bool(changed_boxes),
                    "changed_boxes": changed_boxes,
                    "reviewed_by": (
                        str(gst_return.reviewed_by_id)
                        if gst_return.reviewed_by_id
                        else None
                    ),
                    "reviewed_at": (
                        gst_return.reviewed_at.isoformat()
                        if gst_return.reviewed_at
                        else None
                    ),
                    "filed_by": str(filed_by_id),
                    "note": (
                        "the figures reviewed diverge from the figures "
                        "filed — the reviewer's acknowledgment covered the "
                        "reviewed values above"
                    ),
                }
            declaration: dict[str, object] = {
                "filer": str(filed_by_id),
                "filed_at": filed_at_stamp.isoformat(),
                "boxes": declaration_boxes,
                "computed_snapshot": declaration_snapshot,
                # P324/N-2: which surface the computed_baseline built
                # from — the persisted compute-time snapshot, or the
                # legacy row-at-filing read (the honest disclosure,
                # never a fabricated source).
                "snapshot_source": snapshot_source,
                "snapshot_sha256": hashlib.sha256(
                    json.dumps(
                        {"boxes": declaration_boxes, "computed_snapshot": declaration_snapshot},
                        sort_keys=True,
                    ).encode("utf-8")
                ).hexdigest(),
                "overrides": structured_overrides,
                "filing_reference": filing_reference or "",
                "amendments": [],
            }
            # P325/L-3: the acknowledged-lane attestation — the flag
            # rode the tender for a zero-basis residual state (the
            # typed gate above); the declaration records WHO attested
            # and WHEN (the evidence the audit demanded: the filing
            # never again silently carries the un-attributed residual).
            if residual_acknowledged:
                declaration["residual_acknowledged"] = True
                declaration["residual_acknowledged_by"] = str(filed_by_id)
                declaration["residual_acknowledged_at"] = (
                    filed_at_stamp.isoformat()
                )
            if override_divergence is not None:
                declaration["override_divergence"] = override_divergence
            # P153/M-04 — the F7 confirm trail (the M-02 delta-trail
            # shape): the correction's evidence — what was ORIGINALLY
            # filed against what is NOW confirmed, per box. The key is
            # additive and F7-only (outside the snapshot: the sha256
            # pins the computed snapshot, not this trail).
            if gst_return.return_type == "F7":
                # P231 (e1 — LSG9-M03): the confirm trail's source is
                # the F7's OWN lineage link first (the true corrected
                # record — an F8 or an earlier F7 included, never only
                # an F5); the legacy fallback (a pre-rung row with no
                # link) is the period's latest filed return of ANY
                # type. The F5-centred .order_by("created_at").first()
                # is gone — the myTax lineage is not F5-only, and the
                # OLDEST F5 was never the honest source anyway.
                source_row = (
                    GSTReturn.objects.filter(
                        org_id=org_id,
                        id=gst_return.source_return_id,
                    ).first()
                    if gst_return.source_return_id
                    else GSTReturn.objects.filter(
                        org_id=org_id,
                        period_start=gst_return.period_start,
                        period_end=gst_return.period_end,
                        status__in=("FILED", "AMENDED"),
                    )
                    .exclude(id=gst_return.id)
                    .annotate(_latest_at=Coalesce("filed_at", "created_at"))
                    .order_by("-_latest_at", "-created_at")
                    .first()
                )
                if source_row is not None:
                    confirmed = []
                    for box_name in F5_DECLARATION_BOX_KEYS:
                        # P163: the F7 trail's own names (the 891 loop
                        # already owns source_filed/filed_value) — the
                        # Optional Decimals narrowed honestly per branch.
                        trail_source: Decimal | None = getattr(source_row, box_name, None)
                        trail_filed: Decimal | None = getattr(gst_return, box_name, None)
                        trail_delta: Decimal | None = None
                        if isinstance(trail_filed, Decimal) and isinstance(trail_source, Decimal):
                            trail_delta = Decimal(str(trail_filed)) - Decimal(str(trail_source))
                        confirmed.append(
                            {
                                "box": box_name,
                                "source_filed": _declaration_value(trail_source),
                                "filed_value": _declaration_value(trail_filed),
                                "delta": (
                                    _declaration_value(trail_delta)
                                    if trail_delta is not None
                                    else None
                                ),
                            }
                        )
                    declaration["f7_proposal"] = {
                        "source_return": str(source_row.id),
                        "source_filed_at": _filed_at_iso(source_row),
                        "confirmed": confirmed,
                        "at": filed_at_stamp.isoformat(),
                        "by": str(filed_by_id),
                    }
            gst_return.filing_declaration = declaration

            # P312 (Wave B, the P311 register's M-1 + L-2): the
            # apportionment posting moves ABOVE the status save —
            # the self-lock dies by ordering (a lock query on the
            # not-yet-FILED row never sees the row being filed), the
            # posting date walks the candidates [today, period_end],
            # and the posting rides its own SAVEPOINT inside the
            # swallow so a DB-level failure rolls back to the
            # savepoint and the filing transaction stays usable
            # (L-2: the bare swallow previously poisoned the outer
            # transaction and the whole filing 500s).
            # P310 (Wave C, the 2026-12-26 audit reports 4/5's
            # H-02/H-03 row): the filing seam's statutory GL posting —
            # the apportioned residual re-classes from the expense
            # accounts into GST Input (Dr 1600 / Cr the pool pro-rata)
            # so the ledger's 1600 equals Box 7 after every FILED
            # return (r4's live exhibit was the 84.60 divergence).
            # Idempotent by construction (the once-per-status seam +
            # the service's own existence guard); the posting rides
            # THIS transaction (the pair — the FILED row and its GL
            # truth — lands or dies together).
            apportionment_skip: str | None = None
            try:
                from apps.gst.services import apportionment_service

                org_row = Organisation.objects.filter(id=org_id).first()
                if org_row is not None:
                    with transaction.atomic():
                        result = apportionment_service.post_apportionment_adjustment(
                            org_row, gst_return, filed_by_id
                        )
                    apportionment_skip = result.get("skipped")
                    if result.get("posted") is not None:
                        # the disclosure truth (the never-silently-skip
                        # doctrine): the declaration carries the GL
                        # truth — the posting LANDED, dated and proven;
                        # P330: the entry's DIRECTION (apportionment /
                        # reduction — the below-direct Box-7 lane's own
                        # evidence) and the raw derived figure ride it
                        declaration["apportionment_gl"] = {
                            "posted": True,
                            "entry_date": str(result["posted"].entry_date),
                            "entry_id": str(result["posted"].id),
                            "direction": result.get("direction"),
                            "derived": str(
                                Decimal(str(result.get("derived"))).quantize(
                                    Decimal("0.01"), rounding=ROUND_HALF_UP
                                )
                            ),
                            "at": filed_at_stamp.isoformat(),
                        }
                    elif apportionment_skip:
                        # the operator-visible skip lane (M-1): the
                        # declaration carries the typed reason — the
                        # GL note the module's own docstring promised
                        declaration["apportionment_gl"] = {
                            "posted": False,
                            "skip_reason": apportionment_skip,
                            "at": filed_at_stamp.isoformat(),
                        }
            except Exception:  # noqa: BLE001 — never block a statutory filing
                # The filing itself is the statutory act; a posting
                # failure surfaces to the logs + the declaration (the
                # GL adjustment is recoverable by the operator's own
                # journal — the P109 doctrine's original posture
                # remains the backstop).
                import logging

                logging.getLogger(__name__).exception(
                    "[f5-file] the apportionment adjustment entry FAILED "
                    "to post for return %s — the filing itself stands; "
                    "post the operator adjustment journal",
                    gst_return.id,
                )
                declaration["apportionment_gl"] = {
                    "posted": False,
                    "skip_reason": "posting_error",
                    "at": filed_at_stamp.isoformat(),
                }
                apportionment_skip = "posting_error"

            # P324/M-1 (r5, re-validated at source): the supersession
            # stamp + reversal block RELOCATED above the filing's own
            # save — the pre-fix order mutated the in-memory
            # declaration AFTER the row's last save, so the
            # supersession_reversal evidence never persisted (the POST
            # response showed it; a later GET returned none). The
            # FILED-row immutability trigger forbids a second save of
            # the statutory row — the fix is ordering, never a re-save.
            # P324/M-2: the reversal now rides the TYPED result (the
            # refusal distinguishable from nothing-to-reverse), and it
            # walks its date candidates BEFORE the F7's own FILED save
            # lands — the not-yet-FILED F7 never locks its own period
            # against the source's reversal (the pre-fix refusal cause
            # the r5 audit exhibited).

            # P231 (c1 — LSG9-M03): the supersession stamp. The F7's
            # FILED transition marks its SOURCE return AMENDED — the
            # amend_return shape (the status, the notes line, the
            # declaration's amendments append), under the source's row
            # lock, in the SAME transaction: the correction and the
            # supersession commit together or not at all. The FILED→
            # AMENDED transition is the immutability trigger's own
            # sanctioned write (status/notes/declaration only — the
            # §11e doctrine). A legacy NULL-source F7 (a pre-rung row)
            # stamps nothing (c2's own tolerance contract).
            if gst_return.return_type == "F7" and gst_return.source_return_id:
                superseded = (
                    GSTReturn.objects.select_for_update()
                    .filter(
                        org_id=org_id,
                        id=gst_return.source_return_id,
                    )
                    .first()
                )
                if superseded is not None and superseded.status in (
                    "FILED",
                    "AMENDED",
                ):
                    # P232 (Z10): the HONEST prior status — the
                    # AMENDED-source case (the P158 amend-then-F7
                    # lifecycle) records "AMENDED", never the FILED
                    # hardcode; the v1.2.74 trigger's evidence-append
                    # clause sanctions this write on either source
                    # status.
                    previous_status = superseded.status
                    superseded.status = "AMENDED"
                    amend_stamp = timezone.now().strftime("%Y-%m-%d %H:%M")
                    superseded.notes = (f"{superseded.notes}\n" if superseded.notes else "") + (
                        f"[{amend_stamp}] Amendment: superseded by the F7 "
                        f"revision {gst_return.revision_no} ({gst_return.id}) "
                        "— its revised figures replace this filing."
                    )
                    if superseded.filing_declaration is not None:
                        source_declaration = dict(superseded.filing_declaration)
                        source_declaration.setdefault("amendments", []).append(
                            {
                                "reason": (f"superseded by the F7 amendment {gst_return.id}"),
                                "filer": str(filed_by_id),
                                "at": timezone.now().isoformat(),
                                "previous_status": previous_status,
                                "superseded_by_f7": str(gst_return.id),
                                "f7_revision": gst_return.revision_no,
                            }
                        )
                        superseded.filing_declaration = source_declaration
                    superseded.save()

                    # P318/A (the 2026-12-27 audit report 3's H-01,
                    # validated at source this session): the F7's own
                    # filing posts ITS apportionment entry, so the
                    # superseded return's live entry must take its
                    # reversal HERE — inside the filing transaction,
                    # the same corrections-are-reversals doctrine
                    # amend_return carries. Without this, the ledger's
                    # 1600 carries BOTH the source's and the F7's
                    # entries (r3's live exhibit: Box 7 27.00, ledger
                    # net 36.00, 2× 9.00 journals; every further F7
                    # revision posts once more).
                    # The reversal rides the SAME §11e override-pair +
                    # disarm shape the amend seam carries (the P316
                    # disarm — the pair never outlives the block).
                    # The F7's filing itself proceeds on every
                    # outcome (the never-block doctrine: the
                    # statutory act is the F7's own filing); the
                    # outcome rides the F7's declaration.
                    # P324/M-2: the typed result — the refusal cause
                    # distinguishable from nothing-to-reverse (the
                    # pre-fix bare None labelled both
                    # ``no_apportionment_entry``; r5's exhibit: the
                    # ledger silently stayed at the stale figure while
                    # the declaration said nothing-to-reverse).
                    reversal_result: dict[str, object] | None = None
                    try:
                        from apps.gst.services import apportionment_service

                        org_row = Organisation.objects.filter(id=org_id).first()
                        if org_row is not None:
                            with transaction.atomic():
                                with connection.cursor() as guc_cursor:
                                    guc_cursor.execute(
                                        "SELECT set_config("
                                        "'ledgersg.period_lock_override', 'on', true)"
                                    )
                                    guc_cursor.execute(
                                        "SELECT set_config("
                                        "'ledgersg.period_lock_override_ticket',"
                                        " %s, true)",
                                        [
                                            "f7-supersession:"
                                            f"{gst_return.id}:{superseded.id}"
                                        ],
                                    )
                                reversal_result = (
                                    apportionment_service.reverse_apportionment_adjustment(
                                        org_row, superseded, filed_by_id
                                    )
                                )
                                # the C1 disarm shape (P316): the pair
                                # never outlives the block
                                with connection.cursor() as guc_cursor:
                                    guc_cursor.execute(
                                        "SELECT set_config("
                                        "'ledgersg.period_lock_override', 'off', true)"
                                    )
                                    guc_cursor.execute(
                                        "SELECT set_config("
                                        "'ledgersg.period_lock_override_ticket',"
                                        " '', true)"
                                    )
                        if reversal_result is not None:
                            landed = reversal_result.get("reversed")
                            if landed is not None:
                                _landed_entry = landed  # the JournalEntry the typed result carries
                                declaration["supersession_reversal"] = {
                                    "posted": True,
                                    "entry_id": str(getattr(_landed_entry, "id", "")),
                                    "entry_date": str(getattr(_landed_entry, "entry_date", "")),
                                }
                            else:
                                declaration["supersession_reversal"] = {
                                    "posted": False,
                                    "skip_reason": reversal_result.get("skipped"),
                                }
                        else:
                            declaration["supersession_reversal"] = {
                                "posted": False,
                                "skip_reason": "no_apportionment_entry",
                            }
                    except Exception:  # noqa: BLE001 — never block the statutory filing
                        import logging

                        logging.getLogger(__name__).exception(
                            "[f7-supersession] the source's apportionment "
                            "reversal FAILED for F7 %s (source %s) — the "
                            "filing itself stands; post the operator "
                            "reversal journal",
                            gst_return.id,
                            superseded.id,
                        )
                        declaration["supersession_reversal"] = {
                            "posted": False,
                            "skip_reason": "reversal_error",
                        }

            gst_return.save()

            # the statutory deadline pair re-materialises AT THE
            # FILING SEAM. The F5 compute seam (P256's wiring) refuses
            # FILED returns, so an early filing must not leave the
            # pre-filing provisional deadlines (the filing due date)
            # stale in the coverage rows — the moment the return
            # files, every stored deadline collapses to
            # min(filed_at, filing_due_date) (the IRAS earlier-of
            # pair). A build failure refuses the filing's transaction
            # (the coverage ledger is a statutory surface — the same
            # never-silently-stale doctrine the compute seam carries).
            try:
                from apps.peppol.services.coverage_service import (
                    build_coverage_ledger,
                )

                build_coverage_ledger(Organisation.objects.get(id=org_id), gst_return)
            except Exception as coverage_exc:  # noqa: BLE001 — logged, re-raised: the filing must not silently pass with a stale statutory ledger
                logging.getLogger(__name__).error(
                    "coverage ledger rebuild failed at filing: org=%s return=%s: %s",
                    org_id,
                    gst_return.id,
                    coverage_exc,
                )
                raise

            # P241/M07-deeper: the break-glass accountability row — the
            # statutory record NAMES its emergency evidence. The USED
            # row lands ONLY on the successful FILED mutation (never
            # at the gate — a later gate refusal must not record a use
            # that never happened), in the filing's own transaction
            # (critical — the P126 doctrine: the filing under
            # break-glass and its audit row are atomic).
            if _break_glass_used is not None:
                from apps.core.services import filing_break_glass_service

                filing_break_glass_service.emit_break_glass_used(
                    _break_glass_used,  # type: ignore[arg-type]
                    filed_by_id,
                    gst_return,
                )


            # P196 (the P195-registered edge): an F5's filing moves the
            # F8's world — a live (DRAFT/COMPUTED/REVIEWED) F8 whose
            # segment window contains this F5's period_end re-derives
            # its period_start with the creation's own bounded formula
            # (never a refusal of the F5 itself; FILED/AMENDED F8s are
            # untouchable). Under this transaction, after the F5's FILED
            # save, under the F8's row lock.
            if gst_return.return_type == "F5":
                _rederive_f8_segment_if_stale(org_id, gst_return)

            # P5/H-3: filing changes GST liability — drop the stale dashboard
            try:
                from apps.reporting.services.dashboard_service import (
                    DashboardService,
                )

                DashboardService().invalidate_dashboard_cache(str(org_id))
            except Exception:  # noqa: BLE001 — never fail the filing
                # the module-level logging import serves this seam (the
                # pre-P263 local import shadowed it for the whole
                # file_return scope — the F823 the P263 edit surfaced)
                logging.getLogger(__name__).exception(
                    "dashboard cache invalidation failed for org %s", org_id
                )

            return gst_return

    @staticmethod
    def amend_return(
        org_id: UUID,
        return_id: UUID,
        reason: str,
        filer_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> GSTReturn:
        """
        Mark a filed return for amendment (FILED -> AMENDED).

        P158 (audit 1's L-04, the naming cleanup): AMENDED is the
        amendment MARKER, not a completed amendment — the statutory row
        keeps its filed figures and stops being fileable
        (FILEABLE_STATUSES is COMPUTED/REVIEWED only); the REVISED
        figures ride the F7 flow (request_f7 accepts FILED or AMENDED
        and creates the linked disclosure vehicle). The status
        vocabulary line at the module top lists the terminal states in
        filing order, not a cycle.

        P151/M-02: the reason is now ALSO recorded in the structured
        `filing_declaration.amendments` array ({reason, filer, at,
        previous_status}) — the query surface; the human-readable
        notes line is retained. The pre-v1.2.40 rows (no declaration)
        keep the notes-only trail (the honest fallback).

        P179 (audit report 1's AUD-09): the amendment rides the step-up
        gate — the FILED→AMENDED transition is irreversible (only the
        F7 disclosure follows), exactly the class the filing's own
        seam guards; the fifth seam (DEPLOYMENT §12.10's list moves
        in-step). The gate rides the file/pay template: AFTER the row
        lock, BEFORE the mutation, with the sid threaded from the view.
        """
        # P16/BE-L3 + P19/BE-L3: lock the return row (same rationale as
        # file_return) inside an explicit atomic — the P16 shape ran
        # the lock bare, which only worked under ATOMIC_REQUESTS (any
        # non-transactional caller — a future task or shell — would hit
        # TransactionManagementError).
        with transaction.atomic():
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            if gst_return.status != "FILED":
                raise ValidationError("Only filed returns can be amended")

            if not reason or not reason.strip():
                raise ValidationError("An amendment reason is required")

            # P244 (report _18_1#LSG16-M07's F7 arm): the five-year
            # correction window — a FILED return more than five years
            # past its period close refuses the amendment flow with
            # the typed f7_correction_window_expired (the boundary day
            # itself accepts; the window closes the NEXT day — the
            # inclusive-boundary doctrine the filing seams share).
            if gst_return.period_end is not None:
                # P257 (report 7's H2): the CALENDAR anniversary (the
                # IRAS worked example 31-Dec-2023 → 31-Dec-2028), not
                # the pre-P257 1825 elapsed days (29 Dec 2028 — the
                # two-days-early refusal the audit named).
                window_close = _f7_correction_window_close(gst_return.period_end)
                if timezone.localdate() > window_close:
                    raise ValidationError(
                        "This return is past the five-year correction "
                        "window (its period closed "
                        f"{gst_return.period_end.isoformat()}); IRAS "
                        "does not accept F7 corrections beyond five "
                        "years from the period close.",
                        code="f7_correction_window_expired",
                    )

            # P179 (AUD-09): the step-up seam — AFTER the row lock (no
            # TOCTOU against the status read above), BEFORE the
            # AMENDED mutation (the MFA-enabled filer needs the fresh
            # window exactly as the filing demanded; the non-MFA actor
            # is untouched — the opt-in zero-regression contract).
            from apps.core.services import mfa_service

            if filer_id is not None:
                mfa_service.require_step_up(filer_id, scope="gst_amend", sid=actor_sid)

                # P336/B1: the STRICT half of the filing gate (the P237/M07
                # parity the request seam above now shares) — under
                # ``REQUIRE_FILING_MFA`` a factor-less PRIVILEGED actor is
                # refused even inside the enrolment grace: a filed return
                # flips to AMENDED only for a factor-holding actor.
                from django.conf import settings as dj_settings

                if dj_settings.REQUIRE_FILING_MFA and (
                    mfa_service.filing_actor_is_factorless_privileged(filer_id)
                ):
                    raise ValidationError(
                        "Multi-factor authentication is required before "
                        "amending a filed GST return — this deployment refuses "
                        "a factor-less privileged actor (the enrolment grace "
                        "does not carry a statutory amendment). Enrol a second "
                        "factor first (POST /api/v1/auth/mfa/ — TOTP or a "
                        "passkey), verify it, and re-submit with the fresh "
                        "step-up window.",
                        code="filing_mfa_required",
                    )

            gst_return.status = "AMENDED"
            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            existing_notes = gst_return.notes or ""
            gst_return.notes = (
                f"{existing_notes}\n" if existing_notes else ""
            ) + f"[{timestamp}] Amendment: {reason.strip()}"

            # P151/M-02: the structured amendment evidence — appended to
            # the declaration's own array when it exists (the post-rung
            # rows); the pre-rung NULL declaration falls back to the
            # notes-only trail above (never a crash on the legacy book).
            if gst_return.filing_declaration is not None:
                declaration = dict(gst_return.filing_declaration)
                declaration.setdefault("amendments", []).append(
                    {
                        "reason": reason.strip(),
                        "filer": str(filer_id) if filer_id else None,
                        "at": timezone.now().isoformat(),
                        "previous_status": "FILED",
                    }
                )
                gst_return.filing_declaration = declaration

            gst_return.save()

            # P310 (Wave C): the amendment seam's reversal — the
            # corrections-are-reversals doctrine. The filing seam's
            # apportionment entry (if one exists) takes its reversal
            # here, INSIDE this transaction: the expense accounts
            # carry the residual cost again, 1600 back to the
            # claimable-only figure, and the AMENDED row's GL truth
            # never claims the apportioned figure it no longer files.
            # P312 (Wave B): the reversal mirrors the filing seam's
            # disclosure honesty — a skip/failure is disclosed in the
            # amendments trail (never silently vanished), and the
            # reversal rides its own savepoint so a DB-level failure
            # rolls back cleanly (the L-2 lane's own doctrine).
            reversal_skip: str | None = None
            typed_skip: str | None = None
            # P324: the safe initialization — the absent-org lane never
            # reaches the assignment inside the try (the latent
            # NameError hole the org_row-None path carried).
            reversal = None
            try:
                from apps.gst.services import apportionment_service

                org_row = Organisation.objects.filter(id=org_id).first()
                if org_row is not None:
                    with transaction.atomic():
                        # P315/B1: the DB layer's period-lock trigger
                        # (core.enforce_gst_period_lock) has NO exemption
                        # concept — the P314 app-layer exclude_return_id
                        # admits at the guard and is REFUSED at the INSERT
                        # (both candidates sit inside the row's own
                        # FILED/AMENDED window). The amend seam's statutory
                        # reversal rides the §11e override pair — the P131
                        # doctrine's own attributed path: the GUC pair
                        # (transaction-scoped set_config, the app's own
                        # RLS-tenant precedent), the ticket gate fail-closed,
                        # the evidence trigger emitting the
                        # PERIOD_LOCK_OVERRIDE audit row (a legitimate
                        # correction and a misuse are distinguishable BY
                        # RECORD).
                        # P316/C1: set_config(..., true) is SET LOCAL —
                        # it lasts to the END of the transaction, NOT to
                        # the savepoint (RELEASE SAVEPOINT does not cancel
                        # it), so on the success/no-apportionment lanes
                        # the pair would stay ARMED for the rest of the
                        # outer request transaction (a latent bypass for
                        # any later journal write). The seam DISARMS the
                        # pair at the block's end — the tight local
                        # invariant, independent of what the outer
                        # transaction does later.
                        with connection.cursor() as guc_cursor:
                            guc_cursor.execute(
                                "SELECT set_config('ledgersg.period_lock_override', 'on', true)"
                            )
                            guc_cursor.execute(
                                "SELECT set_config("
                                "'ledgersg.period_lock_override_ticket', %s, true)",
                                [f"amend:{gst_return.id}:{reason.strip()[:120]}"],
                            )
                        # P324/M-2: the typed result — the refusal
                        # cause distinguishable from nothing-to-reverse
                        # (the pre-fix bare None labelled both lanes
                        # ``no_apportionment_entry``).
                        reversal_result = (
                            apportionment_service.reverse_apportionment_adjustment(
                                org_row, gst_return, filer_id
                            )
                        )
                        reversal = reversal_result.get("reversed")
                        typed_skip = reversal_result.get("skipped")
                        # the C1 disarm: the pair never outlives the seam
                        # (the ROLLBACK lane — an exception above — cancels
                        # it naturally; every other lane disarms here)
                        with connection.cursor() as guc_cursor:
                            guc_cursor.execute(
                                "SELECT set_config('ledgersg.period_lock_override', 'off', true)"
                            )
                            guc_cursor.execute(
                                "SELECT set_config("
                                "'ledgersg.period_lock_override_ticket', '', true)"
                            )
                    if reversal is None:
                        # P324/M-2: the typed skip (never the blanket
                        # ``no_apportionment_entry`` label — the typed
                        # result's own reason when the walk ran, the
                        # absent-org lane keeps the no-entry word).
                        reversal_skip = typed_skip or "no_entry_to_reverse"
                    elif reversal is not None and gst_return.filing_declaration is not None:
                        # P315/B2: the SUCCESS lane discloses too (the
                        # P312 doctrine — the GL note is operator-visible
                        # on EVERY lane, never silent on the happy path):
                        # the posted entry_id + entry_date ride the same
                        # amendment record the skip lanes enrich.
                        declaration = dict(gst_return.filing_declaration)
                        amendments = declaration.setdefault("amendments", [])
                        if amendments:
                            amendments[-1]["apportionment_reversal"] = {
                                "posted": True,
                                "entry_id": str(reversal.id),
                                "entry_date": reversal.entry_date.isoformat(),
                            }
                        else:
                            amendments.append(
                                {
                                    "reason": reason.strip(),
                                    "filer": str(filer_id) if filer_id else None,
                                    "at": timezone.now().isoformat(),
                                    "previous_status": "FILED",
                                    "apportionment_reversal": {
                                        "posted": True,
                                        "entry_id": str(reversal.id),
                                        "entry_date": reversal.entry_date.isoformat(),
                                    },
                                }
                            )
                        gst_return.filing_declaration = declaration
                        gst_return.save()
            except Exception:  # noqa: BLE001 — never block a statutory amendment
                import logging

                logging.getLogger(__name__).exception(
                    "[gst-amend] the apportionment reversal entry FAILED "
                    "to post for return %s — the amendment stands; the "
                    "operator posts the reversing journal",
                    gst_return.id,
                )
                reversal_skip = "posting_error"
            if reversal_skip and gst_return.filing_declaration is not None:
                # P313/C3: ENRICH the amendment record the P151 block just
                # appended (same transaction, the entry is this seam's own)
                # — never append a SECOND full amendment record (one amend
                # action, one amendment row; the double-append overcounted
                # every consumer of the trail).
                declaration = dict(gst_return.filing_declaration)
                amendments = declaration.setdefault("amendments", [])
                if amendments:
                    amendments[-1]["apportionment_reversal"] = {
                        "posted": False,
                        "skip_reason": reversal_skip,
                    }
                else:
                    amendments.append(
                        {
                            "reason": reason.strip(),
                            "filer": str(filer_id) if filer_id else None,
                            "at": timezone.now().isoformat(),
                            "previous_status": "FILED",
                            "apportionment_reversal": {
                                "posted": False,
                                "skip_reason": reversal_skip,
                            },
                        }
                    )
                gst_return.filing_declaration = declaration
                gst_return.save()

            return gst_return

    @staticmethod
    def request_f7(
        org_id: UUID,
        return_id: UUID,
        reason: str,
        *,
        actor_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> GSTReturn:
        """P111/B (R1-M-08): request an F7 for a filed period — the
        error-disclosure vehicle IRAS requires when the administrative
        concession does not apply.

        The statutory basis (IRAS "Correcting Errors Made in GST Return
        (Filing GST F7)", fetched live): the concession (correct in the
        NEXT F5) requires BOTH the net GST error ≤ $3,000 across all
        affected periods AND the other-box error ≤ 5% of Box 4; failing
        either — or any Box 12 (pre-registration) error, or a refund
        claim — requires an F7 carrying the REVISED figures for every
        box. The F7 is due within 14 days of the request.

        Fail-closed by design: the source period's figures are NOT
        copied onto the F7 row — the revised figures are the operator's
        (computed with the IRAS F7 calculator), and the platform
        refuses to invent them (the P109 TX-RE precedent). The row is
        the DISCLOSURE vehicle; its compute/filing paths are the F5's
        own (same 21 boxes).
        """
        with transaction.atomic():
            source = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            if source.status not in ("FILED", "AMENDED"):
                raise ValidationError(
                    f"Cannot request an F7 for status '{source.status}' — only a "
                    "FILED (or AMENDED) period can carry errors to disclose."
                )

            # P257 (report 7's H2, the second arm): the request path
            # gains the SAME calendar-anniversary window the
            # amendment path carries (the pre-P257 shape gated ONLY
            # amend_return — the audits' inconsistent-entry-point
            # finding: a request is not the correction horizon, but
            # the statutory window bounds it identically).
            if source.period_end is not None:
                window_close = _f7_correction_window_close(source.period_end)
                if timezone.localdate() > window_close:
                    raise ValidationError(
                        "This return is past the five-year correction "
                        "window (its period closed "
                        f"{source.period_end.isoformat()}); IRAS "
                        "does not accept F7 requests beyond five "
                        "years from the period close.",
                        code="f7_correction_window_expired",
                    )

            # P336/B1 (the 2026-12-31_1 report's REG-01): the F7 request
            # is a statutory submission with its own 14-day filing clock —
            # it carries BOTH halves of the filing gate (the
            # ``extend_f7_deadline`` shape verbatim): the ``filing``-scope
            # step-up window for a factor-holding actor, and the strict
            # ``REQUIRE_FILING_MFA`` refusal for a factor-less privileged
            # actor. AFTER the row lock, BEFORE the request row lands.
            if actor_id is not None:
                from django.conf import settings as dj_settings

                from apps.core.services import mfa_service

                mfa_service.require_step_up(actor_id, scope="filing", sid=actor_sid)
                if dj_settings.REQUIRE_FILING_MFA and (
                    mfa_service.filing_actor_is_factorless_privileged(actor_id)
                ):
                    raise ValidationError(
                        "Multi-factor authentication is required before "
                        "requesting an F7 amendment — this deployment refuses a "
                        "factor-less privileged actor (the enrolment grace does "
                        "not carry a statutory submission). Enrol a second "
                        "factor first (POST /api/v1/auth/mfa/ — TOTP or a "
                        "passkey), verify it, and re-submit with the fresh "
                        "step-up window.",
                        code="filing_mfa_required",
                    )

            if not reason or not reason.strip():
                raise ValidationError("An amendment reason is required — the F7's evidence trail")

            # P231 (d1 — LSG9-M03): the stale-source refusal. The
            # lineage tracks myTax's LATEST filed record for the
            # period: the F7 replaces the LATEST filing (an F5, F7 or
            # F8 — IRAS: "the F7 replaces the previously filed F5, F7
            # or F8"), so a request naming an older record refuses
            # instead of silently forking the lineage off a superseded
            # one. The latest-filed resolution is COALESCE(filed_at,
            # created_at) (legacy direct-ORM rows carry no filed_at).
            latest_filed = (
                GSTReturn.objects.filter(
                    org_id=org_id,
                    period_start=source.period_start,
                    period_end=source.period_end,
                    status__in=("FILED", "AMENDED"),
                )
                .annotate(_latest_at=Coalesce("filed_at", "created_at"))
                .order_by("-_latest_at", "-created_at")
                .first()
            )
            if latest_filed is not None and latest_filed.id != source.id:
                raise ValidationError(
                    "This record is not the period's latest filing — the F7 "
                    f"must source the latest filed record (the "
                    f"{latest_filed.return_type} filed "
                    f"{_filed_at_iso(latest_filed) or 'for this window'}): "
                    "IRAS replaces the LATEST F5/F7/F8, never a record an "
                    "amendment already superseded. Request the F7 against "
                    "the period's current filed record.",
                    code="stale_f7_source",
                )

            # P231 (a1 — LSG9-M03): the ACTIVE-only idempotence. The
            # pre-fix shape returned ANY existing F7 for the period —
            # including a terminal FILED one (the audit's live
            # reproduction: a second request returned the already-FILED
            # UUID). The successive-supersession contract: the request
            # returns the existing F7 only while it is ACTIVE
            # (DRAFT/COMPUTED/REVIEWED — the partial unique
            # uq_gst_return_f7_active's own set); a terminal F7 mints
            # the SUCCESSOR (F5→F7→F7 produces distinct linked records).
            # P232 (Z5 — the expired-request retirement): an ACTIVE F7
            # whose 14-day window is GONE is not a returnable request —
            # IRAS deletes the request at expiry; the tombstone
            # (status EXPIRED, the v1.2.74 widened CHECK) preserves
            # the revision history (never a row DELETE — the
            # statutory-record doctrine) and frees the partial unique
            # for the SUCCESSOR (a fresh window). The lazy form: the
            # retirement fires at re-request — the only consumer that
            # needs the tombstone; file_return already refuses the
            # expired row under either status.
            existing = GSTReturn.objects.filter(
                org_id=org_id,
                return_type="F7",
                period_start=source.period_start,
                period_end=source.period_end,
                status__in=("DRAFT", "COMPUTED", "REVIEWED"),
            ).first()
            if existing is not None:
                if existing.filing_due_date is not None and (
                    existing.filing_due_date < timezone.localdate()
                ):
                    retire_stamp = timezone.now().strftime("%Y-%m-%d %H:%M")
                    existing.status = "EXPIRED"
                    existing.notes = (f"{existing.notes}\n" if existing.notes else "") + (
                        f"[{retire_stamp}] Request expired unfiled (the "
                        "14-day window closed) — retired; a fresh request "
                        "mints the next revision."
                    )
                    existing.save(update_fields=["status", "notes", "updated_at"])
                else:
                    return existing

            # the statutory issue window: the F7 is due 14 days from the
            # request (the IRAS F7 page: "submit your GST F7 within 14
            # days"). timezone-aware → SGT-honest (the P107 doctrine).
            due_date = timezone.localdate() + timedelta(days=14)
            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            # P231 (a2): the revision identity — the period's F7
            # sequence, 1-based, stamped under the source row lock
            # (race-free: the active-only idempotence above holds the
            # unique, and the count runs inside the same transaction).
            revision_no = (
                GSTReturn.objects.filter(
                    org_id=org_id,
                    return_type="F7",
                    period_start=source.period_start,
                    period_end=source.period_end,
                ).count()
                + 1
            )
            requested_at = timezone.now()
            f7 = GSTReturn.objects.create(
                org_id=org_id,
                return_type="F7",
                period_start=source.period_start,
                period_end=source.period_end,
                filing_due_date=due_date,
                status="DRAFT",
                # P231 (a2 — the lineage triple): the corrected record,
                # the request clock's own anchor, the revision identity.
                source_return_id=source.id,
                requested_at=requested_at,
                revision_no=revision_no,
                notes=(
                    f"[{timestamp}] F7 requested for the filed period "
                    f"{source.period_start} → {source.period_end}: {reason.strip()}"
                ),
            )
            return f7

    @staticmethod
    def extend_f7_deadline(
        *,
        org_id: UUID,
        f7_return_id: UUID,
        new_deadline: date,
        reason: str,
        actor_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> GSTReturn:
        """P231/B4 (LSG9-M03) — the IRAS officer's different deadline.

        The F7 request's ``filing_due_date`` IS the deadline (the
        request sets it to localdate()+14; ``file_return``'s P231 gate
        refuses the day after). The auditor exception ("an IRAS
        officer may provide a different deadline") is a property of
        the REQUEST, recorded BEFORE filing with its own evidence
        trail — never a filing-time parameter (the person extending
        the deadline is not the filer). The extension seam:

        - only an ACTIVE F7 (DRAFT/COMPUTED/REVIEWED) — a terminal
          (FILED/AMENDED) row is the statutory record and never
          moves;
        - the reason is the evidence trail (the P179 doctrine — the
          correspondence reference, the officer's name);
        - the previous deadline + the reason land in the notes (the
          amend_return display shape) — the audit trail survives the
          deadline's own mutation.
        """
        with transaction.atomic():
            f7 = (
                GSTReturn.objects.select_for_update().filter(org_id=org_id, id=f7_return_id).first()
            )
            if f7 is None or f7.return_type != "F7":
                raise ValidationError(
                    "The deadline extension is for an F7 amendment "
                    "request (the error-disclosure vehicle).",
                    code="not_an_f7",
                )
            if f7.status not in ("DRAFT", "COMPUTED", "REVIEWED"):
                raise ValidationError(
                    f"Cannot extend the deadline of a '{f7.status}' F7 — "
                    "the statutory record is terminal and never moves. "
                    "A filed correction's own remedy is the next F7 "
                    "request (the successive-supersession flow).",
                    code="f7_not_active",
                )
            if not reason or len(reason.strip()) < 10:
                raise ValidationError(
                    "An extension reason is required (at least 10 "
                    "characters) — the IRAS correspondence's evidence "
                    "trail (the case reference, the officer's direction).",
                    code="extension_reason_required",
                )
            try:
                new_deadline = date.fromisoformat(str(new_deadline))
            except (TypeError, ValueError) as exc:
                raise ValidationError(
                    f"The new deadline must be an ISO date — {new_deadline!r} is not.",
                    code="invalid_deadline",
                ) from exc
            # P232 (Z6): a PAST deadline is a brick, not an extension —
            # the officer's direction can only open (or reshape) the
            # window, never close it below today: a backdated write
            # would make the request unfileable in the same breath
            # that "extends" it. A future-but-shortening date is
            # ALLOWED (the officer's own direction — the evidence
            # trail records the previous → new pair).
            if new_deadline < timezone.localdate():
                raise ValidationError(
                    f"The new deadline {new_deadline} is in the past — an "
                    "extension can only open (or reshape) the window, never "
                    "close it below today (a backdated write would make the "
                    "request unfileable in the same breath that extends it).",
                    code="invalid_deadline",
                )
            # P334/G1 (report 4's L-09): the extension moves a statutory due
            # date on an officer's direction — the same crown-jewel class as
            # filing, so it rides the SAME ``filing`` step-up window every
            # sibling seam demands (after the row lock, before the write; the
            # non-MFA actor is untouched). The pre-P334 seam carried the
            # status/date/reason gates only and took no actor at all.
            if actor_id is not None:
                from apps.core.services import mfa_service

                mfa_service.require_step_up(actor_id, scope="filing", sid=actor_sid)

                # P335/A3: the STRICT half of the filing gate (P237/M07) —
                # the comment above claims the parity; the pre-P335 seam
                # carried the step-up half only. Under
                # ``REQUIRE_FILING_MFA`` a factor-less PRIVILEGED actor is
                # refused even inside the enrolment grace: a statutory due
                # date moves only for a factor-holding actor. The
                # unprivileged tier and the non-strict profiles are
                # untouched (the opt-in contract).
                from django.conf import settings as dj_settings

                if dj_settings.REQUIRE_FILING_MFA and (
                    mfa_service.filing_actor_is_factorless_privileged(actor_id)
                ):
                    raise ValidationError(
                        "Multi-factor authentication is required before "
                        "moving a statutory F7 deadline — this deployment "
                        "refuses a factor-less privileged actor (the enrolment "
                        "grace does not carry a statutory deadline change). "
                        "Enrol a second factor first (POST /api/v1/auth/mfa/ "
                        "— TOTP or a passkey), verify it, and re-submit with "
                        "the fresh step-up window.",
                        code="filing_mfa_required",
                    )
            previous_deadline = f7.filing_due_date
            f7.filing_due_date = new_deadline
            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            f7.notes = (f"{f7.notes}\n" if f7.notes else "") + (
                f"[{timestamp}] Deadline extended {previous_deadline} → "
                f"{new_deadline} by the IRAS officer's direction: "
                f"{reason.strip()}"
            )
            f7.save()
            return f7

    @staticmethod
    def propose_f7_figures(*, org_id: UUID, f7_return_id: UUID) -> dict[str, Any]:
        """P153/M-04 — the F7 assistance view: the PROPOSED revised
        figures from the subledger, as explicitly-labelled drafts the
        operator must confirm box-by-box.

        The refusal-to-invent doctrine is UNCHANGED: this is a READ —
        nothing is written, the F7 row's boxes stay the operator's own
        (compute or override). The proposal sides the SOURCE period's
        filed figures against the live subledger compute (the subledger
        NOW — the honest current truth, not a copy of what was filed),
        per box, with the delta.
        """
        f7 = GSTReturn.objects.filter(org_id=org_id, id=f7_return_id).first()
        if f7 is None or f7.return_type != "F7":
            raise ValidationError(
                "The F7 proposal is for an F7 return (the error-disclosure vehicle)."
            )
        if f7.status != "DRAFT":
            raise ValidationError(
                f"Cannot propose figures for status '{f7.status}' — only a "
                "DRAFT F7 (never computed, never filed) can carry a proposal."
            )
        # P231 (e1/e2 — LSG9-M03): the proposal's source is the F7's
        # OWN lineage link first (the true corrected record — an F8 or
        # an earlier F7 included); the legacy fallback (a pre-rung row
        # with no link) is the period's LATEST filed return of ANY
        # type. The F5-centred .order_by("created_at").first() is gone
        # — the myTax lineage is not F5-only (an F8→F7 request
        # proposed against "no FILED F5 exists" was the audit's own
        # reproduction).
        source = (
            GSTReturn.objects.filter(
                org_id=org_id,
                id=f7.source_return_id,
            ).first()
            if f7.source_return_id
            else GSTReturn.objects.filter(
                org_id=org_id,
                period_start=f7.period_start,
                period_end=f7.period_end,
                status__in=("FILED", "AMENDED"),
            )
            .annotate(_latest_at=Coalesce("filed_at", "created_at"))
            .order_by("-_latest_at", "-created_at")
            .first()
        )
        if source is None:
            raise ValidationError(
                "No FILED (or AMENDED) return exists for this period — the "
                "proposal needs the figures it corrects."
            )
        live = GSTCalculationService.get_f5_box_amounts(
            org_id=org_id,
            period_start=f7.period_start.isoformat(),
            period_end=f7.period_end.isoformat(),
        )
        boxes = []
        for long_key in F5_DECLARATION_BOX_KEYS:
            short_key = long_key.split("_")[0]
            filed_value = getattr(source, long_key, None)
            proposed_value = live.get(short_key)
            proposed_str = (
                _declaration_value(proposed_value) if proposed_value is not None else None
            )
            delta_str = None
            if proposed_value is not None and filed_value is not None:
                delta = Decimal(str(proposed_value)) - Decimal(str(filed_value))
                delta_str = _declaration_value(delta)
            boxes.append(
                {
                    "box": long_key,
                    "filed": _declaration_value(filed_value),
                    "proposed": proposed_str,
                    # the operator-supplied class (Boxes 9-12, 15-17,
                    # 19, 21) has NO computed source — filed with
                    # evidence, never invented
                    "delta": delta_str,
                }
            )
        return {
            "f7_return": str(f7.id),
            "source_return": str(source.id),
            "source_status": source.status,
            "period_start": f7.period_start.isoformat(),
            "period_end": f7.period_end.isoformat(),
            "draft": True,
            "never_applied_automatically": True,
            "boxes": boxes,
        }

    @staticmethod
    def propose_lpa(*, org_id: UUID, return_id: UUID) -> dict[str, Any]:
        """P156/Leg B (audit 1's M-09 (d)+(e)) — the longer-period
        adjustment proposal (schema rung v1.2.42).

        IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
        Recovery" (9th ed.), paras 8.9-8.10: "the longer period
        adjustment requires you to determine how much input tax is
        claimable in the longer period by using the same input tax
        apportionment method as explained in paragraph 7" and "the
        difference in the amount computed for the longer period and
        the amount already claimed in each prescribed accounting
        period in that longer period (whether an over-claim or
        under-claim) should be adjusted for accordingly in Box 7 … of
        the first GST F5 return after the longer period". The longer
        period for the calendar-quarter cycle is the tax year
        1 Apr – 31 Mar (para 8.4 row 1), so the proposal rides the
        Apr-Jun return — the first F5 after the year ends (Appendix
        3's own worked example lands its $842.79 over-claim in the
        return ending 30 Jun).

        The P153 F7-proposal doctrine is UNCHANGED: this is a PURE
        READ — nothing is written; the annual figures recompute from
        the stored quarterly workings (the statutory record: each
        period's N1-excluded taxable — the P145 derivation from the
        stored boxes — its exempt + reg-33 split, the declared
        incidental value, the residual pool, and the provisional
        claim). The annual Regulation 35 Test re-runs per para 6.3;
        the De Minimis gets its second determination per paras 8.7-8.8
        (the four-row table). The operator applies the adjustment
        through the box-override path with the P108 REVIEWED gate —
        never automatically.
        """
        gst_return = GSTReturn.objects.filter(org_id=org_id, id=return_id).first()
        if gst_return is None:
            raise ResourceNotFound(f"GST return {return_id} not found.")
        span = (gst_return.period_end - gst_return.period_start).days + 1
        if (
            gst_return.return_type != "F5"
            or gst_return.period_start.day != 1
            or not (89 <= span <= 92)
        ):
            raise ValidationError(
                "The longer-period adjustment proposal is for a QUARTERLY F5 "
                "return (a prescribed accounting period) — monthly or "
                "annual periods are not the LPA surface.",
                code="lpa_not_quarterly",
            )
        if gst_return.period_start.month != 4:
            raise ValidationError(
                "The longer-period adjustment rides the FIRST return after "
                "the tax year (the Apr-Jun quarter for the calendar-quarter "
                "cycle — the longer period is the tax year 1 Apr – 31 Mar, "
                "IRAS guide para 8.4 row 1 + Appendix 3). This return is not "
                "it.",
                code="lpa_not_first_period",
            )

        year_end = gst_return.period_start - timedelta(days=1)
        year_start = year_end.replace(year=year_end.year - 1) + timedelta(days=1)
        quarters = list(
            GSTReturn.objects.filter(
                org_id=org_id,
                return_type="F5",
                period_start__gte=year_start,
                period_end__lte=year_end,
                status__in=("COMPUTED", "REVIEWED", "FILED", "AMENDED"),
            ).order_by("period_start")
        )
        if not quarters:
            raise ValidationError(
                f"No computed F5 exists in the longer period "
                f"{year_start} to {year_end} — the adjustment proposal "
                "needs the year's provisional claims it recomputes.",
                code="lpa_no_prior_period",
            )

        two_dp = Decimal("0.01")
        zero = Decimal("0")
        q_rows: list[dict[str, Any]] = []
        quarterly_dm: list[bool] = []
        a_taxable = a_exempt = a_reg33 = a_incidental = a_residual = a_claimed = zero
        for q in quarters:
            q_taxable = (
                (q.box1_std_rated_supplies or zero)
                - (q.box14_reverse_charge_supplies or zero)
                - ((q.box15_electronic_marketplace or zero) + (q.box16_lvg_marketplace or zero))
                + (q.box2_zero_rated_supplies or zero)
            )
            q_exempt = q.box3_exempt_supplies or zero
            q_reg33 = q.exempt_reg33_supplies or zero
            q_incidental = q.exempt_incidental_supplies or zero
            q_residual = q.residual_input_tax or zero
            q_claimed = q.apportioned_input_tax or zero
            a_taxable += q_taxable
            a_exempt += q_exempt
            a_reg33 += q_reg33
            a_incidental += q_incidental
            a_residual += q_residual
            a_claimed += q_claimed
            q_rows.append(
                {
                    "period": (f"{q.period_start.isoformat()}..{q.period_end.isoformat()}"),
                    "status": q.status,
                    "taxable_n1": str(q_taxable.quantize(two_dp, rounding=ROUND_HALF_UP)),
                    "exempt": str(q_exempt.quantize(two_dp, rounding=ROUND_HALF_UP)),
                    "exempt_reg33": str(q_reg33.quantize(two_dp, rounding=ROUND_HALF_UP)),
                    "exempt_incidental": str(q_incidental.quantize(two_dp, rounding=ROUND_HALF_UP)),
                    "residual": str(q_residual.quantize(two_dp, rounding=ROUND_HALF_UP)),
                    "claimed": str(q_claimed.quantize(two_dp, rounding=ROUND_HALF_UP)),
                }
            )
            quarterly_dm.append(bool(q.de_minimis_satisfied))

        # the annual Regulation 35 Test (para 6.3) + the 7.1(d) branch
        annual_non_reg33 = a_exempt - a_reg33
        annual_basis = a_taxable + a_exempt
        reg35_satisfied = annual_basis > 0 and annual_non_reg33 <= Decimal("0.05") * annual_basis
        if reg35_satisfied:
            annual_numerator = a_taxable + a_reg33
            annual_exempt_basis = a_exempt - a_incidental - a_reg33
        else:
            annual_numerator = a_taxable
            annual_exempt_basis = a_exempt - a_incidental
        annual_rate, annual_recoverable = GSTCalculationService.compute_apportionment(
            taxable=annual_numerator, exempt=annual_exempt_basis, residual=a_residual
        )

        # the adjustment (para 8.10): claimed − recoverable (positive =
        # over-claim → deduct; negative = under-claim → add)
        delta = a_claimed - annual_recoverable
        if delta > zero:
            direction, amount = "over", delta
        elif delta < zero:
            direction, amount = "under", -delta
        else:
            direction, amount = "none", zero
        if direction == "over":
            remedy = (
                f"An over-claim of S${
                    amount.quantize(two_dp, rounding=ROUND_HALF_UP)
                } — deduct it from "
                "Box 7 of THIS return (the first F5 after the longer "
                "period) via the box-override path with a reason (the "
                "P108 REVIEWED gate), quoting this proposal."
            )
        elif direction == "under":
            remedy = (
                f"An under-claim of S${
                    amount.quantize(two_dp, rounding=ROUND_HALF_UP)
                } — add it to "
                "Box 7 of THIS return (the first F5 after the longer "
                "period) via the box-override path with a reason (the "
                "P108 REVIEWED gate), quoting this proposal."
            )
        else:
            remedy = (
                "No adjustment required — the year's provisional claims "
                "match the longer-period recompute."
            )

        # the De Minimis second determination (paras 8.7-8.8, the
        # four-row table) — DISCLOSURE ONLY (the override path is the
        # remedy, the same reg-28 doctrine)
        annual_dm = GSTCalculationService.compute_de_minimis(
            exempt=a_exempt,
            taxable=a_taxable,
            period_start=year_start,
            period_end=year_end,
        )
        if annual_dm:
            if all(quarterly_dm):
                dm_verdict = "no_adjustment"
                dm_remedy = (
                    "Satisfied in every period AND at the longer-period "
                    "re-test (para 8.8, row 1) — no De Minimis adjustment."
                )
            else:
                dm_verdict = "claim_back"
                dm_remedy = (
                    "Satisfied at the longer-period re-test after failing "
                    "in a period (para 8.7) — claim back the exempt input "
                    "tax not claimed previously, through the Box 7 override "
                    "path with a reason."
                )
        else:
            dm_verdict = "adjustment_required"
            dm_remedy = (
                "Not satisfied at the longer-period re-test (para 8.8) — "
                "adjust for the input tax claimed previously through the "
                "Box 7 override path with a reason."
            )

        return {
            "return_id": str(gst_return.id),
            "longer_period": {
                "start": year_start.isoformat(),
                "end": year_end.isoformat(),
            },
            "quarters": q_rows,
            "annual": {
                "taxable": str(a_taxable.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "exempt": str(a_exempt.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "exempt_reg33": str(a_reg33.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "non_reg33_exempt": str(annual_non_reg33.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "reg35_satisfied": reg35_satisfied,
                "numerator": str(annual_numerator.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "denominator": str(
                    (annual_numerator + annual_exempt_basis).quantize(
                        two_dp, rounding=ROUND_HALF_UP
                    )
                ),
                "rate": annual_rate,
                "residual_total": str(a_residual.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "recoverable": str(annual_recoverable.quantize(two_dp, rounding=ROUND_HALF_UP)),
            },
            "claimed_total": str(a_claimed.quantize(two_dp, rounding=ROUND_HALF_UP)),
            "adjustment": {
                "direction": direction,
                "amount": str(amount.quantize(two_dp, rounding=ROUND_HALF_UP)),
                "remedy": remedy,
            },
            "de_minimis_second_determination": {
                "annual_satisfied": annual_dm,
                "quarterly_satisfied": quarterly_dm,
                "verdict": dm_verdict,
                "remedy": dm_remedy,
            },
            "provisional_note": (
                "Every period's apportionment is only provisionally "
                "allowed (para 8.2) — this proposal recomputes the longer "
                "period per para 8.9 and the difference is adjusted in "
                "Box 7 of this return, the first F5 after the longer "
                "period (para 8.10). Nothing is written by this read."
            ),
            "draft": True,
            "never_applied_automatically": True,
        }

    @staticmethod
    def create_f8_final(
        org_id: UUID,
        actor_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> GSTReturn:
        """P111/C (R1-M-08): the F8 final return on GST deregistration.

        P232 (LSG9-M04): the actor-threaded form — the public route
        (``POST returns/create-f8/``) threads the caller; the
        ``gst_registration`` step-up gate fires for an MFA-enabled
        actor (the deregistration journey's OWN ceremony — the org
        toggle and the final return's creation share the one window;
        the P218 scope-stamping doctrine keeps every other scope
        out). Service-level callers (tests, internal seams) may omit
        the actor — the declare-final precedent's own contract.

        The statutory basis (IRAS "Cancelling GST Registration",
        fetched live, re-fetched P195): the F8 covers "GST up till the
        last day of the registration, which is one day before the
        effective date of cancellation" — i.e. the segment from the
        day after the last FILED period's end to gst_dereg_date — and
        is filed "within one month from the end of the prescribed
        accounting period stated on the return" (P195: the calendar
        month preserving the day — 14 Nov → 14 Dec, the IRAS
        liquidation example — NOT the following month's end). Output
        tax is due on retained business assets whose input tax was
        claimed, or which were obtained as part of a going-concern
        transfer from a GST-registered person (P195/H-06), when their
        total open market value exceeds $10,000 (a going-concern
        transfer TO a GST-registered person is the exempt exception)
        — DISCLOSED on the read surface, never computed here (the
        asset supply is a document the operator issues: Box 1 +
        Box 6).

        P195/M-07: the segment derives from the FILED/AMENDED record
        ONLY (a future DRAFT can no longer push the segment past the
        deregistration date), and the creation REFUSES while
        outstanding F5s remain inside the registration's life (the
        IRAS "file all outstanding GST returns" order — the typed
        ``outstanding_returns_unfiled`` refusal names them).
        """
        with transaction.atomic():
            try:
                org = Organisation.objects.get(id=org_id)
            except Organisation.DoesNotExist as exc:
                raise ResourceNotFound(f"Organisation {org_id} not found") from exc

            # P232 (LSG9-M04): the step-up seam — AFTER the org read
            # (no TOCTOU against the precondition gates), BEFORE the
            # statutory row mints (the MFA-enabled actor needs the
            # fresh deregistration window exactly as the org toggle
            # demanded; the non-MFA actor is untouched — the opt-in
            # zero-regression contract).
            if actor_id is not None:
                from apps.core.services import mfa_service

                mfa_service.require_step_up(actor_id, scope="gst_registration", sid=actor_sid)

            if org.gst_dereg_date is None:
                raise ValidationError(
                    "gst_dereg_date must be set on the organisation before the "
                    "final return can be created — set the deregistration date "
                    "(the settings PATCH surface) first."
                )

            # P195/M-07: the outstanding-returns refusal — an unfiled
            # F5 inside the registration's life blocks the final
            # return's creation (file them first; the segment then
            # derives from the newly-FILED boundary). A future-dated
            # DRAFT beyond the deregistration date is not outstanding
            # (the period_end <= dereg bound excludes it).
            outstanding = _outstanding_f5s(org_id, org.gst_dereg_date)
            if outstanding:
                first = outstanding[0]
                raise ValidationError(
                    f"Cannot create the F8 final return while "
                    f"{len(outstanding)} GST return(s) remain unfiled — "
                    f"e.g. the F5 for {first.period_start} → "
                    f"{first.period_end} (status '{first.status}'). File "
                    "all outstanding GST returns first (IRAS Cancelling "
                    "GST Registration: the final return completes the "
                    "registration's record; its segment then derives "
                    "from the last FILED period's end).",
                    code="outstanding_returns_unfiled",
                )

            # the final segment: from the day after the LAST FILED
            # period's end (falling back to the registration start) to
            # the deregistration date — P195/M-07: FILED/AMENDED ONLY,
            # bounded by the deregistration date (a future DRAFT can
            # no longer move the segment past the registration's end)
            last_end = (
                GSTReturn.objects.filter(
                    org_id=org_id,
                    return_type="F5",
                    status__in=("FILED", "AMENDED"),
                    period_end__lte=org.gst_dereg_date,
                )
                .order_by("-period_end")
                .values_list("period_end", flat=True)
                .first()
            )
            fallback_start = org.gst_reg_date or org.gst_dereg_date
            segment_start = (last_end + timedelta(days=1)) if last_end else fallback_start
            # the empty-segment shape: the dereg date IS the last FILED
            # period's end — the F8 reuses the period's OWN bounds
            # (chk_return_dates requires period_start < period_end; a
            # zero-day period is invalid, and the final period IS the
            # last F5's). P195/M-07: the fallback reads the SAME
            # bounded FILED/AMENDED set — the pre-fix unfiltered read
            # handed chk_return_dates an inverted pair.
            if segment_start > org.gst_dereg_date:
                segment_start = (
                    GSTReturn.objects.filter(
                        org_id=org_id,
                        return_type="F5",
                        status__in=("FILED", "AMENDED"),
                        period_end__lte=org.gst_dereg_date,
                    )
                    .order_by("-period_end")
                    .values_list("period_start", flat=True)
                    .first()
                    or org.gst_dereg_date
                )

            # idempotence: one F8 per org (the final return is unique to
            # the registration's end)
            existing = GSTReturn.objects.filter(
                org_id=org_id, return_type="F8", period_end=org.gst_dereg_date
            ).first()
            if existing is not None:
                return existing

            # P233/Z2: the degenerate segment — the derived period cannot
            # satisfy chk_return_dates (period_end > period_start). Two
            # shapes reach here: a same-day registration (gst_reg_date ==
            # gst_dereg_date, no filed F5 — the fallback start IS the end)
            # and the one-day remainder (the last FILED F5 ending
            # dereg − 1 day — segment_start == dereg). A one-day final
            # period is not a prescribed accounting period; the honest
            # answer is the typed refusal (never the raw IntegrityError
            # 500 the pre-P233 shape died as). The operator's remedy:
            # correct the dates, or the F5's own correction — the
            # empty-tail clamp above already handles the F5-ends-ON-dereg
            # shape (the reused bounds).
            if segment_start >= org.gst_dereg_date:
                raise ValidationError(
                    "The final return's derived segment "
                    f"({segment_start} → {org.gst_dereg_date}) is degenerate: "
                    "a one-day final period is not a prescribed accounting "
                    "period (the period must span at least one full day). "
                    "Correct the registration/deregistration dates, or the "
                    "last filed return's period, so the final segment spans "
                    "a valid period.",
                    code="f8_degenerate_segment",
                )

            # P195/M-07: due ONE CALENDAR MONTH after the period end
            # (the deregistration date is the prescribed accounting
            # period's end), the day preserved, month-length clamped —
            # the IRAS liquidation example maps 14 Nov → 14 Dec; the
            # disclosure block's own copy ("due 1 month after the
            # period stated on the return") finally holds
            due_date = _one_calendar_month_later(org.gst_dereg_date)

            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            # P233/Z3: the concurrent-world idempotence — the
            # filter-then-create is not serialized; a simultaneous POST
            # whose insert lands second blocks on the winner's
            # uncommitted unique entry (uq_gst_return_f5_f8_period is
            # exactly the backstop). The savepoint keeps the outer
            # filing transaction usable after the violation; the
            # re-read answers with the winner's row (the 201 the route
            # returns — never the transient 500 the pre-P233 shape
            # died as under a deliberate double-submit).
            try:
                with transaction.atomic():
                    f8 = GSTReturn.objects.create(
                        org_id=org_id,
                        return_type="F8",
                        period_start=segment_start,
                        period_end=org.gst_dereg_date,
                        filing_due_date=due_date,
                        status="DRAFT",
                        notes=(
                            f"[{timestamp}] F8 final return — the registration segment "
                            f"{segment_start} → {org.gst_dereg_date}, due "
                            f"{due_date} (one month from the period end). Output tax "
                            "is due on retained business assets whose input tax was "
                            "claimed, or which were obtained as part of a going-concern "
                            "transfer from a GST-registered person, when their total "
                            "open market value exceeds $10,000 (a going-concern "
                            "transfer TO a GST-registered person is the exempt "
                            "exception); apply to cancel the registration within 30 "
                            "days of cessation (IRAS Cancelling GST Registration)."
                        ),
                    )
                    return f8
            except IntegrityError as exc:
                # P234/Y3: the catch narrows to the DDL's own named
                # violation (the P219 doctrine 60 lines away —
                # _integrity_error_is_retained_asset_duplicate): only
                # the unique-race class returns the winner; every
                # other integrity failure surfaces the honest typed
                # refusal, never a wrong 201 "race won" masking a
                # genuine failure.
                if _integrity_error_is_f8_period_race(exc):
                    winner = GSTReturn.objects.filter(
                        org_id=org_id,
                        return_type="F8",
                        period_end=org.gst_dereg_date,
                    ).first()
                    if winner is not None:
                        return winner
                    raise
                raise ValidationError(
                    f"The F8 final return was refused by the database: {_violation_text(exc)}",
                    code="f8_create_refused",
                ) from exc

    # ------------------------------------------------------------------
    # P189 (audit 2's M-08): the F8 retained-asset schedule + the
    # final-return declarations + the checklist. The doctrine: the
    # schedule is the operator's own inventory (the platform never
    # invents the figure, never computes the output tax — the supply
    # is filed via the existing Box 1/6 override surface, the P111
    # disclosure doctrine); the declarations are the filing evidence
    # (the P151 JSONB doctrine: NULL = a pre-rung F8); the checklist
    # is a READ surface, never a filing blocker (never_blocks_filing).
    # ------------------------------------------------------------------

    @staticmethod
    def _get_f8_for_declaration(org_id: UUID, return_id: UUID) -> GSTReturn:
        """The shared gate: the org-scoped row, the F8-only typed
        refusal, the DRAFT/REVIEWED-only window (a FILED/AMENDED F8
        is the statutory record — immutable, the P151 doctrine).
        P233/Z4: the row is LOCKED (``select_for_update`` — the
        ``file_return`` lock's own doctrine, one seam up): every
        caller (add/remove_retained_asset, declare_final_return)
        runs inside a transaction, and the staleness-closure void
        decision reads a LOCKED row — a declaration committed by a
        concurrent request can no longer land between the read and
        the void."""
        gst_return = (
            GSTReturn.objects.select_for_update().filter(org_id=org_id, id=return_id).first()
        )
        if gst_return is None:
            raise ResourceNotFound(f"GST return {return_id} not found.")
        if gst_return.return_type != "F8":
            raise ValidationError(
                f"The retained-asset schedule rides only the F8 final "
                f"return (this is return_type '{gst_return.return_type}') — "
                "the $10,000 rule applies at deregistration only.",
                code="retained_assets_f8_only",
            )
        if gst_return.status in ("FILED", "AMENDED", "EXPIRED"):
            # P234/Y6: EXPIRED joins the immutable window (the P233
            # widen's straggler — no production seam mints an EXPIRED
            # F8 today, but a tombstone row must never admit a
            # schedule/declaration mutation).
            raise ValidationError(
                f"Cannot change the retained-asset schedule or declarations "
                f"on the '{gst_return.status}' return — the filed return is "
                "the statutory record and is immutable.",
                code="return_filed_immutable",
            )
        return gst_return

    @staticmethod
    def _reset_f8_review_on_mutation(gst_return: GSTReturn) -> None:
        """P195 (report 2's M-10): the review attestation dies with the
        evidence it certified.

        The mutation surfaces (add asset / remove asset / the final
        declarations) run on a DRAFT-or-REVIEWED row; a REVIEWED row
        whose schedule or declarations just changed can no longer
        carry its reviewer stamps — the P158 recompute precedent
        ("the review stamps die with the status they certify")
        applied at the evidence seam: the row returns to COMPUTED and
        the stamps clear, under the CALLER'S transaction (the
        ``trg_audit_gst_return`` trigger lands the UPDATE evidence
        row — the invalidation is never a silent write). A DRAFT row
        is untouched (nothing certified, nothing to clear — no
        invented COMPUTED)."""
        if gst_return.status != "REVIEWED":
            return
        gst_return.status = "COMPUTED"
        gst_return.reviewed_at = None
        gst_return.reviewed_by_id = None
        gst_return.save(update_fields=["status", "reviewed_at", "reviewed_by_id", "updated_at"])

    @staticmethod
    def add_retained_asset(
        *,
        org_id: UUID,
        return_id: UUID,
        description: str,
        open_market_value: Decimal,
        input_tax_claimed: bool,
        going_concern_transfer: bool = False,
        acquired_as_going_concern: bool = False,
        source_document_ref: str = "",
    ) -> RetainedAsset:
        """P189/Leg C — one retained-asset row on the F8's schedule.

        The $10,000 test's own facts ride the row: the open market
        value, the input_tax_claimed boolean (the audit's "historical
        input tax" — the claimed class), the going-concern transfer
        flag (the OUTGOING whole-business exception), and the P195
        acquired_as_going_concern fact (the INCOMING class — assets
        obtained as part of a business transferred as a going concern
        from a GST-registered person JOIN the claimed class in the
        threshold; the deemed-claimed MES/A3PL class rides
        input_tax_claimed itself). The DDL's
        UNIQUE(return_id, description) is the typed-duplicate
        backstop; the IntegrityError surfaces as the ValidationError
        with the description in the message.
        """
        if not description or not description.strip():
            raise ValidationError(
                "The asset description is required (the schedule's own "
                "typed-duplicate key member).",
                code="retained_asset_description_required",
            )
        value = Decimal(str(open_market_value))
        if not value.is_finite() or value < 0:
            raise ValidationError(
                f"The open market value {open_market_value!s} must be a "
                "finite non-negative number.",
                code="retained_asset_invalid_value",
            )
        with transaction.atomic():
            gst_return = GSTReturnService._get_f8_for_declaration(org_id, return_id)
            try:
                asset = RetainedAsset.objects.create(
                    org_id=gst_return.org_id,
                    return_obj=gst_return,
                    description=description.strip(),
                    open_market_value=value,
                    input_tax_claimed=bool(input_tax_claimed),
                    going_concern_transfer=bool(going_concern_transfer),
                    acquired_as_going_concern=bool(acquired_as_going_concern),
                    source_document_ref=(source_document_ref or "").strip(),
                )
            except IntegrityError as exc:
                # P219 (the 2026-12-15 reports' LSG-L04 class, the LAST
                # actionable residual): the catch narrows to the DDL's own
                # named violation (SQLSTATE 23505 +
                # uq_retained_asset_description — the
                # UNIQUE(return_id, description) the duplicate remedy
                # describes); every other integrity failure re-raises through
                # the honest typed refusal (the constraint's own text, never
                # the misleading duplicate remedy, never the raw 500) — the
                # P206/P217 precedent applied to the F8 declaration seam.
                if _integrity_error_is_retained_asset_duplicate(exc):
                    raise ValidationError(
                        f"'{description.strip()}' is already on the schedule "
                        "for this F8 — the description is the per-return "
                        "duplicate key; rename the entry or remove the "
                        "existing row.",
                        code="retained_asset_duplicate",
                    ) from exc
                raise ValidationError(
                    "The retained-asset declaration was refused by the "
                    f"database: {_violation_text(exc)}",
                    code="retained_asset_refused",
                ) from exc
            # P232 (LSG9-M04 — the staleness closure): the schedule
            # just changed UNDER any standing declaration — the
            # certification dies with the evidence it certified (the
            # _reset_f8_review_on_mutation class applied to the
            # declaration): a NULL declaration is an UNRESOLVED one
            # at file_return's completeness gate, so the operator
            # re-declares over the new schedule (the two-call remedy —
            # declare_final_return's cross-checks are the OPERATOR's
            # own attestation, never a server-side re-derive).
            if gst_return.retained_asset_declaration is not None:
                timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
                gst_return.retained_asset_declaration = None
                gst_return.notes = (f"{gst_return.notes}\n" if gst_return.notes else "") + (
                    f"[{timestamp}] Schedule changed — the prior "
                    "final-return declaration is void; re-declare before "
                    "filing (POST returns/{id}/declare-final/)."
                )
                gst_return.save(
                    update_fields=[
                        "retained_asset_declaration",
                        "notes",
                        "updated_at",
                    ]
                )
            # P195/M-10: the row's evidence changed under the review —
            # the attestation resets with the stamps (the P158 clear)
            GSTReturnService._reset_f8_review_on_mutation(gst_return)
        return asset

    @staticmethod
    def remove_retained_asset(
        *,
        org_id: UUID,
        return_id: UUID,
        asset_id: UUID,
    ) -> None:
        """P189/Leg C — remove one schedule row (the org-scope + the
        F8-only + the DRAFT/REVIEWED gates ride the shared seam; the
        typed refusal names the asset when the row is absent)."""
        with transaction.atomic():
            gst_return = GSTReturnService._get_f8_for_declaration(org_id, return_id)
            deleted, _ = RetainedAsset.objects.filter(
                org_id=org_id, return_obj_id=return_id, id=asset_id
            ).delete()
            if not deleted:
                raise ResourceNotFound(
                    f"Retained asset {asset_id} not found on this F8's schedule."
                )
            # P232 (LSG9-M04 — the staleness closure, the remove arm):
            # the schedule shrank under any standing declaration —
            # void it identically to the add arm (the certification
            # dies with the evidence it certified).
            if gst_return.retained_asset_declaration is not None:
                timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
                gst_return.retained_asset_declaration = None
                gst_return.notes = (f"{gst_return.notes}\n" if gst_return.notes else "") + (
                    f"[{timestamp}] Schedule changed — the prior "
                    "final-return declaration is void; re-declare before "
                    "filing (POST returns/{id}/declare-final/)."
                )
                gst_return.save(
                    update_fields=[
                        "retained_asset_declaration",
                        "notes",
                        "updated_at",
                    ]
                )
            # P195/M-10: evidence that disappears is as material as
            # evidence that appears — the review resets identically
            GSTReturnService._reset_f8_review_on_mutation(gst_return)

    @staticmethod
    def declare_final_return(
        *,
        org_id: UUID,
        return_id: UUID,
        retained_assets_total_omv: Decimal,
        retained_assets_none: bool,
        going_concern_exception: bool,
        actor_id: UUID | None = None,
    ) -> GSTReturn:
        """P189/Leg C — the F8's three explicit declarations (the
        audit's "explicit zero/exception declarations and
        filing-declaration evidence").

        The cross-checks (each a typed refusal carrying both
        numbers): a stated total > 0 must EQUAL the schedule's
        CLAIMED-OR-ACQUIRED conjunct sum (P195/H-06 — the $10,000
        test's class; IRAS "Cancelling GST Registration": assets on
        which input tax was claimed, and assets obtained as part of
        a business transferred as a going concern); the explicit
        ZERO declaration (``retained_assets_none``) requires the
        schedule EMPTY; the going-concern EXCEPTION requires every
        schedule row transfer-flagged. The write is the P151 JSONB
        shape (NULL = a pre-rung F8; here the declaration is written
        once, re-declarable while DRAFT/REVIEWED — the pre-filing
        window).
        """
        with transaction.atomic():
            gst_return = GSTReturnService._get_f8_for_declaration(org_id, return_id)

            stated = Decimal(str(retained_assets_total_omv))
            if not stated.is_finite() or stated < 0:
                raise ValidationError(
                    f"The declared total {retained_assets_total_omv!s} must "
                    "be a finite non-negative number.",
                    code="retained_asset_invalid_total",
                )
            schedule = list(RetainedAsset.objects.filter(return_obj=gst_return))
            claimed_sum = sum(
                (a.open_market_value for a in schedule if a.input_tax_claimed),
                Decimal("0"),
            )
            # P195/H-06: the declared total answers the CONJUNCT class
            threshold_sum = sum(
                (
                    a.open_market_value
                    for a in schedule
                    if a.input_tax_claimed or a.acquired_as_going_concern
                ),
                Decimal("0"),
            )

            if retained_assets_none and schedule:
                raise ValidationError(
                    f"The 'no retained assets' declaration cannot stand — "
                    f"the schedule is not empty ({len(schedule)} row(s) "
                    "totalling "
                    f"{sum((a.open_market_value for a in schedule), Decimal('0'))} "
                    "in open market value). Remove the rows or declare the "
                    "total instead.",
                    code="retained_assets_none_mismatch",
                )
            if not retained_assets_none and stated > 0 and stated != threshold_sum:
                raise ValidationError(
                    f"The declared total ({stated}) does not match the "
                    "schedule's CLAIMED-OR-ACQUIRED open-market-value sum "
                    f"({threshold_sum}) — the $10,000 test scopes to the "
                    "conjunct class (IRAS Cancelling GST Registration: "
                    "assets on which input tax was claimed, and assets "
                    "obtained as part of a business transferred as a going "
                    "concern from a GST-registered person); the "
                    "never-claimed, never-acquired rows stay on the "
                    "schedule but outside the declared total. Adjust the "
                    "declaration or the schedule.",
                    code="retained_asset_total_mismatch",
                )
            if not retained_assets_none and stated == 0 and schedule:
                raise ValidationError(
                    f"A zero declared total with {len(schedule)} schedule "
                    "row(s) is not the honest state — declare the "
                    "claimed-or-acquired class sum "
                    f"({threshold_sum}) or tick the explicit 'no "
                    "retained assets' declaration after clearing the "
                    "schedule.",
                    code="retained_asset_total_mismatch",
                )
            if going_concern_exception:
                unflagged = [a for a in schedule if not a.going_concern_transfer]
                if unflagged:
                    raise ValidationError(
                        f"The going-concern exception declaration cannot "
                        f"stand — {len(unflagged)} schedule row(s) are NOT "
                        "transfer-flagged (e.g. "
                        f"'{unflagged[0].description}'): the exception is "
                        "whole-business (every retained asset left with "
                        "the going-concern transfer to a GST-registered "
                        "person) or it does not apply; the kept-back assets "
                        "stay inside the $10,000 test.",
                        code="going_concern_mismatch",
                    )

            gst_return.retained_asset_declaration = {
                "retained_assets_total_omv": str(stated),
                "retained_assets_none": bool(retained_assets_none),
                "going_concern_exception": bool(going_concern_exception),
                "claimed_class_sum": str(claimed_sum),
                # P195/H-06: the conjunct class the cross-check sums —
                # additive beside the claimed-class sum (old rows lack
                # the key exactly like NULL-declaration rows)
                "threshold_class_sum": str(threshold_sum),
                "schedule_rows": len(schedule),
                "declared_by": str(actor_id) if actor_id else None,
                "declared_at": timezone.now().isoformat(),
            }
            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            note = (
                f"[{timestamp}] final-return declarations: total OMV "
                f"S${stated}, none={bool(retained_assets_none)}, "
                f"going-concern exception={bool(going_concern_exception)}"
            )
            gst_return.notes = f"{gst_return.notes}\n{note}" if gst_return.notes else note
            gst_return.save(update_fields=["retained_asset_declaration", "notes", "updated_at"])
            # P195/M-10: replacing the filing declarations after review
            # invalidates that review — the reset (under this same
            # transaction) clears the stale attestation
            GSTReturnService._reset_f8_review_on_mutation(gst_return)
        return gst_return

    @staticmethod
    def pay_return(
        org_id: UUID,
        return_id: UUID,
        actor_id: UUID,
        payment_date: date,
        payment_amount: Decimal,
        payment_reference: str,
        actor_sid: str | None = None,
    ) -> GSTReturn:
        """P149/Leg A (v1.2.38): record the GST payment — the settlement
        evidence on the FILED statutory record.

        The template is ``file_return``'s own: the row lock first, the
        typed gates (the step-up seam AFTER the lock; only a
        FILED/AMENDED return is payable — the payment is evidence
        against the filed record, never a lifecycle mutation; the
        one-shot gate — a second payment is the typed refusal, the
        amendment path is the remedy; the positive-amount gate), then
        the lost-update-safe conditional write (``paid_at IS NULL``
        rides the UPDATE itself — two interleaved writers can never
        both land).
        """
        from datetime import timedelta  # noqa: F401  (template parity)

        from django.utils import timezone as dj_tz

        from apps.core.services import mfa_service

        with transaction.atomic():
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            # the step-up seam (AFTER the row lock — no TOCTOU; the
            # MFA-enabled actor needs the fresh window before the
            # financial evidence lands). P173: the sid rides the gate
            # exactly as file_return's own template threads it — the
            # P149 lineage-bound window is only reachable by a caller
            # whose token the stamp binds to; the sid-less form this
            # seam previously used refused EVERY MFA-enabled caller
            # (fail-closed, but the happy path was unreachable).
            mfa_service.require_step_up(actor_id, scope="gst_payment", sid=actor_sid)

            # P241/M07-deeper (ADR-P241 — the register's own question,
            # answered: YES, the gst_payment family shares the strict
            # flag): under the strict deployment profile
            # (REQUIRE_FILING_MFA — production defaults ON, the
            # dev/testing profiles keep the P150 grandfather doctrine)
            # a factor-less PRIVILEGED actor is refused at the PAY
            # seam too — money evidence waits for the factor exactly
            # like the return itself (one strict profile, one bar,
            # both statutory-money seams). The factor-holding actor
            # is untouched (the step-up window above governs); the
            # unprivileged tier is untouched (the opt-in contract).
            from django.conf import settings as dj_settings

            if dj_settings.REQUIRE_FILING_MFA and (
                mfa_service.filing_actor_is_factorless_privileged(actor_id)
            ):
                raise ValidationError(
                    "Multi-factor authentication is required before "
                    "recording the payment — this deployment refuses a "
                    "factor-less privileged actor at the payment seam "
                    "(the enrolment grace does not carry money "
                    "evidence). Enrol a second factor first (POST "
                    "/api/v1/auth/mfa/ — TOTP or a passkey), verify "
                    "it, and re-record with the fresh step-up window.",
                    code="payment_mfa_required",
                )

            if gst_return.status not in ("FILED", "AMENDED"):
                # P235/W1: the tombstone's refusal is its OWN copy —
                # the generic branch's "file the return first" is a
                # dead path on a tombstone row (file_return refuses
                # EXPIRED with return_expired_unfileable, the P234
                # closure): the payment rides the period's FILED
                # statutory record, never the retired request.
                if gst_return.status == "EXPIRED":
                    raise ValidationError(
                        "Cannot record a payment on a return with "
                        "status 'EXPIRED' — the IRAS request was "
                        "deleted (expired) and this row is a retired "
                        "tombstone: the tombstone never takes payment "
                        "evidence. The payment rides the period's "
                        "FILED/AMENDED statutory record (its own "
                        "return id — the pay seam); the successor F7 "
                        "(minted at the retirement) takes its own "
                        "payment once it files.",
                        code="return_expired_unpayable",
                    )
                raise ValidationError(
                    f"Cannot record a payment on a return with status "
                    f"'{gst_return.status}' — the payment is evidence "
                    "against the FILED statutory record (file the "
                    "return first: POST /api/v1/{org_id}/gst/"
                    "returns/{id}/file/)."
                )
            if gst_return.paid_at is not None:
                # P226 (LSG10-L02): the recorded date renders in the
                # org zone — the same date the operator declared (the
                # UTC-stored stamp reads the PREVIOUS day raw: the
                # audit's live off-by-one)
                raise ValidationError(
                    "The return's payment is already recorded "
                    f"({dj_tz.localtime(gst_return.paid_at):%Y-%m-%d}, reference "
                    f"'{gst_return.payment_reference}') — one payment "
                    "per return; the amendment path is the remedy, never "
                    "a silent overwrite."
                )
            if payment_amount is None or payment_amount <= 0:
                raise ValidationError(
                    f"Invalid payment amount {payment_amount!s} — the "
                    "recorded amount must be a positive number."
                )

            # P237/M05 (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06 —
            # the audit-recommended minimum): the settlement
            # reconciliation floor. The pre-P237 seam validated state,
            # one-shot, positivity, and the date — but never the
            # AMOUNT: a S$0.01 tender against a filed liability
            # recorded as one-shot settled evidence. The liability is
            # the FILED ``box8_net_gst`` (== Box 18 above DRAFT, the
            # DB CHECK identity the UI payment dialog itself presents
            # as the default): a positive liability accepts EXACTLY
            # that amount (the full-settlement record the one-shot
            # seam models); a tendered mismatch answers the typed
            # ``settlement_amount_mismatch`` carrying both numbers;
            # a zero or refund-position (negative Box 8) row answers
            # the typed ``nothing_payable`` (the refund flows
            # IRAS-side — payment evidence is money paid TO IRAS).
            # The append-only allocation ledger (partial/over/refund
            # states, idempotency keys, controlled corrections) stays
            # REGISTERED — its own schema-rung wave; until then the
            # floor holds the line the reports demanded.
            _liability = gst_return.box8_net_gst or Decimal("0")
            if _liability <= 0:
                raise ValidationError(
                    "The return has no amount payable — the filed net GST "
                    f"(Box 8) is S${_liability}"
                    + (
                        " (a refund position: IRAS owes the refund, and a "
                        "payment record never applies)"
                        if _liability < 0
                        else " (nothing to settle)"
                    )
                    + ". Payment evidence records money paid TO IRAS; a "
                    "zero or refund-position return takes none.",
                    code="nothing_payable",
                )
            if payment_amount != _liability:
                raise ValidationError(
                    f"The tendered payment S${payment_amount} does not "
                    f"reconcile to the filed liability S${_liability} "
                    "(Box 8 net GST — the amount payable on the FILED "
                    "record). The settlement evidence records the FULL "
                    "liability (the one-payment-per-return seam models a "
                    "complete settlement); a mismatched amount is never "
                    "a settled record — verify the filed figures, record "
                    "the exact amount, or correct the return through the "
                    "amendment flow first.",
                    code="settlement_amount_mismatch",
                )

            # P239/M05-deeper (ADR-P239): the two-surface honesty. The
            # allocation ledger now carries the partial/over/refund/
            # correction states beside this one-shot seam — when the
            # ledger already holds POSTED evidence, a fresh /pay/ would
            # double-count the same money (the stamps + the ledger
            # row are one payment, never two). The redirect is typed;
            # the ledger's correction flow is the record for further
            # settlement evidence on a partially-allocated return.
            if GSTSettlementAllocation.objects.filter(
                gst_return_id=return_id, status="POSTED"
            ).exists():
                raise ValidationError(
                    "The return's settlement evidence is already carried "
                    "on the allocation ledger (POSTED allocation rows "
                    "exist) — the one-shot /pay/ seam records a FULL "
                    "settlement from scratch and would double-count the "
                    "same money. Record further settlement evidence on "
                    "the ledger (POST /api/v1/{org_id}/gst/returns/"
                    "{id}/allocations/ — the partial/over/refund/"
                    "correction states), or reverse the standing "
                    "allocations through the correction flow first if "
                    "the one-shot journey is required.",
                    code="already_settled_via_allocations",
                )

            # P216 (report 6's R10-M3 date half): the service parity
            # gate — the future-date refusal the serializer carries
            # holds HERE too (never trust the view to pre-validate:
            # the CLI / any API-client path that drives the service
            # directly is bounded the same way). The org-timezone
            # convention governs the comparison (timezone.localdate()
            # — the same clock the paid_at stamp below uses).
            if payment_date > dj_tz.localdate():
                raise ValidationError(
                    "The payment date cannot be in the future — the "
                    "settlement evidence records what already happened.",
                    code="future_dated_payment",
                )

            # P206 (audit 2026-12-13 report 4's R8-M2): the operator's
            # declared settlement date IS the evidence — ``paid_at``
            # carries it (the org-timezone convention: midnight of the
            # declared date in the active zone), while ``updated_at``
            # stays the write clock. The pre-P206 shape discarded the
            # signature's ``payment_date`` entirely and stamped
            # ``dj_tz.now()`` — a payment declared for 2026-11-15 read
            # back the write instant, and the existing test's
            # ``paid_at is not None`` assertion could never see the
            # discard.
            paid_at = dj_tz.make_aware(datetime.combine(payment_date, time.min))
            updated = GSTReturn.objects.filter(
                org_id=org_id, id=return_id, paid_at__isnull=True
            ).update(
                paid_at=paid_at,
                payment_amount=payment_amount,
                payment_reference=payment_reference,
                updated_at=dj_tz.now(),
            )
            if updated != 1:
                # the interleaved writer won the race — the one-shot
                # refusal (never a 500)
                raise ValidationError(
                    "The return's payment is already recorded — one payment per return."
                )

            # P239/M05-deeper (ADR-P239): the ledger row lands in the
            # SAME transaction — the one-shot evidence and the ledger
            # never diverge (the deterministic pay-seam key; the
            # position read counts this row and suppresses the legacy
            # stamp contribution, so the payment is counted exactly
            # once). A pre-existing row under the same key (a manual
            # allocation that used the seam key) is left standing —
            # the stamps stay the statutory evidence, the ledger row
            # the reconciliation contribution, never two of either.
            # P336/B3 (GST-07): the suppressed create rides its OWN
            # savepoint — an IntegrityError aborts the surrounding
            # PostgreSQL transaction, so without the atomic() every later
            # statement of the request would fail after the "suppressed"
            # error (the pre-P336 shape was never survivable).
            # P337 (the P336 review's L3): the savepoint made the old
            # blanket ``suppress(IntegrityError)`` EFFECTIVE for the first
            # time — and it swallowed EVERY integrity error, not only the
            # duplicate key. The ledger row's table also carries
            # ``CHECK (amount > 0)`` (and FK targets): a non-duplicate
            # integrity failure would have committed the one-shot payment
            # stamps with NO ledger row — the exact divergence the
            # paragraph above forbids. ONLY SQLSTATE 23505 is the
            # idempotent skip now; anything else propagates through the
            # seam's atomic block and the payment stamp rolls back with
            # it (the typed refusal family is upstream of this create —
            # an integrity error here is a defect to surface, not to
            # absorb).
            # P338 (the P337 audit's L1): the handler sits OUTSIDE the
            # savepoint now — the canonical ``get_or_create`` shape
            # Django itself uses (``try: with transaction.atomic():
            # create(...) except IntegrityError: ...``). The P337 shape
            # kept the except INSIDE the atomic body, so the clean exit
            # leaned on ``Model.save()``'s internal
            # ``mark_for_rollback_on_error`` setting ``needs_rollback``
            # for the atomic's no-exception exit to notice: a create
            # refactored to raw SQL (or another driver family) raised
            # the duplicate past that internal mark, and the swallowed
            # error still left the transaction aborted — the savepoint
            # RELEASE itself failed (the audit's demonstrated 500).
            # With the handler outside, the error ESCAPES the atomic:
            # ``Atomic.__exit__`` rolls back to and releases the
            # savepoint on its documented exception path and re-raises
            # into the narrow except — no ORM internals on the seam.
            try:
                with transaction.atomic():
                    GSTSettlementAllocation.objects.create(
                        org_id=org_id,
                        gst_return_id=return_id,
                        idempotency_key=f"pay-seam:{return_id}",
                        allocation_type="PAYMENT",
                        amount=payment_amount,
                        payment_date=payment_date,
                        payment_reference=payment_reference,
                        recorded_by_id=actor_id,
                    )
            except IntegrityError as exc:
                if not _is_unique_violation(exc):
                    raise
                logging.getLogger(__name__).info(
                    "pay seam: settlement allocation %s already carries "
                    "the seam key — the standing row is left in place",
                    f"pay-seam:{return_id}",
                )
            gst_return.refresh_from_db()
            return gst_return

    # ------------------------------------------------------------------
    # P239 / M05-deeper (ADR-P239): the settlement-allocation ledger —
    # the four reports' append-only allocations with full/partial/
    # over/refund states, idempotency keys, liability/cash
    # reconciliation and controlled corrections, SEPARATE from the
    # statutory amounts. docs/REMEDIATION_PLAN_2026-12-17_P239.md.
    # ------------------------------------------------------------------

    # the IRAS sub-S$5 disregard (iras.gov.sg, "Completing GST
    # returns": a net GST payable or refundable below S$5 needs no
    # payment or refund and is not carried forward).
    SUB_SGFIVE = Decimal("5.00")

    @staticmethod
    def _ledger_figures(
        gst_return: GSTReturn, exclude_id: UUID | None = None
    ) -> tuple[Decimal, Decimal, dict[str, object] | None]:
        """The position read's own arithmetic: the POSTED payments and
        refunds sums (a correction judges its replacement against the
        position WITHOUT its target — ``exclude_id``), plus the legacy
        bridge (a pre-rung P149 stamp contributes implicitly when the
        pay-seam ledger row does not exist — the honest reconciliation
        for rows the ledger never saw; never a double count).
        """
        base = GSTSettlementAllocation.objects.filter(gst_return_id=gst_return.id, status="POSTED")
        if exclude_id is not None:
            base = base.exclude(id=exclude_id)
        payments = Decimal("0")
        refunds = Decimal("0")
        for alloc_type, total in (
            base.values("allocation_type")
            .annotate(total=Coalesce(models.Sum("amount"), Decimal("0")))
            .values_list("allocation_type", "total")
        ):
            if alloc_type == "PAYMENT":
                payments = total
            elif alloc_type == "REFUND":
                refunds = total
        legacy: dict[str, object] | None = None
        if gst_return.paid_at is not None:
            # F8: a POSTED seam row is the one that suppresses the bridge.
            # The pre-F8 read asked only whether the key EXISTED — once the
            # seam row was REVERSED (the controlled correction retired it)
            # the ledger contributed zero while the bridge stayed silent:
            # a paid return read as unpaid. A REVERSED row leaves the stamp
            # to contribute, exactly as if no seam row existed.
            seam_exists = GSTSettlementAllocation.objects.filter(
                gst_return_id=gst_return.id,
                idempotency_key=f"pay-seam:{gst_return.id}",
                status="POSTED",
            ).exists()
            if not seam_exists:
                stamp_amount = gst_return.payment_amount or Decimal("0")
                payments += stamp_amount
                legacy = {
                    "paid_at": timezone.localtime(gst_return.paid_at).date().isoformat(),
                    "payment_amount": stamp_amount,
                    "payment_reference": gst_return.payment_reference or "",
                }
        return payments, refunds, legacy

    @staticmethod
    def record_allocation(
        org_id: UUID,
        return_id: UUID,
        actor_id: UUID,
        allocation_type: str,
        amount: Decimal,
        payment_date: date,
        payment_reference: str,
        idempotency_key: str,
        reverses_allocation_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> GSTSettlementAllocation:
        """P239/M05-deeper: record one settlement allocation against
        the FILED Box-8 liability — a PAYMENT (money to IRAS; partial,
        full or over) or a REFUND (money from IRAS against a credit or
        a refund position) — or the controlled CORRECTION (a
        replacement row naming its target via
        ``reverses_allocation_id``; the target flips to REVERSED in
        this same transaction, its evidence retained, its contribution
        dropped).

        The template is ``pay_return``'s own: the row lock first, the
        step-up seam (the same ``gst_payment`` scope), the typed
        gates — and the idempotency-first read: a retried call with
        the same key answers the SAME row, never a second
        contribution (the DB UNIQUE is the backstop).
        """
        from apps.core.services import mfa_service

        with transaction.atomic():
            gst_return = GSTReturn.objects.select_for_update().get(org_id=org_id, id=return_id)

            # the step-up seam (AFTER the row lock — the pay seam's own
            # template; the P149/P173 lineage-bound window).
            mfa_service.require_step_up(actor_id, scope="gst_payment", sid=actor_sid)

            # the idempotency-first read: a retried record (the same
            # key) answers the SAME row BEFORE any gate can refuse it
            # (the duplicate-retry contract — the audit's own
            # scenario). P243 (v1.2.82): the PAYLOAD FINGERPRINT — the
            # replay answers the original row only when the mutable
            # request fields are byte-identical; a CHANGED payload
            # answers the typed 400 idempotency_payload_mismatch (the
            # five 2026-12-18 audit reports; ValidationError → HTTP 400,
            # the P252 prose alignment' M04 rows — report _18_3's
            # E31 live-verified the stale-row replay). A pre-rung row
            # (NULL hash) answers unchanged — the fingerprint compares
            # only when both sides carry one (the honest back-compat).
            existing = GSTSettlementAllocation.objects.filter(
                gst_return_id=return_id, idempotency_key=idempotency_key
            ).first()
            if existing is not None:
                fingerprint = _allocation_request_hash(
                    allocation_type=allocation_type,
                    amount=amount,
                    payment_date=payment_date,
                    payment_reference=payment_reference,
                    reverses_allocation_id=reverses_allocation_id,
                )
                if existing.request_hash is not None and existing.request_hash != fingerprint:
                    raise ValidationError(
                        "This idempotency key was already used with a "
                        "DIFFERENT payload — a retry must repeat the "
                        f"original request verbatim (recorded: "
                        f"{existing.amount}, "
                        f"{existing.payment_date}, "
                        f"'{existing.payment_reference}').",
                        code="idempotency_payload_mismatch",
                    )
                return existing

            # P241/M07-deeper (ADR-P241): the same strict-profile bar at
            # the allocation ledger — the settlement family's two seams
            # (the one-shot /pay/ and the ledger) refuse the factor-less
            # privileged actor identically (the typed
            # payment_mfa_required; the reports' threat — one
            # compromised shared account — extends to recording
            # settlement evidence). The idempotency-first read ABOVE
            # keeps its own doctrine: a retried key answers its row
            # before ANY gate (this one included) can refuse it.
            from django.conf import settings as dj_settings

            if dj_settings.REQUIRE_FILING_MFA and (
                mfa_service.filing_actor_is_factorless_privileged(actor_id)
            ):
                raise ValidationError(
                    "Multi-factor authentication is required before "
                    "recording the settlement allocation — this "
                    "deployment refuses a factor-less privileged "
                    "actor at the payment seam (the enrolment grace "
                    "does not carry money evidence). Enrol a second "
                    "factor first (POST /api/v1/auth/mfa/ — TOTP or "
                    "a passkey), verify it, and re-record with the "
                    "fresh step-up window.",
                    code="payment_mfa_required",
                )

            # the status gates (the pay seam's own copies — the
            # payment rides the period's FILED/AMENDED statutory
            # record; the tombstone never takes settlement evidence).
            if gst_return.status not in ("FILED", "AMENDED"):
                if gst_return.status == "EXPIRED":
                    raise ValidationError(
                        "Cannot record a settlement allocation on a "
                        "return with status 'EXPIRED' — the IRAS "
                        "request was deleted (expired) and this row "
                        "is a retired tombstone: the tombstone never "
                        "takes settlement evidence. The payment rides "
                        "the period's FILED/AMENDED statutory record "
                        "(its own return id — the pay seam); the "
                        "successor F7 (minted at the retirement) "
                        "takes its own payment once it files.",
                        code="return_expired_unpayable",
                    )
                raise ValidationError(
                    f"Cannot record a settlement allocation on a "
                    f"return with status '{gst_return.status}' — the "
                    "allocation is evidence against the FILED "
                    "statutory record (file the return first: "
                    "POST /api/v1/{org_id}/gst/returns/{id}/file/)."
                )
            if amount is None or amount <= 0:
                raise ValidationError(
                    f"Invalid allocation amount {amount!s} — the "
                    "recorded amount must be a positive number (the "
                    "allocation TYPE carries the direction, never "
                    "the sign)."
                )
            if payment_date > timezone.localdate():
                raise ValidationError(
                    "The payment date cannot be in the future — the "
                    "settlement evidence records what already "
                    "happened.",
                    code="future_dated_payment",
                )

            # the correction gates: the replacement names a POSTED
            # target on the same return, of the SAME money direction
            # (a correction replaces mistaken figures — a direction
            # change is a reversal plus a fresh allocation, never a
            # rewrite). The pay-seam row is the statutory one-shot
            # evidence: its correction path is the amendment flow (the
            # P149 doctrine — the stamps never rewrite), so it is not
            # ledger-correctable.
            target: GSTSettlementAllocation | None = None
            if reverses_allocation_id is not None:
                target = GSTSettlementAllocation.objects.filter(
                    gst_return_id=return_id, id=reverses_allocation_id
                ).first()
                if (
                    target is None
                    or target.status != "POSTED"
                    or target.idempotency_key == f"pay-seam:{return_id}"
                ):
                    raise ValidationError(
                        "The allocation to correct must be a POSTED "
                        "ledger row on this return (a REVERSED row is "
                        "terminal; the pay seam's own row is the "
                        "statutory one-shot evidence — its correction "
                        "path is the amendment flow).",
                        code="allocation_not_correctable",
                    )
                if target.allocation_type != allocation_type:
                    raise ValidationError(
                        f"The correction's type '{allocation_type}' "
                        f"does not match the target allocation's type "
                        f"'{target.allocation_type}' — a correction "
                        "replaces mistaken FIGURES; the money "
                        "direction never rewrites (record the "
                        "replacement with the same type).",
                        code="correction_type_mismatch",
                    )

            # the position under the lock — a correction judges its
            # replacement against the position WITHOUT its target
            # (the target flips to REVERSED in this same write).
            payments, refunds, legacy = GSTReturnService._ledger_figures(
                gst_return, exclude_id=target.id if target else None
            )
            liability = gst_return.box8_net_gst or Decimal("0")

            # the type dispatch gates: the P237 doctrine carried onto
            # the ledger — money paid TO IRAS requires a positive
            # liability; money FROM IRAS requires IRAS-side money to
            # receive (the overpaid credit or the refund position
            # itself) and never exceeds it.
            if allocation_type == "PAYMENT":
                if liability <= 0:
                    raise ValidationError(
                        "The return has no amount payable — the filed "
                        f"net GST (Box 8) is S${liability}"
                        + (
                            " (a refund position: IRAS owes the refund, "
                            "and a payment record never applies)"
                            if liability < 0
                            else " (nothing to settle)"
                        )
                        + ". Settlement allocations record money paid "
                        "TO IRAS; a zero or refund-position return "
                        "takes none.",
                        code="nothing_payable",
                    )
            elif allocation_type == "REFUND":
                if liability == 0:
                    raise ValidationError(
                        "The return has no refundable amount — the "
                        "filed net GST (Box 8) is S$0.00. A refund "
                        "allocation records money FROM IRAS against "
                        "an overpaid credit or a refund position.",
                        code="nothing_payable",
                    )
                if liability > 0:
                    refundable = max(payments - liability, Decimal("0")) - refunds
                else:
                    refundable = -liability - refunds
                if amount > refundable:
                    raise ValidationError(
                        f"The refund S${amount} exceeds the refundable "
                        f"amount S${max(refundable, Decimal('0'))} — the "
                        "credit IRAS currently owes on this return "
                        "(the overpaid credit or the refund position "
                        "itself, less refunds already received). A "
                        "fabricated refund is never recorded; verify "
                        "the filed figures or the bank evidence.",
                        code="refund_exceeds_credit",
                    )
            else:
                raise ValidationError(
                    f"Unknown allocation type '{allocation_type}' — "
                    "the ledger carries PAYMENT (money to IRAS) and "
                    "REFUND (money from IRAS) rows only."
                )

            # the append (the DB UNIQUE is the concurrent same-key
            # backstop — the idempotent answer, never a 500). P243:
            # the row carries the request fingerprint; the reversal
            # backstop's race (the v1.2.82 partial unique index) is
            # narrowed to its OWN constraint (SQLSTATE 23505 +
            # uq_settlement_allocation_reverses — any other integrity
            # error propagates honestly, the P234 doctrine).
            # P263 (the audits' AUDIT-M01/FIN-02): the create rides
            # its OWN savepoint — the IntegrityError handler's
            # fallback lookup must run on a LIVE transaction (the
            # pre-fix shape aborted the whole block: PostgreSQL 25P02
            # turned the fallback read into InternalError, the 500
            # class the reports named).
            try:
                with transaction.atomic():
                    allocation = GSTSettlementAllocation.objects.create(
                        org_id=org_id,
                        gst_return_id=return_id,
                        idempotency_key=idempotency_key,
                        allocation_type=allocation_type,
                        amount=amount,
                        payment_date=payment_date,
                        payment_reference=payment_reference,
                        reverses_allocation_id=(target.id if target is not None else None),
                        request_hash=_allocation_request_hash(
                            allocation_type=allocation_type,
                            amount=amount,
                            payment_date=payment_date,
                            payment_reference=payment_reference,
                            reverses_allocation_id=reverses_allocation_id,
                        ),
                        recorded_by_id=actor_id,
                    )
            except IntegrityError as exc:
                # the genuine double-correction race: two transactions
                # past the service's status-flip gate — the second
                # INSERT blocked on the new partial unique index
                # until the first commits (the P242 race-catch
                # doctrine, mirrored). NARROWED to the constraint's
                # own name (the P234 doctrine — any other integrity
                # error propagates honestly, never the false
                # already-reversed translation).
                message = " ".join(
                    str(part) for part in (getattr(exc, "pgerror", None), exc) if part
                )
                if "uq_settlement_allocation_reverses" in message:
                    raise ValidationError(
                        "This allocation is already being corrected — "
                        "one replacement row per target (a second "
                        "correction lost the race).",
                        code="allocation_already_reversed",
                    ) from exc
                raced = GSTSettlementAllocation.objects.filter(
                    gst_return_id=return_id, idempotency_key=idempotency_key
                ).first()
                if raced is not None:
                    # P257 (report 2's LSG19-M07): the race fallback
                    # carries the SAME fingerprint comparison the
                    # normal replay path has (a raced duplicate with a
                    # DIFFERENT payload answers the typed mismatch
                    # refusal — never the winner's row as a replay).
                    return _race_fallback_answer(
                        raced=raced,
                        fingerprint=_allocation_request_hash(
                            allocation_type=allocation_type,
                            amount=amount,
                            payment_date=payment_date,
                            payment_reference=payment_reference,
                            reverses_allocation_id=reverses_allocation_id,
                        ),
                    )
                raise

            # the controlled-correction flip: the sole legal UPDATE the
            # append-only trigger allows (POSTED→REVERSED; the lost
            # race answers the typed refusal, never a 500).
            if target is not None:
                flipped = GSTSettlementAllocation.objects.filter(
                    id=target.id, status="POSTED"
                ).update(status="REVERSED", updated_at=timezone.now())
                if flipped != 1:
                    raise ValidationError(
                        "The allocation to correct is no longer "
                        "POSTED — the correction lost the race; the "
                        "row was reversed or already corrected.",
                        code="allocation_not_correctable",
                    )
            return allocation

    @staticmethod
    def link_cash_evidence(
        org_id: UUID,
        allocation_id: UUID,
        payment_id: UUID | None = None,
        bank_transaction_id: UUID | None = None,
        journal_entry_id: UUID | None = None,
        linked_by: str | None = None,
        return_id: UUID | None = None,
    ) -> Any:
        """P245 (the audit reports' LSG16-M03/M03/LSG18-M03 cash
        half): link ONE cash object — an org-scoped banking.payment,
        an imported bank_transaction, or an explicit journal.entry —
        to a POSTED allocation: the DB proof that money moved.

        P256 (the 2026-12-19 audits' H01/M2 remedy): ``return_id`` —
        when the HTTP route names a return, the allocation lookup is
        scoped to it (the URL's ownership claim enforced at the
        service seam, beside the org one). Optional so the P245
        direct-call tests keep their shape.

        The typed refusal family (the audit's own order): the
        one-only discipline, the reversed-row discipline, the
        org-scoped existence guard, then the duplicate-cash-reuse
        refusal (the read + the partial unique backstop convert the
        genuine race). An identical re-link (the same evidence key on
        the same allocation) is idempotent — the P243 replay doctrine.
        """
        from apps.core.models import GSTSettlementAllocation

        given = [
            (name, value)
            for name, value in (
                ("payment_id", payment_id),
                ("bank_transaction_id", bank_transaction_id),
                ("journal_entry_id", journal_entry_id),
            )
            if value is not None
        ]
        if len(given) != 1:
            raise ValidationError(
                "Exactly one cash-evidence key is required (payment_id, "
                "bank_transaction_id, or journal_entry_id) — one "
                "allocation links ONE cash object; a second cash object "
                "is a SECOND allocation (the append-only doctrine).",
                code="cash_evidence_one_only",
            )
        kind, evidence_id = given[0]

        with transaction.atomic():
            allocation = GSTSettlementAllocation.objects.select_for_update().get(
                org_id=org_id,
                id=allocation_id,
                **({"gst_return_id": return_id} if return_id is not None else {}),
            )
            if allocation.status == "REVERSED":
                raise ValidationError(
                    "This allocation is REVERSED — a reversed row never "
                    "takes a new cash link (its historical link rides the "
                    "append-only evidence); the replacement allocation "
                    "links fresh evidence.",
                    code="allocation_reversed",
                )

            # the idempotent re-link (the P243 replay doctrine)
            _field_for = {
                "payment_id": "linked_payment_id",
                "bank_transaction_id": "linked_bank_transaction_id",
                "journal_entry_id": "linked_journal_entry_id",
            }
            current = getattr(allocation, _field_for[kind], None)
            if current == evidence_id:
                return allocation
            if current is not None:
                raise ValidationError(
                    "This allocation already carries a cash-evidence "
                    "link — unlink first (a new evidence object is a new "
                    "allocation; the append-only doctrine).",
                    code="cash_evidence_already_linked",
                )

            # the org-scoped existence guard (the audit's own
            # validation order): the evidence must exist on THIS org
            from apps.core.models import BankTransaction, JournalEntry, Payment

            model: Any = {
                "payment_id": Payment,
                "bank_transaction_id": BankTransaction,
                "journal_entry_id": JournalEntry,
            }[kind]
            try:
                evidence = model.objects.get(org_id=org_id, id=evidence_id)
            except model.DoesNotExist:
                raise ValidationError(
                    "The cash-evidence object does not exist on this "
                    "organisation — the link is org-scoped by "
                    "construction (the RLS/GUC family).",
                    code="cash_evidence_org_mismatch",
                ) from None

            # the currency guard (the audit's own family) — P274
            # (R1-MED-04): ALL THREE evidence kinds carry the
            # base-currency/direction guard at LINK time, never the
            # link-200-then-read-0 shape (the bank arm enforced
            # nothing; the journal arm had no guard at all)
            org_currency = str(
                Organisation.objects.filter(id=org_id)
                .values_list("base_currency", flat=True)
                .first()
                or "SGD"
            ).upper()
            if kind == "payment_id":
                evidence_currency = str(getattr(evidence, "currency", "") or "").upper()
                if evidence_currency and evidence_currency != org_currency:
                    raise ValidationError(
                        f"The payment's currency ({evidence_currency}) "
                        f"does not match the organisation's base currency "
                        f"({org_currency}) — the cash evidence must "
                        "denominate in the statutory base.",
                        code="cash_evidence_currency_mismatch",
                    )
            elif kind == "bank_transaction_id":
                # P274: the payment arm's own rule, extended to the
                # bank account the transaction rides (a foreign-
                # currency account linked with 200 then evaluated 0.00
                # at read — the honest refusal belongs at the seam)
                account = getattr(evidence, "bank_account", None)
                account_currency = (
                    str(getattr(account, "currency", "") or "").strip().upper()
                    if account is not None
                    else ""
                )
                if account_currency and account_currency != org_currency:
                    raise ValidationError(
                        f"The bank account's currency ({account_currency}) "
                        f"does not match the organisation's base currency "
                        f"({org_currency}) — the cash evidence must "
                        "denominate in the statutory base.",
                        code="cash_evidence_currency_mismatch",
                    )
            elif kind == "journal_entry_id":
                # P274 (the measured-journal doctrine's link-time
                # twin): a journal with no measurable bank/cash leg is
                # an attestation, never cash evidence — refuse the
                # LINK (R1-FIN-01/AUD-H06's live exhibit: a
                # sales-invoice journal flipped a return
                # CASH_RECONCILED)
                if getattr(evidence, "is_reversed", False):
                    raise ValidationError(
                        "This journal entry is REVERSED — a reversed "
                        "entry is no cash evidence at all (the "
                        "corrections-are-reversals doctrine).",
                        code="cash_evidence_journal_reversed",
                    )
                cash_gl_ids = set(
                    _BankAccount.objects.filter(org_id=org_id)
                    .exclude(gl_account_id=None)
                    .values_list("gl_account_id", flat=True)
                )
                cash_lines = [
                    line for line in evidence.lines.all() if line.account_id in cash_gl_ids
                ]
                if not cash_lines:
                    raise ValidationError(
                        "This journal entry carries no bank/cash GL "
                        "line — an attested journal is never measured "
                        "cash evidence (link a bank transaction, a "
                        "payment, or a journal with a cash leg).",
                        code="cash_evidence_journal_no_cash_leg",
                    )

            # the duplicate-cash-reuse refusal (the read; the unique
            # backstop below converts the genuine race)
            field = _field_for[kind]
            if (
                GSTSettlementAllocation.objects.filter(**{field: evidence_id})
                .exclude(status="REVERSED")
                .exists()
            ):
                raise ValidationError(
                    "This cash-evidence object already backs a live "
                    "allocation — one cash object backs at most ONE "
                    "live allocation (the duplicate-cash-reuse "
                    "backstop).",
                    code="cash_evidence_already_linked",
                )

            setattr(allocation, field, evidence_id)
            allocation.linked_at = timezone.now()
            if linked_by is not None:
                allocation.linked_by = linked_by[:100]
            try:
                allocation.save(update_fields=[field, "linked_at", "linked_by"])
            except IntegrityError:
                raise ValidationError(
                    "This cash-evidence object already backs a live "
                    "allocation (the DB backstop) — one cash object "
                    "backs at most ONE live allocation.",
                    code="cash_evidence_already_linked",
                ) from None

            # the evidence IS the row itself (the P239 precedent:
            # record_allocation writes no separate Python audit event
            # — the allocation row + the linkage stamps + the
            # append-only trigger's own trail are the evidence).
            return allocation

    @staticmethod
    def get_settlement_position(org_id: UUID, return_id: UUID) -> dict[str, object]:
        """P239/M05-deeper: the liability/cash reconciliation read —
        the FILED Box-8 liability, the POSTED payments/refunds sums,
        the outstanding/credit/refund-outstanding figures, the state
        (OUTSTANDING → PARTIAL → SETTLED → OVERPAID beside the refund
        line, with the IRAS sub-S$5 disregard states at the boundary),
        the legacy-stamp disclosure and the immutable allocation rows
        themselves.
        """
        gst_return = GSTReturn.objects.get(org_id=org_id, id=return_id)
        if gst_return.status not in ("FILED", "AMENDED"):
            if gst_return.status == "EXPIRED":
                raise ValidationError(
                    "No settlement position on a return with status "
                    "'EXPIRED' — the retired tombstone never takes "
                    "settlement evidence. The position rides the "
                    "period's FILED/AMENDED statutory record.",
                    code="return_expired_unpayable",
                )
            raise ValidationError(
                f"No settlement position on a return with status "
                f"'{gst_return.status}' — the reconciliation is "
                "evidence against the FILED statutory record (file "
                "the return first: POST /api/v1/{org_id}/gst/"
                "returns/{id}/file/)."
            )
        payments, refunds, legacy = GSTReturnService._ledger_figures(gst_return)
        liability = gst_return.box8_net_gst or Decimal("0")

        state: str
        outstanding = Decimal("0")
        credit = Decimal("0")
        refund_outstanding = Decimal("0")
        sub_sgbfive = False
        if liability > 0:
            sub_sgbfive = liability < GSTReturnService.SUB_SGFIVE
            if payments < liability:
                outstanding = liability - payments
                if payments == 0:
                    state = "NO_PAYMENT_REQUIRED" if sub_sgbfive else "OUTSTANDING"
                else:
                    state = "PARTIAL"
            elif payments == liability:
                state = "SETTLED"
            else:
                credit = payments - liability - refunds
                state = "OVERPAID" if credit > 0 else "SETTLED"
        elif liability == 0:
            state = "NOTHING_PAYABLE"
        else:
            refund_outstanding = -liability - refunds
            sub_sgbfive = -liability < GSTReturnService.SUB_SGFIVE
            if refunds == 0:
                state = "NO_REFUND_MADE" if sub_sgbfive else "REFUND_PENDING"
            elif refunds < -liability:
                state = "REFUND_PARTIAL"
            else:
                state = "REFUND_RECEIVED"

        rows = (
            GSTSettlementAllocation.objects.filter(gst_return_id=return_id)
            .order_by("recorded_at", "id")
            .select_related(
                "linked_payment__bank_account",
                "linked_bank_transaction__bank_account",
                "linked_journal_entry",
            )
        )
        allocations = [
            {
                "id": str(alloc.id),
                "allocation_type": alloc.allocation_type,
                "amount": alloc.amount,
                "payment_date": alloc.payment_date,
                "payment_reference": alloc.payment_reference,
                "status": alloc.status,
                "reverses_allocation_id": (
                    str(alloc.reverses_allocation_id) if alloc.reverses_allocation_id else None
                ),
                "recorded_by": (str(alloc.recorded_by_id) if alloc.recorded_by_id else None),
                "recorded_at": alloc.recorded_at,
                # P263 (the audits' AUDIT-H01): the evidence-link
                # disclosure the SettlementDialog renders at row
                # level — the pre-fix view dropped these entirely.
                "linked_payment_id": (
                    str(alloc.linked_payment_id) if alloc.linked_payment_id else None
                ),
                "linked_bank_transaction_id": (
                    str(alloc.linked_bank_transaction_id)
                    if alloc.linked_bank_transaction_id
                    else None
                ),
                "linked_journal_entry_id": (
                    str(alloc.linked_journal_entry_id) if alloc.linked_journal_entry_id else None
                ),
                "linked_at": alloc.linked_at,
            }
            for alloc in rows
        ]
        # P245 (LSG16-M03's cash half): the cash arm — the linked
        # sums beside the declared sums. DECLARED_SETTLED (no linked
        # evidence — the honest P239 posture), PARTIAL_CASH_LINKED,
        # or CASH_RECONCILED (the linked POSTED sums cover the filed
        # Box-8 liability). The unlinked residue is the declared
        # evidence still lacking its cash object (the exception
        # queue's own figure); the unmatched-cash figure is the
        # bank-side residue (the linked cash objects' own sums that
        # exceed their allocations' amounts).
        live = [a for a in rows if a.status != "REVERSED"]
        linked_rows = [
            a
            for a in live
            if a.linked_payment_id is not None
            or a.linked_bank_transaction_id is not None
            or a.linked_journal_entry_id is not None
        ]

        # P274 (R1-HIGH-02/LSG24-H02, the sign truth): the linked sum
        # is LIABILITY-SIGNED — against a positive liability the
        # PAYMENT allocations add and the REFUND allocations NET
        # (money back from IRAS reduces the cash-out evidence); the
        # negative-liability (refund-pending) return is the mirror.
        # The pre-P274 shape summed every allocation POSITIVELY: a
        # 72.00 liability with PAYMENT allocations 30+20 linked and a
        # REFUND allocation 20 linked read linked_sum 70.00 /
        # reconciled 70.00 (the reports' live exhibit) instead of the
        # honest 30.00.
        def _allocation_sign(kind: str) -> int:
            if liability > 0:
                return 1 if kind == "PAYMENT" else -1
            return 1 if kind == "REFUND" else -1

        linked_sum = sum(
            (
                _allocation_sign(a.allocation_type) * (a.amount or Decimal("0.00"))
                for a in linked_rows
            ),
            Decimal("0.00"),
        )
        unlinked_amount = sum(
            (a.amount for a in live if a not in linked_rows),
            Decimal("0.00"),
        )
        unmatched_cash = Decimal("0.00")
        # P263 (the audits' FIN-01/GST-01(r15)/M04 family): the
        # evidence ADMISSION gate — direction, void state and
        # currency are verified before any amount reaches the
        # reconciliation. A bank debit (negative, money out) is the
        # correct evidence for a PAYMENT allocation; a credit
        # (positive, money in) is the correct evidence for a REFUND.
        # The pre-fix block compared the RAW SIGNED bank amount with
        # the positive allocation — an ordinary −100 debit on a 100
        # payable produced reconciled −100 and a 200 shortfall (the
        # reports' own exhibit).
        org_currency = (
            str(
                Organisation.objects.filter(id=org_id)
                .values_list("base_currency", flat=True)
                .first()
                or "SGD"
            )
            .strip()
            .upper()
        )

        def _admitted_magnitude(a: Any) -> Decimal | None:
            """The correctly-directed, non-void, base-currency
            evidence magnitude for one linked row — None keeps the
            journal arm's explicit-assertion doctrine apart."""
            if a.linked_payment_id is not None:
                pay = a.linked_payment
                if getattr(pay, "is_voided", False):
                    return Decimal("0.00")
                expected_type = "MADE" if a.allocation_type == "PAYMENT" else "RECEIVED"
                if getattr(pay, "payment_type", None) != expected_type:
                    return Decimal("0.00")
                pay_currency = str(getattr(pay, "currency", "") or "").strip().upper()
                if pay_currency and pay_currency != org_currency:
                    return Decimal("0.00")
                return pay.amount or Decimal("0.00")
            if a.linked_bank_transaction_id is not None:
                txn = a.linked_bank_transaction
                txn_amount = txn.amount or Decimal("0.00")
                if a.allocation_type == "PAYMENT":
                    if txn_amount >= 0:
                        return Decimal("0.00")  # a credit is not outgoing cash
                    magnitude = -txn_amount
                elif a.allocation_type == "REFUND":
                    if txn_amount <= 0:
                        return Decimal("0.00")  # a debit is not incoming cash
                    magnitude = txn_amount
                else:
                    return Decimal("0.00")
                account = getattr(txn, "bank_account", None)
                txn_currency = (
                    str(getattr(account, "currency", "") or "").strip().upper()
                    if account is not None
                    else ""
                )
                if txn_currency and txn_currency != org_currency:
                    return Decimal("0.00")
                return magnitude
            return None  # no bank/payment evidence on this row

        for a in linked_rows:
            if a.linked_journal_entry_id is not None:
                continue  # the journal arm is measured below
            evidence_amount = _admitted_magnitude(a)
            if evidence_amount is not None and evidence_amount > a.amount:
                unmatched_cash += evidence_amount - a.amount

        # P256 (the audits' M04/FIN-01/H5 family): the reconciled
        # figure is the EVIDENCE-amount truth — each linked row
        # reconciles min(allocation, admitted evidence) toward the
        # liability (a S$1 payment on a S$5 allocation reconciles
        # S$1, never the declared S$5), SIGN-ADJUSTED by the
        # liability's own arm (P274: a REFUND allocation against a
        # positive liability NETS, never adds).
        # P274 (the measured-journal doctrine — FIN-01/AUD-H06/rep7-
        # M02/R16-H07/LSG27-H09): the journal arm no longer credits
        # the full allocation on the operator's assertion — it
        # MEASURES the entry's posted, unreversed, base-currency
        # bank/cash GL lines matching the allocation's direction
        # (PAYMENT → credit cash = money out; REFUND → debit cash =
        # money back in) and caps recognition at the eligible leg. A
        # REVERSED journal entry is no evidence at all (the
        # corrections-are-reversals doctrine); a non-cash journal is
        # an attestation, not reconciled cash (it contributes ZERO).
        def _journal_cash_magnitude(a: Any, cash_gl_ids: set[Any]) -> Decimal:
            entry = a.linked_journal_entry
            if getattr(entry, "is_reversed", False):
                return Decimal("0.00")
            # P310 (Wave D, the audits' FIN-01 minimal shape — r4's
            # M-05/r5's M-03, verified at source): BOTH legs net — a
            # bank-to-bank transfer entry (Dr Bank A / Cr Bank B) rides
            # two cash-account legs whose net is ZERO money out the
            # door; the pre-P310 one-sided sum counted the credit leg
            # as cash paid. The PAYMENT arm nets credits − debits, the
            # REFUND arm debits − credits — each floored at zero (a
            # net INWARD movement is not outgoing cash evidence).
            debit_total = Decimal("0.00")
            credit_total = Decimal("0.00")
            for line in entry.lines.all():
                if line.account_id not in cash_gl_ids:
                    continue
                debit_total += line.base_debit or Decimal("0.00")
                credit_total += line.base_credit or Decimal("0.00")
            if a.allocation_type == "PAYMENT":
                return max(credit_total - debit_total, Decimal("0.00"))
            return max(debit_total - credit_total, Decimal("0.00"))

        reconciled = Decimal("0.00")
        # P310 (Wave D, the N+1 hoist): the bank-account cash-GL set is
        # ONE query per return (the pre-P310 shape re-ran it inside the
        # per-allocation helper — the audits' M-05/M-03 row's own
        # query-budget class).
        cash_gl_ids: set[Any] = set(
            _BankAccount.objects.filter(org_id=org_id)
            .exclude(gl_account_id=None)
            .values_list("gl_account_id", flat=True)
        )
        for a in linked_rows:
            sign = _allocation_sign(a.allocation_type)
            if a.linked_journal_entry_id is not None:
                eligible = _journal_cash_magnitude(a, cash_gl_ids)
                reconciled += sign * min(a.amount or Decimal("0.00"), eligible)
                continue
            admitted = _admitted_magnitude(a)
            if admitted is None:
                reconciled += sign * (a.amount or Decimal("0.00"))
            else:
                reconciled += sign * min(a.amount or Decimal("0.00"), admitted)
        shortfall = liability - reconciled if liability > 0 else -liability - reconciled
        if max(shortfall, Decimal("0.00")) > 0:
            shortfall = max(shortfall, Decimal("0.00"))
        else:
            shortfall = Decimal("0.00")

        if not linked_rows:
            # P256: the honest unpaid posture — a filed return with
            # NO cash evidence at all is UNPAID (the pre-fix shape
            # unconditionally read DECLARED_SETTLED even for an
            # OUTSTANDING return — the audits' mislabel finding).
            cash_state = "UNPAID"
        elif (liability > 0 and reconciled >= liability) or (
            liability <= 0 and reconciled >= -liability
        ):
            cash_state = "CASH_RECONCILED"
        else:
            cash_state = "PARTIAL_CASH_LINKED"

        return {
            "return_id": str(return_id),
            "return_status": gst_return.status,
            "liability": liability,
            "payments_total": payments,
            "refunds_total": refunds,
            "allocated": payments - refunds,
            "outstanding": outstanding,
            "credit": credit,
            "refund_outstanding": refund_outstanding,
            "state": state,
            "sub_sgbfive_disregard": sub_sgbfive,
            "legacy_payment_evidence": legacy,
            "allocations": allocations,
            # P245: the cash arm
            "cash_state": cash_state,
            "linked_sum": linked_sum,
            "unlinked_amount": unlinked_amount,
            "unmatched_cash": unmatched_cash,
            # P256: the honest shortfall figure (the evidence-amount
            # truth's own gap — a S$1 payment on a S$5 liability
            # reports the S$4 gap explicitly)
            "cash_shortfall": shortfall,
            "reconciled_cash": reconciled,
        }

    @staticmethod
    def get_upcoming_deadlines(org_id: UUID, days: int = 30) -> list[GSTReturn]:
        """
        Get upcoming GST filing deadlines.

        Args:
            org_id: Organisation ID
            days: Number of days to look ahead

        Returns:
            List of GSTReturn instances with upcoming deadlines
        """
        today = timezone.localdate()
        deadline = today + timedelta(days=days)

        # P11/M-11: REVIEWED is the state between compute and file — a
        # return reviewed but not yet filed was invisible to the deadline
        # banner exactly one step before the statutory deadline.
        # P243 (ADR-8, report _18_4's M04 row): the lower bound drops
        # for the unfiled statuses — an OVERDUE return surfaces (the
        # penalty-bearing state is exactly the one the banner must
        # not hide; the pre-fix __gte=today bound hid it silently).
        return list(
            GSTReturn.objects.filter(
                org_id=org_id,
                status__in=["DRAFT", "COMPUTED", "REVIEWED"],
                filing_due_date__lte=deadline,
            ).order_by("filing_due_date")
        )

    @staticmethod
    def get_missing_filing_periods(org_id: UUID) -> list[dict[str, Any]]:
        """P243 (ADR-8 arm b): the expected periods with NO return row
        — derived from the org's ``gst_filing_frequency`` +
        ``gst_reg_date`` up to today (the audit's missing-period
        disclosure).

        P298 (report ``2026-12-23_6``'s R3-M01, Wave B): the period
        spans ``step`` months — the pre-fix walk computed
        ``period_end`` as the last day of the cursor's OWN month (the
        one-month rows labelled QUARTERLY the audit reproduced live),
        listed the not-yet-ended period (``while cursor <= today``),
        and ran one ``.exists()`` per period. Now: ``period_end`` is
        the last day of ``(cursor + step − 1)`` months, only periods
        with ``period_end < today`` are disclosed (a not-yet-ended
        period is not a skipped statutory return — honestly applied
        to BOTH frequencies), and the existing rows are fetched in
        ONE bulk query.

        P299 (the P298 changeset self-audit's A1/D2 — the prescribed
        grid's own disclosure): the cycle anchors on the ORG'S OWN
        prescribed grid — ``gst_prescribed_offset_months`` (P111: the
        IRAS-assigned prescribed accounting period offset, NULL = the
        calendar grid), the same anchor as the whole prescribed-grid
        family (``create_return_periods``, ``current_prescribed_period``,
        ``last_ended_prescribed_period`` — ``(m − offset) mod 3 == 0``).
        The P298 registration-month anchor walked a grid the create
        path never generates (a NULL-offset org registered February
        read Feb/May/Aug/Nov "missing" forever while its real returns'
        Apr/Jul/Oct/Jan starts were never credited); the MONTHLY first
        period joins the create path's P158 forward anchor (a
        mid-month registration's first period is the FOLLOWING month).
        """
        org = Organisation.objects.filter(id=org_id).first()
        if org is None or not org.gst_registered:
            return []
        frequency = (org.gst_filing_frequency or "MONTHLY").upper()
        if frequency not in ("MONTHLY", "QUARTERLY"):
            return []
        start = org.gst_reg_date or org.created_at.date()
        today = timezone.localdate()
        step = {"MONTHLY": 1, "QUARTERLY": 3}[frequency]
        # the ONE bulk fetch (the pre-fix N+1: a per-period .exists())
        existing: set[date] = set(
            GSTReturn.objects.filter(org_id=org_id).values_list("period_start", flat=True)
        )
        missing: list[dict[str, Any]] = []
        if frequency == "QUARTERLY":
            # P299: the prescribed grid — the create path's own anchor
            # arithmetic (P111: ``(m − offset) mod 3 == 0``, NULL = the
            # calendar grid; the first anchor AT-OR-AFTER the
            # registration month, day-insensitive — the quarterly
            # branch of ``create_return_periods``).
            offset = org.gst_prescribed_offset_months
            m = start.year * 12 + (start.month - 1)
            steps = (m % 3) if offset is None else ((m - offset) % 3)
            anchor_m = m if steps == 0 else m + (3 - steps)
            cursor = date(anchor_m // 12, (anchor_m % 12) + 1, 1)
        else:
            # P299: the monthly forward anchor (P158 — the create
            # path's own first-period arithmetic): a day-1
            # registration's first period is the registration month;
            # a mid-month registration's first period is the
            # FOLLOWING month (the registration month is not a
            # prescribed period for a mid-month registrant).
            if start.day == 1:
                cursor = date(start.year, start.month, 1)
            else:
                nxt_year, nxt_month = _next_month(start.year, start.month)
                cursor = date(nxt_year, nxt_month, 1)
        while True:
            # the period END: the last day of (cursor + step − 1) months
            end_year, end_month = cursor.year, cursor.month + step - 1
            while end_month > 12:
                end_month -= 12
                end_year += 1
            nxt_year, nxt_month = _next_month(end_year, end_month)
            period_end = date(nxt_year, nxt_month, 1) - timedelta(days=1)
            # a not-yet-ended period is not a missing statutory return
            if period_end >= today:
                break
            if cursor not in existing:
                missing.append(
                    {
                        "period_start": cursor,
                        "period_end": period_end,
                        "filing_frequency": frequency,
                    }
                )
            # the next period start: cursor + step months
            adv_year, adv_month = cursor.year, cursor.month + step
            while adv_month > 12:
                adv_month -= 12
                adv_year += 1
            cursor = date(adv_year, adv_month, 1)
        return missing
