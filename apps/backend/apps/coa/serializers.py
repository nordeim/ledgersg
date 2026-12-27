"""
Chart of Accounts serializers for LedgerSG.

Serializers for Account model and related operations.
"""

from typing import Any

from rest_framework import serializers

from apps.core.models import Account


class AccountListSerializer(serializers.ModelSerializer[Account]):
    """Lightweight serializer for account list views."""

    balance = serializers.SerializerMethodField()
    has_children = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = [
            "id",
            "code",
            "name",
            "account_type",
            "is_system",
            "is_active",
            "is_bank",
            "parent_id",
            "has_children",
            "balance",
        ]
        read_only_fields = ["id", "is_system"]

    def get_balance(self, obj: Account) -> str | None:
        """Get account balance if requested via context."""
        if self.context.get("include_balance"):
            # Import here to avoid circular import
            from .services import AccountService

            balance = AccountService.get_account_balance(obj.org_id, obj.id)
            return str(balance)
        return None

    def get_has_children(self, obj: Account) -> bool:
        """Check if account has children.

        P113 (the query-budget ratchet's maiden find): the list path
        annotates ``has_children`` on the queryset (a correlated EXISTS
        folded into the list query — no per-row probes). This method
        runs only for callers that did NOT annotate (the detail path,
        ad-hoc serializer use) and keeps its per-row probe semantics.
        """
        annotated = getattr(obj, "has_children", None)
        if annotated is not None:
            return bool(annotated)
        return Account.objects.filter(parent=obj).exists()


class AccountDetailSerializer(serializers.ModelSerializer[Account]):
    """Detailed serializer for account views."""

    balance = serializers.SerializerMethodField()
    parent = AccountListSerializer(read_only=True)
    children = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = [
            "id",
            "code",
            "name",
            "account_type",
            "description",
            "parent",
            "parent_id",
            "children",
            "tax_code_default",
            "is_bank",
            "is_system",
            "is_active",
            "created_at",
            "updated_at",
            "balance",
        ]
        read_only_fields = ["id", "is_system", "created_at", "updated_at", "balance"]

    def get_balance(self, obj: Account) -> str:
        """Get account balance."""
        from .services import AccountService

        balance = AccountService.get_account_balance(obj.org_id, obj.id)
        return str(balance)

    def get_children(self, obj: Account) -> list[dict[str, Any]]:
        """Get child accounts."""
        children = Account.objects.filter(parent=obj, is_active=True)
        # P170: many=True .data is the ReturnList-of-dicts surface —
        # the honest list claim, the value unchanged.
        data: list[dict[str, Any]] = list(
            AccountListSerializer(children, many=True, context=self.context).data
        )
        return data


class AccountCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating a new account."""

    code = serializers.CharField(max_length=10)
    name = serializers.CharField(max_length=255)
    account_type = serializers.CharField(max_length=50)
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    parent_id = serializers.UUIDField(required=False, allow_null=True)
    gst_tax_code_id = serializers.UUIDField(required=False, allow_null=True)
    bank_account_id = serializers.UUIDField(required=False, allow_null=True)
    is_bank = serializers.BooleanField(default=False)

    def validate_code(self, value: str) -> str:
        """Validate account code format."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Account code is required.")
        if len(value) < 4:
            raise serializers.ValidationError("Account code must be at least 4 characters.")
        if not (value.isascii() and value.isdigit()):
            raise serializers.ValidationError("Account code must be numeric.")
        return value

    def validate_name(self, value: str) -> str:
        """Validate account name."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Account name is required.")
        if len(value) < 2:
            raise serializers.ValidationError("Account name must be at least 2 characters.")
        return value

    def validate_account_type(self, value: str) -> str:
        """Validate account type."""
        from .services import ACCOUNT_TYPE_GROUPS

        if value not in ACCOUNT_TYPE_GROUPS:
            valid_types = ", ".join(ACCOUNT_TYPE_GROUPS.keys())
            raise serializers.ValidationError(f"Invalid account type. Valid types: {valid_types}")
        return value


class AccountUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for updating an account."""

    name = serializers.CharField(max_length=255, required=False)
    code = serializers.CharField(max_length=10, required=False)
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    gst_tax_code_id = serializers.UUIDField(required=False, allow_null=True)
    is_bank = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)

    def validate_name(self, value: str) -> str:
        """Validate account name."""
        if value:
            value = value.strip()
            if len(value) < 2:
                raise serializers.ValidationError("Account name must be at least 2 characters.")
        return value

    def validate_code(self, value: str) -> str:
        """Validate account code format."""
        if value:
            value = value.strip()
            if not (value.isascii() and value.isdigit()):
                raise serializers.ValidationError("Account code must be numeric.")
        return value
