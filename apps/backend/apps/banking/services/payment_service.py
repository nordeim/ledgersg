"""
Payment Service for LedgerSG Banking Module.

Business logic for payment creation, allocation, and voiding.
SEC-001 Remediation: All operations validated and logged.
"""

import builtins
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import UUID

from django.db import connection, transaction
from django.db.models import QuerySet, Sum
from django.utils import timezone

from apps.core.models import (
    Account,
    AuditEventLog,
    BankAccount,
    Contact,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
    JournalEntry,
    Payment,
    PaymentAllocation,
)
from common.decimal_utils import money
from common.exceptions import (
    ResourceNotFound,
    TaxPointFiledPeriodAckRequired,
    ValidationError,
)


def _invalidate_dashboard_cache(org_id: UUID) -> None:
    """
    Invalidate the 5-minute dashboard cache after a mutation (P5/H-3).

    The cache existed but nothing ever invalidated it, so every approve /
    payment / filing left the dashboard serving stale KPIs until TTL.
    Local import: reporting must not be a hard dependency of the
    transactional services.

    P21/BE-M3: the invalidation is registered on COMMIT — running it
    inside the open transaction re-seeds the stale value in the
    delete->commit window (a concurrent read re-populates the cache from
    the still-pre-commit DB and it survives to TTL). In autocommit
    contexts on_commit fires immediately, so non-transactional callers
    keep the old behavior.
    """
    try:
        from apps.reporting.services.dashboard_service import DashboardService

        def _invalidate() -> None:
            DashboardService().invalidate_dashboard_cache(str(org_id))

        transaction.on_commit(_invalidate)
    except Exception:  # noqa: BLE001 — cache invalidation must never fail a mutation
        import logging

        logging.getLogger(__name__).exception(
            "dashboard cache invalidation failed for org %s", org_id
        )


def _initial_fx_recognition(data: dict[str, Any], payment_rate: Decimal) -> tuple[Decimal, Decimal]:
    """P82 (audit F-04): the realized FX difference for the allocations
    riding the create payload.

    For each allocation: the AR/AP subledger leg settles at the
    document's BOOKED base (the document's stamped exchange_rate — the
    P82 document seam), while the cash leg settles at the payment rate
    (the bank's actual rate). The difference is REALIZED:

        fx = sum(allocated x payment_rate) - sum(allocated x doc_rate)

    (positive = the receivable cleared for more than booked = GAIN).
    Returned as (booked_base_total, fx_difference) — the entry posts
    the AR/AP leg at the booked base and the difference to the seeded
    FX accounts (7500 gain / 8100 loss). A pre-P82 document carrying
    exchange_rate=1 by default contributes its payment-rate base only
    when the document currency matches the payment's (SGD x SGD is the
    inert path: rate 1, difference 0)."""
    from apps.core.models import InvoiceDocument

    booked_total = Decimal("0.0000")
    payment_base_total = Decimal("0.0000")
    for alloc in data.get("allocations") or []:
        amount = money(alloc["allocated_amount"])
        payment_base_total += money(amount * payment_rate)
        try:
            doc = InvoiceDocument.objects.get(id=alloc["document_id"])
        except InvoiceDocument.DoesNotExist:
            continue
        # only a POSTED document carries a booked basis — the P82
        # document seam stamps the rate at posting. An unposted
        # document has no booked rate (the model default 1.0 is a
        # placeholder, not authority): there is nothing to recognize
        # against, so the slice is inert (the pre-P82 semantics).
        if doc.journal_entry_id is None:
            payment_base_total -= money(amount * payment_rate)
            continue
        booked_rate = doc.exchange_rate or Decimal("1.000000")
        booked_total += money(amount * booked_rate)
    return booked_total, money(payment_base_total - booked_total)


def _initial_allocated_total(data: dict[str, Any]) -> Decimal:
    """P47/BE-P47-M2: the total of the allocations riding the create
    payload (create_received_with_allocations validates and applies them
    inside the same transaction — the posting may trust the input: a
    failing allocation rolls the payment AND its entry back together)."""
    return sum(
        (money(a["allocated_amount"]) for a in (data.get("allocations") or [])),
        Decimal("0.0000"),
    )


class PaymentService:
    """Service class for payment operations."""

    @staticmethod
    def _get_next_payment_number(org_id: UUID, payment_type: str) -> str:
        """
        Get next payment number from sequence.

        Args:
            org_id: Organisation UUID
            payment_type: 'RECEIVED' or 'MADE'

        Returns:
            Payment number (e.g., 'RCP-00042' or 'PAY-00042')
        """
        prefix = "RCP" if payment_type == "RECEIVED" else "PAY"

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT core.get_next_document_number(%s, %s)",
                [str(org_id), f"PAYMENT_{payment_type}"],
            )
            next_num = cursor.fetchone()[0]

        return f"{prefix}-{next_num:05d}"

    @staticmethod
    @transaction.atomic()
    def create_received(
        org_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> Payment:
        """
        Create a received payment from a customer.

        Args:
            org_id: Organisation UUID
            data: Validated serializer data
            user_id: Creating user ID

        Returns:
            Created Payment instance

        Raises:
            ValidationError: If validation fails
        """
        # P340 (audit auth review MFA-04): the payments step-up gate — the
        # contract ``allocate`` already rides. A factor-holding actor
        # needs the fresh session-bound window BEFORE any write; a
        # factor-less actor (or a caller with no user_id) is untouched.
        if user_id is not None:
            from apps.core.services import mfa_service

            mfa_service.require_step_up(user_id, scope="payments", sid=actor_sid)
        contact = Contact.objects.get(id=data["contact_id"], org_id=org_id)
        bank_account = BankAccount.objects.get(id=data["bank_account_id"], org_id=org_id)

        amount = money(data["amount"])
        exchange_rate = PaymentService._validated_exchange_rate(
            data.get("exchange_rate", Decimal("1.000000"))
        )
        currency = data.get("currency", "SGD")

        # P16/L1: money() (HALF_UP, 4dp) — the raw .quantize() default
        # is HALF_EVEN and drifted sub-cent on FX conversions.
        base_amount = money(amount * exchange_rate)

        payment_number = PaymentService._get_next_payment_number(org_id, "RECEIVED")

        payment = Payment.objects.create(
            org_id=org_id,
            payment_type="RECEIVED",
            payment_number=payment_number,
            payment_date=data["payment_date"],
            contact=contact,
            bank_account=bank_account,
            currency=currency,
            exchange_rate=exchange_rate,
            amount=amount,
            base_amount=base_amount,
            fx_gain_loss=Decimal("0.0000"),
            payment_method=data["payment_method"],
            payment_reference=data.get("payment_reference", ""),
            notes=data.get("notes", ""),
            is_reconciled=False,
            is_voided=False,
        )

        # Create journal entry — P47/BE-P47-M2: allocation-aware. The
        # entry credits AR only for the allocations riding this payload;
        # the unallocated remainder credits 2510 Deposits Received (an
        # unallocated payment is a customer advance, not a receivable
        # reduction — posting it to AR made the control account
        # permanently disagree with the per-invoice subledger).
        journal_entry = PaymentService._create_payment_journal_entry(
            org_id, payment, user_id, _initial_allocated_total(data)
        )
        payment.journal_entry = journal_entry

        # P82 (audit F-04): the realized FX recognition for the
        # allocations riding this payload — the AR leg settles at the
        # document's BOOKED base while the cash leg settled at the
        # payment rate; the difference lands in fx_gain_loss (positive
        # = gain) and posts as the FX leg of the recognition entry
        # (below). SGD x SGD is the inert path: rate 1, difference 0,
        # nothing changes (the pre-P82 behaviour preserved).
        booked_base, fx_diff = _initial_fx_recognition(data, exchange_rate)
        if fx_diff != 0:
            PaymentService._post_fx_recognition(org_id, payment, booked_base, fx_diff, user_id)
            payment.fx_gain_loss = fx_diff
        payment.save()

        _invalidate_dashboard_cache(org_id)
        return payment

    @staticmethod
    @transaction.atomic()
    def create_made(
        org_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> Payment:
        """
        Create a payment made to a supplier.

        Args:
            org_id: Organisation UUID
            data: Validated serializer data
            user_id: Creating user ID

        Returns:
            Created Payment instance
        """
        # P340 (audit auth review MFA-04): the payments step-up gate — the
        # contract ``allocate`` already rides. A factor-holding actor
        # needs the fresh session-bound window BEFORE any write; a
        # factor-less actor (or a caller with no user_id) is untouched.
        if user_id is not None:
            from apps.core.services import mfa_service

            mfa_service.require_step_up(user_id, scope="payments", sid=actor_sid)
        contact = Contact.objects.get(id=data["contact_id"], org_id=org_id)
        bank_account = BankAccount.objects.get(id=data["bank_account_id"], org_id=org_id)

        amount = money(data["amount"])
        exchange_rate = PaymentService._validated_exchange_rate(
            data.get("exchange_rate", Decimal("1.000000"))
        )
        currency = data.get("currency", "SGD")

        # P16/L1: money() (HALF_UP, 4dp) — the raw .quantize() default
        # is HALF_EVEN and drifted sub-cent on FX conversions.
        base_amount = money(amount * exchange_rate)

        payment_number = PaymentService._get_next_payment_number(org_id, "MADE")

        payment = Payment.objects.create(
            org_id=org_id,
            payment_type="MADE",
            payment_number=payment_number,
            payment_date=data["payment_date"],
            contact=contact,
            bank_account=bank_account,
            currency=currency,
            exchange_rate=exchange_rate,
            amount=amount,
            base_amount=base_amount,
            fx_gain_loss=Decimal("0.0000"),
            payment_method=data["payment_method"],
            payment_reference=data.get("payment_reference", ""),
            notes=data.get("notes", ""),
            is_reconciled=False,
            is_voided=False,
        )

        # Create journal entry — P47/BE-P47-M2: allocation-aware (the MADE
        # twin: Dr AP only for the allocated part; the remainder Dr 1410
        # Deposits Paid — a supplier advance, not a payable reduction).
        journal_entry = PaymentService._create_payment_journal_entry(
            org_id, payment, user_id, _initial_allocated_total(data)
        )
        payment.journal_entry = journal_entry

        # P98/M-04: the MADE twin's recognition — pre-P98 `create_made`
        # hardcoded `fx_gain_loss=0.0000` and never called the recognizer
        # (the AP settlement's realized difference vanished). The same
        # `_initial_fx_recognition` seam as `create_received`, the same
        # recognition entry, the AP control account as the balancing leg.
        # The SIGN is inverted here: `_initial_fx_recognition` computes
        # `payment_base - booked_base` (the RECEIVED convention, where
        # collecting more than booked is a gain); for a MADE payment the
        # SAME positive number is a LOSS (paying more base than booked
        # costs more). `fx_gain_loss` stays "positive = gain" for both
        # twins: the MADE field is booked_base - payment_base.
        booked_base, fx_diff = _initial_fx_recognition(data, exchange_rate)
        if fx_diff != 0:
            fx_diff = -fx_diff
            PaymentService._post_fx_recognition(org_id, payment, booked_base, fx_diff, user_id)
            payment.fx_gain_loss = fx_diff
        payment.save()

        _invalidate_dashboard_cache(org_id)
        return payment

    @staticmethod
    def list(
        org_id: UUID,
        payment_type: str | None = None,
        contact_id: UUID | None = None,
        bank_account_id: UUID | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_reconciled: bool | None = None,
        is_voided: bool | None = None,
    ) -> QuerySet[Payment]:
        """
        List payments with optional filters.

        Args:
            org_id: Organisation UUID
            payment_type: Filter by type ('RECEIVED' or 'MADE')
            contact_id: Filter by contact
            bank_account_id: Filter by bank account
            date_from: Filter from date
            date_to: Filter to date
            is_reconciled: Filter by reconciliation status
            is_voided: Filter by void status

        Returns:
            Lazy Payment queryset (P28/BE-H1: the LAZY queryset — the
            view counts via .count() and pages at the SQL level; the
            pre-P28 list() materialisation fetched the entire filtered
            set on every page)
        """
        # P17/BE-M7: the serializer traverses contact + bank_account per
        # row — select_related keeps the list O(1) queries instead of 1+2N.
        queryset = Payment.objects.filter(org_id=org_id).select_related("contact", "bank_account")

        if payment_type:
            queryset = queryset.filter(payment_type=payment_type)

        if contact_id:
            queryset = queryset.filter(contact_id=contact_id)

        if bank_account_id:
            queryset = queryset.filter(bank_account_id=bank_account_id)

        if date_from:
            queryset = queryset.filter(payment_date__gte=date_from)

        if date_to:
            queryset = queryset.filter(payment_date__lte=date_to)

        if is_reconciled is not None:
            queryset = queryset.filter(is_reconciled=is_reconciled)

        if is_voided is not None:
            queryset = queryset.filter(is_voided=is_voided)

        # P24/I1: the id tiebreaker — same-date payments tie, and Postgres
        # tie order is not stable across executions (a paginated page
        # boundary could skip or duplicate a row).
        # P28/BE-H1: returned LAZY — evaluate inside the request (the
        # RLS tenant context holds there).
        return queryset.order_by("-payment_date", "-created_at", "-id")

    @staticmethod
    def get(org_id: UUID, payment_id: UUID) -> Payment:
        """
        Get a single payment.

        Args:
            org_id: Organisation UUID
            payment_id: Payment UUID

        Returns:
            Payment instance

        Raises:
            ResourceNotFound: If not found
        """
        try:
            # P29/BE-H1: the detail seam joins the related rows — the
            # pre-P29 plain .get() left the serializer walking contact
            # and bank_account as two extra per-row SELECTs on every
            # serialisation (the detail GET, the create/void/make/
            # receive responses).
            return Payment.objects.select_related("contact", "bank_account").get(
                id=payment_id, org_id=org_id
            )
        except Payment.DoesNotExist as exc:
            raise ResourceNotFound(f"Payment {payment_id} not found") from exc

    @staticmethod
    def _validated_exchange_rate(value: object) -> Decimal:
        """P17/BE-L1: the FX rate contract is 6 dp (wire DecimalField and
        NUMERIC(12,6) column). money() quantizes to the 4-dp MONEY contract
        and silently truncated the rate before storage and before the FX
        math; only the MONETARY products are 4-dp. Validates finite +
        positive at full 6-dp precision.
        """
        if value is None:
            return Decimal("1.000000")
        # P18/BE-L6: the service seam must be typed like every other
        # entry point — a garbage string from a direct (non-DRF) caller
        # is a 400-class ValidationError, not an InvalidOperation 500.
        try:
            rate = Decimal(str(value))
        except (ArithmeticError, TypeError, ValueError) as exc:
            raise ValidationError(
                f"Exchange rate must be a valid decimal number (got {value!r})."
            ) from exc
        if not rate.is_finite():
            raise ValidationError("Exchange rate must be a finite number.")
        if rate <= 0:
            raise ValidationError("Exchange rate must be positive.")
        return rate.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)

    @staticmethod
    @transaction.atomic()
    def void(
        org_id: UUID,
        payment_id: UUID,
        reason: str,
        user_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> Payment:
        """
        Void a payment.

        Args:
            org_id: Organisation UUID
            payment_id: Payment UUID
            reason: Reason for voiding
            user_id: Voiding user ID

        Returns:
            Voided Payment instance

        Raises:
            ValidationError: If payment cannot be voided
        """
        # P17/BE-H2: the payment row is locked for the whole void — the
        # is_voided check is otherwise a TOCTOU (two concurrent voids both
        # read False and both post reversals). Mirrors the P16/BE-M1
        # allocate() lock; ResourceNotFound keeps the not-found contract.
        try:
            payment = Payment.objects.select_for_update().get(id=payment_id, org_id=org_id)
        except Payment.DoesNotExist as exc:
            raise ResourceNotFound(f"Payment {payment_id} not found") from exc
        # P340 (audit auth review MFA-04): the payments step-up gate — the
        # contract ``allocate`` already rides. A factor-holding actor
        # needs the fresh session-bound window BEFORE any write; a
        # factor-less actor (or a caller with no user_id) is untouched.
        if user_id is not None:
            from apps.core.services import mfa_service

            mfa_service.require_step_up(user_id, scope="payments", sid=actor_sid)

        if payment.is_voided:
            raise ValidationError("Payment is already voided.")

        if payment.journal_entry:
            try:
                fiscal_period = FiscalPeriod.objects.get(
                    org_id=org_id,
                    start_date__lte=payment.payment_date,
                    end_date__gte=payment.payment_date,
                )
                if not fiscal_period.is_open:
                    raise ValidationError(
                        f"Cannot void payment in closed fiscal period ({fiscal_period.label})."
                    )
            except FiscalPeriod.DoesNotExist as exc:
                raise ValidationError(
                    "No fiscal period found for payment date. Cannot void."
                ) from exc

            # P5/H-2: a voided payment must not stay in the ledger — mirror
            # DocumentService.void_document's reversal (corrections are
            # reversals; entries are immutable). The reversal prefers
            # today's period and falls back to the original entry's date
            # when the current period is closed (e.g. year-end).
            # P47/BE-P47-M2: the reversal covers ALL the payment's entries
            # — the creation entry AND the deposit clearings/returns (each
            # carries source_id = the payment id) — so the ledger nets back
            # to zero across the payment's whole entry set.
            from apps.journal.services import JournalService

            # P163 (the typing slice): the void path requires the entry;
            # the assert states the invariant (the narrow convention —
            # no typed raise, so no P159 atomic-commit stake).
            assert payment.journal_entry_id is not None, "no entry to reverse"
            original_entry = JournalService.get_entry(org_id, payment.journal_entry_id)
            # P16/L9: the Asia/Singapore calendar date (consistent with
            # the journal void path; UTC dates diverge 00:00-07:59 SGT).
            reversal_date = timezone.localdate()
            if not JournalService._get_fiscal_period(org_id, reversal_date):
                reversal_date = original_entry.entry_date

            # P32/BE-P32-H1: the reversal binding was dead (never read —
            # the void path needs only the side effect); the call stays.
            entry_ids_to_reverse = set(
                JournalEntry.objects.filter(org_id=org_id, source_id=payment.id).values_list(
                    "id", flat=True
                )
            )
            # P163: same not-None claim as the get_entry guard above.
            if payment.journal_entry_id is not None:
                entry_ids_to_reverse.add(payment.journal_entry_id)
            for entry_id in sorted(entry_ids_to_reverse, key=str):
                JournalService.create_reversal(
                    org_id=org_id,
                    original_entry_id=entry_id,
                    reversal_date=reversal_date,
                    reason=(f"Void of payment {payment.payment_number}: {reason}"),
                    user_id=user_id,
                )

        # P5/H-2: a voided payment no longer represents money — release its
        # allocations and recompute each document's amount_paid/status.
        # P20/BE-H1: lock the affected documents FIRST (sorted-id order —
        # the deterministic sequence that closes the AB-BA class between
        # two concurrent voids over shared documents) and recompute under
        # the locks. allocate() and unallocate() (the P19/BE-M3 fix) both
        # hold the invoicing.document lock for this same recompute; the
        # unlocked SUM here could silently lose a concurrently-committed
        # allocation (the P14/H-1 "allocations are the truth" invariant —
        # amount_paid/status diverge until the next allocation event).
        affected_ids = sorted(
            set(
                InvoiceDocument.objects.filter(
                    paymentallocation__payment_id=payment.id
                ).values_list("id", flat=True)
            ),
            key=str,
        )
        affected_documents = []
        for doc_id in affected_ids:
            affected_documents.append(
                InvoiceDocument.objects.select_for_update().get(id=doc_id, org_id=org_id)
            )
        PaymentAllocation.objects.filter(payment=payment).delete()
        # P89/N+1: the recompute SUM runs ONCE, grouped by document — never
        # one PaymentAllocation SUM per document (the P29 doctrine at the
        # void seam; the gates: tests/integration/test_n1_batch_query_counts_p89.py)
        totals_by_doc: dict[UUID, Decimal] = dict(
            PaymentAllocation.objects.filter(
                document_id__in=[document.id for document in affected_documents]
            )
            .values("document_id")
            .annotate(total=Sum("allocated_amount"))
            .values_list("document_id", "total")
        )
        for document in affected_documents:
            remaining = totals_by_doc.get(document.id) or Decimal("0")
            document.amount_paid = remaining
            if remaining <= 0:
                # P16/L2: restore the pre-payment lifecycle status where
                # evidence exists — an InvoiceNow-transmitted document
                # returns to SENT, not a blanket APPROVED (the
                # transmission state must survive an allocate-void cycle).
                # Email-only sends restore to APPROVED pending a lifecycle
                # evidence column (registered debt).
                document.status = "SENT" if document.invoicenow_sent_at else "APPROVED"
            elif remaining < document.total_incl:
                document.status = "PARTIALLY_PAID"
            else:
                document.status = "PAID"
            document.save()

        payment.is_voided = True
        payment.notes = f"{payment.notes}\n\nVOIDED: {reason}".strip()
        payment.save()

        _invalidate_dashboard_cache(org_id)
        return payment

    @staticmethod
    @transaction.atomic()
    def allocate(
        org_id: UUID,
        payment_id: UUID,
        allocations: builtins.list[dict[str, Any]],
        user_id: UUID | None = None,
        initial: bool = False,
        acknowledge_filed_period: bool = False,
        actor_sid: str | None = None,
    ) -> Payment:
        """
        Allocate a payment to one or more documents.

        Args:
            org_id: Organisation UUID
            payment_id: Payment UUID
            allocations: List of {'document_id': UUID, 'allocated_amount': Decimal}
            user_id: Allocating user ID
            initial: P48/BE-P48-M1 — True when this call applies the
                CREATE payload's own allocations (create_*_with_
                allocations): their AR/AP leg is already posted by the
                creation entry's allocation-aware posting, so posting
                the deposit clearing for the same slice would
                DOUBLE-COUNT the recognition (the AR credit posts once
                at creation and once as the clearing). The allocation
                rows, document recomputes, audit log, and cache
                invalidation all still run.
            acknowledge_filed_period: P134 (audit 1's F-01 option (2)) —
                the explicit operator acknowledgement for a crossing
                that would move a supply's tax point into an
                already-FILED/AMENDED GST period. False (the default)
                REFUSES the crossing with the typed 409 disclosure;
                True proceeds with the move + the warning envelope +
                the audit row carrying the acknowledged marker.

        Returns:
            Updated Payment instance

        Raises:
            ValidationError: If validation fails
            TaxPointFiledPeriodAckRequired: the unacknowledged crossing
        """
        # P16/BE-M1: lock the PAYMENT row for the payment-level cap check —
        # the document rows are locked below, but without this lock two
        # concurrent allocations against DIFFERENT documents each read
        # already_allocated = 0 and can jointly exceed the payment amount.
        payment = Payment.objects.select_for_update().get(id=payment_id, org_id=org_id)

        # P137/H-02 (the second leg): the payments step-up gate — an
        # MFA-enabled allocating actor needs the fresh re-verification
        # window BEFORE the allocation mutation (the P134 ack gate keeps
        # its own precedence below: an unverified actor never reaches the
        # acknowledgement decision). The non-MFA actor (or the create-path
        # rider with no user_id) is untouched — the opt-in contract.
        if user_id is not None:
            from apps.core.services import mfa_service

            mfa_service.require_step_up(user_id, scope="payments", sid=actor_sid)

        if payment.is_voided:
            raise ValidationError("Cannot allocate a voided payment.")

        existing_allocations = PaymentAllocation.objects.filter(payment=payment)
        already_allocated = sum(
            (alloc.allocated_amount for alloc in existing_allocations),
            Decimal("0"),
        )

        new_allocations_total = sum(money(alloc["allocated_amount"]) for alloc in allocations)

        if already_allocated + new_allocations_total > payment.amount:
            remaining = payment.amount - already_allocated
            raise ValidationError(
                f"Total allocations ({already_allocated + new_allocations_total}) "
                f"exceed payment amount ({payment.amount}). "
                f"Remaining available: {remaining}"
            )

        # P20/BE-L2: the service seam must gate positive amounts — the DB
        # CHECK chk_allocated_positive turns zero/negative into an
        # untyped IntegrityError for non-DRF callers (the serializers
        # gate it; the seam must too).
        for alloc in allocations:
            if money(alloc["allocated_amount"]) <= 0:
                raise ValidationError("Allocated amounts must be positive (greater than zero).")

        # P20/BE-M1: pre-lock the deduplicated document ids in sorted
        # order — the user-supplied allocation order is an AB-BA deadlock
        # vector for two concurrent allocations over overlapping document
        # sets (PG 40P01 → untyped 500). The create_entry() sorted
        # account pre-lock (P19/BE-M2) is the pattern.
        document_ids = sorted({str(alloc["document_id"]) for alloc in allocations})
        locked_documents = {}
        for doc_id in document_ids:
            locked_documents[doc_id] = InvoiceDocument.objects.select_for_update().get(
                id=doc_id, org_id=org_id
            )

        # P130/audit-1 F-01: the typed warning collector — one entry per
        # document whose tax-point move crosses a FILED/AMENDED return
        # (stashed on the returned instance; the response envelope reads
        # it — the logging.warning was the audit's "only signal").
        tax_point_warnings: list[dict[str, str | dict[str, str]]] = []

        for alloc_data in allocations:
            document_id = str(alloc_data["document_id"])
            allocated_amount = money(alloc_data["allocated_amount"])

            # P14/H-1: lock the document row for the balance check + the
            # recompute below — the row was pre-locked in sorted order
            # above (P20/BE-M1); the per-document gates read the locked
            # instance.
            document = locked_documents[document_id]

            if document.contact.id != payment.contact.id:
                raise ValidationError(
                    f"Document {document.document_number} contact does not match payment contact."
                )

            # P14/H-1: allocation-eligible statuses — the same set the
            # serializer now accepts (previously APPROVED/PARTIALLY_PAID
            # here and APPROVED-only at the serializer; a SENT/OVERDUE
            # invoice is billed money-not-yet-received and MUST be
            # allocatable, and VOID/DRAFT never are).
            # P100/A18: a SENT row may still carry its pre-approval
            # DRAFT- reference (the DRAFT→SENT transition precedes the
            # approval allocation) — unissued, unbilled, never journal-
            # posted: the H-1 refusal class (money may only settle against
            # an issued document carrying its legal number; the pre-A18
            # world held this by construction — every SENT carried its
            # creation-time INV- number).
            if document.status not in ("APPROVED", "SENT", "PARTIALLY_PAID", "OVERDUE"):
                raise ValidationError(
                    f"Document {document.document_number} must be APPROVED, SENT, "
                    "PARTIALLY_PAID or OVERDUE for allocation."
                )
            if document.status == "SENT" and document.document_number.startswith("DRAFT-"):
                raise ValidationError(
                    f"Document {document.document_number} is SENT but not yet issued "
                    "(no legal number — approve the document before allocating "
                    "payments to it)."
                )

            # P14/H-1: an allocation may never exceed the document's
            # outstanding balance. amount_due is the GENERATED
            # (total_incl - amount_paid) column — the pre-P14 code checked
            # only allocations-vs-payment-amount, so a 5000.00 allocation
            # against a 109.00 invoice settled it with amount_due = -4891.
            # (Voided payments release their allocations by DELETE — the
            # same convention the recompute below relies on.)
            already_allocated_to_doc = sum(
                (a.allocated_amount for a in PaymentAllocation.objects.filter(document=document)),
                Decimal("0"),
            )
            outstanding = document.total_incl - already_allocated_to_doc
            if allocated_amount > outstanding:
                raise ValidationError(
                    f"Allocation of {allocated_amount} for document "
                    f"{document.document_number} exceeds its outstanding balance "
                    f"of {outstanding}."
                )

            existing = PaymentAllocation.objects.filter(payment=payment, document=document).first()

            if existing:
                raise ValidationError(
                    f"Payment is already allocated to {document.document_number}."
                )

            # P16/L1: money() (HALF_UP) — consistency with every other
            # money path.
            base_allocated = money(allocated_amount * payment.exchange_rate)

            PaymentAllocation.objects.create(
                org_id=org_id,
                payment=payment,
                document=document,
                allocated_amount=allocated_amount,
                base_allocated_amount=base_allocated,
            )

            document_allocations = PaymentAllocation.objects.filter(document=document)
            total_allocated_to_doc = sum(
                (a.allocated_amount for a in document_allocations), Decimal("0")
            )

            # P5/H-1: persist amount_paid — the allocations table is the
            # truth; the dashboard's outstanding-AR/AP filters and the
            # amount_due generated column both read it.
            document.amount_paid = total_allocated_to_doc

            if total_allocated_to_doc >= document.total_incl:
                document.status = "PAID"
            elif total_allocated_to_doc > 0:
                document.status = "PARTIALLY_PAID"

            # P108 (R1-M-04): the deposit half of the IRAS earlier-of
            # rule — a payment received BEFORE the invoice (the
            # deposits-received flow) pulls the supply's tax point
            # back to the payment date, so the output tax lands in the
            # receipt period (F5 aggregates on COALESCE(tax_point_date,
            # document_date)). SALES-side only: the rule is an
            # output-tax timing concept. The move never blocks cash
            # settlement — when a FILED/AMENDED return covers the
            # payment-date period the statutory figures are locked and
            # the amendment flow is the remedy (logged, disclosed in
            # the README's known-limitations register).
            if document.document_type.startswith("SALES") and payment.payment_date < (
                document.tax_point_date or document.issue_date
            ):
                document.tax_point_date = payment.payment_date
                # P130/audit-1 F-01: the crossing's TYPED warning — the
                # beat-log warning stays (log, don't block); the
                # response envelope + the audit row are the disclosure
                # the audit asked for (the logging-only gap closed).
                crossing = PaymentService._warn_tax_point_crosses_filed_return(
                    org_id, document, payment.payment_date
                )
                if crossing is not None:
                    filed_period = {
                        "period_start": crossing.period_start.isoformat(),
                        "period_end": crossing.period_end.isoformat(),
                        "status": crossing.status,
                        "return_type": crossing.return_type,
                    }
                    # P134 (audit 1's F-01 option (2)): the BLOCKING
                    # semantics — the unacknowledged crossing REFUSES
                    # (the typed 409; the refusal body IS the
                    # disclosure: the same filed-period payload the
                    # P130 warning carries, so a client renders the
                    # confirm dialog straight from the 409). The
                    # atomic transaction rolls back — no allocation
                    # row, no recompute, no tax-point move. The design
                    # call (the P133 §4 register): the ACKNOWLEDGEMENT
                    # over the earliest-open-period rewrite — the
                    # earlier-of rule is the IRAS statutory rule (the
                    # tax point FOLLOWS the payment; re-dating it to
                    # the open period would misstate the supply date);
                    # the block makes the operator's F7-amendment duty
                    # explicit instead.
                    if not acknowledge_filed_period:
                        raise TaxPointFiledPeriodAckRequired(
                            details={
                                "document_id": str(document.id),
                                "document_number": document.document_number,
                                "tax_point_moved_to": payment.payment_date.isoformat(),
                                "filed_period": filed_period,
                            }
                        )
                    tax_point_warnings.append(
                        {
                            "code": "tax_point_crosses_filed_return",
                            "message": (
                                "This payment moved the document's tax point "
                                f"into the {crossing.status} GST period "
                                f"({crossing.period_start.isoformat()} to "
                                f"{crossing.period_end.isoformat()}). The "
                                "figures of that return are locked — the "
                                "supply and its output tax now feed no "
                                "filable return; the IRAS remedy is the "
                                "amendment flow (F7)."
                            ),
                            "document_id": str(document.id),
                            "document_number": document.document_number,
                            "tax_point_moved_to": payment.payment_date.isoformat(),
                            "filed_period": filed_period,
                        }
                    )
                    # the audit row rides the whitelisted live payment row
                    # (the org derivation's own ground truth — the P96
                    # live-row doctrine; invoicing.document is not an
                    # emission-whitelisted table, and this leg is
                    # app-level: NO schema change)
                    AuditEventLog.emit(
                        user_id=user_id,
                        action="UPDATE",
                        entity_schema="banking",
                        entity_table="payment",
                        entity_id=payment.id,
                        new_data={
                            "operation": "TAX_POINT_MOVE_INTO_FILED_PERIOD",
                            "document_id": str(document.id),
                            "document_number": document.document_number,
                            "tax_point_moved_to": payment.payment_date.isoformat(),
                            "filed_period": filed_period,
                            "acknowledged": True,
                            "disclosure": (
                                "The earlier-of rule moved this supply's tax "
                                "point into an already-filed period — the "
                                "locked figures exclude it; correct via the "
                                "amendment flow (F7). The operator explicitly "
                                "acknowledged this move (F-01 option (2), "
                                "P134)."
                            ),
                        },
                    )

            document.save()

        # P47/BE-P47-M2: the clearing entry — money that was standing on
        # the deposit account (the unallocated remainder at receipt) moves
        # to the AR/AP control account as it is applied. Bounded by the
        # payment's standing deposit (min): a payment created under the
        # pre-P47 posting carries no deposit lines, derives standing 0,
        # and posts NO clearing — its old semantics (the ledger pre-dropped
        # the full amount at creation) are preserved by construction.
        # P48/BE-P48-M1: skipped entirely for the create payload's own
        # allocations (initial=True) — their AR/AP leg is posted by the
        # creation entry (the allocation-aware posting), so a clearing
        # for the same slice would double-count the recognition.
        # P48/BE-P48-M2: both sides of the min() are in the BASE basis —
        # the base-basis total of the new allocations (allocated x rate,
        # the base_allocated_amount formula) against the deposit standing
        # derived from the entries (always base). At exchange_rate != 1 a
        # payment-currency total min'd against a base standing compared
        # two different currencies.
        new_allocations_base = sum(
            (money(money(a["allocated_amount"]) * payment.exchange_rate) for a in allocations),
            Decimal("0.0000"),
        )
        standing_deposit, _cleared = PaymentService._deposit_flows(org_id, payment)
        clearing = min(new_allocations_base, standing_deposit)
        if clearing > 0 and not initial:
            from apps.journal.services import JournalService

            # P47: entries carry a NOT NULL poster — service callers may
            # pass user_id=None (the concurrency contracts do); the
            # payment's own entry poster is the faithful attribution for
            # the clearing leg of the same money story.
            # P163 (the typing slice): the entry was created + assigned
            # above (the P47 attribution) — the assert states the
            # invariant (the isinstance-narrow convention; NOT a typed
            # raise, so the P159 atomic-commit rule has no stake here).
            entry_for_poster = payment.journal_entry
            assert entry_for_poster is not None, "clearing entry missing"
            poster_id = user_id or entry_for_poster.posted_by_id

            if payment.payment_type == "RECEIVED":
                ar_account = payment.contact.receivable_account
                if not ar_account:
                    ar_account = JournalService._get_ar_account(org_id)
                deposits_account = PaymentService._get_deposits_account(org_id)
                clearing_lines = [
                    {
                        "account_id": deposits_account.id,
                        "debit": clearing,
                        "credit": Decimal("0.0000"),
                        "description": (f"Deposit applied: {payment.payment_number}"),
                    },
                    {
                        "account_id": ar_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": clearing,
                        "description": (f"Allocated to documents: {payment.contact.name}"),
                    },
                ]
                clearing_description = (
                    f"Deposit clearing: {payment.payment_number} - {payment.contact.name}"
                )
            else:
                ap_account = payment.contact.payable_account
                if not ap_account:
                    ap_account = JournalService._get_ap_account(org_id)
                deposits_paid_account = PaymentService._get_deposits_paid_account(org_id)
                clearing_lines = [
                    {
                        "account_id": ap_account.id,
                        "debit": clearing,
                        "credit": Decimal("0.0000"),
                        "description": (f"Allocated to documents: {payment.contact.name}"),
                    },
                    {
                        "account_id": deposits_paid_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": clearing,
                        "description": (f"Deposit applied: {payment.payment_number}"),
                    },
                ]
                clearing_description = (
                    f"Deposit clearing: {payment.payment_number} - {payment.contact.name}"
                )
            JournalService.create_entry(
                org_id=org_id,
                entry_date=PaymentService._clearing_entry_date(org_id, payment),
                source_type=(
                    "PAYMENT_RECEIVED" if payment.payment_type == "RECEIVED" else "PAYMENT_MADE"
                ),
                description=clearing_description,
                lines=clearing_lines,
                user_id=poster_id,
                source_id=payment.id,
            )

        AuditEventLog.emit(
            user_id=user_id,
            action="UPDATE",
            entity_schema="banking",
            entity_table="payment",
            entity_id=payment.id,
            new_data={
                "allocations": [
                    {"document_id": str(a["document_id"]), "amount": str(a["allocated_amount"])}
                    for a in allocations
                ],
                "operation": "ALLOCATE",
            },
        )

        _invalidate_dashboard_cache(org_id)
        # P130/audit-1 F-01: the typed warning stash — the view folds it
        # into the response envelope (the additive ``warnings`` key); the
        # internal create_*_with_allocations callers keep their signatures.
        # setattr: the transient response-payload contract on the returned
        # instance (NOT a model field; the view reads it with getattr).
        if tax_point_warnings:
            payment.tax_point_warnings = tax_point_warnings
        return payment

    @staticmethod
    @transaction.atomic()
    def create_received_with_allocations(
        org_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> Payment:
        """P16/BE-M4: create a received payment AND its allocations in ONE
        transaction. The pre-P16 view called create_received (commits the
        payment + its journal entry) then allocate as a separate
        transaction — an allocation failure (e.g. exceeding a document's
        outstanding) left an orphaned payment behind a 400 response.
        Inner @atomic blocks become savepoints; the outer block is the
        single commit boundary."""
        payment = PaymentService.create_received(
            org_id=org_id, data=data, user_id=user_id, actor_sid=actor_sid
        )
        if data.get("allocations"):
            # P48/BE-P48-M1: initial=True — these allocations' AR leg is
            # posted by the creation entry (the allocation-aware posting);
            # the clearing would double-count it.
            # P134 (F-01 option (2)): the create path reads the same
            # acknowledge_filed_period flag the dedicated endpoint reads
            # (blocking only the bulk endpoint would leave the CREATE
            # path — the web's own allocation UI rides it — as a bypass
            # hole).
            # P174: the sid rides the internal allocate call — the
            # dedicated endpoint's own threading (the P173 gst_payment
            # repair's class: without it every MFA-enabled actor was
            # refused at the create path by construction).
            PaymentService.allocate(
                org_id=org_id,
                payment_id=payment.id,
                allocations=data["allocations"],
                user_id=user_id,
                initial=True,
                acknowledge_filed_period=bool(data.get("acknowledge_filed_period", False)),
                actor_sid=actor_sid,
            )
        return payment

    @staticmethod
    @transaction.atomic()
    def create_made_with_allocations(
        org_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
        actor_sid: str | None = None,
    ) -> Payment:
        """P16/BE-M4: the make-payment twin of create_received_with_allocations."""
        payment = PaymentService.create_made(
            org_id=org_id, data=data, user_id=user_id, actor_sid=actor_sid
        )
        if data.get("allocations"):
            # P48/BE-P48-M1: initial=True — the MADE twin (see the
            # receive path's note). P134 (F-01 option (2)): the MADE
            # twin carries the same acknowledge flag (the bypass-hole
            # discipline — every allocate() call site reads it).
            # P174: the MADE twin's own sid threading (the receive
            # path's note applies verbatim).
            PaymentService.allocate(
                org_id=org_id,
                payment_id=payment.id,
                allocations=data["allocations"],
                user_id=user_id,
                initial=True,
                acknowledge_filed_period=bool(data.get("acknowledge_filed_period", False)),
                actor_sid=actor_sid,
            )
        return payment

    @staticmethod
    def get_allocations(payment_id: UUID) -> builtins.list[PaymentAllocation]:
        """
        Get all allocations for a payment.

        Args:
            payment_id: Payment UUID

        Returns:
            List of PaymentAllocation instances
        """
        return list(
            PaymentAllocation.objects.filter(payment_id=payment_id).select_related("document")
        )

    @staticmethod
    @transaction.atomic()
    def unallocate(
        org_id: UUID,
        allocation_id: UUID,
        user_id: UUID | None = None,
    ) -> None:
        """
        Remove an allocation from a payment.

        Args:
            org_id: Organisation UUID
            allocation_id: PaymentAllocation UUID
            user_id: User performing the action

        Raises:
            ResourceNotFound: If allocation not found
            ValidationError: If allocation belongs to different org
        """
        # P18/BE-M2 + P19/BE-M3: the payment row lock comes FIRST, then
        # the allocation row, then the document — the pre-P19 shape
        # locked the allocation first, inverting against void()/allocate()
        # (which hold the payment lock and then write allocation rows):
        # T1 unallocate holds the allocation row and waits for the
        # payment; T2 void holds the payment and waits to delete the
        # allocation — the AB-BA deadlock (PG 40P01 → untyped 500).
        # The initial allocation read is unlocked (ids only, stable);
        # the row is re-fetched under the payment lock for current
        # state before any mutation.
        try:
            allocation_ref = PaymentAllocation.objects.get(id=allocation_id, org_id=org_id)
        except PaymentAllocation.DoesNotExist as exc:
            raise ResourceNotFound(f"Allocation {allocation_id} not found") from exc

        payment = Payment.objects.select_for_update().get(id=allocation_ref.payment_id)
        try:
            allocation = PaymentAllocation.objects.select_for_update().get(
                id=allocation_id, org_id=org_id
            )
        except PaymentAllocation.DoesNotExist as exc:
            # Deleted between the unlocked id read and the lock — a
            # concurrent unallocate won; the typed contract holds.
            raise ResourceNotFound(f"Allocation {allocation_id} not found") from exc
        document = InvoiceDocument.objects.select_for_update().get(id=allocation_ref.document_id)

        # Store old values for audit
        old_amount = allocation.allocated_amount

        # Delete allocation
        allocation.delete()

        # P6/F-7: recompute amount_paid from the surviving allocations and
        # derive the status with the same thresholds as allocate() — the
        # outstanding-AR dashboard filters and the amount_due generated
        # column both read amount_paid (P5/H-1 parity).
        total_allocated = sum(
            a.allocated_amount for a in PaymentAllocation.objects.filter(document=document)
        )
        document.amount_paid = total_allocated
        if total_allocated >= document.total_incl:
            document.status = "PAID"
        elif total_allocated > 0:
            document.status = "PARTIALLY_PAID"
        else:
            # P16/L2: same evidence-based restoration as the void path.
            document.status = "SENT" if document.invoicenow_sent_at else "APPROVED"
        document.save()

        # P47/BE-P47-M2: the return entry — the released slice's money
        # moves back from the AR/AP control account to the deposit
        # account (the allocation is gone from the subledger, so the
        # ledger must release the matching control-account leg).
        # P48/BE-P48-M3: the bound is the released slice's RECOGNITION,
        # wherever it was posted — at CREATION (the create payload's
        # allocation-aware posting) or through a later CLEARING — never
        # the clearing flow alone (the creation-recognized slice was
        # invisible to the old bound, so releasing an initial allocation
        # left the AR/AP leg credited with no allocation backing it).
        # P48/BE-P48-M2: the released slice is its stored BASE amount
        # (base_allocated_amount), never the payment-currency amount.
        # The identity every payment entry set maintains (R + S =
        # base_amount: each entry posts its AR/AP leg or its deposit leg
        # against the bank leg) derives the recognized total without
        # walking account identities:
        #   recognized = base_amount - standing
        # and the recognition the SURVIVING allocations still need:
        #   surviving base total. The released recognition is the excess:
        #   returning = min(released base, max(recognized - surviving, 0)).
        # Compat: a payment whose entries carry NO deposit line (the
        # old-model shape — and its byte-identical twin, the
        # fully-allocated-at-creation payment) never re-raises the
        # control-account leg without attribution: returning = 0 (the
        # registered INFO-48-1 residual; the old semantics preserved).
        _standing, _cleared = PaymentService._deposit_flows(org_id, payment)
        released_base = allocation.base_allocated_amount
        if _standing == 0 and _cleared == 0:
            returning = Decimal("0.0000")
        else:
            surviving_base = sum(
                (
                    a.base_allocated_amount
                    for a in PaymentAllocation.objects.filter(payment=payment)
                ),
                Decimal("0.0000"),
            )
            recognized = payment.base_amount - _standing
            returning = min(
                released_base,
                max(recognized - surviving_base, Decimal("0.0000")),
            )
        if returning > 0:
            from apps.journal.services import JournalService

            # P47: the NOT NULL poster fallback (see the clearing note).
            # P163 (the typing slice): the entry was created + assigned
            # above (the P47 attribution) — the assert states the
            # invariant (the isinstance-narrow convention; NOT a typed
            # raise, so the P159 atomic-commit rule has no stake here).
            entry_for_poster = payment.journal_entry
            assert entry_for_poster is not None, "clearing entry missing"
            poster_id = user_id or entry_for_poster.posted_by_id

            if payment.payment_type == "RECEIVED":
                ar_account = payment.contact.receivable_account
                if not ar_account:
                    ar_account = JournalService._get_ar_account(org_id)
                deposits_account = PaymentService._get_deposits_account(org_id)
                return_lines = [
                    {
                        "account_id": ar_account.id,
                        "debit": returning,
                        "credit": Decimal("0.0000"),
                        "description": (f"Allocation released: {payment.payment_number}"),
                    },
                    {
                        "account_id": deposits_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": returning,
                        "description": (f"Deposit restored: {payment.payment_number}"),
                    },
                ]
                return_description = (
                    f"Deposit return: {payment.payment_number} - {payment.contact.name}"
                )
            else:
                ap_account = payment.contact.payable_account
                if not ap_account:
                    ap_account = JournalService._get_ap_account(org_id)
                deposits_paid_account = PaymentService._get_deposits_paid_account(org_id)
                return_lines = [
                    {
                        "account_id": deposits_paid_account.id,
                        "debit": returning,
                        "credit": Decimal("0.0000"),
                        "description": (f"Deposit restored: {payment.payment_number}"),
                    },
                    {
                        "account_id": ap_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": returning,
                        "description": (f"Allocation released: {payment.payment_number}"),
                    },
                ]
                return_description = (
                    f"Deposit return: {payment.payment_number} - {payment.contact.name}"
                )
            JournalService.create_entry(
                org_id=org_id,
                entry_date=PaymentService._clearing_entry_date(org_id, payment),
                source_type=(
                    "PAYMENT_RECEIVED" if payment.payment_type == "RECEIVED" else "PAYMENT_MADE"
                ),
                description=return_description,
                lines=return_lines,
                user_id=poster_id,
                source_id=payment.id,
            )

        # Audit log
        # The allocation row is already deleted — the org is derived from
        # the locked payment (the org_source anchor: a LIVE whitelisted
        # row whose own org is the ground truth).
        AuditEventLog.emit(
            user_id=user_id,
            action="DELETE",  # Using DELETE since UNALLOCATE is not in check constraint
            entity_schema="banking",
            entity_table="payment_allocation",
            entity_id=allocation_id,
            org_source_schema="banking",
            org_source_table="payment",
            org_source_id=payment.id,
            old_data={
                "payment_id": str(payment.id),
                "document_id": str(document.id),
                "allocated_amount": str(old_amount),
                "operation": "UNALLOCATE",
            },
        )

    @staticmethod
    def _post_fx_recognition(
        org_id: UUID,
        payment: Payment,
        booked_base: Decimal,
        fx_diff: Decimal,
        user_id: UUID | None = None,
    ) -> None:
        """P82 (audit F-04) + P98/M-04: post the realized FX difference.

        The recognition entry restores the CONTROL account the
        settlement over/under-shot (AR for a RECEIVED payment, AP for a
        MADE one — the payment entry clears it at the PAYMENT rate while
        the document was booked at its own) and carries the realized
        difference to the seeded chart's FX P&L accounts (7500 Foreign
        Exchange Gain / 8100 Foreign Exchange Loss — resolved by code,
        org-scoped, fail-closed if the chart carries neither).

        P98/M-04's RED discovery: the pre-P98 shape posted the balancing
        leg on the FX ACCOUNT itself (``Dr 7500 x / Cr 7500 x`` — the P&L
        impact netted to zero and the residual stood on the control
        account as a phantom credit/debit). The golden book now pinned
        by ``tests/invariants/test_fx_gl_golden_p98.py``: the control
        account nets to zero, the FX account carries exactly the
        realized difference, and the whole trial balance ties in base.

        A positive fx_diff (the receivable cleared for more than
        booked / the payable cleared for less) is a GAIN: credit 7500;
        a negative difference is a LOSS: debit 8100. The entry's every
        leg is base (the P33 one-basis precedent).
        """
        from apps.core.models import Account
        from apps.journal.services import JournalService

        control_account = PaymentService._recognition_control_account(payment)

        if fx_diff > 0:
            fx_account = Account.objects.filter(org_id=org_id, code="7500", is_active=True).first()
            if fx_account is None:
                raise ValidationError(
                    "FX gain account 7500 (Foreign Exchange Gain) not found "
                    "for this organisation — the realized FX difference "
                    "cannot be recognized. Seed the default chart."
                )
            fx_lines = [
                {
                    "account_id": control_account.id,
                    "debit": fx_diff,
                    "credit": Decimal("0.0000"),
                    "description": (
                        f"FX recognition control leg: {payment.payment_number} "
                        f"(booked base {booked_base})"
                    ),
                },
                {
                    "account_id": fx_account.id,
                    "debit": Decimal("0.0000"),
                    "credit": fx_diff,
                    "description": (f"Realized FX gain: {payment.payment_number}"),
                },
            ]
        else:
            loss = -fx_diff
            fx_account = Account.objects.filter(org_id=org_id, code="8100", is_active=True).first()
            if fx_account is None:
                raise ValidationError(
                    "FX loss account 8100 (Foreign Exchange Loss) not found "
                    "for this organisation — the realized FX difference "
                    "cannot be recognized. Seed the default chart."
                )
            fx_lines = [
                {
                    "account_id": fx_account.id,
                    "debit": loss,
                    "credit": Decimal("0.0000"),
                    "description": (f"Realized FX loss: {payment.payment_number}"),
                },
                {
                    "account_id": control_account.id,
                    "debit": Decimal("0.0000"),
                    "credit": loss,
                    "description": (
                        f"FX recognition control leg: {payment.payment_number} "
                        f"(booked base {booked_base})"
                    ),
                },
            ]

        # P47: entries carry a NOT NULL poster — the payment's own entry
        # poster is the faithful attribution for the same money story.
        # P47's NOT NULL poster fallback: the payment's own entry
        # poster is the faithful attribution. The entry is always
        # created BEFORE this method runs (create_received sets
        # payment.journal_entry then calls us) — P95/A19: the pre-P95
        # `assert` narrowing is stripped under `python -O` (bandit
        # B101); the typed exception narrows for the type checker AND
        # stays a real guard in optimized runs.
        if payment.journal_entry is None:
            raise ValidationError(
                "the payment's own entry must exist before FX "
                "recognition (create_received posts it first)"
            )
        poster_id = user_id or payment.journal_entry.posted_by_id

        JournalService.create_entry(
            org_id=org_id,
            entry_date=payment.payment_date,
            source_type=(
                "PAYMENT_RECEIVED" if payment.payment_type == "RECEIVED" else "PAYMENT_MADE"
            ),
            narration=(f"FX recognition: {payment.payment_number} - {payment.contact.name}"),
            lines=fx_lines,
            user_id=poster_id,
            source_id=payment.id,
        )

    @staticmethod
    def _create_payment_journal_entry(
        org_id: UUID,
        payment: Payment,
        user_id: UUID | None = None,
        initial_allocated: Decimal | None = None,
    ) -> JournalEntry:
        """
        Create journal entry for a payment — P47/BE-P47-M2 allocation-aware.

        For RECEIVED payments:
        - Debit: Bank Account (GL), the full amount
        - Credit: Accounts Receivable — only the initially-allocated total
        - Credit: 2510 Deposits Received — the unallocated remainder

        For MADE payments:
        - Debit: Accounts Payable — only the initially-allocated total
        - Debit: 1410 Deposits Paid — the unallocated remainder
        - Credit: Bank Account (GL), the full amount

        An unallocated payment is a customer/supplier ADVANCE, not a
        receivable/payable reduction: posting it to the AR/AP control
        account made the control account permanently disagree with the
        per-invoice subledger by the unapplied remainder (the P47
        finding: 19 x 10.90 standing on the demo books). The fully-
        allocated case emits no deposit line — byte-identical to the
        pre-P47 posting (the compat contract).
        """
        from apps.journal.services import JournalService

        # P47: the AR/AP leg covers only the allocations riding the
        # create payload (validated by the with-allocations path in the
        # same transaction — a failing allocation rolls the payment AND
        # its entry back together); the remainder lands on the deposit
        # account the seeded CoA carries for every org.
        # P48/BE-P48-M2: the allocated total converts to the BASE basis
        # (x exchange_rate, the base_allocated_amount formula) — the
        # pre-P48 code posted the payment-currency sum as the AR/AP leg
        # against the base-currency bank line, so an FX payment's AR leg
        # and deposit remainder were cross-currency nonsense at any
        # rate != 1. One basis per thread (the P33 precedent): every leg
        # of this entry is base.
        allocated = money(money(initial_allocated or Decimal("0.0000")) * payment.exchange_rate)
        remainder = money(payment.base_amount - allocated)

        # Get bank account's GL account
        # P7/F-5 defense-in-depth: the schema (NOT NULL) and the bank-account
        # service already guarantee a GL account, but this money path must
        # fail closed with a clear message if that ever changes — never an
        # AttributeError crash mid-transaction.
        bank_gl_account = payment.bank_account.gl_account
        if bank_gl_account is None:
            raise ValidationError(
                f"Bank account '{payment.bank_account.account_name}' has no GL "
                "account configured — payments cannot be posted to the ledger."
            )

        # Get AR/AP account for contact
        if payment.payment_type == "RECEIVED":
            ar_account = payment.contact.receivable_account
            if not ar_account:
                # P6/F-5: exact control-account resolution, fail-closed —
                # the pre-P6 broad Q(account_type="ASSET").first() could
                # post AR to any asset (e.g. 1010 Cash on Hand). Mirrors
                # the P5/H-4 resolver used by journal_service.
                ar_account = JournalService._get_ar_account(org_id)

            lines = [
                {
                    "account_id": bank_gl_account.id,
                    "debit": payment.base_amount,
                    "credit": Decimal("0.0000"),
                    "description": f"Payment received: {payment.payment_number}",
                },
            ]
            if allocated > 0:
                lines.append(
                    {
                        "account_id": ar_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": allocated,
                        "description": f"Payment from: {payment.contact.name}",
                    }
                )
            if remainder > 0:
                # P47/BE-P47-M2: the unallocated remainder is a customer
                # advance — 2510 Deposits Received, never the AR control
                # account (the divergence source).
                deposits_account = PaymentService._get_deposits_account(org_id)
                lines.append(
                    {
                        "account_id": deposits_account.id,
                        "debit": Decimal("0.0000"),
                        "credit": remainder,
                        "description": (
                            f"Customer advance: {payment.payment_number} (unallocated at receipt)"
                        ),
                    }
                )
            description = f"Payment received: {payment.payment_number} - {payment.contact.name}"

        else:  # MADE
            ap_account = payment.contact.payable_account
            if not ap_account:
                # P6/F-5: exact control-account resolution, fail-closed
                # (see the RECEIVED branch above).
                ap_account = JournalService._get_ap_account(org_id)

            lines = [
                {
                    "account_id": bank_gl_account.id,
                    "debit": Decimal("0.0000"),
                    "credit": payment.base_amount,
                    "description": f"Payment made: {payment.payment_number}",
                },
            ]
            if allocated > 0:
                lines.append(
                    {
                        "account_id": ap_account.id,
                        "debit": allocated,
                        "credit": Decimal("0.0000"),
                        "description": f"Payment to: {payment.contact.name}",
                    }
                )
            if remainder > 0:
                # P47/BE-P47-M2: the supplier advance — 1410 Deposits Paid.
                deposits_paid_account = PaymentService._get_deposits_paid_account(org_id)
                lines.append(
                    {
                        "account_id": deposits_paid_account.id,
                        "debit": remainder,
                        "credit": Decimal("0.0000"),
                        "description": (
                            f"Supplier advance: {payment.payment_number} (unallocated at payment)"
                        ),
                    }
                )
            description = f"Payment made: {payment.payment_number} - {payment.contact.name}"

        return JournalService.create_entry(
            org_id=org_id,
            entry_date=payment.payment_date,
            entry_type="PAYMENT",
            description=description,
            lines=lines,
            user_id=user_id,
            source_id=payment.id,
        )

    @staticmethod
    def _recognition_control_account(payment: Payment) -> Account:
        """P98/M-04: the control account the FX recognition's balancing
        leg restores — AR (1200) for a RECEIVED payment, AP (2100) for a
        MADE one. Mirrors `_create_payment_journal_entry`'s own
        resolution (the contact's account first, the exact control
        account fail-closed second) so the recognition leg lands on the
        SAME account the payment entry cleared."""
        from apps.journal.services import JournalService

        if payment.payment_type == "MADE":
            account = payment.contact.payable_account
            if not account:
                account = JournalService._get_ap_account(payment.org_id)
            return account
        account = payment.contact.receivable_account
        if not account:
            account = JournalService._get_ar_account(payment.org_id)
        return account

    @staticmethod
    def _get_deposits_account(org_id: UUID) -> Account:
        """2510 Deposits Received — the customer-advance liability the
        seeded CoA creates for every org (P47/BE-P47-M2)."""
        from apps.journal.services import JournalService

        return JournalService._resolve_control_account(
            org_id,
            code="2510",
            names=("Deposits Received",),
            sub_type_code=None,
            label="Deposits Received",
            hint="Please set up your Chart of Accounts.",
        )

    @staticmethod
    def _get_deposits_paid_account(org_id: UUID) -> Account:
        """1410 Deposits Paid — the supplier-advance asset (P47/BE-P47-M2)."""
        from apps.journal.services import JournalService

        return JournalService._resolve_control_account(
            org_id,
            code="1410",
            names=("Deposits Paid",),
            sub_type_code=None,
            label="Deposits Paid",
            hint="Please set up your Chart of Accounts.",
        )

    @staticmethod
    def _warn_tax_point_crosses_filed_return(
        org_id: UUID, document: InvoiceDocument, payment_date: date
    ) -> GSTReturn | None:
        """P108 (R1-M-04): the tax-point move's operator signal.

        The earlier-of rule just moved a supply's statutory period back
        to the payment date. If a FILED/AMENDED return covers that
        period, its figures are locked (the statutory record is
        immutable) and the document now feeds no filable return — the
        IRAS remedy is the amendment flow (F7). The move is NEVER
        blocked (a statutory timing nuance must not block cash
        settlement); the warning is the disclosure (the beat-log
        doctrine: log, don't block).

        P130/audit-1 F-01: returns the crossing GSTReturn (or None) —
        the caller builds the TYPED warning object (the response
        envelope + the audit row; the logging-only era closed).
        """
        import logging

        crossing = GSTReturn.objects.filter(
            org_id=org_id,
            status__in=("FILED", "AMENDED"),
            period_start__lte=payment_date,
            period_end__gte=payment_date,
        ).first()
        if crossing:
            logging.getLogger(__name__).warning(
                "P108 tax-point move crosses a FILED return: org=%s document=%s "
                "tax_point moved to %s which falls inside an already-filed GST "
                "period — the figures are locked; correct via the amendment "
                "flow (F7)",
                org_id,
                document.document_number,
                payment_date.isoformat(),
            )
        return crossing

    @staticmethod
    def _deposit_flows(org_id: UUID, payment: Payment) -> tuple[Decimal, Decimal]:
        """P47/BE-P47-M2: the payment's deposit-account flows, derived from
        the linked entries (every payment entry carries source_id = the
        payment id):
          - standing: credits minus debits on the deposit account — the
            advance still carried on the books for this payment;
          - cleared: debits minus credits on the CLEARING entries (the
            creation entry excluded) — how much has moved deposit ->
            AR/AP and may move back on unallocate.
        Backward-compatible by construction: a payment posted under the
        pre-P47 model carries no deposit lines, so both derive 0 and no
        clearing/return is ever posted for it."""
        from apps.core.models import JournalLine

        deposit_code = "2510" if payment.payment_type == "RECEIVED" else "1410"
        # RECEIVED: the deposit is a CREDIT-side advance (liability) —
        # standing = credits − debits; MADE: a DEBIT-side advance (asset)
        # — standing = debits − credits.
        if payment.payment_type == "RECEIVED":
            standing_sign, cleared_sign = 1, 1
        else:
            standing_sign, cleared_sign = -1, -1
        all_lines = JournalLine.objects.filter(
            entry__org_id=org_id,
            entry__source_id=payment.id,
            account__org_id=org_id,
            account__code=deposit_code,
        )
        standing = standing_sign * sum(
            (line.credit - line.debit for line in all_lines), Decimal("0.0000")
        )
        cleared = cleared_sign * sum(
            (
                line.debit - line.credit
                for line in all_lines.exclude(entry_id=payment.journal_entry_id)
            ),
            Decimal("0.0000"),
        )
        return standing, cleared

    @staticmethod
    def _clearing_entry_date(org_id: UUID, payment: Payment) -> date:
        """The clearing/return entry date: today's calendar date, falling
        back to the payment's own date when no open period covers today
        (the void path's reversal-date convention)."""
        from apps.journal.services import JournalService

        entry_date = timezone.localdate()
        if not JournalService._get_fiscal_period(org_id, entry_date):
            entry_date = payment.payment_date
        return entry_date
