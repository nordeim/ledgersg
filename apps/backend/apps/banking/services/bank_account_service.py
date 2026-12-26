"""
BankAccount Service for LedgerSG Banking Module.

Business logic for bank account CRUD operations.
SEC-001 Remediation: All operations validated and logged.
"""

from decimal import Decimal
from typing import Any
from uuid import UUID

from django.db import transaction

from apps.core.models import Account, AuditEventLog, BankAccount
from common.decimal_utils import money
from common.exceptions import DuplicateResource, ResourceNotFound, ValidationError


class BankAccountService:
    """Service class for bank account operations."""

    @staticmethod
    @transaction.atomic()
    def create(
        org_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
    ) -> BankAccount:
        """
        Create a new bank account with GL linkage.

        Args:
            org_id: Organisation UUID
            data: Validated serializer data
            user_id: Creating user ID (for audit)

        Returns:
            Created BankAccount instance

        Raises:
            ValidationError: If validation fails
            DuplicateResource: If account_number already exists
        """
        existing = BankAccount.objects.filter(
            org_id=org_id,
            account_number=data["account_number"],
        ).first()

        if existing:
            raise DuplicateResource(
                f"Bank account with number '{data['account_number']}' already exists."
            )

        gl_account_id = data.get("gl_account")
        if gl_account_id:
            try:
                gl_account = Account.objects.get(id=gl_account_id.id, org_id=org_id)
            except Account.DoesNotExist as exc:
                raise ValidationError("GL account not found in this organisation.") from exc
        else:
            # P7/F-5: the schema (bank_account.gl_account_id UUID NOT NULL) and
            # the API serializer both require a GL account — the service is
            # the third seam (CLI/direct callers) and must fail closed with a
            # clean ValidationError instead of surfacing the database's raw
            # IntegrityError as a 500.
            raise ValidationError(
                "A GL account is required for every bank account "
                "(payments post to it in the general ledger)."
            )

        if data.get("is_default"):
            BankAccount.objects.filter(org_id=org_id, is_default=True).update(is_default=False)

        # P170: the paynow pair is OPTIONAL — null is the correct wire
        # value for "no PayNow" (the DB columns are nullable, asserted
        # by test_bank_account_p9; "" would violate the CHECK). The
        # None-typed locals carry the claim; the value is VERBATIM.
        paynow_type: str | None = data.get("paynow_type") or None
        paynow_id: str | None = data.get("paynow_id") or None

        bank_account = BankAccount.objects.create(
            org_id=org_id,
            account_name=data["account_name"],
            bank_name=data["bank_name"],
            account_number=data["account_number"],
            bank_code=data.get("bank_code", ""),
            branch_code=data.get("branch_code", ""),
            currency=data.get("currency", "SGD"),
            gl_account=gl_account,
            paynow_type=paynow_type,
            paynow_id=paynow_id,
            is_default=data.get("is_default", False),
            is_active=True,
            opening_balance=money(data.get("opening_balance", 0)),
            opening_balance_date=data.get("opening_balance_date"),
        )

        AuditEventLog.emit(
            user_id=user_id,
            action="CREATE",
            entity_schema="banking",
            entity_table="bank_account",
            entity_id=bank_account.id,
            new_data={
                "account_name": bank_account.account_name,
                "account_number": bank_account.account_number,
                "bank_name": bank_account.bank_name,
                "currency": bank_account.currency,
            },
        )

        return bank_account

    @staticmethod
    def list(
        org_id: UUID,
        is_active: bool | None = None,
        currency: str | None = None,
        search: str | None = None,
    ) -> list[BankAccount]:
        """
        List bank accounts for an organisation.

        Args:
            org_id: Organisation UUID
            is_active: Filter by active status
            currency: Filter by currency
            search: Search in account_name, bank_name, account_number

        Returns:
            List of BankAccount instances
        """
        queryset = BankAccount.objects.filter(org_id=org_id)

        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        if currency:
            queryset = queryset.filter(currency=currency.upper())

        if search:
            from django.db.models import Q

            queryset = queryset.filter(
                Q(account_name__icontains=search)
                | Q(bank_name__icontains=search)
                | Q(account_number__icontains=search)
            )

        # P310/D1 (the N+1 closure, budget-neutral shape): the page's
        # live balances ride the ONE list query as an annotate — the
        # serializer reads the annotated attr, the per-account
        # AccountService.get_account_balance stays the detail-path
        # fallback. The account implies its org (the app's own
        # invariant — an account belongs to one org), so the line sums
        # through the account need no entry-side org re-scope.
        from django.db.models import Sum, Value
        from django.db.models.functions import Coalesce

        queryset = queryset.annotate(
            # Coalesce: a no-lines account carries 0.0000 (never NULL —
            # NULL would send the serializer down the per-account
            # fallback and re-open the N+1)
            _gl_balance=Coalesce(
                Sum("gl_account__journalline__base_debit")
                - Sum("gl_account__journalline__base_credit"),
                Value(Decimal("0.0000")),
            ),
        )

        return list(queryset.order_by("-is_default", "account_name"))

    @staticmethod
    def get(org_id: UUID, account_id: UUID) -> BankAccount:
        """
        Get a single bank account.

        Args:
            org_id: Organisation UUID
            account_id: Bank Account UUID

        Returns:
            BankAccount instance

        Raises:
            ResourceNotFound: If not found
        """
        try:
            return BankAccount.objects.get(id=account_id, org_id=org_id)
        except BankAccount.DoesNotExist as exc:
            raise ResourceNotFound(f"Bank account {account_id} not found") from exc

    @staticmethod
    def _get_locked(org_id: UUID, account_id: UUID) -> BankAccount:
        """P21/BE-M1: the locked read for mutation paths — the update/
        deactivate/set_default services previously raced concurrent
        writers with unlocked reads + full-row saves (last-write-wins
        clobbers, the duplicate-default TOCTOU)."""
        try:
            return BankAccount.objects.select_for_update().get(id=account_id, org_id=org_id)
        except BankAccount.DoesNotExist as exc:
            raise ResourceNotFound(f"Bank account {account_id} not found") from exc

    @staticmethod
    @transaction.atomic()
    def update(
        org_id: UUID,
        account_id: UUID,
        data: dict[str, Any],
        user_id: UUID | None = None,
    ) -> BankAccount:
        """
        Update a bank account.

        Args:
            org_id: Organisation UUID
            account_id: Bank Account UUID
            data: Validated serializer data
            user_id: Updating user ID

        Returns:
            Updated BankAccount instance

        Raises:
            ResourceNotFound: If not found
            ValidationError: If validation fails
        """
        bank_account = BankAccountService._get_locked(org_id, account_id)

        old_data = {
            "account_name": bank_account.account_name,
            "bank_name": bank_account.bank_name,
            "is_default": bank_account.is_default,
            "is_active": bank_account.is_active,
        }

        if data.get("is_default") and not bank_account.is_default:
            BankAccount.objects.filter(org_id=org_id, is_default=True).update(is_default=False)

        allowed_fields = [
            "account_name",
            "bank_name",
            "bank_code",
            "branch_code",
            "paynow_type",
            "paynow_id",
            "is_default",
            "is_active",
            "opening_balance",
            "opening_balance_date",
        ]

        for field in allowed_fields:
            if field in data:
                setattr(bank_account, field, data[field])

        # P21/BE-M1: scoped write — the full-row save clobbered
        # concurrently-committed fields the caller never sent.
        changed_fields = [field for field in allowed_fields if field in data]
        if changed_fields:
            bank_account.save(update_fields=changed_fields)

        AuditEventLog.emit(
            user_id=user_id,
            action="UPDATE",
            entity_schema="banking",
            entity_table="bank_account",
            entity_id=bank_account.id,
            old_data=old_data,
            new_data={
                "account_name": bank_account.account_name,
                "bank_name": bank_account.bank_name,
                "is_default": bank_account.is_default,
                "is_active": bank_account.is_active,
            },
        )

        return bank_account

    @staticmethod
    @transaction.atomic()
    def deactivate(
        org_id: UUID,
        account_id: UUID,
        user_id: UUID | None = None,
    ) -> BankAccount:
        """
        Deactivate a bank account (soft delete).

        Args:
            org_id: Organisation UUID
            account_id: Bank Account UUID
            user_id: Deactivating user ID

        Returns:
            Deactivated BankAccount instance

        Raises:
            ResourceNotFound: If not found
            ValidationError: If account is the only active one
        """
        bank_account = BankAccountService._get_locked(org_id, account_id)

        active_count = BankAccount.objects.filter(org_id=org_id, is_active=True).count()
        if active_count == 1 and bank_account.is_active:
            raise ValidationError(
                "Cannot deactivate the only active bank account. "
                "Please create another bank account first."
            )

        old_is_default = bank_account.is_default
        bank_account.is_active = False
        bank_account.is_default = False
        # P21/BE-M1: scoped write under the row lock.
        bank_account.save(update_fields=["is_active", "is_default"])

        AuditEventLog.emit(
            user_id=user_id,
            action="UPDATE",
            entity_schema="banking",
            entity_table="bank_account",
            entity_id=bank_account.id,
            # P21: the old_data snapshot previously read the ALREADY-MUTATED
            # is_default (False) — record the pre-mutation value captured
            # before the write.
            old_data={"is_active": True, "is_default": old_is_default},
            new_data={"is_active": False, "is_default": False},
        )

        return bank_account

    @staticmethod
    @transaction.atomic()
    def set_default(
        org_id: UUID,
        account_id: UUID,
        user_id: UUID | None = None,
    ) -> BankAccount:
        """
        Set a bank account as the default.

        Args:
            org_id: Organisation UUID
            account_id: Bank Account UUID
            user_id: User ID

        Returns:
            Updated BankAccount instance
        """
        bank_account = BankAccountService._get_locked(org_id, account_id)

        if not bank_account.is_active:
            raise ValidationError("Cannot set inactive bank account as default.")

        # P21/BE-M1: the one-default invariant is org-wide — lock the
        # org's account set (sorted, the create_entry pattern) so two
        # concurrent set_default calls serialize instead of leaving
        # two defaults behind unlocked interleavings.
        list(
            BankAccount.objects.filter(org_id=org_id)
            .select_for_update()
            .order_by("id")
            .values_list("id", flat=True)
        )

        BankAccount.objects.filter(org_id=org_id, is_default=True).update(is_default=False)

        bank_account.is_default = True
        # P21/BE-M1: scoped write — the full-row save clobbered
        # concurrently-committed opening_balance edits.
        bank_account.save(update_fields=["is_default"])

        AuditEventLog.emit(
            user_id=user_id,
            action="UPDATE",
            entity_schema="banking",
            entity_table="bank_account",
            entity_id=bank_account.id,
            old_data={"is_default": False},
            new_data={"is_default": True},
        )

        return bank_account
