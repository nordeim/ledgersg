"""The P310 apportionment adjustment service — the filing seam's
statutory GL posting (the 2026-12-26 audit reports 4/5's H-02/H-03
row, r4 verified live).

The defect the audits named: the F5 apportionment grows Box 7 by the
apportioned residual (``return_service``'s compute) while the GL
never re-classes it — the residual code's GST was capitalised into
the expense accounts at document posting (the P106 fail-closed
split, ``is_claimable = FALSE``), so after a filing the ledger's
1600 misses the apportioned amount exactly (r4's live exhibit: the
ledger 180.00 vs Box 7 264.60 — the 84.60 delta; the class the
P109 register's own docstring deferred to "the operator books the
input-tax adjustment journal").

The fix lands the operator's journal at the platform seam:

- ``post_apportionment_adjustment`` — at the FILING seam: ONE entry,
  ``source_type='GST_APPORTIONMENT'`` (the v1.2.102 CHECK value),
  ``source_id`` the return's id — Dr 1600 (GST Input) the
  apportioned total / Cr each expense account that carries the
  period's residual pool, pro-rata by the account's share
  (largest-remainder so the credits sum EXACTLY to the apportioned
  total — the balancing invariant is the entry's own law).
- ``reverse_apportionment_adjustment`` — at the AMENDMENT seam: the
  corrections-are-reversals doctrine (the repo's own law — the
  reversal entry's legs are the flipped pair, the original carries
  ``is_reversed``; never an edit).

Idempotent by construction: the entry's (source_type, source_id)
pair is unique per return (the filing seam is once-per-status; the
existence check skips a second post), and the reversal refuses a
second reversal through ``create_reversal``'s own guard.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING, Any

from django.db import connection

from common.exceptions import ValidationError

if TYPE_CHECKING:
    from uuid import UUID

    from apps.core.models import GSTReturn, Organisation

TWO_PLACES = Decimal("0.01")


def _pool_composition(
    org_id: UUID, period_start: Any, period_end: Any
) -> dict[UUID, Decimal]:
    """The period's residual pool by expense account (the compute's
    own population mirrored: the posting document types, the
    tax-point basis, the base-column fallback, the credit-note signs,
    the BCRS exclusion — the F5 compute's ``residual_input_tax``
    walk at the account grain)."""
    posting_types = (
        "SALES_INVOICE",
        "SALES_CREDIT_NOTE",
        "SALES_DEBIT_NOTE",
        "PURCHASE_INVOICE",
        "PURCHASE_CREDIT_NOTE",
        "PURCHASE_DEBIT_NOTE",
    )
    placeholders = ", ".join(["%s"] * len(posting_types))  # noqa: S608 — the module-constant tuple builds the placeholder list only; every value flows through the params list (the P32 documented posture)
    # P32/BE-P32-H1 (the family's own documented posture): the f-string
    # interpolates ONLY the %s placeholder list built from the
    # module-constant tuple; every value flows through the params
    # list — no user input reaches the SQL text.
    query = f"""
        SELECT dl.account_id,
               SUM(CASE
                     WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                          OR d.document_type::text = 'PURCHASE_DEBIT_NOTE'
                     THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
                     ELSE COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
                   END) AS pool
        FROM invoicing.document_line dl
        JOIN invoicing.document d ON d.id = dl.document_id
        JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
        WHERE d.org_id = %s
          AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
          AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
          AND d.document_type IN ({placeholders})
          AND COALESCE(dl.is_bcrs_deposit, FALSE) = FALSE
          AND tc.is_residual_input_tax = TRUE
          AND dl.account_id IS NOT NULL
        GROUP BY dl.account_id
    """
    with connection.cursor() as cursor:
        cursor.execute(
            query,
            [str(org_id), period_start, period_end, *posting_types],
        )
        rows = cursor.fetchall()
    return {
        account_id: Decimal(pool or "0.00")
        for account_id, pool in rows
        if Decimal(pool or "0.00") != 0
    }


def _allocate(
    total: Decimal, weights: dict[UUID, Decimal]
) -> dict[UUID, Decimal]:
    """The largest-remainder allocation: the per-account credits sum
    EXACTLY to ``total`` (the entry's balancing law) while staying
    pro-rata by the pool share. Only POSITIVE weights allocate (a
    negative share — a credit-note reversal dominating an account —
    never credits that account for another account's claim).

    P333 (Wave A2): only legs with a share > 0 are RETURNED. The
    pre-P333 shape kept every positive-weight account in the result even
    when its share rounded to 0 cents, so a ``0.00`` leg rode the entry
    — ``journal_service`` refuses a line with neither debit nor credit
    ("Line must have either debit or credit amount"), the candidate walk
    reads the refusal as a blocked date, and the WHOLE adjustment is
    skipped (``posting_refused``): GL 1600 then diverges from the filed
    Box 7 (the H-02 class). The remainder walk below is untouched — an
    account whose share floors to zero still receives a residue cent
    when it carries the largest remainder (such a leg is 0.01, kept);
    dropping a zero leg cannot change the sum (it contributes nothing)."""
    positive = {k: v for k, v in weights.items() if v > 0}
    if not positive:
        # the degenerate pool (the residual rows all reversal-signed):
        # no honest expense target exists — the caller refuses below
        return {}
    weight_total = sum(positive.values())
    if weight_total == 0:
        return {}
    cents = int((total / TWO_PLACES).to_integral_value(ROUND_HALF_UP))
    allocations: dict[UUID, int] = {}
    remainders: list[tuple[UUID, Decimal]] = []
    running = 0
    for account_id, weight in positive.items():
        exact = cents * (weight / weight_total)
        floor_c = int(exact)
        allocations[account_id] = floor_c
        remainders.append((account_id, exact - Decimal(floor_c)))
        running += floor_c
    # distribute the residue cents to the largest remainders (the
    # deterministic order: remainder desc, then account id asc)
    remainders.sort(key=lambda pair: (-pair[1], str(pair[0])))
    for i in range(cents - running):
        if not remainders:
            break
        allocations[remainders[i % len(remainders)][0]] += 1
    return {
        account_id: Decimal(c) * TWO_PLACES
        for account_id, c in allocations.items()
        if c > 0
    }


def _direct_pool_composition(
    org_id: UUID, period_start: Any, period_end: Any
) -> dict[UUID, Decimal]:
    """P330 (the 2026-12-29 audit reports' H-02): the period's DIRECTLY
    ATTRIBUTABLE input tax by expense account — the compute's own Box-7
    direct population (``calculation_service``: the PURCHASE-side
    lines whose tax code carries ``f5_tax_box = 7`` AND
    ``is_claimable = TRUE``) mirrored at the account grain. The
    below-direct reduction debits THIS pool (the disallowed claim
    re-expenses to the accounts that carried it), exactly as the
    apportionment credits the residual pool.

    P333 (Wave A3): the population is the THREE posting purchase types
    — the same tuple ``_pool_composition`` and the compute use. The
    pre-P333 shape filtered ``document_type::text LIKE 'PURCHASE%'``,
    which admits PURCHASE_ORDER: an order is not a posting document (no
    journal, no tax point), yet its lines weighted the direct pool and
    would have absorbed a share of the below-direct reduction."""
    posting_purchase_types = (
        "PURCHASE_INVOICE",
        "PURCHASE_CREDIT_NOTE",
        "PURCHASE_DEBIT_NOTE",
    )
    placeholders = ", ".join(["%s"] * len(posting_purchase_types))  # noqa: S608 — the module-constant tuple builds the placeholder list only; every value flows through the params list (the P32 documented posture)
    # P32/BE-P32-H1 (the family's own documented posture): the f-string
    # interpolates ONLY the %s placeholder list built from the
    # module-constant tuple; every value flows through the params
    # list — no user input reaches the SQL text.
    query = f"""
        SELECT dl.account_id,
               SUM(CASE
                     WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                          OR d.document_type::text = 'PURCHASE_DEBIT_NOTE'
                     THEN -COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
                     ELSE COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)
                   END) AS pool
        FROM invoicing.document_line dl
        JOIN invoicing.document d ON d.id = dl.document_id
        JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
        WHERE d.org_id = %s
          AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
          AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
          AND d.document_type IN ({placeholders})
          AND COALESCE(dl.is_bcrs_deposit, FALSE) = FALSE
          AND tc.f5_tax_box = 7
          AND tc.is_claimable = TRUE
          AND dl.account_id IS NOT NULL
        GROUP BY dl.account_id
    """
    with connection.cursor() as cursor:
        cursor.execute(
            query,
            [str(org_id), period_start, period_end, *posting_purchase_types],
        )
        rows = cursor.fetchall()
    return {
        account_id: Decimal(pool or "0.00")
        for account_id, pool in rows
        if Decimal(pool or "0.00") != 0
    }


def _entry_date_candidates(gst_return: GSTReturn) -> list[Any]:
    """The P312/Wave-B date candidates (the M-1 lane's own fix): the
    posting used ``timezone.localdate()`` alone, so an early filing
    (today inside the return's own period — the just-saved FILED row
    covers today under ``assert_not_gst_locked``) or an out-of-order
    filing (a later FILED period covering today) refused to post and
    the skip was swallowed. The candidates walk ``[today, period_end]``
    — the first with an open fiscal period and no OTHER filed return
    covering it wins (the ``void_document_entry`` date-fallback
    precedent)."""
    from django.utils import timezone

    today = timezone.localdate()
    candidates = [today]
    period_end = getattr(gst_return, "period_end", None)
    if period_end is not None and period_end != today:
        candidates.append(period_end)
    return candidates


def post_apportionment_adjustment(
    org: Organisation, gst_return: GSTReturn, user_id: UUID | None
) -> dict[str, Any]:
    """The FILING seam's statutory posting: Dr 1600 the apportioned
    total / Cr the pool's expense accounts (pro-rata, exact sum).
    Idempotent: an existing GST_APPORTIONMENT entry for the return
    skips (the once-per-status filing seam's own belt-and-braces).

    P312/Wave B: the posting date walks the candidates
    ``[today, period_end]`` (the first date with an open fiscal
    period and no OTHER filed return covering it), and the return is
    a TYPED result — ``{"posted": entry, "skipped": reason}`` — never
    a silent None: the caller (the filing seam) discloses the skip in
    ``filing_declaration`` (the never-silently-skip doctrine)."""
    from apps.core.models import JournalEntry

    # P324/N-1 (r5's critical, re-validated at source): the journal
    # amount derives from the figure ACTUALLY FILED — filed Box 7 −
    # directly-attributable input tax — NEVER the stale computed
    # apportioned figure. The review seam's boxes lane writes
    # ``box7_input_tax_claimable`` but never re-derives
    # ``apportioned_input_tax`` (r5's exhibit: computed Box 7 = 135,
    # reviewer certified 0.00, the row filed 0 — account 1600 was
    # debited 135.00, the GL claiming input tax IRAS was never asked
    # for). directly-attributable = computed Box 7 − the computed
    # apportioned figure (the compute's own split, so the override's
    # delta flows 1:1 into the posted figure); computed Box 7 reads
    # the IMMUTABLE compute-time snapshot (a pre-rung row — no
    # snapshot — falls back to the row's current figure, which at
    # this seam on the legacy lane is the filed figure: the
    # derivation reduces to the identity and the legacy posting is
    # byte-identical). The derived figure quantises to cents (the GL
    # accounts' own granularity, HALF_UP — a 4dp residue never posts
    # against 2dp legs). A NEGATIVE derived figure — the filed Box 7
    # below the directly-attributable input tax — posts the P330
    # CONTROLLED REDUCTION (Cr 1600 / Dr the direct pool; the
    # pre-P330 ``derived_negative`` skip left the ledger claiming the
    # full direct figure against a smaller statutory row).
    apportioned_computed = (
        getattr(gst_return, "apportioned_input_tax", None) or Decimal("0.00")
    )
    computed_box7: Decimal | None = None
    snapshot = getattr(gst_return, "computed_boxes_snapshot", None)
    if isinstance(snapshot, dict):
        snap_boxes = snapshot.get("boxes")
        if isinstance(snap_boxes, dict):
            snap_box7 = snap_boxes.get("box7_input_tax_claimable")
            if snap_box7 is not None:
                try:
                    computed_box7 = Decimal(str(snap_box7))
                except (TypeError, ValueError, ArithmeticError):
                    computed_box7 = None
    if computed_box7 is None:
        computed_box7 = (
            getattr(gst_return, "box7_input_tax_claimable", None)
            or Decimal("0.00")
        )
    filed_box7 = (
        getattr(gst_return, "box7_input_tax_claimable", None) or Decimal("0.00")
    )
    directly_attributable = computed_box7 - apportioned_computed
    derived_raw = filed_box7 - directly_attributable

    if JournalEntry.objects.filter(
        org_id=org.id, source_type="GST_APPORTIONMENT", source_id=gst_return.id
    ).exists():
        # the idempotent skip (the filing seam is once-per-status by
        # construction; this guard is the belt-and-braces row)
        return {"posted": None, "skipped": "already_posted"}

    if derived_raw < 0:
        # P330 (the 2026-12-29 audit reports 1/4/5's H-02, reproduced
        # live by two auditors): the filed Box 7 falls BELOW the
        # directly-attributable input tax — the pre-P330 lane answered
        # the ``derived_negative`` skip and left the ledger claiming
        # the FULL direct figure against a smaller statutory row (the
        # auditors' exhibit: filed 10.00, GL 1600 18.00). The GL must
        # follow the filed figure (the P324 N-1 doctrine's negative
        # arm): the disallowed claim posts its CONTROLLED REDUCTION —
        # Cr 1600 / Dr the direct pool's expense accounts pro-rata —
        # the same entry, the legs flipped.
        reduction = (-derived_raw).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
        if reduction <= 0:
            # a sub-cent negative residue never posts (the cent
            # granularity lane — the A11 row's own shape)
            return {"posted": None, "skipped": "no_apportioned_figure"}
        pool = _direct_pool_composition(
            org.id, gst_return.period_start, gst_return.period_end
        )
        if not pool:
            # the direct pool is empty while the derived figure is
            # negative — no honest expense target exists for the
            # re-expense; the typed refusal, disclosed on the
            # declaration (the filing itself proceeds)
            return {"posted": None, "skipped": "degenerate_direct_pool"}
        debit_legs = _allocate(reduction, pool)
        if not debit_legs:
            return {"posted": None, "skipped": "degenerate_direct_pool"}
        return _post_entry(
            org,
            gst_return,
            user_id,
            amount=reduction,
            expense_legs=debit_legs,
            direction="reduction",
            derived=derived_raw,
        )

    apportioned = derived_raw.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    if apportioned <= 0:
        return {"posted": None, "skipped": "no_apportioned_figure"}

    pool = _pool_composition(
        org.id, gst_return.period_start, gst_return.period_end
    )
    if not pool:
        # the degenerate pool: the apportioned figure exists while no
        # positive residual row does (an amendment-history edge) — the
        # honest refusal rather than an unbalanced or MANUAL-laundered
        # posting; the filing itself proceeds (the statutory row is
        # filed; the skip reason rides the declaration).
        return {"posted": None, "skipped": "degenerate_pool"}

    credit_legs = _allocate(apportioned, pool)
    if not credit_legs:
        return {"posted": None, "skipped": "degenerate_pool"}

    return _post_entry(
        org,
        gst_return,
        user_id,
        amount=apportioned,
        expense_legs=credit_legs,
        direction="apportionment",
        derived=derived_raw,
    )


def _post_entry(
    org: Organisation,
    gst_return: GSTReturn,
    user_id: UUID | None,
    *,
    amount: Decimal,
    expense_legs: dict[UUID, Decimal],
    direction: str,
    derived: Decimal,
) -> dict[str, Any]:
    """The one posting primitive both directions share: the 1600 leg and
    the pro-rata expense legs (the reduction flips the pair — the
    disallowed input tax re-expenses), the candidate date walk, the
    typed result carrying the entry's ``direction`` and the raw
    ``derived`` figure (the declaration's own evidence)."""
    from apps.journal.services import JournalService

    gst_input = JournalService._get_gst_input_account(org.id)
    is_reduction = direction == "reduction"
    period_label = f"{gst_return.period_start}..{gst_return.period_end}"
    if is_reduction:
        gst_line = {
            "account_id": gst_input.id,
            "debit": Decimal("0.00"),
            "credit": amount,
            "description": f"GST input-tax reduction for return {period_label}",
        }
    else:
        gst_line = {
            "account_id": gst_input.id,
            "debit": amount,
            "credit": Decimal("0.00"),
            "description": f"GST apportionment claim for return {period_label}",
        }
    expense_description = (
        f"Disallowed input-tax re-expense for return {period_label}"
        if is_reduction
        else f"Residual input-tax re-class for return {period_label}"
    )
    lines = [gst_line]
    for account_id, leg in expense_legs.items():
        lines.append(
            {
                "account_id": account_id,
                "debit": leg if is_reduction else Decimal("0.00"),
                "credit": Decimal("0.00") if is_reduction else leg,
                "description": expense_description,
            }
        )

    narration = (
        f"GST input-tax reduction for return {period_label} "
        f"(filed Box 7 {getattr(gst_return, 'box7_input_tax_claimable', None)} "
        f"below the directly-attributable claim; derived {derived})"
        if is_reduction
        else (
            f"GST apportionment adjustment for return {period_label} "
            f"(rate {getattr(gst_return, 'apportionment_rate', None) or 0}%, "
            f"residual {getattr(gst_return, 'residual_input_tax', None) or 0})"
        )
    )

    entry, skip_reason, last_refusal = None, None, "no candidate landed"
    for candidate in _entry_date_candidates(gst_return):
        try:
            entry = JournalService.create_entry(
                org_id=org.id,
                entry_date=candidate,
                source_type="GST_APPORTIONMENT",
                source_id=gst_return.id,
                narration=narration,
                lines=lines,
                user_id=user_id,
            )
            break
        except ValidationError as exc:
            # a REFUSED candidate is the lane's own shape (no open
            # fiscal period, a GST-locked covering period): try the
            # next candidate; if none lands, the typed skip below
            # discloses the verbatim cause. A DB-level error is NOT a
            # refusal — it propagates to the caller's savepoint (the
            # L-2 lane: never swallowed into a skip).
            last_refusal = str(exc)
            continue
    if entry is None:
        # P313/C2: the verbatim refusal cause (the walk's LAST refusal
        # message) — "no_open_fiscal_period" was a false label for the
        # GST-locked and no-control-account refusals alike.
        skip_reason = f"posting_refused: {last_refusal}"
    return {
        "posted": entry,
        "skipped": skip_reason,
        "direction": direction,
        "derived": derived,
    }


def reverse_apportionment_adjustment(
    org: Organisation, gst_return: GSTReturn, user_id: UUID | None
) -> dict[str, Any]:
    """The AMENDMENT seam's reversal (the corrections-are-reversals
    doctrine): the return's apportionment entry — if one exists —
    takes its reversal entry (the flipped legs, ``is_reversed`` on
    the original, the linkage the §11c trigger verifies).

    P324/M-2 (r5's own row, re-validated at source): the TYPED result
    ``{"reversed": entry | None, "skipped": reason | None}`` — the
    pre-fix bare ``None`` made a REFUSED reversal indistinguishable
    from nothing-to-reverse (both lanes labelled
    ``no_apportionment_entry``; r5's exhibit: with no open period for
    the filing day both candidates refuse and the ledger silently
    stays at the stale figure). The skip reasons:
    ``no_entry_to_reverse`` (no GST_APPORTIONMENT entry exists),
    ``already_reversed`` (the entry took its reversal),
    ``reversal_refused: <the verbatim last refusal cause>`` (both
    date candidates refused — the operator's posting remedy)."""
    from django.utils import timezone

    from apps.core.models import JournalEntry
    from apps.journal.services import JournalService

    entry = JournalEntry.objects.filter(
        org_id=org.id,
        source_type="GST_APPORTIONMENT",
        source_id=gst_return.id,
    ).first()
    if entry is None:
        return {"reversed": None, "skipped": "no_entry_to_reverse"}
    if entry.is_reversed:
        return {"reversed": None, "skipped": "already_reversed"}
    # P313/C1: the reversal mirrors the filing seam's candidate walk —
    # [today, period_end] (an early-filed return amended inside its own
    # period self-locks at today; the period_end candidate posts the
    # statutory row anyway; the M-1 class fixed at the mirror).
    from common.exceptions import ValidationError as _Ve

    reversal = None
    last_refusal = "no candidate landed"
    for candidate in (timezone.localdate(), gst_return.period_end):
        try:
            # P314/A2: the walk passes the return's OWN id as the lock
            # exemption — at the amend seam the row being amended is BY
            # DEFINITION the covering row (its own window must never
            # block its own statutory reversal); every OTHER covering
            # row still refuses the date.
            reversal = JournalService.create_reversal(
                org_id=org.id,
                original_entry_id=entry.id,
                reversal_date=candidate,
                exclude_return_id=gst_return.id,
                reason=(
                    f"Amendment of return {gst_return.period_start}.."
                    f"{gst_return.period_end} — the apportionment claim reverses "
                    "with the statutory row"
                ),
                user_id=user_id,
            )
            break
        except _Ve as exc:
            # a REFUSED candidate is the lane's own shape (a GST-locked
            # covering period): try the next candidate; a DB-level error
            # propagates to the caller (the L-2 lane, never swallowed).
            # P324/M-2: the verbatim refusal cause (the walk's LAST
            # refusal — the typed skip's own evidence).
            last_refusal = str(exc)
            continue
    if reversal is None:
        return {"reversed": None, "skipped": f"reversal_refused: {last_refusal}"}
    return {"reversed": reversal, "skipped": None}
