"""
Bank Transaction / Reconciliation Service for LedgerSG Banking Module.

Business logic for bank statement imports and reconciliation.
SEC-001 Remediation: All operations validated and logged.
"""

import csv
import io
from contextlib import suppress
from datetime import date
from decimal import Decimal
from typing import IO, Any
from uuid import UUID, uuid4

from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils import timezone

from apps.core.models import (
    AuditEventLog,
    BankAccount,
    BankTransaction,
    Payment,
)
from common.decimal_utils import money
from common.exceptions import ResourceNotFound, ValidationError


class ReconciliationService:
    """Service class for bank transaction and reconciliation operations."""

    @staticmethod
    def list_transactions(
        org_id: UUID,
        bank_account_id: UUID | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        is_reconciled: bool | None = None,
        unreconciled_only: bool = False,
    ) -> QuerySet[BankTransaction]:
        """
        List bank transactions with optional filters.

        Args:
            org_id: Organisation UUID
            bank_account_id: Filter by bank account
            date_from: Filter from date
            date_to: Filter to date
            is_reconciled: Filter by reconciliation status
            unreconciled_only: Show only unreconciled transactions

        Returns:
            Lazy BankTransaction queryset (P28/BE-H1: the LAZY queryset
            — the view counts via .count() and pages at the SQL level;
            the pre-P28 list() materialisation fetched the entire
            filtered set on every page)
        """
        # P17/BE-M7: the serializer reads bank_account.account_name per
        # row — select_related keeps the list O(1) queries.
        queryset = BankTransaction.objects.filter(org_id=org_id).select_related("bank_account")

        if bank_account_id:
            queryset = queryset.filter(bank_account_id=bank_account_id)

        if date_from:
            queryset = queryset.filter(transaction_date__gte=date_from)

        if date_to:
            queryset = queryset.filter(transaction_date__lte=date_to)

        if is_reconciled is not None:
            queryset = queryset.filter(is_reconciled=is_reconciled)

        if unreconciled_only:
            queryset = queryset.filter(is_reconciled=False)

        # P24/I1: the id tiebreaker (same rationale as the payments list
        # — a paginated page boundary must not skip or duplicate a row).
        # P28/BE-H1: returned LAZY — evaluate inside the request (the
        # RLS tenant context holds there).
        return queryset.order_by("-transaction_date", "-created_at", "-id")

    @staticmethod
    def get_transaction(org_id: UUID, transaction_id: UUID) -> BankTransaction:
        """
        Get a single bank transaction.

        Args:
            org_id: Organisation UUID
            transaction_id: BankTransaction UUID

        Returns:
            BankTransaction instance

        Raises:
            ResourceNotFound: If not found
        """
        try:
            return BankTransaction.objects.get(id=transaction_id, org_id=org_id)
        except BankTransaction.DoesNotExist as exc:
            raise ResourceNotFound(f"Bank transaction {transaction_id} not found") from exc

    @staticmethod
    @transaction.atomic()
    def import_csv(
        org_id: UUID,
        bank_account_id: UUID,
        csv_file: IO[bytes],
        user_id: UUID | None = None,
    ) -> dict[str, Any]:
        """
        Import bank transactions from a CSV file.

        Expected CSV columns:
        - transaction_date (YYYY-MM-DD)
        - amount (decimal, positive for credit, negative for debit)
        - description
        - reference (optional)
        - value_date (optional)
        - running_balance (optional)

        Args:
            org_id: Organisation UUID
            bank_account_id: Bank Account UUID
            csv_file: CSV file object
            user_id: Importing user ID

        Returns:
            Dict with import results: {'imported': int, 'skipped': int, 'errors': list}
        """
        bank_account = BankAccount.objects.get(id=bank_account_id, org_id=org_id)
        if not bank_account.is_active:
            raise ValidationError("Bank account is not active.")

        batch_id = uuid4()
        imported = 0
        skipped = 0
        errors = []
        # P97/H-03: the skipped-duplicate rows, reported per row (never
        # a silent import)
        duplicates: list[str] = []

        # P16/BE-L4: read the bytes ONCE, then try both encodings — the
        # pre-P16 fallback re-read() the already-consumed stream, got b""
        # back, and a non-UTF-8 statement silently imported 0 rows with a
        # success-shaped response.
        raw_bytes = csv_file.read()

        # P19/X-M2: a size cap BEFORE the decode (the decode doubles the
        # memory) and a row ceiling on the parsed statement — an
        # authenticated CanManageBanking user could otherwise OOM a worker
        # with one oversized upload.
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise ValidationError(
                "Statement file is too large (over 5 MB). Split the export and import it in parts."
            )
        try:
            decoded_file = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                decoded_file = raw_bytes.decode("latin-1")
            except UnicodeDecodeError as e:
                raise ValidationError(f"Could not decode file: {e}") from None

        reader = csv.DictReader(io.StringIO(decoded_file))

        row_count = sum(1 for _ in reader)
        if row_count > 10_000:
            raise ValidationError(
                f"Statement has too many rows ({row_count}; the ceiling is "
                "10,000). Split the export and import it in parts."
            )
        # Rewind for the real pass.
        reader = csv.DictReader(io.StringIO(decoded_file))

        for row_num, row in enumerate(reader, start=2):
            try:
                # Normalize keys to lowercase for easier lookup
                row_lower = {k.lower().strip(): v for k, v in row.items() if k}

                transaction_date = row_lower.get("transaction_date") or row_lower.get("date")
                if not transaction_date:
                    errors.append(f"Row {row_num}: Missing transaction_date")
                    skipped += 1
                    continue

                amount_str = row_lower.get("amount") or row_lower.get("txn_amount")
                if not amount_str:
                    errors.append(f"Row {row_num}: Missing amount")
                    skipped += 1
                    continue

                description = row_lower.get("description") or row_lower.get("narration") or ""
                if not description:
                    errors.append(f"Row {row_num}: Missing description")
                    skipped += 1
                    continue

                try:
                    from datetime import datetime as dt

                    transaction_date_parsed = dt.strptime(
                        transaction_date.strip(), "%Y-%m-%d"
                    ).date()
                except ValueError:
                    try:
                        transaction_date_parsed = dt.strptime(
                            transaction_date.strip(), "%d/%m/%Y"
                        ).date()
                    except ValueError:
                        errors.append(f"Row {row_num}: Invalid date format '{transaction_date}'")
                        skipped += 1
                        continue

                try:
                    amount = money(amount_str.replace(",", "").strip())
                except ValueError:
                    errors.append(f"Row {row_num}: Invalid amount '{amount_str}'")
                    skipped += 1
                    continue

                # P20/BE-H2: money() has no magnitude bound while
                # banking.bank_transaction.amount is NUMERIC(19,4) (15
                # integer digits) — an oversized CSV amount raised DataError
                # at INSERT and poisoned the whole import transaction
                # (untyped 500, the per-row errors[] contract never
                # delivered). Refuse it as a typed row error instead.
                if abs(amount) >= Decimal("1E15"):
                    errors.append(
                        f"Row {row_num}: Amount out of range '{amount_str}' "
                        "(the maximum is 999,999,999,999,999.9999)"
                    )
                    skipped += 1
                    continue

                reference = row_lower.get("reference", "").strip()
                external_id = (
                    row_lower.get("external_id")
                    or row_lower.get("txn_id")
                    or row_lower.get("reference_number")
                    or ""
                )

                # P264/A09+N-04 (the PR-2 RUNG-3 design): the bank's
                # own external identifier is the STRONGEST identity and
                # was previously collected, stored, and then IGNORED by
                # the dedupe filter. Identity precedence:
                # external_id > reference > description — two separate
                # namespaces, never COALESCE'd into one expression (a
                # bank reference must not collide with another bank's
                # external identifier). The v1.2.88 rung's two partial
                # unique indexes (org_id included) backstop the races
                # the filter cannot see.
                from django.db.models import Q

                base_ident: dict[str, object] = {
                    "org_id": org_id,
                    "bank_account": bank_account,
                    "transaction_date": transaction_date_parsed,
                    "amount": amount,
                }
                ext = (external_id or "").strip()[:100]
                ref = (reference or "").strip()[:100]
                ident_q: Q
                if ext:
                    ident_q = Q(external_id=ext)
                elif ref:
                    ident_q = Q(reference=ref)
                else:
                    ident_q = Q(description=description[:500])
                existing = BankTransaction.objects.filter(
                    ident_q, **base_ident
                ).first()

                if existing:
                    duplicates.append(
                        f"Row {row_num}: duplicate of transaction {existing.id} "
                        f"({transaction_date} {amount} "
                        f"{reference or description[:30]})"
                    )
                    skipped += 1
                    continue

                value_date = None
                value_date_str = row_lower.get("value_date")
                if value_date_str:
                    # P32/BE-P32-H1: the best-effort parse (the column is
                    # optional in bank exports; the None default stands).
                    with suppress(ValueError):
                        value_date = dt.strptime(value_date_str.strip(), "%Y-%m-%d").date()

                running_balance = None
                running_balance_str = row_lower.get("running_balance") or row_lower.get("balance")
                if running_balance_str:
                    with suppress(ValueError):
                        running_balance = money(running_balance_str.replace(",", "").strip())

                # P20/BE-H2: the per-row savepoint — a DB-level row error
                # (the exact class the P19/BE-M4 fix closed for
                # create_return_periods) must land in errors[], never
                # abort the statement's transaction and 500 the import.
                # P264/A09: the rung's identity indexes adjudicate the
                # TOCTOU races the filter cannot see — the IntegrityError
                # they raise lands in duplicates[] (the reported-duplicate
                # contract), never in the generic errors[] and never as
                # an aborted file.
                try:
                    with transaction.atomic():
                        BankTransaction.objects.create(
                            org_id=org_id,
                            bank_account=bank_account,
                            transaction_date=transaction_date_parsed,
                            value_date=value_date,
                            description=description[:500],
                            reference=reference[:100],
                            amount=amount,
                            running_balance=running_balance,
                            is_reconciled=False,
                            import_batch_id=batch_id,
                            import_source="CSV",
                            external_id=external_id[:100],
                        )
                    imported += 1
                except IntegrityError as exc:
                    diag = getattr(getattr(exc, "__cause__", None), "diag", None)
                    constraint = getattr(diag, "constraint_name", "") or ""
                    if constraint in {
                        "uq_bank_txn_external_identity",
                        "uq_bank_txn_reference_identity",
                    }:
                        duplicates.append(
                            f"Row {row_num}: duplicate import identity "
                            f"({transaction_date} {amount} {ext or ref or description[:30]})"
                        )
                        skipped += 1
                    else:
                        errors.append(f"Row {row_num}: {exc}")
                        skipped += 1
                except Exception as e:  # noqa: BLE001 — a per-row failure is SKIPPED with its error string (the import contract: one bad row never aborts the file)
                    errors.append(f"Row {row_num}: {str(e)}")
                    skipped += 1

            except Exception as e:  # noqa: BLE001 — the row-level parse guards land here (the savepoint above handles the DB-level class); a bad row is skipped, the file continues
                # The row-level parse guards land here (the savepoint above
                # handles the DB-level class).
                errors.append(f"Row {row_num}: {str(e)}")
                skipped += 1

        # The batch id is a virtual identifier — the org is derived from
        # the bank account the import targeted (the org_source anchor: a
        # LIVE whitelisted row whose own org is the ground truth).
        AuditEventLog.emit(
            user_id=user_id,
            action="IMPORT",
            entity_schema="banking",
            entity_table="bank_transaction",
            entity_id=batch_id,
            org_source_schema="banking",
            org_source_table="bank_account",
            org_source_id=bank_account.id,
            new_data={
                "bank_account_id": str(bank_account_id),
                "imported": imported,
                "skipped": skipped,
                "import_source": "CSV",
            },
        )

        return {
            "imported": imported,
            "skipped": skipped,
            "duplicates": duplicates[:20],
            "errors": errors[:20],
            "batch_id": str(batch_id),
        }

    @staticmethod
    @transaction.atomic()
    def reconcile(
        org_id: UUID,
        transaction_id: UUID,
        payment_id: UUID,
        user_id: UUID | None = None,
    ) -> BankTransaction:
        """
        Reconcile a bank transaction to a payment.

        Args:
            org_id: Organisation UUID
            transaction_id: BankTransaction UUID
            payment_id: Payment UUID
            user_id: Reconciling user ID

        Returns:
            Updated BankTransaction instance

        Raises:
            ValidationError: If validation fails
        """
        # P17/BE-M5: lock BOTH rows — a concurrent double-reconcile of the
        # same transaction and the payment-side double-match (payment P
        # already matched to transaction A) are both TOCTOUs on plain
        # reads. The payment-side check is NEW: the write path trusted
        # the caller (suggest_matches filtered candidates, nothing
        # guarded the write), so P could be matched to A AND B — the
        # bank rec double-counts it.
        # P30/BE-M2: select_related("bank_account") — the response
        # serializer walks bank_account.account_name; the row rides the
        # locked fetch (one JOIN, never a separate walk). The FOR UPDATE
        # extends to the joined bank_account row: a reference row no
        # sibling path locks after transactions (concurrent reconciles
        # on the same account acquire it first, consistently).
        try:
            transaction_obj = (
                BankTransaction.objects.select_for_update()
                .select_related("bank_account")
                .get(id=transaction_id, org_id=org_id)
            )
        except BankTransaction.DoesNotExist as exc:
            raise ResourceNotFound(f"Bank transaction {transaction_id} not found") from exc

        if transaction_obj.is_reconciled:
            raise ValidationError("Transaction is already reconciled.")

        try:
            payment = Payment.objects.select_for_update().get(id=payment_id, org_id=org_id)
        except Payment.DoesNotExist as exc:
            raise ResourceNotFound(f"Payment {payment_id} not found") from exc

        if payment.is_voided:
            raise ValidationError("Cannot reconcile to a voided payment.")

        if payment.is_reconciled and transaction_obj.matched_payment_id != payment.id:
            raise ValidationError(
                f"Payment {payment.payment_number} is already matched to another bank transaction."
            )

        if payment.bank_account_id != transaction_obj.bank_account_id:
            raise ValidationError("Payment bank account does not match transaction bank account.")

        # P264/A08 (the PR-2 Blocker): matching tolerance belongs to
        # suggest_matches() ONLY. Marking both rows reconciled with an
        # unexplained residual leaves the bank ledger and the bank
        # statement differing by that residual — the reconciliation
        # itself no longer ties out. A fixed absolute S$1.00 is also
        # scale-blind (50% of a S$2 payment) and currency-blind (JPY
        # has 0 decimals). Variances require an explicit, audited
        # adjustment posting (the workflow is REGISTERED — inventing
        # a bank-charges account code without CA sign-off would be
        # worse than the defect).
        if transaction_obj.amount != payment.amount:
            raise ValidationError(
                f"Amount mismatch: Transaction ({transaction_obj.amount}) vs "
                f"Payment ({payment.amount}). Automatic reconciliation requires "
                "an exact match. Use suggest_matches() for tolerant candidates "
                "and post an explicit adjustment for bank charges, rounding or "
                "FX differences."
            )

        transaction_obj.is_reconciled = True
        transaction_obj.reconciled_at = timezone.now()
        transaction_obj.matched_payment = payment
        transaction_obj.save()

        payment.is_reconciled = True
        payment.save()

        AuditEventLog.emit(
            user_id=user_id,
            action="RECONCILE",
            entity_schema="banking",
            entity_table="bank_transaction",
            entity_id=transaction_obj.id,
            old_data={"is_reconciled": False},
            new_data={
                "is_reconciled": True,
                "payment_id": str(payment_id),
                "payment_number": payment.payment_number,
            },
        )

        return transaction_obj

    @staticmethod
    @transaction.atomic()
    def unreconcile(
        org_id: UUID,
        transaction_id: UUID,
        user_id: UUID | None = None,
    ) -> BankTransaction:
        """
        Remove reconciliation from a bank transaction.

        Args:
            org_id: Organisation UUID
            transaction_id: BankTransaction UUID
            user_id: User ID

        Returns:
            Updated BankTransaction instance
        """
        # P18/BE-M2: lock the transaction then the matched payment (the
        # same order reconcile() takes) — the pre-P18 shape read the txn,
        # flipped flags, and bulk-updated the payment with no locks, so a
        # concurrent reconcile() could re-set is_reconciled=True between
        # the read and the bulk update, leaving the flags contradictory.
        # P30/BE-M2: select_related("bank_account") — the response
        # serializer walks bank_account.account_name; the row rides the
        # locked fetch (the same contract reconcile() carries).
        transaction_obj = (
            BankTransaction.objects.select_for_update()
            .select_related("bank_account")
            .filter(org_id=org_id, id=transaction_id)
            .first()
        )
        if transaction_obj is None:
            raise ResourceNotFound(f"Bank transaction {transaction_id} not found")

        if not transaction_obj.is_reconciled:
            raise ValidationError("Transaction is not reconciled.")

        old_payment_id = transaction_obj.matched_payment_id

        matched_payment = None
        if old_payment_id:
            # P20/BE-L3: the org filter every sibling lock carries — a
            # NULL-context read must not lock a cross-org payment row
            # (defense-in-depth consistency).
            matched_payment = Payment.objects.select_for_update().get(
                id=old_payment_id, org_id=org_id
            )

        transaction_obj.is_reconciled = False
        transaction_obj.reconciled_at = None
        transaction_obj.matched_payment = None
        transaction_obj.save()

        if matched_payment:
            matched_payment.is_reconciled = False
            matched_payment.save(update_fields=["is_reconciled"])

        AuditEventLog.emit(
            user_id=user_id,
            action="DELETE",
            entity_schema="banking",
            entity_table="bank_transaction",
            entity_id=transaction_obj.id,
            old_data={"is_reconciled": True, "payment_id": str(old_payment_id)},
            new_data={"is_reconciled": False},
        )

        return transaction_obj

    @staticmethod
    def suggest_matches(
        org_id: UUID,
        transaction_id: UUID,
        tolerance: Decimal = Decimal("1.00"),
    ) -> list[dict[str, Any]]:
        """
        Suggest payment matches for a bank transaction.

        Args:
            org_id: Organisation UUID
            transaction_id: BankTransaction UUID
            tolerance: Amount tolerance for matching

        Returns:
            List of suggested payment matches with scores
        """
        transaction_obj = ReconciliationService.get_transaction(org_id, transaction_id)

        if transaction_obj.is_reconciled:
            return []

        candidates = Payment.objects.filter(
            org_id=org_id,
            bank_account_id=transaction_obj.bank_account_id,
            is_voided=False,
            is_reconciled=False,
        ).select_related("contact")  # P19/BE-L5: the per-row payment.contact.name read was an N+1

        suggestions: list[dict[str, Any]] = []
        for payment in candidates:
            amount_diff = abs(transaction_obj.amount - payment.amount)

            if amount_diff <= tolerance:
                suggestions.append(
                    {
                        "payment_id": str(payment.id),
                        "payment_number": payment.payment_number,
                        "payment_date": payment.payment_date.isoformat(),
                        "amount": str(payment.amount),
                        "contact": payment.contact.name if payment.contact else None,
                        "amount_difference": str(amount_diff),
                        "score": 100 - int(amount_diff * 10),
                    }
                )

        suggestions.sort(key=lambda x: x["score"], reverse=True)

        return suggestions[:10]
