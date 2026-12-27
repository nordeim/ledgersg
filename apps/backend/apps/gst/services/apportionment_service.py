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
    never credits that account for another account's claim)."""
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
    from apps.journal.services import JournalService

    apportioned = getattr(gst_return, "apportioned_input_tax", None) or Decimal("0.00")
    if apportioned <= 0:
        return {"posted": None, "skipped": "no_apportioned_figure"}

    if JournalEntry.objects.filter(
        org_id=org.id, source_type="GST_APPORTIONMENT", source_id=gst_return.id
    ).exists():
        # the idempotent skip (the filing seam is once-per-status by
        # construction; this guard is the belt-and-braces row)
        return {"posted": None, "skipped": "already_posted"}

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

    gst_input = JournalService._get_gst_input_account(org.id)
    lines = [
        {
            "account_id": gst_input.id,
            "debit": apportioned,
            "credit": Decimal("0.00"),
            "description": (
                f"GST apportionment claim for return "
                f"{gst_return.period_start}..{gst_return.period_end}"
            ),
        }
    ]
    for account_id, credit in credit_legs.items():
        lines.append(
            {
                "account_id": account_id,
                "debit": Decimal("0.00"),
                "credit": credit,
                "description": (
                    f"Residual input-tax re-class for return "
                    f"{gst_return.period_start}..{gst_return.period_end}"
                ),
            }
        )

    entry, skip_reason, last_refusal = None, None, "no candidate landed"
    for candidate in _entry_date_candidates(gst_return):
        try:
            entry = JournalService.create_entry(
                org_id=org.id,
                entry_date=candidate,
                source_type="GST_APPORTIONMENT",
                source_id=gst_return.id,
                narration=(
                    f"GST apportionment adjustment for return "
                    f"{gst_return.period_start}..{gst_return.period_end} "
                    f"(rate {getattr(gst_return, 'apportionment_rate', None) or 0}%, "
                    f"residual {getattr(gst_return, 'residual_input_tax', None) or 0})"
                ),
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
    return {"posted": entry, "skipped": skip_reason}


def reverse_apportionment_adjustment(
    org: Organisation, gst_return: GSTReturn, user_id: UUID | None
) -> Any:
    """The AMENDMENT seam's reversal (the corrections-are-reversals
    doctrine): the return's apportionment entry — if one exists —
    takes its reversal entry (the flipped legs, ``is_reversed`` on
    the original, the linkage the §11c trigger verifies)."""
    from django.utils import timezone

    from apps.core.models import JournalEntry
    from apps.journal.services import JournalService

    entry = JournalEntry.objects.filter(
        org_id=org.id,
        source_type="GST_APPORTIONMENT",
        source_id=gst_return.id,
    ).first()
    if entry is None or entry.is_reversed:
        return None
    # P313/C1: the reversal mirrors the filing seam's candidate walk —
    # [today, period_end] (an early-filed return amended inside its own
    # period self-locks at today; the period_end candidate posts the
    # statutory row anyway; the M-1 class fixed at the mirror).
    from common.exceptions import ValidationError as _Ve

    reversal = None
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
        except _Ve:
            # a REFUSED candidate is the lane's own shape (a GST-locked
            # covering period): try the next candidate; a DB-level error
            # propagates to the caller (the L-2 lane, never swallowed).
            continue
    return reversal
