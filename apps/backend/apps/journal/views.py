"""
Journal views for LedgerSG.

Journal entry management and trial balance reporting.
"""

from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING
from uuid import UUID

if TYPE_CHECKING:
    # P162: the `date` annotations are lazy (the __future__ import at
    # the module head) — the runtime never needs the name; TYPE_CHECKING
    # keeps ruff's TC003 honest without any runtime import cost.
    from datetime import date

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import JournalEntry
from apps.core.permissions import CanCreateJournals, CanViewReports, IsOrgMember
from apps.journal.serializers import (
    JournalEntryCreateSerializer,
    JournalEntryDetailSerializer,
    JournalEntryListSerializer,
    ReversalCreateSerializer,
)
from apps.journal.services import SOURCE_TYPES, JournalService
from common.exceptions import ResourceNotFound
from common.exceptions import ValidationError as ServiceValidationError
from common.views import wrap_response


class JournalEntryListCreateView(APIView):
    """
    GET: List journal entries
    POST: Create journal entry
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List journal entries with filters."""
        source_type = request.query_params.get("type") or request.query_params.get("source_type")
        fiscal_period_id = request.query_params.get("fiscal_period_id")
        account_id = request.query_params.get("account_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        source_id = request.query_params.get("source_id") or request.query_params.get(
            "source_document_id"
        )

        from common.query_params import parse_date_param, parse_uuid_param

        # P7/F-11: garbage query params are a 400, not an unhandled 500.
        # P162 (the typing slice): each parsed form gets its OWN name —
        # a re-binding across a type change is the assignment error.
        fiscal_period: UUID | None = (
            parse_uuid_param(fiscal_period_id, "fiscal_period_id")
            if fiscal_period_id
            else None
        )
        account_uuid: UUID | None = (
            parse_uuid_param(account_id, "account_id") if account_id else None
        )
        source_uuid: UUID | None = (
            parse_uuid_param(source_id, "source_id") if source_id else None
        )

        # P7/F-11: garbage query params are a 400, not an unhandled 500
        # (the service passes the raw string into queryset date filters).
        date_from_parsed: date | None = (
            parse_date_param(date_from, "date_from").date() if date_from else None
        )
        date_to_parsed: date | None = (
            parse_date_param(date_to, "date_to").date() if date_to else None
        )

        entries = JournalService.list_entries(
            org_id=UUID(str(org_id)),
            source_type=source_type,
            fiscal_period_id=fiscal_period,
            account_id=account_uuid,
            date_from=date_from_parsed,
            date_to=date_to_parsed,
            source_id=source_uuid,
        )

        # P24/BE-M1: the additive pagination contract — without `limit`
        # the response stays {results, count}; with it, next/previous +
        # count as the TOTAL.
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        serializer = JournalEntryListSerializer(
            entries if limit is None else entries[offset : offset + limit],
            many=True,
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), len(entries))

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create new journal entry."""
        self._check_permission(request, "can_create_journals")

        serializer = JournalEntryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from uuid import UUID

        data = serializer.validated_data

        fiscal_period_id = data.get("fiscal_period_id")
        if fiscal_period_id:
            fiscal_period_id = UUID(str(fiscal_period_id))

        source_id = data.get("source_id")
        if source_id:
            source_id = UUID(str(source_id))

        entry = JournalService.create_entry(
            org_id=UUID(str(org_id)),
            entry_date=data["entry_date"],
            source_type=data["source_type"],
            narration=data["narration"],
            lines=data["lines"],
            fiscal_period_id=fiscal_period_id,
            source_id=source_id,
            user_id=request.user.id,
        )

        return Response(JournalEntryDetailSerializer(entry).data, status=status.HTTP_201_CREATED)

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class JournalEntryDetailView(APIView):
    """
    GET: Get journal entry details
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, entry_id: str) -> Response:
        """Get journal entry details."""
        from uuid import UUID

        entry = JournalService.get_entry(UUID(str(org_id)), UUID(str(entry_id)))
        return Response(JournalEntryDetailSerializer(entry).data)


class JournalEntryReversalView(APIView):
    """
    POST: Create reversal entry
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateJournals]

    @wrap_response
    def post(self, request: Request, org_id: str, entry_id: str) -> Response:
        """Create reversal for journal entry."""
        from uuid import UUID

        serializer = ReversalCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        reversal = JournalService.create_reversal(
            org_id=UUID(str(org_id)),
            original_entry_id=UUID(str(entry_id)),
            reversal_date=data["reversal_date"],
            reason=data["reason"],
            user_id=request.user.id,
        )

        return Response(
            {
                "message": "Reversal entry created",
                "reversal": JournalEntryDetailSerializer(reversal).data,
                "original_entry_id": entry_id,
            },
            status=status.HTTP_201_CREATED,
        )


class TrialBalanceView(APIView):
    """
    GET: Get trial balance
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get trial balance as of date."""

        from common.query_params import parse_date_param

        date_to_str = request.query_params.get("date_to")
        # P162 (the typing slice): the parsed form gets its OWN name.
        date_to: date | None = None
        if date_to_str:
            # P7/F-11: garbage query params are a 400, not an unhandled 500.
            date_to = parse_date_param(date_to_str, "date_to").date()

        entries = JournalService.get_trial_balance(org_id=UUID(str(org_id)), date_to=date_to)

        total_debits = sum((Decimal(e["total_debits"]) for e in entries), Decimal("0"))
        total_credits = sum(
            (Decimal(e["total_credits"]) for e in entries), Decimal("0")
        )

        return Response(
            {
                # P21/BE-M6: the list-envelope unification ({results, count}).
                "results": entries,
                "count": len(entries),
                "totals": {
                    "total_debits": str(total_debits),
                    "total_credits": str(total_credits),
                    "balanced": abs(total_debits - total_credits) < Decimal("0.001"),
                },
                "as_of_date": date_to.isoformat() if date_to else timezone.localdate().isoformat(),
            }
        )


class AccountBalanceView(APIView):
    """
    GET: Get account running balance
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: str, account_id: str) -> Response:
        """Get account balance."""
        from uuid import UUID

        from common.query_params import parse_date_param

        date_to_str = request.query_params.get("date_to")
        # P162 (the typing slice): the parsed form gets its OWN name.
        date_to: date | None = None
        if date_to_str:
            # P7/F-11: garbage query params are a 400, not an unhandled 500.
            date_to = parse_date_param(date_to_str, "date_to").date()

        balance = JournalService.get_account_balance(
            org_id=UUID(str(org_id)), account_id=UUID(str(account_id)), date_to=date_to
        )

        from apps.core.models import Account

        try:
            account = Account.objects.get(id=account_id, org_id=UUID(str(org_id)))
            account_info = {
                "account_id": str(account.id),
                "account_code": account.code,
                "account_name": account.name,
                "account_type": account.account_type,
                "balance": str(balance),
                "as_of_date": date_to.isoformat() if date_to else timezone.localdate().isoformat(),
            }
        except Account.DoesNotExist as exc:
            raise ResourceNotFound(f"Account {account_id} not found") from exc

        return Response(account_info)


class EntryTypesView(APIView):
    """
    GET: List available entry types
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get entry types."""
        types = [{"code": code, "name": name} for code, name in SOURCE_TYPES.items()]

        # P21/BE-M6: the list-envelope unification ({results, count}).
        return Response({"results": types, "count": len(types)})


class JournalEntrySummaryView(APIView):
    """
    GET: Get journal entry statistics
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get journal summary statistics."""
        from django.db.models import Count

        org_uuid = UUID(str(org_id))

        type_counts = (
            JournalEntry.objects.filter(org_id=org_uuid)
            .values("source_type")
            .annotate(count=Count("id"))
        )

        period_counts = (
            JournalEntry.objects.filter(org_id=org_uuid)
            .values("fiscal_period__label")
            .annotate(count=Count("id"))
            .order_by("-fiscal_period__start_date")[:6]
        )

        recent_entries = JournalEntry.objects.filter(org_id=org_uuid).order_by("-created_at")[:5]

        return Response(
            {
                "by_type": {t["source_type"]: t["count"] for t in type_counts},
                "by_period": {p["fiscal_period__label"]: p["count"] for p in period_counts},
                "recent_entries": JournalEntryListSerializer(recent_entries, many=True).data,
                "total_entries": JournalEntry.objects.filter(org_id=org_uuid).count(),
            }
        )


class ValidateBalanceView(APIView):
    """
    POST: Validate debits equal credits for proposed entry
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Validate entry balance without creating."""

        lines = request.data.get("lines", [])

        # P21/BE-M5: the body is untrusted input — the P7/F-11 typed-400
        # pattern, applied to the body this view missed. A non-list
        # `lines` (dict/string) or a non-numeric debit/credit used to
        # surface as AttributeError/InvalidOperation 500s.
        if not isinstance(lines, list):
            raise ServiceValidationError("'lines' must be a list of line objects")

        if len(lines) < 2:
            # P338 (the register's C1): the report's ``error`` key
            # carries the typed shape — a validation REPORT body, not a
            # refusal envelope (``valid`` is the contract the clients
            # read; the totals ride the balanced answer beside it). The
            # plain string pinned no client (no test, no guide entry,
            # no frontend call reads it); the code/message/details
            # shape is the additive fix.
            return Response(
                {
                    "valid": False,
                    "error": {
                        "code": "entry_needs_two_lines",
                        "message": "Entry must have at least 2 lines",
                        "details": {},
                    },
                }
            )

        parsed_totals: list[tuple[Decimal, Decimal]] = []
        for line in lines:
            if not isinstance(line, dict):
                raise ServiceValidationError(
                    "each entry in 'lines' must be an object with debit/credit fields"
                )
            row: list[Decimal] = []
            for field in ("debit", "credit"):
                raw_value = line.get(field, 0)
                try:
                    row.append(Decimal(str(raw_value)))
                except (InvalidOperation, TypeError, ValueError):
                    raise ServiceValidationError(
                        f"'lines.{field}' must be a decimal amount, got {raw_value!r}"
                    ) from None
            # the loop always appends exactly [debit, credit] — the
            # tuple it becomes (P162: the honest shape, not a cast)
            parsed_totals.append((row[0], row[1]))

        total_debits = sum((row[0] for row in parsed_totals), Decimal("0"))
        total_credits = sum((row[1] for row in parsed_totals), Decimal("0"))

        difference = abs(total_debits - total_credits)
        is_valid = difference < Decimal("0.001")

        return Response(
            {
                "valid": is_valid,
                "total_debits": str(total_debits),
                "total_credits": str(total_credits),
                "difference": str(difference),
                "line_count": len(lines),
            }
        )


class LedgerView(APIView):
    """
    GET: flat line-level ledger rows (P6/C-5).

    The entries list endpoint returns aggregated entries (totals, line
    counts) which cannot drive the line-level general-ledger table. This
    endpoint joins each line with its entry and account: one row per
    journal line, filters on date range / account / source type.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List ledger lines with filters."""

        from apps.core.models import JournalLine

        # P11/L-4: no is_reversed filter — both sides of a reversal pair
        # are visible, consistent with the trial balance (which includes
        # both). The old filter hid every original entry's lines the
        # moment it was reversed, so the ledger stopped reconciling to the
        # TB by construction.
        queryset = (
            JournalLine.objects.filter(org_id=UUID(str(org_id)))
            .select_related("entry", "account")
            .order_by("-entry__entry_date", "-entry__entry_number", "line_number")
        )

        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        account_id = request.query_params.get("account_id")
        source_type = request.query_params.get("source_type") or request.query_params.get("type")

        if date_from:
            from common.query_params import parse_date_param

            # P8/G-2: garbage dates are a 400, not a Django filter 500.
            queryset = queryset.filter(
                entry__entry_date__gte=parse_date_param(date_from, "date_from").date()
            )
        if date_to:
            from common.query_params import parse_date_param

            queryset = queryset.filter(
                entry__entry_date__lte=parse_date_param(date_to, "date_to").date()
            )
        if account_id:
            from common.query_params import parse_uuid_param

            # P7/F-11: garbage query params are a 400, not an unhandled 500.
            queryset = queryset.filter(account_id=parse_uuid_param(account_id, "account_id"))
        if source_type:
            queryset = queryset.filter(entry__source_type=source_type)

        # P24/BE-M1: server-side pagination (SQL-level on this — the
        # unbounded line-level surface). `?limit=&offset=` slices the
        # queryset and the envelope gains next/previous with count as
        # the TOTAL; without limit the response stays {results, count}.
        from common.pagination import page_envelope, parse_limit_offset

        def _serialize(line: JournalLine) -> dict[str, object]:
            return {
                "id": str(line.id),
                "entry_id": str(line.entry_id),
                "entry_number": line.entry.entry_number,
                "entry_date": str(line.entry.entry_date),
                "source_type": line.entry.source_type,
                "reference": line.entry.reference,
                "narration": line.entry.narration,
                "line_number": line.line_number,
                "account_id": str(line.account_id),
                "account_code": line.account.code,
                "account_name": line.account.name,
                "description": line.description,
                "debit": str(line.debit),
                "credit": str(line.credit),
            }

        limit, offset = parse_limit_offset(request)
        if limit is None:
            results = [_serialize(line) for line in queryset]
            return Response({"results": results, "count": len(results)})

        total = queryset.count()
        page = queryset[offset : offset + limit]
        return page_envelope(request, limit, offset, [_serialize(line) for line in page], total)
