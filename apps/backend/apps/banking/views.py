"""
Banking views for LedgerSG.

SEC-001 Remediation: All stubs replaced with validated implementations.
Bank accounts, payments, and reconciliation API.
"""

from uuid import UUID

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.banking.serializers import (
    BankAccountCreateSerializer,
    BankAccountSerializer,
    BankAccountUpdateSerializer,
    BankTransactionImportSerializer,
    BankTransactionReconcileSerializer,
    BankTransactionSerializer,
    BulkAllocationSerializer,
    PaymentAllocationSerializer,
    PaymentMakeSerializer,
    PaymentReceiveSerializer,
    PaymentSerializer,
    PaymentVoidSerializer,
)
from apps.banking.services import BankAccountService, PaymentService, ReconciliationService
from apps.core.authentication import CORSJWTAuthentication
from apps.core.permissions import CanManageBanking, IsOrgMember
from apps.core.services import mfa_service
from common.exceptions import PermissionDenied
from common.exceptions import ValidationError as AppValidationError
from common.views import wrap_response


class BankAccountListView(APIView):
    """
    GET: List bank accounts.
    POST: Create bank account.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List bank accounts for the organisation."""
        is_active = request.query_params.get("is_active")
        currency = request.query_params.get("currency")
        search = request.query_params.get("search")

        is_active_bool = None
        if is_active is not None:
            is_active_bool = is_active.lower() in ("true", "1", "yes")

        accounts = BankAccountService.list(
            org_id=UUID(str(org_id)),
            is_active=is_active_bool,
            currency=currency,
            search=search,
        )

        serializer = BankAccountSerializer(accounts, many=True)
        return Response({"results": serializer.data, "count": len(serializer.data)})

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create a new bank account."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage bank accounts.")

        serializer = BankAccountCreateSerializer(
            data=request.data,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        account = BankAccountService.create(
            org_id=UUID(str(org_id)),
            data=serializer.validated_data,
            user_id=request.user.id if request.user else None,
        )

        response_serializer = BankAccountSerializer(account)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class BankAccountDetailView(APIView):
    """
    GET: Get bank account details.
    PATCH: Update bank account.
    DELETE: Deactivate bank account.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, account_id: str) -> Response:
        """Get a single bank account."""
        account = BankAccountService.get(
            org_id=UUID(str(org_id)),
            account_id=UUID(str(account_id)),
        )

        serializer = BankAccountSerializer(account)
        return Response(serializer.data)

    @wrap_response
    def patch(self, request: Request, org_id: str, account_id: str) -> Response:
        """Update a bank account."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage bank accounts.")

        # P10/M-1: the instance must be bound so partial-PATCH semantics
        # hold — the PayNow pair validation reads the persisted values for
        # the fields the request omitted (an unbound serializer saw None).
        # P11/M-2: routed through the service — the raw .get() raised
        # DoesNotExist → 500 on a missing/deactivated account where the
        # GET/DELETE siblings correctly 404 (ResourceNotFound).
        account = BankAccountService.get(org_id=UUID(str(org_id)), account_id=UUID(str(account_id)))

        serializer = BankAccountUpdateSerializer(
            account,
            data=request.data,
            partial=True,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        # P194 (audit 2's M-08): the bank-detail PATCH joins the
        # step-up-gated family — the money-routing detail mutation is a
        # comparably-sensitive operation (a stolen privileged token
        # must not retarget the account name/number/PayNow pair). AFTER
        # the payload's own typed validation, BEFORE the mutation; the
        # three-tier doctrine rides (MFA-enabled actors need the fresh
        # window; the factor-less tiers ride the P150 enrolment
        # doctrine exactly like every standing seam).
        # P194/M-08 + P165: the DRF user union narrowed per the
        # _mfa_caller doctrine — IsOrgMember guarantees a real AppUser
        # past the gate; a misroute refuses fail-closed
        from apps.core.models import AppUser
        from apps.core.services import mfa_service
        from common.exceptions import UnauthorizedOrgAccess

        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        mfa_service.require_step_up(
            caller.id, scope="bank_details", sid=mfa_service.actor_sid(request)
        )

        account = BankAccountService.update(
            org_id=UUID(str(org_id)),
            account_id=UUID(str(account_id)),
            data=serializer.validated_data,
            user_id=request.user.id if request.user else None,
        )

        response_serializer = BankAccountSerializer(account)
        return Response(response_serializer.data)

    @wrap_response
    def delete(self, request: Request, org_id: str, account_id: str) -> Response:
        """Deactivate a bank account (soft delete)."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage bank accounts.")

        account = BankAccountService.deactivate(
            org_id=UUID(str(org_id)),
            account_id=UUID(str(account_id)),
            user_id=request.user.id if request.user else None,
        )

        return Response(
            {
                "message": "Bank account deactivated successfully.",
                "id": str(account.id),
                "is_active": account.is_active,
            }
        )


class PaymentListView(APIView):
    """
    GET: List payments.
    POST: Create payment (deprecated - use /receive/ or /make/).

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List payments for the organisation."""
        payment_type = request.query_params.get("payment_type")
        contact_id = request.query_params.get("contact_id")
        bank_account_id = request.query_params.get("bank_account_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        is_reconciled = request.query_params.get("is_reconciled")
        is_voided = request.query_params.get("is_voided")

        is_reconciled_bool = None
        if is_reconciled is not None:
            is_reconciled_bool = is_reconciled.lower() in ("true", "1", "yes")

        is_voided_bool = None
        if is_voided is not None:
            is_voided_bool = is_voided.lower() in ("true", "1", "yes")

        from common.query_params import parse_date_param, parse_uuid_param

        # P7/F-11 + P8/G-2: garbage query params are a 400, not an unhandled 500
        # (the UUID filters in this same function were left raw by the P7 sweep).
        date_from_parsed = parse_date_param(date_from, "date_from").date() if date_from else None
        date_to_parsed = parse_date_param(date_to, "date_to").date() if date_to else None

        payments = PaymentService.list(
            org_id=UUID(str(org_id)),
            payment_type=payment_type,
            contact_id=parse_uuid_param(contact_id, "contact_id") if contact_id else None,
            bank_account_id=(
                parse_uuid_param(bank_account_id, "bank_account_id") if bank_account_id else None
            ),
            date_from=date_from_parsed,
            date_to=date_to_parsed,
            is_reconciled=is_reconciled_bool,
            is_voided=is_voided_bool,
        )

        # P24/BE-M1: the additive pagination contract.
        # P28/BE-H1: the count is the SQL COUNT(*) — the pre-P28
        # len(payments) materialised the full filtered set per page; the
        # queryset slice below renders SQL LIMIT/OFFSET.
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        serializer = PaymentSerializer(
            payments if limit is None else payments[offset : offset + limit],
            many=True,
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), payments.count())

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """
        Create payment (deprecated).

        Use /payments/receive/ for customer payments.
        Use /payments/make/ for supplier payments.
        """
        # P338 (the register's C1): the deprecated-create refusal joins
        # the typed envelope — the plain-string ``error`` + sibling
        # ``hint`` 400 (a string-valued ``error`` key, the one shape the
        # P335/P336 two-key-DICT sweeps never saw) becomes the house
        # shape: the message byte-identical, the hint riding
        # ``details`` (additive).
        return Response(
            {
                "error": {
                    "code": "payment_create_deprecated",
                    "message": "Use /payments/receive/ or /payments/make/ to create payments.",
                    "details": {
                        "hint": (
                            "POST to /payments/receive/ for customer payments, "
                            "/payments/make/ for supplier payments."
                        ),
                    },
                }
            },
            status=status.HTTP_400_BAD_REQUEST,
        )


class ReceivePaymentView(APIView):
    """
    POST: Receive payment from customer.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create a received payment from a customer."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage payments.")

        serializer = PaymentReceiveSerializer(
            data=request.data,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        # P16/BE-M4: one transaction for payment + allocations — the old
        # two-transaction shape left an orphaned payment behind a 400 when
        # the allocation step failed.
        # P174: the sid rides the create path (the allocate view's own
        # sourcing — the P173 gst_payment repair's class).
        payment = PaymentService.create_received_with_allocations(
            org_id=UUID(str(org_id)),
            data=serializer.validated_data,
            user_id=request.user.id if request.user else None,
            actor_sid=mfa_service.actor_sid(request),
        )

        response_serializer = PaymentSerializer(payment)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class MakePaymentView(APIView):
    """
    POST: Make payment to supplier.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create a payment made to a supplier."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage payments.")

        serializer = PaymentMakeSerializer(
            data=request.data,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        # P16/BE-M4 (the make-payment twin).
        # P174: the sid rides the create path (the receive twin's own
        # threading — the allocate view's sourcing).
        payment = PaymentService.create_made_with_allocations(
            org_id=UUID(str(org_id)),
            data=serializer.validated_data,
            user_id=request.user.id if request.user else None,
            actor_sid=mfa_service.actor_sid(request),
        )

        response_serializer = PaymentSerializer(payment)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    """
    GET: Get payment details.

    SEC-001 Remediation: Uses validated services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, payment_id: str) -> Response:
        """Get a single payment with allocations."""
        payment = PaymentService.get(
            org_id=UUID(str(org_id)),
            payment_id=UUID(str(payment_id)),
        )

        allocations = PaymentService.get_allocations(payment_id=payment.id)
        serializer = PaymentSerializer(payment)
        data = serializer.data
        data["allocations"] = PaymentAllocationSerializer(allocations, many=True).data

        return Response(data)


class PaymentAllocateView(APIView):
    """
    POST: Allocate payment to invoices/bills.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str, payment_id: str) -> Response:
        """Allocate a payment to one or more documents."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage payments.")

        serializer = BulkAllocationSerializer(
            data={
                "payment_id": payment_id,
                "allocations": request.data.get("allocations", []),
                # P134 (F-01 option (2)): the explicit acknowledgement rides
                # the same wire the dedicated endpoint owns — the unflagged
                # crossing answers the typed 409 (the refusal body IS the
                # disclosure: the filed period the tax point would move
                # into); the acknowledged retry proceeds with the warning
                # envelope + the acknowledged audit marker.
                "acknowledge_filed_period": request.data.get(
                    "acknowledge_filed_period", False
                ),
            },
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        payment = PaymentService.allocate(
            org_id=UUID(str(org_id)),
            payment_id=UUID(str(payment_id)),
            allocations=serializer.validated_data["allocations"],
            user_id=request.user.id if request.user else None,
            acknowledge_filed_period=serializer.validated_data.get(
                "acknowledge_filed_period", False
            ),
            # P149/Leg B: the step-up window is session-lineage-bound
            actor_sid=mfa_service.actor_sid(request),
        )

        response_serializer = PaymentSerializer(payment)
        # P130/audit-1 F-01: the allocation response's typed warning —
        # when the earlier-of rule moved a document's tax point into an
        # already-FILED return's period, the operator sees it HERE (the
        # logging-only era closed). Additive key: the no-warning envelope
        # is byte-identical.
        tax_point_warnings = getattr(payment, "tax_point_warnings", None)
        body = dict(response_serializer.data)
        if tax_point_warnings:
            body["warnings"] = tax_point_warnings
        return Response(body)


class PaymentVoidView(APIView):
    """
    POST: Void a payment.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str, payment_id: str) -> Response:
        """Void a payment."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage payments.")

        serializer = PaymentVoidSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment = PaymentService.void(
            org_id=UUID(str(org_id)),
            payment_id=UUID(str(payment_id)),
            reason=serializer.validated_data["reason"],
            user_id=request.user.id if request.user else None,
            actor_sid=mfa_service.actor_sid(request),
        )

        response_serializer = PaymentSerializer(payment)
        return Response(response_serializer.data)


class BankTransactionListView(APIView):
    """
    GET: List bank transactions (imported bank feed).

    SEC-001 Remediation: Uses validated services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List imported bank transactions."""
        bank_account_id = request.query_params.get("bank_account_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        is_reconciled = request.query_params.get("is_reconciled")
        unreconciled_only = request.query_params.get("unreconciled_only", "false").lower() in (
            "true",
            "1",
        )

        is_reconciled_bool = None
        if is_reconciled is not None:
            is_reconciled_bool = is_reconciled.lower() in ("true", "1", "yes")

        from common.query_params import parse_date_param, parse_uuid_param

        # P7/F-11 + P8/G-2: garbage query params are a 400, not an unhandled 500.
        date_from_parsed = parse_date_param(date_from, "date_from").date() if date_from else None
        date_to_parsed = parse_date_param(date_to, "date_to").date() if date_to else None

        transactions = ReconciliationService.list_transactions(
            org_id=UUID(str(org_id)),
            bank_account_id=(
                parse_uuid_param(bank_account_id, "bank_account_id") if bank_account_id else None
            ),
            date_from=date_from_parsed,
            date_to=date_to_parsed,
            is_reconciled=is_reconciled_bool,
            unreconciled_only=unreconciled_only,
        )

        # P24/BE-M1: the additive pagination contract.
        # P28/BE-H1: the count is the SQL COUNT(*) — the pre-P28
        # len(transactions) materialised the full filtered set per page;
        # the queryset slice below renders SQL LIMIT/OFFSET.
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        serializer = BankTransactionSerializer(
            transactions if limit is None else transactions[offset : offset + limit],
            many=True,
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), transactions.count())


class BankTransactionImportView(APIView):
    """
    POST: Import bank transactions from CSV.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Import bank transactions from a CSV file."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to manage bank transactions.")

        serializer = BankTransactionImportSerializer(
            data=request.data,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        csv_file = request.FILES.get("file")
        if not csv_file:
            # P337 (the P336 review's I5): a plain-string
            # ``{"error": "…"}`` body in apps/ — not a two-key literal,
            # so the P335/P336 typed-envelope pins never saw it. The
            # house envelope rides the typed exception (``wrap_response``
            # renders code + message + ``details: {}`` at the 400).
            # P338 (the register's C1): this was NOT the last — two
            # string-valued ``error`` keys the sweeps equally missed
            # (the deprecated payment-create refusal above, the journal
            # validate report) joined the envelope in this wave.
            raise AppValidationError("CSV file is required.", code="csv_file_required")

        result = ReconciliationService.import_csv(
            org_id=UUID(str(org_id)),
            bank_account_id=serializer.validated_data["bank_account_id"],
            csv_file=csv_file,
            user_id=request.user.id if request.user else None,
        )

        return Response(result, status=status.HTTP_201_CREATED)


class BankTransactionReconcileView(APIView):
    """
    POST: Reconcile a bank transaction to a payment.

    SEC-001 Remediation: Uses validated serializers and services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str, transaction_id: str) -> Response:
        """Reconcile a bank transaction to a payment."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to reconcile transactions.")

        serializer = BankTransactionReconcileSerializer(
            data=request.data,
            context={"org_id": org_id},
        )
        serializer.is_valid(raise_exception=True)

        transaction_obj = ReconciliationService.reconcile(
            org_id=UUID(str(org_id)),
            # P17/BE-L2: the route's uuid converter passes a UUID object —
            # UUID(str(...)) accepts both it and any legacy str call site.
            transaction_id=UUID(str(transaction_id)),
            payment_id=serializer.validated_data["payment_id"],
            user_id=request.user.id if request.user else None,
        )

        response_serializer = BankTransactionSerializer(transaction_obj)
        return Response(response_serializer.data)


class BankTransactionUnreconcileView(APIView):
    """
    POST: Remove reconciliation from a bank transaction.

    SEC-001 Remediation: Uses validated services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str, transaction_id: str) -> Response:
        """Remove reconciliation from a bank transaction."""
        # P210/X-1: the typed refusal — the plain-string body rode the
        # pre-P209 shape (the external API authorization audit
        # finding 1: banking was the outlier against the
        # typed-envelope doctrine).
        if not CanManageBanking().has_permission(request, self):
            raise PermissionDenied("You do not have permission to reconcile transactions.")

        transaction_obj = ReconciliationService.unreconcile(
            org_id=UUID(str(org_id)),
            transaction_id=UUID(str(transaction_id)),
            user_id=request.user.id if request.user else None,
        )

        response_serializer = BankTransactionSerializer(transaction_obj)
        return Response(response_serializer.data)


class BankTransactionSuggestMatchesView(APIView):
    """
    GET: Suggest payment matches for a bank transaction.

    SEC-001 Remediation: Uses validated services.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, transaction_id: str) -> Response:
        """Suggest payment matches for a bank transaction."""
        from decimal import Decimal, InvalidOperation

        from common.query_params import parse_uuid_param

        # P9/B-7: the path id is parsed with the shared helper (garbage is a
        # 400), and the tolerance branch raises the APP ValidationError —
        # the P7 fix raised the bare name, which is not imported here (the
        # NameError turned a malformed tolerance into a 500).
        # P162 (the typing slice): the re-binding narrows str -> UUID —
        # the shared helper's typed return; a new name keeps both facts
        # readable instead of re-binding across a type change.
        transaction_uuid = parse_uuid_param(transaction_id, "transaction_id")

        tolerance_str = request.query_params.get("tolerance", "1.00")
        try:
            tolerance = Decimal(tolerance_str)
        except InvalidOperation as err:
            # P7/F-11: a malformed tolerance is a 400 — the pre-P7 bare
            # except: silently defaulted it, hiding client bugs.
            raise AppValidationError(
                f"Invalid 'tolerance' — expected a decimal, got '{tolerance_str}'."
            ) from err
        if not tolerance.is_finite():
            # NaN/Infinity parse as Decimal but compare falsely against
            # everything — reject them as malformed.
            raise AppValidationError(
                f"Invalid 'tolerance' — must be a finite decimal, got '{tolerance_str}'."
            )

        suggestions = ReconciliationService.suggest_matches(
            org_id=UUID(str(org_id)),
            transaction_id=transaction_uuid,
            tolerance=tolerance,
        )

        return Response({"results": suggestions, "count": len(suggestions)})
