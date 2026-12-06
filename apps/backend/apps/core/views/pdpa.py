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
- ``POST /api/v1/{org}/invoicing/contacts/{id}/erase/`` — the
  retention-floor-aware erasure (can_manage_org-gated, ratelimited).
- ``POST /api/v1/{org}/pdpa/subject-access/`` — the subject-access
  export (can_export_data-gated, ratelimited; POST never GET — the
  identifier never lands in a URL or the audit request_path).
"""

from __future__ import annotations

import logging

from django_ratelimit import ALL
from django_ratelimit.core import is_ratelimited
from django_ratelimit.exceptions import Ratelimited
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.core.permissions import IsOrgMember
from apps.core.serializers.pdpa import (
    ConsentGrantSerializer,
    ConsentRecordSerializer,
    ConsentWithdrawSerializer,
    MarketingClearanceSerializer,
    SubjectAccessSerializer,
)
from apps.core.services.pdpa_service import (
    ConsentService,
    ErasureService,
    SubjectAccessService,
)
from apps.invoicing.views import require_permission  # the shared role-flag gate
from common.exceptions import ValidationError
from common.views import wrap_response

logger = logging.getLogger("ledgersg.pdpa")


def _enforce_ip_ratelimit(request, view_method, group: str, rate: str) -> None:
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


class ContactConsentListCreateView(APIView):
    """GET: the consent history · POST: grant a live consent."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request, org_id: str, contact_id: str) -> Response:
        from uuid import UUID

        records = ConsentService.list_consents(UUID(str(org_id)), UUID(str(contact_id)))
        return Response(
            {"results": ConsentRecordSerializer(records, many=True).data, "count": len(records)}
        )

    @wrap_response
    def post(self, request, org_id: str, contact_id: str) -> Response:
        from uuid import UUID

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

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request, org_id: str, contact_id: str, consent_id: str) -> Response:
        from uuid import UUID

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

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request, org_id: str, contact_id: str) -> Response:
        from uuid import UUID

        channel = request.query_params.get("channel")
        if not channel:
            raise ValidationError("channel is required (EMAIL | SMS | PHONE)")
        report = ConsentService.marketing_clearance(
            UUID(str(org_id)), UUID(str(contact_id)), channel.upper()
        )
        return Response(MarketingClearanceSerializer(report).data)


class ContactEraseView(APIView):
    """POST: the retention-floor-aware erasure (can_manage_org-gated)."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request, org_id: str, contact_id: str) -> Response:
        from uuid import UUID

        _enforce_ip_ratelimit(
            request, ContactEraseView.post, "pdpa_erase", "config.ratelimits.pdpa_erase_ip"
        )
        require_permission(request, "can_manage_org")
        contact = ErasureService.erase_contact(
            UUID(str(org_id)), UUID(str(contact_id)), user_id=request.user.id
        )
        return Response(
            {
                "message": "Contact PII redacted (the IRAS 5-year floor retains the"
                " business identifiers and every anchored financial row)",
                "contact": {
                    "id": str(contact.id),
                    "name": contact.name,
                    "is_active": contact.is_active,
                },
            }
        )


class SubjectAccessView(APIView):
    """POST: the subject-access export (can_export_data-gated)."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def post(self, request, org_id: str) -> Response:
        from uuid import UUID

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
