"""
GST views for LedgerSG.

Tax code management, GST calculation, and GST return filing.
"""

from datetime import date as date_type
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication
from apps.core.permissions import CanFileGST, IsOrgMember
from apps.core.services import mfa_service
from apps.gst.serializers import (
    DocumentGSTCalculationSerializer,
    GSTCalculationRequestSerializer,
    GSTFinalReturnDeclarationSerializer,
    GSTIncidentalExemptDeclarationSerializer,
    GSTRetainedAssetSerializer,
    GSTReturnAmendSerializer,
    GSTReturnCreateSerializer,
    GSTReturnDetailSerializer,
    GSTReturnExtendF7DeadlineSerializer,
    GSTReturnFileSerializer,
    GSTReturnListSerializer,
    GSTReturnPaymentSerializer,
    GSTReturnRequestF7Serializer,
    GSTSettlementAllocationSerializer,
    TaxCodeCreateSerializer,
    TaxCodeDetailSerializer,
    TaxCodeListSerializer,
    TaxCodeUpdateSerializer,
)
from apps.gst.services import (
    GSTCalculationService,
    GSTReturnService,
    TaxCodeService,
)
from common.decimal_utils import money
from common.exceptions import PermissionDenied, ResourceNotFound, ValidationError
from common.views import _typed_envelope, wrap_response


def _authenticated_user_id(request: Request) -> UUID:
    """P162 (the typing slice): the filer/actor id claim made honest.

    These seams sit behind IsAuthenticated; a user with a None id is
    an auth misconfiguration, not a data state — refuse it loudly
    (the typed refusal) instead of narrowing with a fake value.
    """
    user_id = request.user.id
    if user_id is None:
        from common.exceptions import ValidationError

        raise ValidationError(
            "The authenticated request carries no user id — refusing to "
            "record the act without its actor.",
            code="actor_id_missing",
        )
    return user_id


class TaxCodeListCreateView(APIView):
    """
    GET: List tax codes
    POST: Create custom tax code
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List tax codes.

        Query params: is_active, is_gst_charged, code, include_system, and
        effective_on (ISO date — restrict to the rate rows in force on that
        date, e.g. ?effective_on=2023-06-01 returns the 8% SR row only).
        """
        is_active = request.query_params.get("is_active")
        is_gst_charged = request.query_params.get("is_gst_charged")
        code = request.query_params.get("code")
        include_system = request.query_params.get("include_system", "true").lower() == "true"
        effective_on = request.query_params.get("effective_on")

        # P162 (the typing slice): the parsed forms get their OWN names.
        is_active_parsed: bool | None = (
            is_active.lower() == "true" if is_active is not None else None
        )
        is_gst_charged_parsed: bool | None = (
            is_gst_charged.lower() == "true" if is_gst_charged is not None else None
        )

        effective_on_date = None
        if effective_on:
            try:
                effective_on_date = date_type.fromisoformat(effective_on)
            except ValueError as exc:
                raise ValidationError("effective_on must be an ISO date (YYYY-MM-DD).") from exc

        tax_codes = TaxCodeService.list_tax_codes(
            org_id=UUID(str(org_id)),
            is_active=is_active_parsed,
            is_gst_charged=is_gst_charged_parsed,
            include_system=include_system,
            code=code,
            effective_on=effective_on_date,
        )

        serializer = TaxCodeListSerializer(tax_codes, many=True)
        return Response({"results": serializer.data, "count": len(serializer.data)})

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create custom tax code."""
        # Check permission
        self._check_permission(request, "can_manage_coa")

        serializer = TaxCodeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        rate = data.get("rate")
        if rate is not None:
            rate = Decimal(str(rate))

        tax_code = TaxCodeService.create_tax_code(
            org_id=UUID(str(org_id)),
            code=data["code"],
            name=data["name"],
            rate=rate,
            is_gst_charged=data["is_gst_charged"],
            description=data.get("description", ""),
            f5_supply_box=data.get("f5_supply_box"),
            f5_purchase_box=data.get("f5_purchase_box"),
            f5_tax_box=data.get("f5_tax_box"),
        )

        return Response(TaxCodeDetailSerializer(tax_code).data, status=status.HTTP_201_CREATED)

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class TaxCodeDetailView(APIView):
    """
    GET: Get tax code details
    PATCH: Update tax code
    DELETE: Deactivate tax code
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, tax_code_id: str) -> Response:
        """Get tax code details."""
        from uuid import UUID

        tax_code = TaxCodeService.get_tax_code(UUID(str(org_id)), UUID(str(tax_code_id)))
        return Response(TaxCodeDetailSerializer(tax_code).data)

    @wrap_response
    def patch(self, request: Request, org_id: str, tax_code_id: str) -> Response:
        """Update tax code."""
        self._check_permission(request, "can_manage_coa")

        from uuid import UUID

        serializer = TaxCodeUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tax_code = TaxCodeService.update_tax_code(
            UUID(str(org_id)), UUID(str(tax_code_id)), **serializer.validated_data
        )

        return Response(TaxCodeDetailSerializer(tax_code).data)

    @wrap_response
    def delete(self, request: Request, org_id: str, tax_code_id: str) -> Response:
        """Deactivate tax code."""
        self._check_permission(request, "can_manage_coa")

        from uuid import UUID

        tax_code = TaxCodeService.deactivate_tax_code(UUID(str(org_id)), UUID(str(tax_code_id)))

        return Response(
            {"message": "Tax code deactivated", "tax_code": TaxCodeDetailSerializer(tax_code).data}
        )

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class TaxCodeIrasInfoView(APIView):
    """
    GET: Get IRAS-defined tax code information
    """

    authentication_classes = [CORSJWTAuthentication]
    # P7/F-15: org-scoped tax-code resolution — carry IsOrgMember like every
    # sibling view (the tenant middleware already blocks non-members; this
    # is the documented second layer).
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get IRAS tax code definitions."""
        info = TaxCodeService.get_iras_tax_codes_info()
        # P21/BE-M6: the list-envelope unification ({results, count}) —
        # `results` carries the IRAS tax-code map.
        return Response({"results": info, "count": len(info)})


class GSTCalculateView(APIView):
    """
    POST: Calculate GST for a line item
    """

    authentication_classes = [CORSJWTAuthentication]
    # P7/F-15: org-scoped tax-code resolution — carry IsOrgMember like every
    # sibling view (the tenant middleware already blocks non-members; this
    # is the documented second layer).
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Calculate GST for a line."""
        serializer = GSTCalculationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        amount = money(data["amount"])
        is_bcrs = data.get("is_bcrs_deposit", False)

        # Get rate from tax code or use provided rate
        code = data.get("tax_code") or data.get("tax_code_id")
        if code:
            # org_id arrives as UUID (URL kwarg) — never re-wrap
            org_uuid = org_id if isinstance(org_id, UUID) else UUID(str(org_id))

            # Resolve the rate in force on document_date (default today) —
            # unknown codes fail closed with 404 instead of a silent 9%
            # fallback (B-3/H-04: a wrong rate is worse than an error).
            tax_code = TaxCodeService.get_tax_code_by_code(
                org_uuid,
                str(code),
                as_of=data.get("document_date"),
            )
            if tax_code is None:
                raise ResourceNotFound(f"Tax code '{code}' is not in force on the requested date.")
            # P162 (the typing slice): the model stub types rate as
            # Optional; the domain pins every code's rate at seed time —
            # the not-None claim is explicit (a None would be a seed
            # defect worth refusing, not a fallback to invent).
            if tax_code.rate is None:
                raise ResourceNotFound(
                    f"Tax code '{code}' carries no rate — the catalogue row "
                    "is incomplete; the calculation refuses to invent one."
                )
            rate = tax_code.rate
        else:
            rate = Decimal(str(data.get("rate", "0.09")))

        result = GSTCalculationService.calculate_line_gst(
            amount=amount, rate=rate, is_bcrs_deposit=is_bcrs
        )

        # IRAS display convention: monetary amounts at 2 decimal places
        two_dp = Decimal("0.01")
        return Response(
            {
                "net_amount": str(result["net_amount"].quantize(two_dp, rounding=ROUND_HALF_UP)),
                "gst_amount": str(result["gst_amount"].quantize(two_dp, rounding=ROUND_HALF_UP)),
                "total_amount": str(
                    result["total_amount"].quantize(two_dp, rounding=ROUND_HALF_UP)
                ),
                "rate": str(rate) if rate else "0.00",
                "is_bcrs_exempt": result["is_bcrs_exempt"],
            }
        )


class GSTCalculateDocumentView(APIView):
    """
    POST: Calculate GST for a document with multiple lines
    """

    authentication_classes = [CORSJWTAuthentication]
    # P7/F-15: org-scoped tax-code resolution — carry IsOrgMember like every
    # sibling view (the tenant middleware already blocks non-members; this
    # is the documented second layer).
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Calculate GST for a document.

        P96/A10 (audit H-01): a line that names its ``tax_code_id``
        resolves its rate SERVER-SIDE from the row in force on
        ``issue_date`` (default today) — the dated row is the only rate
        source. A client-sent ``rate`` that disagrees with the resolved
        rate is rejected (400): a stale snapshot must never be accepted
        silently. Lines without a code keep the explicit-rate /
        default-rate contract (pure-arithmetic previews).
        """
        serializer = DocumentGSTCalculationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        # org_id arrives as UUID (URL kwarg) — never re-wrap
        org_uuid = org_id if isinstance(org_id, UUID) else UUID(str(org_id))
        # P109/C (R2-M-05's residue): the SGT-aligned local date (the P84
        # date-line doctrine — a bare date.today() resolves the wrong
        # effective-rate boundary inside the 00:00–08:00 SGT window);
        # the same clock TaxCodeService.get_tax_code_by_code uses
        issue_date = data.get("issue_date") or timezone.localdate()
        # P155/L-06 (audit 1's "remove the silent default"): the dead
        # ``data.get("default_rate", "0.09")`` literal dies with the
        # serializer's own DRF default — an absent default_rate passes
        # through as None and the service refuses a rate-less line with
        # the typed gst_rate_missing (the opt-in preview contract).
        default_rate = data.get("default_rate")

        resolved_lines = []
        for line in data["lines"]:
            tax_code_id = line.get("tax_code_id")
            if not tax_code_id:
                resolved_lines.append(line)
                continue
            resolved_rate = TaxCodeService.resolve_rate(org_uuid, tax_code_id, issue_date)
            client_rate = line.get("rate")
            if client_rate is not None and client_rate != resolved_rate:
                raise ValidationError(
                    f"Line rate {client_rate} disagrees with the rate in force "
                    f"for the line's tax code on {issue_date.isoformat()} "
                    f"({resolved_rate}) — the dated row is the only rate source.",
                    code="rate_mismatch",
                )
            resolved_lines.append({**line, "rate": resolved_rate})

        result = GSTCalculationService.calculate_document_gst(
            lines=resolved_lines, default_rate=default_rate
        )

        return Response(result)


class GSTReturnListCreateView(APIView):
    """
    GET: List GST returns
    POST: Create GST return periods

    P210/X-3 (the external API authorization audit's finding 3): the
    class-level CanFileGST gate is retired for the READ — the
    read-only Viewer reads the returns surface (the sibling posture:
    the F7/LPA proposals, the deadlines, the turnover status are
    member-open; the dashboard already surfaces the GST figures to
    the Viewer). The POST (the create path) keeps the CanFileGST gate
    at the METHOD level (the typed refusal).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """List GST returns."""
        status_filter = request.query_params.get("status")
        year = request.query_params.get("year")

        # P162 (the typing slice): the parsed form gets its OWN name —
        # bound UNCONDITIONALLY (the P161 NameError class: a name bound
        # only inside `if year:` and read at the call is a 500 when the
        # param is absent — the test_gst_returns list caught it live).
        from common.query_params import parse_int_param

        # P7/F-11: garbage query params are a 400, not an unhandled 500.
        year_parsed: int | None = parse_int_param(year, "year") if year else None

        returns = GSTReturnService.list_returns(
            org_id=UUID(str(org_id)), status=status_filter, year=year_parsed
        )

        # P196 (audit 2's L-02): the additive pagination contract — the
        # contacts-shape (the P24/BE-M1 + P28/BE-H1 doctrine). Without
        # `limit` the response stays byte-identical {results, count};
        # with it, the queryset slice renders SQL LIMIT/OFFSET and
        # page_envelope carries count as the TOTAL (the SQL COUNT) +
        # next/previous (the caller's status/year filters preserved).
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        serializer = GSTReturnListSerializer(
            returns if limit is None else returns[offset : offset + limit],
            many=True,
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), returns.count())

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Create GST return periods."""
        # P210/X-3: the write gate moves from the class to the method
        # (the read above it is member-open).
        if not CanFileGST().has_permission(request, self):
            raise PermissionDenied("You do not have permission to file GST returns.")

        serializer = GSTReturnCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        created = GSTReturnService.create_return_periods(
            org_id=UUID(str(org_id)),
            filing_frequency=data["filing_frequency"],
            start_date=data["start_date"],
            periods=data["periods"],
        )

        return Response(
            {
                "message": f"Created {len(created)} return periods",
                "count": len(created),
                # P21/BE-M6: the list-envelope unification ({results, count}).
                "results": GSTReturnListSerializer(created, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class GSTReturnPayView(APIView):
    """
    P149/Leg A: record payment for a filed GST return (restored at the
    P148-dropped path with REAL semantics — the v1.2.38 columns).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """Record GST payment evidence on the FILED return."""
        from uuid import UUID

        serializer = GSTReturnPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        gst_return = GSTReturnService.pay_return(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            actor_id=_authenticated_user_id(request),
            # P173: the sid off the verified token — file_return's own
            # threading (the P149 lineage-bound window needs the claim
            # the stamp binds to; the sid-less call refused every
            # MFA-enabled caller).
            actor_sid=mfa_service.actor_sid(request),
            payment_date=data["payment_date"],
            payment_amount=Decimal(str(data["payment_amount"])),
            payment_reference=data["payment_reference"],
        )

        return Response(
            {"message": "Payment recorded", "return": GSTReturnDetailSerializer(gst_return).data}
        )


class GSTReturnAllocationsView(APIView):
    """
    P239/M05-deeper (ADR-P239): record one settlement allocation on
    the ledger — the append-only evidence beside the one-shot /pay/
    seam (a PAYMENT partial/full/over, a REFUND against a credit or
    the refund position, or the controlled CORRECTION via
    ``reverses_allocation_id``).

    The idempotency contract: a retried POST with the same
    ``idempotency_key`` answers the SAME row (201 both times, one
    contribution).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """Record one settlement allocation against the FILED return."""
        from uuid import UUID

        serializer = GSTSettlementAllocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        allocation = GSTReturnService.record_allocation(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            actor_id=_authenticated_user_id(request),
            # the step-up seam rides the service (the pay seam's own
            # gst_payment scope; the P173 sid threading)
            actor_sid=mfa_service.actor_sid(request),
            allocation_type=data["allocation_type"],
            amount=Decimal(str(data["amount"])),
            payment_date=data["payment_date"],
            payment_reference=data["payment_reference"],
            idempotency_key=data["idempotency_key"],
            reverses_allocation_id=data.get("reverses_allocation_id"),
        )

        return Response(
            {
                "message": "Allocation recorded",
                "allocation": {
                    "id": str(allocation.id),
                    "allocation_type": allocation.allocation_type,
                    "amount": str(
                        allocation.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    ),
                    "payment_date": allocation.payment_date.isoformat(),
                    "payment_reference": allocation.payment_reference,
                    "status": allocation.status,
                    "reverses_allocation_id": (
                        str(allocation.reverses_allocation_id)
                        if allocation.reverses_allocation_id
                        else None
                    ),
                },
            },
            status=status.HTTP_201_CREATED,
        )


class GSTAllocationLinkCashView(APIView):
    """
    P245 (the audit reports' LSG16-M03/M03/LSG18-M03 cash half):
    link ONE cash-evidence object — an org-scoped banking.payment,
    an imported bank_transaction, or an explicit journal.entry — to
    a POSTED allocation: the DB proof that money moved. Exactly one
    evidence key per call (the at-most-one discipline); an identical
    re-link returns the row unchanged (the P243 replay doctrine).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(
        self,
        request: Request,
        org_id: UUID,
        return_id: UUID,
        allocation_id: UUID,
    ) -> Response:
        """Link cash evidence to one allocation (P245).

        P256 (the 2026-12-19 audits' H01 family): the URL converters
        hand this view already-typed ``uuid.UUID`` objects — the old
        ``uuid_mod.UUID(org_id)`` re-wrap raised ``AttributeError`` on
        EVERY well-formed call (HTTP 500, the live-proven bug). The
        values pass through as-is now, and ``return_id`` rides the
        service call so the allocation lookup is scoped to the return
        named in the URL (the ownership the audits asked for).
        """
        from apps.gst.services import GSTReturnService

        def _as_uuid(raw: object, field: str) -> UUID | None:
            if raw is None:
                return None
            try:
                return UUID(str(raw))
            except (TypeError, ValueError):
                raise ValidationError(
                    f"'{field}' must be a UUID — got {raw!r}",
                    code="cash_evidence_not_a_uuid",
                ) from None

        payment_id = _as_uuid(request.data.get("payment_id"), "payment_id")
        bank_txn_id = _as_uuid(request.data.get("bank_transaction_id"), "bank_transaction_id")
        journal_id = _as_uuid(request.data.get("journal_entry_id"), "journal_entry_id")
        try:
            allocation = GSTReturnService.link_cash_evidence(
                org_id=org_id,
                return_id=return_id,
                allocation_id=allocation_id,
                payment_id=payment_id,
                bank_transaction_id=bank_txn_id,
                journal_entry_id=journal_id,
                linked_by=getattr(request.user, "email", None) or "api",
            )
        except ValidationError as exc:
            status_code = (
                status.HTTP_409_CONFLICT
                if exc.code == "cash_evidence_already_linked"
                else status.HTTP_400_BAD_REQUEST
            )
            return _typed_envelope(exc, status_code)
        return Response(
            {
                "id": str(allocation.id),
                "status": allocation.status,
                "linked_payment_id": (
                    str(allocation.linked_payment_id) if allocation.linked_payment_id else None
                ),
                "linked_bank_transaction_id": (
                    str(allocation.linked_bank_transaction_id)
                    if allocation.linked_bank_transaction_id
                    else None
                ),
                "linked_journal_entry_id": (
                    str(allocation.linked_journal_entry_id)
                    if allocation.linked_journal_entry_id
                    else None
                ),
                "linked_at": (allocation.linked_at.isoformat() if allocation.linked_at else None),
            },
            status=status.HTTP_200_OK,
        )


class GSTReturnSettlementView(APIView):
    """
    P239/M05-deeper (ADR-P239): the liability/cash reconciliation
    read — the FILED Box-8 liability, the POSTED payments/refunds
    sums, the outstanding/credit/refund-outstanding figures, the
    state (with the IRAS sub-S$5 disregard at the boundary), the
    legacy-stamp disclosure and the immutable allocation rows.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, return_id: str) -> Response:
        """Read the settlement position on the FILED return (the
        P210 read doctrine: member-open reads, the typed 403s stay
        on the write family)."""
        from uuid import UUID

        position = GSTReturnService.get_settlement_position(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
        )

        def _money(value: object) -> str:
            assert isinstance(value, Decimal)
            return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

        rows = position["allocations"]
        assert isinstance(rows, list), "the position read carries the row list"
        allocations = [
            {
                "id": alloc["id"],
                "allocation_type": alloc["allocation_type"],
                "amount": _money(alloc["amount"]),
                "payment_date": alloc["payment_date"].isoformat(),
                "payment_reference": alloc["payment_reference"],
                "status": alloc["status"],
                "reverses_allocation_id": alloc["reverses_allocation_id"],
                "recorded_by": alloc["recorded_by"],
                "recorded_at": (
                    timezone.localtime(alloc["recorded_at"]).isoformat()
                    if alloc["recorded_at"]
                    else None
                ),
                # P263 (the audits' AUDIT-H01): the evidence-link
                # disclosure the SettlementDialog renders at row
                # level — the pre-fix view dropped every linked_*
                # field (the service carried them, HTTP never did).
                "linked_payment_id": alloc["linked_payment_id"],
                "linked_bank_transaction_id": alloc["linked_bank_transaction_id"],
                "linked_journal_entry_id": alloc["linked_journal_entry_id"],
                "linked_at": (
                    timezone.localtime(alloc["linked_at"]).isoformat()
                    if alloc["linked_at"]
                    else None
                ),
            }
            for alloc in rows
        ]
        legacy = position["legacy_payment_evidence"]
        if isinstance(legacy, dict):
            legacy = {
                **legacy,
                "payment_amount": _money(legacy["payment_amount"]),
            }
        return Response(
            {
                "settlement": {
                    "return_id": position["return_id"],
                    "return_status": position["return_status"],
                    "liability": _money(position["liability"]),
                    "payments_total": _money(position["payments_total"]),
                    "refunds_total": _money(position["refunds_total"]),
                    "allocated": _money(position["allocated"]),
                    "outstanding": _money(position["outstanding"]),
                    "credit": _money(position["credit"]),
                    "refund_outstanding": _money(position["refund_outstanding"]),
                    "state": position["state"],
                    "sub_sgbfive_disregard": position["sub_sgbfive_disregard"],
                    "legacy_payment_evidence": legacy,
                    # P263 (the audits' AUDIT-H01): the six
                    # P245/P256 cash-reconciliation fields the view
                    # dropped — the SettlementDialog renders
                    # cash_state/shortfall/linked_sum; the reports'
                    # own live probe read them all as null.
                    "cash_state": position["cash_state"],
                    "linked_sum": _money(position["linked_sum"]),
                    "unlinked_amount": _money(position["unlinked_amount"]),
                    "unmatched_cash": _money(position["unmatched_cash"]),
                    "cash_shortfall": _money(position["cash_shortfall"]),
                    "reconciled_cash": _money(position["reconciled_cash"]),
                    "allocations": allocations,
                }
            }
        )


class GSTReturnDetailView(APIView):
    """
    GET: Get GST return details
    POST: Generate F5 data

    P210/X-3: the class-level CanFileGST gate is retired for the READ
    (the member-open sibling posture — see GSTReturnListCreateView);
    the POST (the F5 recompute) keeps the gate at the METHOD level.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, return_id: str) -> Response:
        """Get GST return with F5 data."""
        from uuid import UUID

        gst_return = GSTReturnService.get_return(UUID(str(org_id)), UUID(str(return_id)))
        return Response(GSTReturnDetailSerializer(gst_return).data)

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """Generate/regenerate F5 data."""
        from uuid import UUID

        # P210/X-3: the write gate moves from the class to the method.
        if not CanFileGST().has_permission(request, self):
            raise PermissionDenied("You do not have permission to file GST returns.")

        force = request.query_params.get("force", "false").lower() == "true"

        gst_return = GSTReturnService.generate_f5(
            org_id=UUID(str(org_id)), return_id=UUID(str(return_id)), force_recalculate=force
        )

        return Response(GSTReturnDetailSerializer(gst_return).data)


class GSTReturnFileView(APIView):
    """
    POST: File a GST return
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """File GST return."""
        from uuid import UUID

        serializer = GSTReturnFileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        boxes = data.get("boxes")
        if boxes:
            # P16/BE-M2: reject non-finite values before they reach the
            # service (NaN/Infinity parse cleanly out of Decimal()).
            # P17/BE-M1: non-numeric VALUES (None/dict/"garbage") raise
            # InvalidOperation out of Decimal(str(v)) — a typed 400, not
            # a 500 out of the handler.
            boxes = {}
            for k, v in data["boxes"].items():
                try:
                    parsed = Decimal(str(v))
                except (ArithmeticError, TypeError, ValueError) as exc:
                    from rest_framework.exceptions import ValidationError as DRFValidationError

                    raise DRFValidationError(
                        {"boxes": f"Box {k} must be a finite number (got {v!r})"}
                    ) from exc
                if not parsed.is_finite():
                    from rest_framework.exceptions import ValidationError as DRFValidationError

                    raise DRFValidationError(
                        {"boxes": f"Box {k} must be a finite number (got {v!r})"}
                    )
                boxes[k] = parsed

        gst_return = GSTReturnService.file_return(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            filed_by_id=_authenticated_user_id(request),
            filing_reference=data.get("filing_reference"),
            boxes=boxes,
            # P14/H-05b: the override evidence trail (validated at the
            # service: required with boxes, persisted into notes).
            override_reason=data.get("override_reason"),
            # P325/L-3: the filer's attestation for the zero-basis
            # residual state (the typed gate at the service; the
            # declaration carries the acknowledgment with it).
            residual_acknowledged=data.get("residual_acknowledged", False),
            # P149/Leg B: the step-up window is session-lineage-bound
            actor_sid=mfa_service.actor_sid(request),
        )

        return Response(
            {
                "message": "GST return filed successfully",
                "return": GSTReturnDetailSerializer(gst_return).data,
            }
        )


class GSTReturnRequestF7View(APIView):
    """
    POST: request an F7 error-disclosure return for a FILED period
    (P111/B; the P153 routing fix — the service seam existed, the HTTP
    surface did not).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        serializer = GSTReturnRequestF7Serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        from apps.core.services import mfa_service

        # P336/B1: the actor + lineage ride the filing gate
        gst_return = GSTReturnService.request_f7(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            reason=serializer.validated_data["reason"],
            actor_id=request.user.pk,
            actor_sid=mfa_service.actor_sid(request),
        )
        return Response(
            {
                "message": "F7 error-disclosure return requested",
                "return": GSTReturnDetailSerializer(gst_return).data,
            },
            status=status.HTTP_201_CREATED,
        )


class GSTReturnF7ProposalView(APIView):
    """
    GET: the F7 assistance view (P153/M-04) — the PROPOSED revised
    figures from the subledger as explicitly-labelled drafts the
    operator confirms box-by-box. A READ: the refusal-to-invent
    doctrine is unchanged (nothing is written).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        return Response(
            GSTReturnService.propose_f7_figures(
                org_id=UUID(str(org_id)), f7_return_id=UUID(str(return_id))
            )
        )


class GSTReturnExtendF7DeadlineView(APIView):
    """
    POST: record the IRAS officer's extended F7 deadline (P231 /
    LSG9-M03 — the auditor exception to the 14-day request window).

    The deadline is a property of the REQUEST: the extension lands
    BEFORE filing, with its own evidence trail (the correspondence
    reference), on an ACTIVE F7 only — never a filing-time parameter
    (the person extending the deadline is not the filer).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        serializer = GSTReturnExtendF7DeadlineSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        from apps.core.services import mfa_service

        gst_return = GSTReturnService.extend_f7_deadline(
            org_id=UUID(str(org_id)),
            f7_return_id=UUID(str(return_id)),
            new_deadline=serializer.validated_data["new_deadline"],
            reason=serializer.validated_data["reason"],
            # P334/G1: the actor threads to the filing step-up gate
            actor_id=_authenticated_user_id(request),
            actor_sid=mfa_service.actor_sid(request),
        )
        return Response(
            {
                "message": "F7 request deadline extended",
                "return": GSTReturnDetailSerializer(gst_return).data,
            },
        )


class GSTReturnLPAProposalView(APIView):
    """
    GET: the longer-period adjustment proposal (P156/Leg B, audit 1's
    M-09 (d)) — the para 8.9 recompute over the tax year's stored
    quarterly workings + the para 8.10 Box 7 difference, as an
    explicitly-labelled draft the operator applies through the
    box-override path (the P108 REVIEWED gate). A PURE READ on the
    P153 F7-proposal template: nothing is written.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        return Response(
            GSTReturnService.propose_lpa(org_id=UUID(str(org_id)), return_id=UUID(str(return_id)))
        )


class GSTReturnIncidentalExemptView(APIView):
    """
    POST: the reg 29(3) incidental-exempt declaration (P156/Leg A,
    audit 1's M-09 (c)) — the operator's SELF-ASSESSED exempt portion
    (IRAS guide para 9) that leaves the apportionment denominator (the
    formula's N2/N3). CanFileGST — the GST-surface convention; the DB
    trigger trg_audit_gst_return lands the evidence row and the reason
    rides the row's notes. A declared value requires the recompute
    (POST /gst/returns/{id}/?force=true) to move the ratio.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        serializer = GSTIncidentalExemptDeclarationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        gst_return = GSTReturnService.declare_incidental_exempt(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            value=serializer.validated_data["value"],
            reason=serializer.validated_data["reason"],
            actor_id=request.user.id if request.user and request.user.is_authenticated else None,
        )
        return Response(
            {
                "message": (
                    "Incidental-exempt declaration recorded — recompute the "
                    "return (POST /gst/returns/{id}/?force=true) "
                    "so the ratio reflects the denominator deduction."
                ),
                "return": GSTReturnDetailSerializer(gst_return).data,
            },
            status=status.HTTP_200_OK,
        )


class GSTReturnAmendView(APIView):
    """
    POST: Mark return for amendment
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """Amend GST return."""
        from uuid import UUID

        serializer = GSTReturnAmendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        gst_return = GSTReturnService.amend_return(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            reason=serializer.validated_data["reason"],
            # P151/M-02: the structured amendment evidence names its filer
            filer_id=request.user.id if request.user and request.user.is_authenticated else None,
            # P179 (AUD-09): the amendment's step-up window is
            # session-lineage-bound — the sid rides the gate exactly as
            # the filing's own seam threads it (the P173 pay template)
            actor_sid=mfa_service.actor_sid(request),
        )

        return Response(
            {
                "message": "GST return marked for amendment",
                "return": GSTReturnDetailSerializer(gst_return).data,
            }
        )


class GSTReturnReviewView(APIView):
    """
    POST: Mark a computed return as reviewed (COMPUTED -> REVIEWED).

    P10/H-3: the review transition existed in the service
    (return_service.review_return) but had NO route — the F5 state
    machine (DRAFT -> COMPUTED -> REVIEWED -> FILED -> AMENDED) could not
    be walked by any client while its sibling edges (file/amend) were
    routed. Permission parity with file/amend (CanFileGST).

    P319/A (r3's M-01, the full segregation shape): the payload gains
    the optional ``boxes`` + ``override_reason`` — the REVIEWER supplies
    the FINAL box figures under the review transaction (the
    store-overrides-pre-review leg; the reviewer certifies the figures
    that will file). A plain review (empty body) stays a plain review.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        """Review GST return."""
        from uuid import UUID

        from apps.gst.serializers import GSTReturnReviewSerializer

        serializer = GSTReturnReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        gst_return = GSTReturnService.review_return(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            reviewed_by_id=_authenticated_user_id(request),
            boxes=serializer.validated_data.get("boxes"),
            override_reason=serializer.validated_data.get("override_reason"),
        )

        return Response(
            {
                "message": "GST return reviewed",
                "return": GSTReturnDetailSerializer(gst_return).data,
            }
        )


class GSTReturnDeadlinesView(APIView):
    """
    GET: Get upcoming filing deadlines
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """Get upcoming deadlines."""

        from common.query_params import parse_int_param

        # P7/F-11 + P8/G-2: garbage or negative lookaheads are a 400.
        days = parse_int_param(request.query_params.get("days", "30"), "days", min_value=0)

        deadlines = GSTReturnService.get_upcoming_deadlines(org_id=UUID(str(org_id)), days=days)

        # P243 (ADR-8 arm b, report _18_4's M04 row): the additive
        # missing-periods disclosure — the expected periods derived
        # from the org's gst_filing_frequency + gst_reg_date with NO
        # return row (the audit's live shape: a monthly org with one
        # FILED period read "no upcoming deadlines" while nine unfiled
        # periods accrued penalties).
        missing_periods = GSTReturnService.get_missing_filing_periods(org_id=UUID(str(org_id)))
        return Response(
            # P11/M-1: the repo's list envelope ({results, count}) — the
            # hook reads results, so the old "data" key left the deadlines
            # banner permanently blank.
            {
                "results": GSTReturnListSerializer(deadlines, many=True).data,
                "count": len(deadlines),
                "missing_periods": missing_periods,
            }
        )


class GSTReturnRetainedAssetsView(APIView):
    """
    POST: add one retained-asset row to the F8's schedule (P189/Leg C,
    audit 2's M-08 + P195/H-06 — the retained-asset open market value
    + the historical input-tax fact + the OUTGOING going-concern
    exception flag + the INCOMING acquired-as-going-concern class).
    CanFileGST — the GST-surface convention; the service holds the
    F8-only + DRAFT/REVIEWED-only gates (a FILED F8 is the statutory
    record); the DB audit trigger trg_audit_retained_asset lands the
    evidence row. DELETE is not on this view — the row's own endpoint
    carries it.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        serializer = GSTRetainedAssetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        asset = GSTReturnService.add_retained_asset(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            description=serializer.validated_data["description"],
            open_market_value=serializer.validated_data["open_market_value"],
            input_tax_claimed=serializer.validated_data["input_tax_claimed"],
            going_concern_transfer=serializer.validated_data.get("going_concern_transfer", False),
            acquired_as_going_concern=serializer.validated_data.get(
                "acquired_as_going_concern", False
            ),
            source_document_ref=serializer.validated_data.get("source_document_ref", ""),
        )
        return Response(
            {
                "message": "Retained-asset row added to the F8 schedule.",
                "asset": {
                    "id": str(asset.id),
                    "description": asset.description,
                    "open_market_value": str(asset.open_market_value),
                    "input_tax_claimed": asset.input_tax_claimed,
                    "going_concern_transfer": asset.going_concern_transfer,
                    "acquired_as_going_concern": asset.acquired_as_going_concern,
                    "source_document_ref": asset.source_document_ref,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class GSTReturnRetainedAssetRowView(APIView):
    """
    DELETE: remove one retained-asset row from the F8's schedule
    (P189/Leg C — the row's own endpoint; the service's typed refusal
    names the row when absent).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def delete(self, request: Request, org_id: str, return_id: str, asset_id: str) -> Response:
        from uuid import UUID

        GSTReturnService.remove_retained_asset(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            asset_id=UUID(str(asset_id)),
        )
        return Response(
            {"message": "Retained-asset row removed from the F8 schedule."},
            status=status.HTTP_200_OK,
        )


class GSTReturnDeclareFinalView(APIView):
    """
    POST: the F8's three explicit retained-asset declarations
    (P189/Leg C, audit 2's M-08 — "explicit zero/exception
    declarations and filing-declaration evidence"): the stated
    input-tax-claimed total, the explicit ZERO declaration, the
    going-concern EXCEPTION. CanFileGST — the GST-surface convention;
    the service cross-checks the stated total against the schedule's
    claimed-class sum and refuses the mismatch with both numbers.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str, return_id: str) -> Response:
        from uuid import UUID

        serializer = GSTFinalReturnDeclarationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        gst_return = GSTReturnService.declare_final_return(
            org_id=UUID(str(org_id)),
            return_id=UUID(str(return_id)),
            retained_assets_total_omv=serializer.validated_data["retained_assets_total_omv"],
            retained_assets_none=serializer.validated_data["retained_assets_none"],
            going_concern_exception=serializer.validated_data["going_concern_exception"],
            actor_id=request.user.id if request.user and request.user.is_authenticated else None,
        )
        return Response(
            {
                "message": (
                    "Final-return declarations recorded — the checklist on "
                    "the F8 detail reads the declared basis."
                ),
                "return": GSTReturnDetailSerializer(gst_return).data,
            },
            status=status.HTTP_200_OK,
        )


class GSTReturnCreateF8View(APIView):
    """
    POST: create the F8 final return on GST deregistration (P232 /
    LSG9-M04 — the register's head statutory item: the
    externally-unreachable ``create_f8_final`` service seam gains its
    public route; the audit: "a real deregistration journey cannot be
    completed publicly"). CanFileGST — the F8 family's own permission
    posture (the retained-assets/declare-final convention); the
    service holds the statutory gates (``gst_dereg_date`` set, no
    outstanding F5s) and the ``gst_registration`` step-up seam (the
    deregistration journey's OWN ceremony — the org toggle and the
    final return's creation share the one window, the P218
    scope-stamping doctrine). An empty request body: the segment
    derives from the org's own filing record, never client input.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        from uuid import UUID

        from apps.core.services import mfa_service

        gst_return = GSTReturnService.create_f8_final(
            UUID(str(org_id)),
            actor_id=(request.user.id if request.user and request.user.is_authenticated else None),
            actor_sid=mfa_service.actor_sid(request),
        )
        return Response(
            {
                "message": (
                    "F8 final return created — the statutory segment runs "
                    "from the last filed period's end to the "
                    "deregistration date; complete the retained-asset "
                    "schedule and the declarations before filing."
                ),
                "return": GSTReturnDetailSerializer(gst_return).data,
            },
            status=status.HTTP_201_CREATED,
        )


class GSTTurnoverStatusView(APIView):
    """P155 / audit 2's M-07 — the GST-registration turnover monitor's
    READ; P182 (audit 2's H-02, ADR-P182) — the STATUTORY basis: the
    completed calendar year's taxable turnover (capital-asset-excluded,
    the strict > S$1M test, the 30-January application deadline), the
    operator's declared evidenced forecast, the informational rolling
    run-rate, both pcts and the alert level, plus the org's latest
    snapshot row.

    GET /api/v1/{org_id}/gst/turnover-status/

    A pure read (the P144 doctrine — a GET never writes); the snapshot
    lands via the POST twin or the monthly beat task. The API guide's
    3.97.0 contract: the payload's new keys are additive; the two pct
    keys are REDEFINED (retrospective_pct = the statutory calendar-year
    pct; prospective_pct = the declared-forecast pct).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: str) -> Response:
        """The live turnover status + the latest snapshot row."""
        from apps.core.models import ThresholdSnapshot
        from apps.gst.services import compute_registration_liability

        org_uuid = org_id if isinstance(org_id, UUID) else UUID(str(org_id))
        # P203 (the ADR-P202 execution contract): the regime-aware
        # dispatch — the NONE/DOMESTIC org answers today's domestic
        # body byte-identical PLUS the one registration_regime key
        # (additive-first); the RC/OVR org answers its own class
        # monitor (the 3.99.10 contract). The snapshot row stays the
        # domestic monitor's evidence store in this first cut.
        status_body = compute_registration_liability(org_uuid)

        latest = (
            ThresholdSnapshot.objects.filter(org_id=org_uuid).order_by("-snapshot_date").first()
        )
        # the envelope spread (never a mutation of the service's typed
        # dict — the view-layer key joins a NEW dict, the value union
        # stays the view's own concern). The latest-snapshot row
        # carries the v1.2.51 statutory columns in-step.
        return Response(
            {
                **status_body,
                "latest_snapshot": (
                    {
                        "snapshot_date": latest.snapshot_date.isoformat(),
                        "rolling_12m_revenue": str(latest.rolling_12m_revenue),
                        "statutory_cy_revenue": str(latest.statutory_cy_revenue),
                        "forecast_amount": (
                            str(latest.forecast_amount)
                            if latest.forecast_amount is not None
                            else None
                        ),
                        "threshold_pct": str(latest.threshold_pct),
                        "alert_level": latest.alert_level,
                        # P204 (v1.2.61, the 3.99.11 additive contract): the
                        # regime evidence keys — the class figures the
                        # v1.2.61 rung added to the evidence row
                        "registration_regime": latest.registration_regime,
                        "rc_imported_services_value": str(latest.rc_imported_services_value),
                        "ovr_b2c_remote_value": str(latest.ovr_b2c_remote_value),
                        "ovr_global_turnover_declared": (
                            str(latest.ovr_global_turnover_declared)
                            if latest.ovr_global_turnover_declared is not None
                            else None
                        ),
                        "regime_alert_level": latest.regime_alert_level,
                    }
                    if latest
                    else None
                ),
            }
        )


class GSTTurnoverSnapshotsView(APIView):
    """P155 — the monitor's RECORD: POST records the day's snapshot
    (the upsert on UNIQUE(org_id, snapshot_date)); the DB trigger
    (trg_audit_threshold_snapshot) lands the audit row — the
    compliance evidence the audit's remedy demands.

    POST /api/v1/{org_id}/gst/turnover-snapshots/

    CanFileGST (the GST-surface convention — the filing-capable member
    records the statutory evidence).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: str) -> Response:
        """Record today's turnover snapshot (idempotent same-day)."""
        from apps.gst.services import compute_turnover, record_snapshot

        org_uuid = org_id if isinstance(org_id, UUID) else UUID(str(org_id))
        snapshot = record_snapshot(org_uuid)
        status_body = compute_turnover(org_uuid)
        return Response(
            {
                "message": "Turnover snapshot recorded",
                "snapshot": {
                    "id": str(snapshot.id),
                    "snapshot_date": snapshot.snapshot_date.isoformat(),
                    "rolling_12m_revenue": str(snapshot.rolling_12m_revenue),
                    "statutory_cy_revenue": str(snapshot.statutory_cy_revenue),
                    "forecast_amount": (
                        str(snapshot.forecast_amount)
                        if snapshot.forecast_amount is not None
                        else None
                    ),
                    "threshold_amount": str(snapshot.threshold_amount),
                    "threshold_pct": str(snapshot.threshold_pct),
                    "alert_level": snapshot.alert_level,
                    # P204 (v1.2.61, the 3.99.11 additive contract): the
                    # regime evidence keys on the recorded row's own body
                    "registration_regime": snapshot.registration_regime,
                    "rc_imported_services_value": str(snapshot.rc_imported_services_value),
                    "ovr_b2c_remote_value": str(snapshot.ovr_b2c_remote_value),
                    "ovr_global_turnover_declared": (
                        str(snapshot.ovr_global_turnover_declared)
                        if snapshot.ovr_global_turnover_declared is not None
                        else None
                    ),
                    "regime_alert_level": snapshot.regime_alert_level,
                },
                "status": status_body,
            }
        )
