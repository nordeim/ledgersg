"""P102/M-03 — the PDPA surface's views.

The M-03 remediation's API layer (the service seam:
apps/core/services/pdpa_service.py):

- ``POST /api/v1/{org}/invoicing/contacts/{id}/consents/`` — grant a
  live MARKETING consent (can_manage_org-gated; a fresh grant
  supersedes the live predecessor).
- ``GET  /api/v1/{org}/invoicing/contacts/{id}/consents/`` — the
  consent history (any org member; compliance evidence).
- ``POST /api/v1/{org}/invoicing/contacts/{id}/consents/{consent_id}/withdraw/``
  — withdraw (can_manage_org-gated; a record, never a delete).
- ``GET  /api/v1/{org}/invoicing/contacts/{id}/marketing-clearance/?channel=``
  — the DNC clearance seam (any org member): cleared only with a live
  consent for the channel AND the contact's do_not_contact flag unset.
- ``POST /api/v1/{org}/invoicing/contacts/{id}/dnc-check/`` — record
  the operator's statutory DNC-registry check (can_manage_org-gated;
  the evidence the SMS/PHONE clearance requires).
- ``POST /api/v1/{org}/invoicing/contacts/{id}/erase/`` — the
  retention-floor-aware erasure (can_manage_org-gated, ratelimited).
- ``POST /api/v1/{org}/pdpa/subject-access/`` — the subject-access
  export (can_export_data-gated, ratelimited; POST never GET — the
  identifier never lands in a URL or the audit request_path).
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING
from uuid import UUID

from django_ratelimit import ALL
from django_ratelimit.core import is_ratelimited
from django_ratelimit.exceptions import Ratelimited
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import AppUser
from apps.core.permissions import IsOrgMember
from apps.core.serializers.pdpa import (
    BreachLogSerializer,
    ConsentGrantSerializer,
    ConsentRecordSerializer,
    ConsentWithdrawSerializer,
    DNCCheckSerializer,
    MarketingClearanceSerializer,
    SubjectAccessSerializer,
)
from apps.core.services.pdpa_service import (
    ConsentService,
    ErasureService,
    RetentionFloorBlockedError,
    SubjectAccessService,
)
from apps.invoicing.views import require_permission  # the shared role-flag gate
from common.exceptions import UnauthorizedOrgAccess, ValidationError
from common.views import wrap_response

if TYPE_CHECKING:
    from collections.abc import Callable

    from rest_framework.request import Request

logger = logging.getLogger("ledgersg.pdpa")


def _enforce_ip_ratelimit(
    request: Request, view_method: Callable[..., object], group: str, rate: str
) -> None:
    """P102/M-03: the per-IP rate gate for the CBV-method shape.

    django-ratelimit's decorator wraps ``_wrapped(request, *args)`` — the
    request must be the FIRST positional argument, which the repo's own
    ratelimit surfaces satisfy as ``@api_view`` FUNCTIONS (auth.py).
    These PDPA views are APIView METHODS (self first), so the same core
    call runs here: ``increment=True`` + the Ratelimited raise is the
    decorator's own block contract (a PermissionDenied subclass — the
    same 403 the auth surfaces emit).
    """
    if is_ratelimited(
        request=request,
        group=group,
        fn=view_method,
        key="ip",
        rate=rate,
        method=ALL,
        increment=True,
    ):
        raise Ratelimited()


def _authenticated_actor(request: Request) -> AppUser:
    """P170: the DRF user union narrowed once — both breach views sit
    behind IsAuthenticated, which refuses anonymous at the gate."""
    if isinstance(request.user, AppUser):
        return request.user
    raise NotAuthenticated()


class ContactConsentListCreateView(APIView):
    """GET: the consent history · POST: grant a live consent."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:

        records = ConsentService.list_consents(UUID(str(org_id)), UUID(str(contact_id)))
        return Response(
            {"results": ConsentRecordSerializer(records, many=True).data, "count": len(records)}
        )

    @wrap_response
    def post(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:

        _enforce_ip_ratelimit(
            request,
            ContactConsentListCreateView.post,
            "pdpa_consent",
            "config.ratelimits.pdpa_erase_ip",
        )
        require_permission(request, "can_manage_org")
        serializer = ConsentGrantSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = ConsentService.grant_consent(
            UUID(str(org_id)),
            UUID(str(contact_id)),
            user_id=request.user.id,
            purpose=serializer.validated_data.get("purpose", "MARKETING"),
            channel=serializer.validated_data["channel"],
            source=serializer.validated_data.get("source", ""),
        )
        return Response(ConsentRecordSerializer(record).data, status=status.HTTP_201_CREATED)


class ContactConsentWithdrawView(APIView):
    """POST: withdraw a live consent (a record, never a delete)."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID, contact_id: UUID, consent_id: UUID) -> Response:

        _enforce_ip_ratelimit(
            request,
            ContactConsentWithdrawView.post,
            "pdpa_withdraw",
            "config.ratelimits.pdpa_erase_ip",
        )
        require_permission(request, "can_manage_org")
        serializer = ConsentWithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = ConsentService.withdraw_consent(
            UUID(str(org_id)),
            UUID(str(consent_id)),
            user_id=request.user.id,
            reason=serializer.validated_data.get("reason", ""),
        )
        return Response(ConsentRecordSerializer(record).data)


class ContactMarketingClearanceView(APIView):
    """GET: the DNC clearance probe for one channel (any org member)."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:

        channel = request.query_params.get("channel")
        if not channel:
            raise ValidationError("channel is required (EMAIL | SMS | PHONE)")
        report = ConsentService.marketing_clearance(
            UUID(str(org_id)), UUID(str(contact_id)), channel.upper()
        )
        return Response(MarketingClearanceSerializer(report).data)


class ContactDNCCheckView(APIView):
    """P152/H-03: POST — record the operator's statutory DNC-registry
    check (the evidence the SMS/PHONE clearance requires;
    can_manage_org-gated, ratelimited like the consent grant)."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:

        _enforce_ip_ratelimit(
            request, ContactDNCCheckView.post, "pdpa_dnc", "config.ratelimits.pdpa_erase_ip"
        )
        require_permission(request, "can_manage_org")

        serializer = DNCCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # P166: the DRF user union narrowed — IsOrgMember + the role-flag
        # gate refuse anonymous before this call; the narrow is typed
        # defense-in-depth (the P165 doctrine).
        checker = request.user
        if not isinstance(checker, AppUser) or checker.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        attestation = ConsentService.record_dnc_check(
            org_id=UUID(str(org_id)),
            contact_id=UUID(str(contact_id)),
            source=serializer.validated_data["source"],
            ticket=serializer.validated_data["ticket"],
            checked_by_id=checker.id,
        )
        return Response(attestation, status=status.HTTP_201_CREATED)


class ContactEraseView(APIView):
    """POST: the retention-floor-aware erasure (can_manage_org-gated)."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID, contact_id: UUID) -> Response:

        _enforce_ip_ratelimit(
            request, ContactEraseView.post, "pdpa_erase", "config.ratelimits.pdpa_erase_ip"
        )
        require_permission(request, "can_manage_org")

        # P114/M-04: the two-mode erasure — mode=anonymise (the default,
        # the P102 behavior) or mode=delete (the fail-closed hard erase)
        mode = request.data.get("mode", "anonymise") if hasattr(request, "data") else "anonymise"
        if mode not in ("anonymise", "delete"):
            from common.exceptions import ValidationError

            raise ValidationError(
                details={"mode": "mode must be 'anonymise' or 'delete'"}
            )

        try:
            result = ErasureService.erase_contact(
                UUID(str(org_id)), UUID(str(contact_id)),
                user_id=request.user.id, mode=mode,
            )
        except RetentionFloorBlockedError as blocked:
            # the audit's exact ask: 409 + retention-until on blocked erase
            payload: dict[str, object] = {
                "retention_until": str(blocked.retention_until)
                if blocked.retention_until
                else None,
                "blocked_by": blocked.blocked_by,
                "alternative": "anonymise",
            }
            if blocked.reason == "payment_allocations":
                payload["blocked_reason"] = "payment_allocations"
                payload["allocation_count"] = blocked.allocation_count
            elif blocked.reason == "statutory_evidence":
                # P278 (the v1.2.92 retention rung): the statutory-
                # evidence hazard — the transmission log rows that block
                # the delete (the delivery evidence IS the record, the
                # row-11 doctrine enforced at the DDL).
                payload["blocked_reason"] = "statutory_evidence"
                payload["transmission_log_count"] = blocked.transmission_log_count
            elif blocked.reason == "payments":
                # P130/audit-1 F-04: the payment-FK hazard — the same
                # typed 409, with the blocking payments' count + dates +
                # the payment-derived retention floor (payments are
                # financial records: the same 5-year derivation).
                payload["blocked_reason"] = "payments"
                payload["payment_count"] = blocked.payment_count
                payload["payment_dates"] = list(blocked.payment_dates)
                payload["retention_until"] = (
                    str(blocked.retention_until) if blocked.retention_until else None
                )
            return Response(
                {
                    "error": {
                        "code": "retention_floor_blocked",
                        "message": "Hard delete is blocked: the IRAS 5-year"
                        " retention floor (5 years after the year of"
                        " transaction) still applies. Use mode=anonymise"
                        " now, or retry the hard delete after the"
                        " retention-until date.",
                        # P336/D1: the ONE typed envelope — details always
                        # present (the blocking facts stay top-level, the
                        # audit's own 409 shape, unchanged)
                        "details": {},
                    },
                    **payload,
                },
                status=status.HTTP_409_CONFLICT,
            )

        if result["mode"] == "delete":
            return Response(
                {
                    "message": "Contact hard-deleted (past the IRAS floor):"
                    " the contact row and its anchored documents are gone;"
                    " the journal entries, the transmission evidence and"
                    " the audit trail survive.",
                    "mode": "delete",
                    "deleted": True,
                    "retention_until": result["retention_until"],
                }
            )
        contact = result["contact"]
        return Response(
            {
                "message": "Contact PII redacted (the IRAS 5-year floor retains the"
                " business identifiers and every anchored financial row)",
                "mode": "anonymise",
                "retention_until": result["retention_until"],
                "contact": {
                    "id": str(contact.id),
                    "name": contact.name,
                    "is_active": contact.is_active,
                },
            }
        )


class SubjectAccessView(APIView):
    """POST: the subject-access export (can_export_data-gated)."""

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:

        _enforce_ip_ratelimit(
            request, SubjectAccessView.post, "pdpa_export", "config.ratelimits.pdpa_export_ip"
        )
        require_permission(request, "can_export_data")
        serializer = SubjectAccessSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = SubjectAccessService.subject_access_report(
            UUID(str(org_id)),
            email=serializer.validated_data["email"],
            user_id=request.user.id,
        )
        return Response(report)


class BreachLogListCreateView(APIView):
    """P104/B — the PDPA s26 record surface (the operator/DPO console).

    POST /api/v1/{org}/pdpa/breach-log/  (can_manage_org-gated)
    GET  /api/v1/{org}/pdpa/breach-log/  (any org member)

    The log is the RECORD surface a DPO-operator writes into when a
    suspected breach occurs: the discovery clock (s26A's own), the
    breach class, the significant-scale count (>= 500 -> the PDPC
    notification trigger), the minimised description. The platform
    records the operator's assessment — it does NOT detect breaches
    (the honest scope; the detection class is a tenant-side process).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        from apps.core.serializers.pdpa import BreachLogCreateSerializer
        from apps.core.services import breach_log_service

        require_permission(request, "can_manage_org")
        serializer = BreachLogCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        breach = breach_log_service.log_breach(
            org_id, actor_user=_authenticated_actor(request), payload=serializer.validated_data
        )
        return Response(BreachLogSerializer(breach).data, status=status.HTTP_201_CREATED)

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        from apps.core.services import breach_log_service

        rows = breach_log_service.list_breaches(org_id)
        data = [BreachLogSerializer(row).data for row in rows]
        return Response({"results": data, "count": len(data)})


class BreachLogDetailView(APIView):
    """P104/B — the s26B assessment surface.

    PATCH /api/v1/{org}/pdpa/breach-log/{id}/  (can_manage_org-gated)

    The assessment stamps the outcome (NOT_NOTIFIABLE /
    NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS) + the two
    notification-duty stamps; a CHANGED outcome supersedes and
    re-audits (the P103 ack-ingest doctrine); the record is KEPT
    either way (the assessment record survives a not-notifiable
    conclusion — PDPA's own record-keeping duty).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def patch(self, request: Request, org_id: UUID, breach_id: UUID) -> Response:
        from apps.core.serializers.pdpa import BreachLogAssessSerializer
        from apps.core.services import breach_log_service

        require_permission(request, "can_manage_org")
        serializer = BreachLogAssessSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        breach = breach_log_service.assess_breach(
            org_id,
            breach_id,
            actor_user=_authenticated_actor(request),
            assessment_outcome=serializer.validated_data["assessment_outcome"],
            pdpc_notified_at=serializer.validated_data.get("pdpc_notified_at"),
            individuals_notified_at=serializer.validated_data.get("individuals_notified_at"),
        )
        return Response(BreachLogSerializer(breach).data)
