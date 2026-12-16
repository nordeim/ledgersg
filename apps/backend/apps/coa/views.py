"""
Chart of Accounts views for LedgerSG.

Account CRUD, hierarchy, balance retrieval, trial balance.
"""

from uuid import UUID

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import Account
from apps.core.permissions import CanViewReports, IsOrgMember
from common.views import wrap_response

from .serializers import (
    AccountCreateSerializer,
    AccountDetailSerializer,
    AccountListSerializer,
    AccountUpdateSerializer,
)
from .services import AccountService


class AccountListCreateView(APIView):
    """
    GET: List accounts with filters
    POST: Create new custom account
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List accounts with optional filters."""
        # Parse query parameters
        account_type = request.query_params.get("account_type")
        is_active = request.query_params.get("is_active")
        is_system = request.query_params.get("is_system")
        is_bank = request.query_params.get("is_bank")
        parent_id = request.query_params.get("parent_id")
        code = request.query_params.get("code")
        search = request.query_params.get("search")
        order_by = request.query_params.get("order_by", "code")
        include_balance = request.query_params.get("include_balance", "false").lower() == "true"

        # P162 (the typing slice): the parsed forms get their OWN names —
        # a re-binding across a type change (str|None -> bool/UUID) is
        # the assignment error; the parsed variable carries its own type.
        is_active_parsed: bool | None = (
            is_active.lower() == "true" if is_active is not None else None
        )
        is_system_parsed: bool | None = (
            is_system.lower() == "true" if is_system is not None else None
        )
        is_bank_parsed: bool | None = (
            is_bank.lower() == "true" if is_bank is not None else None
        )
        parent_id_parsed: UUID | None = None
        if parent_id:
            try:
                parent_id_parsed = UUID(parent_id)
            except ValueError:
                parent_id_parsed = None

        # Get accounts
        accounts = AccountService.list_accounts(
            org_id=UUID(str(org_id)),
            account_type=account_type,
            is_active=is_active_parsed,
            is_system=is_system_parsed,
            is_bank=is_bank_parsed,
            parent_id=parent_id_parsed,
            code=code,
            search=search,
            order_by=order_by,
        )

        # P113: the has_children annotation is applied inside
        # AccountService.list_accounts (the correlated EXISTS folds the
        # per-row probe into the one list query).
        serializer = AccountListSerializer(
            accounts, many=True, context={"include_balance": include_balance}
        )

        return Response({"results": serializer.data, "count": len(serializer.data)})

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create new custom account."""
        # Check permission
        self._check_permission(request, "can_manage_coa")

        serializer = AccountCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create account
        account = AccountService.create_account(
            org_id=UUID(str(org_id)), **serializer.validated_data
        )

        return Response(AccountDetailSerializer(account).data, status=status.HTTP_201_CREATED)

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class AccountDetailView(APIView):
    """
    GET: Get account details with balance
    PATCH: Update account
    DELETE: Archive account
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, account_id: str) -> Response:
        """Get account details."""

        account = AccountService.get_account(UUID(str(org_id)), UUID(str(account_id)))
        serializer = AccountDetailSerializer(account)
        return Response(serializer.data)

    @wrap_response
    def patch(self, request: Request, org_id: str, account_id: str) -> Response:
        """Update account."""
        # Check permission
        self._check_permission(request, "can_manage_coa")

        serializer = AccountUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        account = AccountService.update_account(
            org_id=UUID(str(org_id)),
            account_id=UUID(str(account_id)),
            **serializer.validated_data
        )

        return Response(AccountDetailSerializer(account).data)

    @wrap_response
    def delete(self, request: Request, org_id: str, account_id: str) -> Response:
        """Archive (soft delete) account."""
        # Check permission
        self._check_permission(request, "can_manage_coa")

        account = AccountService.archive_account(UUID(str(org_id)), UUID(str(account_id)))

        return Response(
            {
                "message": "Account archived successfully",
                "account": AccountDetailSerializer(account).data,
            },
            status=status.HTTP_200_OK,
        )

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class AccountBalanceView(APIView):
    """
    GET: Get account balance
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: str, account_id: str) -> Response:
        """Get account balance."""

        balance = AccountService.get_account_balance(UUID(str(org_id)), UUID(str(account_id)))
        account = AccountService.get_account(UUID(str(org_id)), UUID(str(account_id)))

        return Response(
            {
                "account_id": account_id,
                "account_code": account.code,
                "account_name": account.name,
                "balance": str(balance),
                # P33/BE-P33-M2: the account's own currency — the balance is
                # the account's balance; the model has carried the field all
                # along (this retired the literal "TODO: Get from org
                # settings" the hardcode hid behind).
                "currency": account.currency,
            }
        )


class AccountHierarchyView(APIView):
    """
    GET: Get account hierarchy tree
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get account hierarchy."""
        account_type = request.query_params.get("account_type")

        hierarchy = AccountService.get_account_hierarchy(
            UUID(str(org_id)), account_type=account_type
        )

        return Response({"results": hierarchy, "count": len(hierarchy)})


class AccountTypesView(APIView):
    """
    GET: List all valid account types
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @wrap_response
    def get(self, request: Request, **kwargs: object) -> Response:
        """Get all account types."""
        types = AccountService.get_account_types()

        data = [
            {
                "key": key,
                "name": info["name"],
                "code_prefix": info["code_prefix"],
                "category": info["category"],
            }
            for key, info in types.items()
        ]

        return Response({"results": data, "count": len(data)})


class TrialBalanceView(APIView):
    """
    GET: Get trial balance
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get trial balance."""
        from common.query_params import parse_uuid_param

        fiscal_year_id_str = request.query_params.get("fiscal_year_id")
        # P162 (the typing slice): the parsed form gets its OWN name (the
        # str|None -> UUID re-binding is the assignment error)
        fiscal_year_id: UUID | None = None
        if fiscal_year_id_str:
            # P7/F-11: garbage query params are a 400, not an unhandled 500.
            fiscal_year_id = parse_uuid_param(fiscal_year_id_str, "fiscal_year_id")

        trial_balance = AccountService.get_trial_balance(
            UUID(str(org_id)), fiscal_year_id=fiscal_year_id
        )

        # Calculate totals
        total_debit = sum(row["total_debit"] for row in trial_balance)
        total_credit = sum(row["total_credit"] for row in trial_balance)

        return Response(
            {
                "results": trial_balance,
                "count": len(trial_balance),
                "totals": {
                    "debit": str(total_debit),
                    "credit": str(total_credit),
                    "balanced": abs(total_debit - total_credit) < 0.0001,
                },
            }
        )


class AccountSearchView(APIView):
    """
    GET: Search accounts

    Quick search endpoint for autocomplete/typeahead.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Search accounts."""
        query = request.query_params.get("q", "").strip()
        account_type = request.query_params.get("account_type")
        from common.query_params import parse_int_param

        # P7/F-11 + P8/G-2: garbage or negative limits are a 400 (a negative
        # slice bound is an AssertionError 500 inside Django's queryset).
        limit = parse_int_param(request.query_params.get("limit", "10"), "limit", min_value=1)

        if not query:
            return Response({"results": [], "count": 0})

        # Search in code and name
        accounts = Account.objects.filter(org_id=UUID(str(org_id)), is_active=True)

        if account_type:
            accounts = accounts.filter(account_type=account_type)

        accounts = accounts.filter(
            models.Q(code__icontains=query) | models.Q(name__icontains=query)
        )[:limit]

        serializer = AccountListSerializer(accounts, many=True)

        return Response({"results": serializer.data, "count": len(serializer.data)})


# Import at end to avoid circular imports
from django.db import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    models,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)
