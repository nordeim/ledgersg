"""
Peppol/InvoiceNow integration views for LedgerSG.

Provides endpoints for Peppol transmission management and settings.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication
from apps.core.models import AppUser
from apps.core.permissions import CanFileGST, CanManageOrg, IsOrgMember

if TYPE_CHECKING:
    from collections.abc import Sequence

    from rest_framework.permissions import _SupportsHasPermission
    from rest_framework.request import Request

    from apps.core.models import GSTReturn, Organisation
from common.views import wrap_response


class PeppolTransmissionLogView(APIView):
    """
    GET: Peppol transmission log.

    Returns transmission history for InvoiceNow/Peppol documents.

    P26/BE-M4: the additive `?limit=&offset=` pagination contract (the
    P24 surface rule — this was the last unbounded backend list). With
    `limit` absent the envelope stays byte-identical
    {results, count, pending, failed, completed}; with it the envelope
    gains next/previous (absolute URLs carrying the caller's filters)
    and count reads as the TOTAL matching rows. The order gains the
    `id` tiebreaker (Postgres tie order is not stable across
    executions — the cross-page skip/dup hazard the P24 tiebreaker rule
    closes), and the three status counters are computed in ONE
    conditional-aggregation query instead of three COUNTs.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get Peppol transmission log with real data from database."""
        from django.db.models import Count, Q

        from apps.peppol.models import PeppolTransmissionLog
        from common.pagination import page_envelope, parse_limit_offset

        queryset = PeppolTransmissionLog.objects.filter(org_id=org_id)

        # Apply filters
        status_filter = request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # The P24 tiebreaker rule: a deterministic total order (the id
        # final key) so pages never skip or dup on equal transmitted_at.
        queryset = queryset.order_by("-transmitted_at", "-id")

        # One conditional-aggregation query for the status counters
        # (the current semantics preserved: they count the FILTERED set).
        counters = queryset.aggregate(
            pending=Count("id", filter=Q(status="PENDING")),
            failed=Count("id", filter=Q(status="FAILED")),
            completed=Count("id", filter=Q(status="DELIVERED")),
        )

        # The additive pagination contract (P24/BE-M1 shape, P26 on this
        # surface): typed 400s on garbage, the SQL-level slice, the
        # envelope with the counters riding in both modes.
        limit, offset = parse_limit_offset(request)
        total = queryset.count()
        page_qs = queryset if limit is None else queryset[offset : offset + limit]

        transmissions = [
            {
                "id": str(t.id),
                "document_id": str(t.document_id),
                "status": t.status,
                "attempt_number": t.attempt_number,
                "peppol_message_id": t.peppol_message_id,
                "error_message": t.error_message,
                "transmitted_at": t.transmitted_at.isoformat() if t.transmitted_at else None,
                "access_point_provider": t.access_point_provider,
            }
            for t in page_qs
        ]

        if limit is None:
            # Byte-identical back-compat: the plain envelope + counters.
            return Response(
                {
                    "results": transmissions,
                    "count": total,
                    "pending": counters["pending"],
                    "failed": counters["failed"],
                    "completed": counters["completed"],
                }
            )
        return page_envelope(
            request,
            limit,
            offset,
            transmissions,
            total,
            extra={
                "pending": counters["pending"],
                "failed": counters["failed"],
                "completed": counters["completed"],
            },
        )


class PeppolSettingsView(APIView):
    """
    GET / PATCH: Peppol settings.

    Manage Peppol/InvoiceNow configuration for the organisation.
    P7/F-10: PATCH is typed (IntegerField retry_attempts, booleans) and
    gated on can_manage_org — the pre-P7 raw setattr crashed on a
    non-numeric retry_attempts (500) and any member could flip the
    InvoiceNow enablement or the access-point provider.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get_permissions(self) -> Sequence[_SupportsHasPermission]:
        """PATCH mutates InvoiceNow configuration (enablement, access
        point) — manager-only (P7/F-10); GET stays member-readable."""
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsOrgMember(), CanManageOrg()]
        return super().get_permissions()

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get Peppol settings from database."""
        from apps.core.models import Organisation
        from apps.peppol.models import OrganisationPeppolSettings

        try:
            org = Organisation.objects.get(id=org_id)
            settings = OrganisationPeppolSettings.objects.filter(org_id=org_id).first()

            return Response(
                {
                    "enabled": org.invoicenow_enabled,
                    "participant_id": org.peppol_participant_id,
                    "is_configured": settings.is_configured if settings else False,
                    "access_point_provider": settings.access_point_provider if settings else None,
                    # P285/B1 (reports 4 F-H03, 5 M-03, 6 H07): the
                    # non-secret AP pair rides the GET — the settings
                    # card prefills from this response and PATCHes
                    # both fields on every save; omitting them meant
                    # any unrelated save (auto_transmit, retry) wiped
                    # the stored URL/LEI with the '' fallbacks and
                    # flipped is_configured false. The WRITE-ONLY pair
                    # (api_key, client_id) still never renders.
                    "access_point_url": (
                        settings.access_point_api_url if settings else None
                    ),
                    "access_point_legal_entity_id": (
                        settings.access_point_legal_entity_id
                        if settings
                        else None
                    ),
                    "auto_transmit": settings.auto_transmit if settings else False,
                    "retry_attempts": settings.transmission_retry_attempts if settings else 3,
                    "status": "configured"
                    if (settings and settings.is_configured)
                    else "not_configured",
                }
            )
        except Organisation.DoesNotExist:
            return Response(
                {
                    "error": {
                        "code": "not_found",
                        "message": "Organisation not found",
                        "details": {},
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )

    @wrap_response
    def patch(self, request: Request, org_id: UUID) -> Response:
        """Update Peppol settings (typed + validated, P7/F-10)."""
        from apps.core.models import Organisation
        from apps.peppol.models import OrganisationPeppolSettings
        from apps.peppol.serializers import PeppolSettingsSerializer

        serializer = PeppolSettingsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            org = Organisation.objects.get(id=org_id)
            settings, created = OrganisationPeppolSettings.objects.get_or_create(
                org_id=org_id,
                defaults={
                    "access_point_provider": "Storecove",
                    "access_point_api_key": "",
                    "access_point_client_id": "",
                    "access_point_api_url": "https://api.storecove.com",
                    "auto_transmit": False,
                    "transmission_retry_attempts": 3,
                },
            )

            updated_fields = []

            if "enabled" in data:
                org.invoicenow_enabled = data["enabled"]
                updated_fields.append("enabled")

            if "participant_id" in data:
                org.peppol_participant_id = data["participant_id"]
                updated_fields.append("participant_id")

            if "auto_transmit" in data:
                settings.auto_transmit = data["auto_transmit"]
                updated_fields.append("auto_transmit")

            if "access_point_provider" in data:
                settings.access_point_provider = data["access_point_provider"]
                updated_fields.append("access_point_provider")

            if "retry_attempts" in data:
                settings.transmission_retry_attempts = data["retry_attempts"]
                updated_fields.append("retry_attempts")

            # P263 (the audits' OPS-01/H04 arm): the AP onboarding
            # writes — the columns have existed since P81; the PATCH
            # never reached them. The api key is write-only (never in
            # any response); the URL/LEI validations ride the
            # serializer's own typed refusals.
            if "access_point_url" in data:
                settings.access_point_api_url = data["access_point_url"]
                updated_fields.append("access_point_url")

            if "access_point_api_key" in data:
                settings.access_point_api_key = data["access_point_api_key"]
                updated_fields.append("access_point_api_key")

            if "access_point_client_id" in data:
                settings.access_point_client_id = data["access_point_client_id"]
                updated_fields.append("access_point_client_id")

            if "access_point_legal_entity_id" in data:
                settings.access_point_legal_entity_id = data[
                    "access_point_legal_entity_id"
                ]
                updated_fields.append("access_point_legal_entity_id")

            org.save()
            settings.save()

            return Response(
                {
                    "message": "Peppol settings updated",
                    "enabled": org.invoicenow_enabled,
                    "participant_id": org.peppol_participant_id,
                    "is_configured": settings.is_configured,
                    "auto_transmit": settings.auto_transmit,
                    "updated_fields": updated_fields,
                }
            )
        except Organisation.DoesNotExist:
            return Response(
                {
                    "error": {
                        "code": "not_found",
                        "message": "Organisation not found",
                        "details": {},
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )


class PeppolAckIngestView(APIView):
    """P103/M-08 — POST: the IRAS/MLR acknowledgment ingest.

    The operational half of the InvoiceNow mandate: the ack the
    operator's AP relay (or an agent driving the API) posts reconciles
    the transmission — the MLR stamp, the IRAS reference column's
    first writer, the status transition, the PEPPOL_ACK audit row.
    Idempotent-calm on the re-ingest; the calm 404 on the unknown
    reference (no enumeration of what was transmitted).

    Manager-gated (the PeppolSettingsView.PATCH precedent: a typed
    operator surface, not a stranger-facing flood vector — no rate
    knob by design).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanManageOrg]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:

        from apps.peppol.serializers import PeppolAckSerializer
        from apps.peppol.services.acknowledgement_service import AcknowledgementService

        serializer = PeppolAckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = AcknowledgementService.ingest_ack(
            UUID(str(org_id)),
            decision=data["decision"],
            user_id=request.user.id,
            peppol_message_id=str(data.get("peppol_message_id"))
            if data.get("peppol_message_id")
            else None,
            iras_submission_id=data.get("iras_submission_id") or None,
            mlr_status=data.get("mlr_status", ""),
            reason=data.get("reason", ""),
        )
        return Response(result)


class PeppolExceptionQueueView(APIView):
    """P103/M-08 — GET: the unreconciled exception queue.

    The live-derived reconciliation surface: ACK_OVERDUE (DELIVERED,
    un-acked, past the 3-day SLA), STUCK_TRANSMITTING (in-flight past
    24h), REJECTED_UNACTIONED (an AP-level reject with no ack row).
    Every entry carries its age; the floors ride the envelope (the
    operator's SLA posture is visible in the response itself).
    Member-readable (the P7 read doctrine).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        from uuid import UUID

        from apps.peppol.services.acknowledgement_service import AcknowledgementService

        return Response(AcknowledgementService.exception_queue(UUID(str(org_id))))


class InvoiceNowCoverageView(APIView):
    """P249/LSG16-H03: the GST InvoiceNow coverage ledger's member
    surface — the distinct compliance ledger the audit asked for
    (sales AND purchases, non-Peppol documents, the earlier-of
    deadline, the never-submitted coverage).

    GET reads the period's honest position (member-open — the
    compliance posture is the members' business, the UEN-claim /
    break-glass read doctrine): the rows with their COMPUTED
    status (a row without evidence past its deadline is
    OVERDUE_NEVER_SUBMITTED), the totals, and the activation
    honesty (the AP presence vs the C5/IRAS activation — the H03
    naming ask). POST declares a manual document (an INWARD
    purchase received outside the app, the non-Peppol OUTWARD
    evidence, or the honest exclusion) — CanFileGST (the filer's
    own act, the filing family's floor).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get_permissions(self) -> Sequence[_SupportsHasPermission]:
        """POST is the filer's deliberate act — CanFileGST; GET stays
        member-readable (the per-method pattern)."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsOrgMember(), CanFileGST()]
        return super().get_permissions()

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Read the period's coverage position (the honest state —
        the computed statuses, the totals, the activation honesty).

        P256 (the audits' H03 wiring row): ``build_coverage_ledger``
        had no production caller, so a freshly-computed period could
        read as an empty "all clear". The build now rides the WRITE
        seams (the F5 compute — ``generate_f5`` — and the manual
        POST declarations). This GET — a P144 read-only span — never
        writes; instead it reconciles the source documents against
        the ledger rows and reports the gap HONESTLY
        (``missing_source_rows``): a period whose approved documents
        lack ledger rows is never presented as a clean all-clear."""
        from apps.peppol.services.coverage_service import (
            count_extra_source_documents,
            count_stale_source_documents,
            count_unmaterialised_source_documents,
            coverage_position,
        )

        gst_return = self._get_return(request, org_id)
        org = self._get_org(org_id)
        # P312/D10 (the 12-23 family's M-04/M3/CON-M3 row): the additive
        # ?limit=&offset= pagination contract over the rows list (the
        # P26/BE-M4 envelope precedent — absent the knobs the response
        # stays byte-identical; with them the rows slice + the envelope)
        from common.pagination import parse_limit_offset
        limit, offset = parse_limit_offset(request)
        # P330 (the 2026-12-29 audit reports' M-02): the window lives in
        # the SERVICE — an omitted ``limit`` over a period larger than
        # the default returns the default page AND the envelope (never
        # an unbounded materialisation, never a silent truncation); a
        # period inside the default keeps the unpaginated shape.
        position = coverage_position(
            org=org, gst_return=gst_return, limit=limit, offset=offset
        )
        if limit is not None or position.get("windowed"):
            query = request.GET.copy()
            if limit is None:
                query.setlist("limit", [str(position["limit"])])

            def _page(off: int) -> str:
                query.setlist("offset", [str(off)])
                return f"{request.path}?{query.urlencode()}"

            position["pagination"] = {
                "count": position["row_count"],
                "limit": position["limit"],
                "offset": offset,
                "next": (
                    _page(offset + position["limit"])
                    if offset + position["limit"] < position["row_count"]
                    else None
                ),
                "previous": (
                    _page(max(0, offset - position["limit"])) if offset > 0 else None
                ),
            }
        position["missing_source_rows"] = count_unmaterialised_source_documents(
            org, gst_return
        )
        # P268 (M03's read-side slice): the OVER-COMPLETE side —
        # source-linked rows whose document left the build's set
        # (deleted, voided, or basis-moved). The additive key; the
        # manual declarations are never extras (the build preserves
        # them BY DESIGN).
        position["extra_source_rows"] = count_extra_source_documents(
            org, gst_return
        )
        # P270 (the content arm of the same read family): the CONTENT
        # side — source-linked rows whose materialised content no
        # longer matches what the build would materialise from the
        # source's CURRENT content (the amounts/date/identity drift
        # that previously read a clean all-clear). The additive key;
        # the manual declarations are never stale (their content is
        # the operator's own assertion).
        position["stale_source_rows"] = count_stale_source_documents(
            org, gst_return
        )
        if (
            position["missing_source_rows"]
            or position["extra_source_rows"]
            or position["stale_source_rows"]
        ):
            position.setdefault("activation", {})[
                "ledger_stale"
            ] = True
        return Response(position)

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Declare a manual coverage document (the INWARD
        purchases / the non-Peppol evidence / the exclusions) — the
        typed refusals ride the CoverageError family."""
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        org = self._get_org(org_id)
        gst_return = self._get_return(request, org_id)
        # P286/F1 (reports 4's F-L02 / 6's L01): the strict boundary —
        # unknown keys and non-scalar values refuse typed BEFORE the
        # service's own domain validation (which stays the single
        # source of truth for the domain rules)
        from apps.peppol.serializers import CoverageDeclarationBoundarySerializer

        boundary = CoverageDeclarationBoundarySerializer(data=request.data)
        boundary.is_valid(raise_exception=True)
        payload = boundary.validated_data

        try:
            row = declare_document(
                org=org,
                gst_return=gst_return,
                payload=payload,
                user=request.user if isinstance(request.user, AppUser) else None,
            )
        except CoverageError as exc:
            # P256 (the audits' envelope row): the house
            # {error:{code,message}} shape — the pre-fix
            # {detail, code} envelope was the platform's only
            # non-standard error shape.
            return Response(
                {
                    "error": {
                        "code": exc.code,
                        "message": str(exc),
                        # P336/D1: CoverageError is not a LedgerSGException —
                        # the literal stays, carrying the contract's details key
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "coverage_document": {
                    "id": str(row.id),
                    "direction": row.direction,
                    "channel": row.channel,
                    "document_type": row.document_type,
                    "document_ref": row.document_ref,
                    "deadline": row.deadline.isoformat(),
                    "evidence_ref": row.evidence_ref,
                    "exclusion_reason": row.exclusion_reason,
                }
            },
            status=status.HTTP_201_CREATED,
        )

    def _get_org(self, org_id: UUID) -> Organisation:
        from apps.core.models import Organisation

        try:
            return Organisation.objects.get(id=org_id)
        except Organisation.DoesNotExist as exc:
            from common.exceptions import UnauthorizedOrgAccess

            raise UnauthorizedOrgAccess("Organisation not found") from exc

    def _get_return(self, request: Request, org_id: UUID) -> GSTReturn:
        """The ?return_id= target (404-shaped on an unknown id, the
        honest-miss family) or the org's open return (the latest
        non-FILED — the period a declaration targets).

        P263 (the audits' M01(r12)/AUDIT-M03 row): the raw
        ``return_id`` string is parsed as a UUID FIRST — the pre-fix
        shape fed it straight to ``qs.filter(id=return_id)`` and a
        malformed value (``not-a-uuid``) crashed the ORM lookup into
        HTTP 500. The typed boundary: malformed → 400
        ``coverage_invalid_return_id``; well-formed but unknown → the
        404 ``not_found`` family (the honest miss — a foreign return
        is not an authorisation statement about it)."""
        from apps.core.models import GSTReturn
        from common.exceptions import ResourceNotFound, ValidationError

        return_id = request.query_params.get("return_id") or (
            request.data.get("return_id") if isinstance(request.data, dict) else None
        )
        qs = GSTReturn.objects.filter(org_id=org_id)
        if return_id:
            try:
                parsed = UUID(str(return_id))
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValidationError(
                    "The return_id must be a valid UUID (the coverage "
                    "ledger's target identifier).",
                    code="coverage_invalid_return_id",
                ) from exc
            try:
                return qs.get(id=parsed)
            except GSTReturn.DoesNotExist as exc:
                raise ResourceNotFound(
                    "GST return not found for this organisation."
                ) from exc
        # P274 (R1-LOW-01): the FULL immutable family — FILED,
        # AMENDED and EXPIRED are all unactionable targets for a
        # declaration (the POST refuses the family with
        # ``coverage_period_filed``); an AMENDED or EXPIRED return
        # must never shadow the open period a declaration targets
        # (the pre-P274 shape excluded FILED only).
        obj = (
            qs.exclude(status__in=["FILED", "AMENDED", "EXPIRED"])
            .order_by("-period_end")
            .first()
        )
        if obj is None:
            raise ResourceNotFound(
                "No open GST return for this organisation."
            )
        return obj


class InvoiceNowCoverageSupersedeView(APIView):
    """P279 (report 2's LSG26-H06, the v1.2.93 rung): the manual
    declaration's controlled correction — POST the corrected content
    + the reason; the immutable original keeps its evidence (the
    chain survives), the successor row carries the correction, and
    the audit row rides the same transaction. The filer's deliberate
    act (CanFileGST — the declare family's own posture).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(
        self, request: Request, org_id: UUID, declaration_id: UUID
    ) -> Response:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            supersede_declaration,
        )

        try:
            from apps.core.services import mfa_service

            # P286/F1: the controlled-correction seam carries the same
            # strict boundary (the declaration vocabulary + the
            # correction's own reason key)
            from apps.peppol.serializers import (
                CoverageSupersedeBoundarySerializer,
            )

            boundary = CoverageSupersedeBoundarySerializer(data=request.data)
            boundary.is_valid(raise_exception=True)

            successor = supersede_declaration(
                org=InvoiceNowCoverageView()._get_org(org_id),
                declaration_id=declaration_id,
                payload=boundary.validated_data,
                user=request.user if isinstance(request.user, AppUser) else None,
                sid=mfa_service.actor_sid(request),
            )
        except CoverageError as exc:
            # the tenant-isolation 404 (a cross-org declaration reads
            # exactly like a missing one); the typed family stays 400
            return Response(
                {
                    "error": {
                        "code": exc.code,
                        "message": str(exc),
                        # P336/D1: CoverageError is not a LedgerSGException —
                        # the literal stays, carrying the contract's details key
                        "details": {},
                    }
                },
                status=(
                    status.HTTP_404_NOT_FOUND
                    if exc.code == "coverage_declaration_not_found"
                    else status.HTTP_400_BAD_REQUEST
                ),
            )
        return Response(
            {
                "successor_declaration_id": str(successor.id),
                "supersedes_declaration_id": str(declaration_id),
                "document_ref": successor.document_ref,
                "declaration_status": "ACTIVE",
                "supersession_reason": (
                    request.data.get("supersession_reason")
                    if isinstance(request.data, dict)
                    else None
                ),
            }
        )


class InvoiceNowCoverageEvidenceView(APIView):
    """P275 Wave D (the registered manual-evidence UPGRADE seam's HTTP
    half): POST upgrades a DECLARED manual row with its IRAS
    submission evidence — exactly once (the one-shot doctrine; the
    v1.2.91 rung's guarded carve-out is the DB half).

    POST-only by design (never PATCH): the append-only doctrine's own
    shape — a new submission event, never an edit of a prior one.
    The permission is CanFileGST (the filer's own act — the
    declaration endpoint's own floor).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanFileGST]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        from datetime import datetime

        from apps.peppol.services.coverage_service import (
            CoverageError,
            submit_manual_evidence,
        )

        org = InvoiceNowCoverageView()._get_org(org_id)
        gst_return = InvoiceNowCoverageView()._get_return(request, org_id)
        # P286/F1: the evidence-upgrade seam carries the same strict
        # boundary (unknown keys / non-scalars refuse typed)
        from apps.peppol.serializers import CoverageEvidenceBoundarySerializer

        boundary = CoverageEvidenceBoundarySerializer(data=request.data)
        boundary.is_valid(raise_exception=True)
        payload = boundary.validated_data

        submitted_raw = payload.get("submitted_at")
        submitted_at: datetime | None = None
        if submitted_raw:
            try:
                submitted_at = datetime.fromisoformat(str(submitted_raw))
            except (TypeError, ValueError):
                return Response(
                    {
                        "error": {
                            "code": "coverage_invalid_submitted_at",
                            "message": "The submitted_at must be an ISO datetime.",
                            "details": {},
                        }
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            row = submit_manual_evidence(
                org=org,
                gst_return=gst_return,
                direction=str(payload.get("direction", "")),
                document_type=str(payload.get("document_type", "")),
                document_ref=str(payload.get("document_ref", "")),
                evidence_ref=str(payload.get("evidence_ref", "") or ""),
                submitted_at=submitted_at,
                user=request.user if isinstance(request.user, AppUser) else None,
            )
        except CoverageError as exc:
            return Response(
                {
                    "error": {
                        "code": exc.code,
                        "message": str(exc),
                        # P336/D1: CoverageError is not a LedgerSGException —
                        # the literal stays, carrying the contract's details key
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "coverage_document": {
                    "id": str(row.id),
                    "direction": row.direction,
                    "document_type": row.document_type,
                    "document_ref": row.document_ref,
                    "evidence_ref": row.evidence_ref,
                    "submitted_at": (
                        row.submitted_at.isoformat() if row.submitted_at else None
                    ),
                    "status": "SUBMITTED",
                }
            }
        )
