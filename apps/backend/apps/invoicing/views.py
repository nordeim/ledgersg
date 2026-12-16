"""
Invoicing views for LedgerSG.

Contact management and document (invoice/quote) operations.
"""

from decimal import (
    ROUND_HALF_UP,
    Decimal,  # P20/BE-L1: module-level — the function-local, ROUND_HALF_UP
)
from typing import TYPE_CHECKING
from uuid import UUID

# import below came AFTER a module-scope use (ruff F821, a latent NameError
# masked only by the serializer's default)
from django.http import FileResponse
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from common.exceptions import UnauthorizedOrgAccess

if TYPE_CHECKING:
    from datetime import date

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import AppUser, InvoiceDocument
from apps.core.permissions import (
    CanApproveInvoices,
    CanCreateInvoices,
    CanViewReports,
    CanVoidInvoices,
    IsOrgMember,
)
from apps.invoicing.serializers import (
    ContactCreateSerializer,
    ContactDetailSerializer,
    ContactListSerializer,
    ContactUpdateSerializer,
    InvoiceDocumentCreateSerializer,
    InvoiceDocumentDetailSerializer,
    InvoiceDocumentListSerializer,
    InvoiceDocumentUpdateSerializer,
    InvoiceLineCreateSerializer,
    QuoteConversionSerializer,
    StatusTransitionSerializer,
)
from apps.invoicing.services import STATUS_TRANSITIONS, ContactService, DocumentService
from common.exceptions import ValidationError
from common.views import wrap_response


def _authenticated_user(request: Request) -> AppUser:
    """P167: the DRF user union narrowed once — every caller sits behind
    IsAuthenticated, which refuses anonymous at the gate; the explicit
    narrow documents it for mypy (the P165/P166 doctrine)."""
    if isinstance(request.user, AppUser):
        return request.user
    raise UnauthorizedOrgAccess("Authentication required.")


def require_permission(request: Request, permission: str) -> None:
    """P14/M-5: the shared role-flag gate (the same convention the
    document views' _check_permission uses — request.org_role is set by
    the tenant middleware). Raises UnauthorizedOrgAccess when the
    member's role lacks the flag; a Viewer (all manage flags false) is
    read-only."""
    org_role = getattr(request, "org_role", {}) or {}
    if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
        return
    from common.exceptions import UnauthorizedOrgAccess

    raise UnauthorizedOrgAccess("Insufficient permissions")


def _pii_visible(request: Request) -> bool:
    """P102/M-03: the role-based PII masking flag — the requesting
    member's can_view_contact_pii (the tenant middleware's role dict;
    a superadmin sees the true values)."""
    if getattr(request.user, "is_superadmin", False):
        return True
    org_role = getattr(request, "org_role", {}) or {}
    return bool(org_role.get("can_view_contact_pii", True))


class ContactListCreateView(APIView):
    """
    GET: List contacts
    POST: Create contact
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """List contacts with filters."""
        # P167: the query params parse straight into their honest bool
        # shapes (fresh locals — a str | None local reassigned to bool
        # was the reassignment lie mypy flags).
        is_customer_raw = request.query_params.get("is_customer")
        is_supplier_raw = request.query_params.get("is_supplier")
        is_active_raw = request.query_params.get("is_active", "true")
        search = request.query_params.get("search")

        is_customer = is_customer_raw == "true" if is_customer_raw is not None else None
        is_supplier = is_supplier_raw == "true" if is_supplier_raw is not None else None
        is_active = is_active_raw == "true"

        contacts = ContactService.list_contacts(
            org_id=UUID(str(org_id)),
            is_customer=is_customer,
            is_supplier=is_supplier,
            is_active=is_active,
            search=search,
        )

        # P24/BE-M1: the additive pagination contract.
        # P28/BE-H1: the count is the SQL COUNT(*) — the pre-P28
        # len(contacts) materialised the full filtered set per page; the
        # queryset slice below renders SQL LIMIT/OFFSET.
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        # P102/M-03: the role-based PII masking — the serializer masks
        # email/phone when the requesting member's role lacks
        # can_view_contact_pii (the Viewer system seed).
        serializer = ContactListSerializer(
            contacts if limit is None else contacts[offset : offset + limit],
            many=True,
            context={"pii_visible": _pii_visible(request)},
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), contacts.count())

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Create new contact."""
        # P14/M-5: contacts are the master data invoices consume — the
        # Viewer role is read-only (pre-P14 only IsOrgMember gated this).
        require_permission(request, "can_create_invoices")

        serializer = ContactCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)


        contact = ContactService.create_contact(
            org_id=UUID(str(org_id)), **serializer.validated_data
        )

        return Response(ContactDetailSerializer(contact).data, status=status.HTTP_201_CREATED)


class ContactDetailView(APIView):
    """
    GET: Get contact details
    PATCH: Update contact
    DELETE: Deactivate contact
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:
        """Get contact details."""

        contact = ContactService.get_contact(UUID(str(org_id)), UUID(str(contact_id)))
        return Response(
            ContactDetailSerializer(contact, context={"pii_visible": _pii_visible(request)}).data
        )

    @wrap_response
    def patch(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:
        """Update contact."""
        # P14/M-5: the Viewer role is read-only.
        require_permission(request, "can_create_invoices")


        serializer = ContactUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        contact = ContactService.update_contact(
            UUID(str(org_id)), UUID(str(contact_id)), **serializer.validated_data
        )

        return Response(
            ContactDetailSerializer(contact, context={"pii_visible": _pii_visible(request)}).data
        )

    @wrap_response
    def delete(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:
        """Deactivate contact.

        P210/X-6 (the external API authorization audit's finding 6):
        the DELETE rides the BODYLESS 204 — the P106 verb doctrine
        (RFC 9110 §9.3.5; the org deactivate and the member revoke
        already answer bodyless 204s; the 200 + {message, contact}
        body was the last DELETE surface off the contract). The
        soft-deactivation itself is unchanged.
        """
        # P14/M-5: the Viewer role is read-only.
        require_permission(request, "can_create_invoices")


        ContactService.deactivate_contact(UUID(str(org_id)), UUID(str(contact_id)))

        return Response(status=status.HTTP_204_NO_CONTENT)


class InvoiceDocumentListCreateView(APIView):
    """
    GET: List documents
    POST: Create document
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """List documents with filters."""
        doc_type = request.query_params.get("type")
        status_filter = request.query_params.get("status")
        contact_id_raw = request.query_params.get("contact_id")
        # P45/BE-P45-M1: the already-credited query — the credit-note
        # creation UI asks "which credit notes correct THIS invoice" (the
        # remaining-creditable display: the original total − the already
        # credited). Additive: absent the param, the response is
        # byte-identical (the P24 back-compat shape).
        related_document_id_raw = request.query_params.get("related_document_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        search = request.query_params.get("search")


        from common.query_params import parse_date_param, parse_uuid_param

        contact_id: UUID | None = (
            parse_uuid_param(contact_id_raw, "contact_id") if contact_id_raw else None
        )
        related_document_id: UUID | None = (
            parse_uuid_param(related_document_id_raw, "related_document_id")
            if related_document_id_raw
            else None
        )

        # P9/S-1: garbage date params are a 400, not a Django filter 500
        # (the service passes the raw string into issue_date filters).
        date_from_parsed: date | None = (
            parse_date_param(date_from, "date_from").date() if date_from else None
        )
        date_to_parsed: date | None = (
            parse_date_param(date_to, "date_to").date() if date_to else None
        )

        documents = DocumentService.list_documents(
            org_id=UUID(str(org_id)),
            document_type=doc_type,
            status=status_filter,
            contact_id=contact_id,
            related_document_id=related_document_id,
            date_from=date_from_parsed,
            date_to=date_to_parsed,
            search=search,
        )

        # P24/BE-M1: the additive pagination contract.
        # P28/BE-H1: the count is the SQL COUNT(*) — the pre-P28
        # len(documents) materialised the full filtered set per page;
        # the queryset slice below renders SQL LIMIT/OFFSET.
        from common.pagination import page_envelope, parse_limit_offset

        limit, offset = parse_limit_offset(request)
        serializer = InvoiceDocumentListSerializer(
            documents if limit is None else documents[offset : offset + limit],
            many=True,
        )
        if limit is None:
            return Response({"results": serializer.data, "count": len(serializer.data)})
        return page_envelope(request, limit, offset, list(serializer.data), documents.count())

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Create new document."""
        # Check permission
        self._check_permission(request, "can_create_invoices")

        serializer = InvoiceDocumentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)


        data = serializer.validated_data

        document = DocumentService.create_document(
            org_id=UUID(str(org_id)),
            document_type=data["document_type"],
            contact_id=data["contact_id"],
            issue_date=data["issue_date"],
            due_date=data.get("due_date"),
            reference=data.get("reference", ""),
            notes=data.get("notes", ""),
            lines=data["lines"],
            user_id=request.user.id,
            # P14/H-4: the original invoice a credit note corrects (the
            # service enforces the same-contact + cap rules).
            related_document_id=data.get("related_document_id"),
            # P203 (the ADR-P202 execution contract): the supply class
            # rides the typed seam (the serializer's ChoiceField
            # default keeps every pre-change caller byte-identical).
            supply_class=data.get("supply_class", "STANDARD"),
        )

        return Response(
            InvoiceDocumentDetailSerializer(document).data, status=status.HTTP_201_CREATED
        )

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class InvoiceDocumentDetailView(APIView):
    """
    GET: Get document details
    PATCH: Update document (DRAFT only)
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Get document details."""

        document = DocumentService.get_document(UUID(str(org_id)), UUID(str(document_id)))
        return Response(InvoiceDocumentDetailSerializer(document).data)

    @wrap_response
    def patch(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Update document."""
        self._check_permission(request, "can_create_invoices")


        serializer = InvoiceDocumentUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        document = DocumentService.update_document(
            UUID(str(org_id)), UUID(str(document_id)), **serializer.validated_data
        )

        return Response(InvoiceDocumentDetailSerializer(document).data)

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class InvoiceDocumentStatusView(APIView):
    """
    POST: Transition document status
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Transition document status.

        P7/F-2: the target status is validated against the real doc_status
        vocabulary, every transition is permission-gated (the pre-P7 code
        compared against the non-existent "VOIDED" literal, so the
        CanVoidInvoices check never fired and any member could void), and the
        payment-derived statuses are refused — they are owned by the
        allocation service, which derives them from real payments.
        VOID/APPROVED delegate to the same canonical service methods as the
        dedicated /void/ and /approve/ endpoints (reason persistence,
        journal posting/reversal).
        """

        serializer = StatusTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]

        # Payment-derived statuses are owned by the allocation service —
        # setting them here would assert a payment that does not exist.
        if new_status in ("PAID", "PARTIALLY_PAID"):
            raise ValidationError(
                "PAID/PARTIALLY_PAID are derived from payment allocations; "
                "allocate a payment instead."
            )

        # Per-target-status permission map (the generic endpoint must be no
        # weaker than the dedicated /approve/ and /void/ endpoints).
        if new_status == "VOID":
            self._check_permission(request, "can_void_invoices")
        elif new_status in ("APPROVED", "SENT", "OVERDUE"):
            self._check_permission(request, "can_approve_invoices")

        org_uuid, doc_uuid = UUID(str(org_id)), UUID(str(document_id))

        if new_status == "VOID":
            # Canonical void path: persists the reason and posts the reversal.
            # P8/G-5: the reason contract matches the dedicated /void/
            # endpoint — no silent filler default (a void without a recorded
            # reason violates the audit trail the DB CHECK exists for).
            reason = serializer.validated_data.get("reason", "")
            if not reason:
                raise ValidationError("Void reason is required.")
            document = DocumentService.void_document(
                org_uuid, doc_uuid, _authenticated_user(request), reason=reason
            )
        elif new_status == "APPROVED":
            # Canonical approve path: posts the journal entry.
            document = DocumentService.approve_document(
                org_uuid, doc_uuid, _authenticated_user(request)
            )
        else:
            document = DocumentService.transition_status(
                org_uuid, doc_uuid, new_status, user_id=request.user.id
            )

        return Response(
            {
                "message": f"Status changed to {new_status}",
                "document": InvoiceDocumentDetailSerializer(document).data,
            }
        )

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        from common.exceptions import UnauthorizedOrgAccess

        raise UnauthorizedOrgAccess("Insufficient permissions")


class InvoiceLineAddView(APIView):
    """
    POST: Add line to document
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Add line to document."""

        serializer = InvoiceLineCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        line = DocumentService.add_line(
            org_id=UUID(str(org_id)),
            document_id=UUID(str(document_id)),
            account_id=data["account_id"],
            description=data["description"],
            quantity=data.get("quantity", 1),
            unit_price=data["unit_price"],
            tax_code_id=data["tax_code_id"],
            is_bcrs_deposit=data.get("is_bcrs_deposit", False),
            # P16/BE-M5: forward the validated discount — the create path
            # applied it while the line-add path silently dropped it (the
            # same payload produced different line amounts per endpoint).
            discount_pct=data.get("discount_pct", Decimal("0")),
        )

        from apps.invoicing.serializers import InvoiceLineSerializer

        return Response(
            {"message": "Line added", "line": InvoiceLineSerializer(line).data},
            status=status.HTTP_201_CREATED,
        )


class InvoiceLineRemoveView(APIView):
    """
    DELETE: Remove line from document
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]

    @wrap_response
    def delete(self, request: Request, org_id: UUID, document_id: UUID, line_id: UUID) -> Response:
        """Remove line from document."""

        DocumentService.remove_line(UUID(str(org_id)), UUID(str(document_id)), UUID(str(line_id)))

        return Response({"message": "Line removed"})


class QuoteConvertView(APIView):
    """
    POST: Convert quote to invoice
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Convert quote to invoice."""

        serializer = QuoteConversionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        invoice = DocumentService.convert_quote_to_invoice(
            UUID(str(org_id)), serializer.validated_data["quote_id"], user_id=request.user.id
        )

        return Response(
            {
                "message": "Quote converted to invoice",
                "invoice": InvoiceDocumentDetailSerializer(invoice).data,
            },
            status=status.HTTP_201_CREATED,
        )


class DocumentSummaryView(APIView):
    """
    GET: Get document summary statistics
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get document summary.

        P89/N+1: the status/type counts arrive via TWO grouped queries and
        the outstanding total via ONE aggregate — never one COUNT per
        enum value plus a Python-side SUM over a materialised queryset
        (the P87 sweep's registered note; the gates:
        tests/integration/test_n1_batch_query_counts_p89.py). The
        response bytes are byte-identical (the existing summary suite
        pins them).
        """
        from django.db.models import Count, F

        # Counts by status: one grouped query over the org's documents
        status_counts = {
            row["status"]: row["count"]
            for row in InvoiceDocument.objects.filter(org_id=org_id)
            .values("status")
            .annotate(count=Count("id"))
            if row["count"] > 0
        }

        # Counts by type (A-2: the model vocabulary is DOCUMENT_TYPES)
        type_counts = {
            row["document_type"]: row["count"]
            for row in InvoiceDocument.objects.filter(org_id=org_id)
            .values("document_type")
            .annotate(count=Count("id"))
            if row["count"] > 0
        }

        # P217 (the 2026-12-15 audits' A3-M01): the outstanding pair is
        # the AR/AP SPLIT with the credit-note netting the dashboard
        # service's own _netted_outstanding semantics carry (the same
        # family the aged report uses) — the all-types gross SUM
        # overstated receivables by the CN's addition and folded
        # payables into one number; a credit note is never overdue.
        from apps.reporting.services.aged_service import _netting_map


        def _split(doc_types: list[str], netting_types: list[str]) -> Decimal:
            rows = InvoiceDocument.objects.filter(
                org_id=org_id,
                document_type__in=doc_types,
                status__in=["APPROVED", "SENT", "PARTIALLY_PAID", "OVERDUE"],
                amount_paid__lt=F("total_incl"),
            ).values_list("id", "total_incl", "amount_paid")
            netting = _netting_map(org_id, netting_types, timezone.localdate())
            total = Decimal("0.0000")
            for doc_id, total_incl, amount_paid in rows:
                out = (total_incl or Decimal("0")) - (amount_paid or Decimal("0"))
                out -= netting.get(doc_id, Decimal("0"))
                if out > 0:
                    total += out
            return total

        ar_total = _split(
            ["SALES_INVOICE", "SALES_DEBIT_NOTE"], ["SALES_CREDIT_NOTE"]
        )
        ap_total = _split(
            ["PURCHASE_INVOICE"],
            ["PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE"],
        )
        # the legacy field keeps its own documented semantics — the
        # outstanding RECEIVABLES figure (the AR split), never the
        # all-types gross sum.
        total_outstanding = ar_total

        # P217: the overdue pair — the AR invoice family only (a credit
        # note is not "overdue"), the amount-paid bound the dashboard
        # census carries.
        overdue_count = InvoiceDocument.objects.filter(
            org_id=org_id,
            document_type__in=["SALES_INVOICE", "SALES_DEBIT_NOTE"],
            status__in=["APPROVED", "SENT", "PARTIALLY_PAID", "OVERDUE"],
            due_date__lt=timezone.localdate(),
        ).filter(amount_paid__lt=F("total_incl")).count()

        return Response(
            {
                # P89/N+1: derived from the grouped status counts (every
                # row carries a status) — no extra total-COUNT query
                "total_count": sum(status_counts.values()),
                "by_status": status_counts,
                "by_type": type_counts,
                "total_outstanding": str(total_outstanding.quantize(Decimal("0.01"),
                    rounding=ROUND_HALF_UP)),
                "total_outstanding_ar": str(ar_total.quantize(Decimal("0.01"),
                    rounding=ROUND_HALF_UP)),
                "total_outstanding_ap": str(ap_total.quantize(Decimal("0.01"),
                    rounding=ROUND_HALF_UP)),
                "overdue_count": overdue_count,
            }
        )


# ═══════════════════════════════════════════════════════════════════════════
# INVOICE WORKFLOW OPERATIONS (Phase 2 Implementation)
# ═══════════════════════════════════════════════════════════════════════════


class InvoiceApproveView(APIView):
    """
    POST: Approve invoice (DRAFT → APPROVED)

    Approves the invoice and creates journal entries.
    Requires: CanApproveInvoices permission
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanApproveInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Approve invoice and create journal entries."""

        from apps.invoicing.services import DocumentService

        document = DocumentService.approve_document(
            org_id=UUID(str(org_id)),
            document_id=UUID(str(document_id)),
            user=_authenticated_user(request)
        )

        return Response(InvoiceDocumentDetailSerializer(document).data, status=status.HTTP_200_OK)


class InvoiceVoidView(APIView):
    """
    POST: Void invoice (APPROVED → VOID)

    Voids the invoice and creates reversal journal entries.
    Requires: CanVoidInvoices permission
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanVoidInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Void invoice and create reversal entries."""

        from apps.invoicing.services import DocumentService

        reason = request.data.get("reason", "")
        if not reason:
            raise ValidationError("Void reason is required.")

        document = DocumentService.void_document(
            org_id=UUID(str(org_id)),
            document_id=UUID(str(document_id)),
            user=_authenticated_user(request),
            reason=reason,
        )

        return Response(InvoiceDocumentDetailSerializer(document).data, status=status.HTTP_200_OK)


class InvoicePDFView(APIView):
    """
    GET: Generate PDF for invoice

    Returns PDF file directly.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get(self, request: Request, org_id: UUID, document_id: UUID) -> FileResponse:
        """Generate PDF and return file response."""

        from apps.invoicing.services import DocumentService

        # Get document for filename
        document = DocumentService.get_document(UUID(str(org_id)), UUID(str(document_id)))

        # Generate PDF stream
        pdf_stream = DocumentService.generate_pdf(
            org_id=UUID(str(org_id)), document_id=UUID(str(document_id))
        )

        response = FileResponse(pdf_stream, content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{document.document_number}.pdf"'

        return response


class InvoiceSendView(APIView):
    """
    POST: Send invoice via email

    Sends the invoice to the specified email addresses.
    """

    authentication_classes = [CORSJWTAuthentication]
    # P14/M-5: sending a document is a write-grade action — the Viewer
    # role must not reach the send path (parity with the InvoiceNow send,
    # which has carried CanCreateInvoices since P9/C-3).
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Send invoice email.

        P7/F-6: recipients are validated and NORMALIZED here — a single
        string `to` becomes a one-element list (the pre-P7 path passed the
        string through, the truthiness check kept it a string, and the
        Celery task crashed building EmailMultiAlternatives(to=<string>) —
        a silent permanent failure after the API had returned success).
        """

        from apps.invoicing.serializers import InvoiceSendSerializer
        from apps.invoicing.services import DocumentService

        serializer = InvoiceSendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = DocumentService.send_email(
            org_id=UUID(str(org_id)),
            document_id=UUID(str(document_id)),
            email_data=serializer.validated_data,
        )

        return Response(result, status=status.HTTP_200_OK)


class InvoiceSendInvoiceNowView(APIView):
    """
    POST: Send invoice via InvoiceNow (Peppol)

    Queues the invoice for InvoiceNow transmission.
    """

    authentication_classes = [CORSJWTAuthentication]
    # P9/C-3: parity with QuoteConvertView — the send is an invoice-creating
    # transmission; IsOrgMember alone was looser than every sibling mutation.
    permission_classes = [IsAuthenticated, IsOrgMember, CanCreateInvoices]

    @wrap_response
    def post(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Queue invoice for InvoiceNow transmission."""

        from apps.invoicing.services import DocumentService

        result = DocumentService.send_invoicenow(
            org_id=UUID(str(org_id)),
            document_id=UUID(str(document_id)),
            user=_authenticated_user(request)
        )

        return Response(result, status=status.HTTP_200_OK)


class InvoiceInvoiceNowStatusView(APIView):
    """
    GET: Get InvoiceNow transmission status

    Returns transmission status and logs.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID, document_id: UUID) -> Response:
        """Get transmission status."""

        from apps.invoicing.services import DocumentService

        status_data = DocumentService.get_invoicenow_status(
            org_id=UUID(str(org_id)), document_id=UUID(str(document_id))
        )

        return Response(status_data, status=status.HTTP_200_OK)


class ValidStatusTransitionsView(APIView):
    """
    GET: Get valid status transitions
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get valid status transitions (org_id comes from the org-scoped
        route — A-4: the previous signature raised TypeError on the kwarg)."""
        return Response({"transitions": STATUS_TRANSITIONS})
