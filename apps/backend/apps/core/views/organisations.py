"""
Organisation views for LedgerSG.

Organisation CRUD, GST registration, fiscal year management.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import IntegrityError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.authentication import CORSJWTAuthentication

if TYPE_CHECKING:
    from collections.abc import Sequence
    from uuid import UUID

    from rest_framework.permissions import _SupportsHasPermission
    from rest_framework.request import Request

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    FiscalYear,
    Organisation,
)
from apps.core.permissions import (
    CanFileGST,
    CanManageOrg,
    CanViewReports,
    IsOrgMember,
)
from apps.core.serializers import (
    FiscalYearSerializer,
    GSTRegistrationSerializer,
    OrganisationCreateSerializer,
    OrganisationSerializer,
)
from apps.core.services import organisation_service
from common.exceptions import UnauthorizedOrgAccess, ValidationError
from common.views import wrap_response

# P194 (audit 2's M-08): the settings PATCH's GST-critical subset —
# ONLY a payload touching one of these fields demands the step-up
# window (the tax-registration/filing shape is the statutory mutation;
# profile-only PATCHes stay ungated — the proportionality the audit's
# "tax-critical settings" names).
_GST_CRITICAL_SETTINGS: frozenset[str] = frozenset(
    {
        "gst_registered",
        "gst_reg_number",
        "gst_reg_date",
        # P217: the deregistration date is the statutory twin of the
        # registration pair (the F8 final-return's own dependency).
        "gst_dereg_date",
        "gst_scheme",
        "gst_filing_frequency",
        # P203 (the ADR-P202 execution contract): the registration
        # regime is the tax-registration shape (the P194/M-08
        # doctrine's own class — the statutory question the org's
        # registration answers); a PATCH touching it demands the
        # fresh step-up window like its GST siblings do.
        "gst_registration_regime",
        # P207 (F-02, audit 1's Medium): the IGDS approval — the Import
        # GST Deferment Scheme approval is the tax-registration shape
        # (the audit's own scope row: "under the existing gst_settings
        # step-up scope"). P221: the evidence triple rides the same
        # gate (the reference/date/attestation are the approval's own
        # statutory mutation class).
        "igds_approved",
        "igds_approval_reference",
        "igds_approval_date",
        "igds_attestation_text",
    }
)


class OrganisationListCreateView(APIView):
    """
    GET: List user's organisations
    POST: Create new organisation
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @wrap_response
    def get(self, request: Request) -> Response:
        """List organisations where user is a member.

        P263 (the audits' L03/H02(r13) family): deactivated orgs
        (``is_active=False`` — the retired audit/test fixtures) stay
        OFF the member list by default; the explicit
        ``?include_inactive=true`` keeps the audit trail reachable
        for the manager who asks for it.
        """
        caller = request.user
        if not isinstance(caller, AppUser):
            raise ValidationError("Authentication required.", code="not_authenticated")
        include_inactive = str(
            request.query_params.get("include_inactive", "")
        ).strip().lower() in {"true", "1", "yes"}
        qs = Organisation.objects.filter(user_memberships__user=caller)
        if not include_inactive:
            qs = qs.filter(is_active=True)
        orgs = qs.distinct()

        serializer = OrganisationSerializer(orgs, many=True)
        # P21/BE-M6: the list-envelope unification — every list surface
        # speaks {results, count} (reports keep their {data: {...}}
        # payloads); the frontend + API guide read one key.
        return Response({"results": serializer.data, "count": len(serializer.data)})

    @wrap_response
    def post(self, request: Request) -> Response:
        """Create new organisation with full setup."""
        serializer = OrganisationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create organisation
        caller = request.user
        if not isinstance(caller, AppUser):
            raise ValidationError("Authentication required.", code="not_authenticated")
        org = organisation_service.create_organisation(
            user=caller, **serializer.validated_data
        )

        return Response(OrganisationSerializer(org).data, status=status.HTTP_201_CREATED)


class OrganisationDetailView(APIView):
    """
    GET: Get organisation details
    PATCH: Update organisation
    DELETE: Deactivate organisation (soft delete)
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get organisation details."""
        org = self._get_org(org_id)
        serializer = OrganisationSerializer(org)

        # Add additional data
        data = serializer.data
        data["member_count"] = org.user_memberships.count()
        data["fiscal_year_count"] = org.fiscalyear_set.count()
        data["account_count"] = org.account_set.filter(is_system=False).count()

        return Response(data)

    @wrap_response
    def patch(self, request: Request, org_id: UUID) -> Response:
        """Update organisation settings."""
        org = self._get_org(org_id)

        # Check permission
        self._check_permission(request, "can_manage_org")

        # P11/M-5: typed allowlist — the raw filter let entity_type /
        # base_currency / country values that violate the schema's CHECKs
        # and column sizes through to IntegrityError/DataError 500s.
        from apps.core.serializers.organisation import OrganisationUpdateSerializer

        serializer = OrganisationUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updates = serializer.validated_data

        # P10: DB-level uen UNIQUE must surface as a 400 field error here
        # too.
        _uen_in_updates = "uen" in updates
        _uen_before = org.uen
        if _uen_in_updates:
            from apps.core.serializers.organisation import ensure_uen_available

            ensure_uen_available(updates["uen"], exclude_org=org)

        org = organisation_service.update_organisation(org, **updates)

        # P240/M06-deeper (ADR-P240): the PATCH re-claim seam — a uen
        # change relinquishes the old claim (RELEASES, its evidence
        # retained) and claims the new UEN (a fresh PENDING claim
        # riding the same window); a uen clear is the same relinquish
        # with no successor. The lifecycle stays in step with the org
        # row's uen on every write path.
        if _uen_in_updates:
            from apps.core.services import uen_claim_service

            caller_for_claim = request.user
            _actor_id = (
                caller_for_claim.id
                if isinstance(caller_for_claim, AppUser)
                else None
            )
            uen_claim_service.sync_claim_on_uen_change(
                org, _uen_before, updates["uen"], actor_id=_actor_id
            )
        return Response(OrganisationSerializer(org).data)

    @wrap_response
    def delete(self, request: Request, org_id: UUID) -> Response:
        """Deactivate organisation (soft delete).

        P194 (audit 2's M-08): the deactivation joins the step-up-gated
        family — a comparably-sensitive organisation-level mutation (a
        stolen privileged token must not flip an org off on its own).
        """
        org = self._get_org(org_id)

        # Check permission
        self._check_permission(request, "can_manage_org")

        # P194/M-08: the step-up gate (the session-lineage-bound window;
        # the three-tier doctrine — MFA-enabled actors need the fresh
        # window, the factor-less tiers ride the P150 enrolment
        # doctrine exactly like every standing seam)
        from apps.core.services import mfa_service

        # P194/M-08 + P165: the DRF user union narrowed per the
        # _mfa_caller doctrine (the audit_log gate's own pattern)
        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        mfa_service.require_step_up(
            caller.id, scope="org_deactivation", sid=mfa_service.actor_sid(request)
        )

        # Deactivate
        org.is_active = False
        org.save()

        # P240/M06-deeper (LSG11-M04's own line: "Release the UEN on
        # org deactivation"): a deactivated org is not operating — its
        # live UEN claim RELEASES and the reservation returns to the
        # pool (the claim row's evidence retained; a LEGACY org's uen
        # clears with the same audited org-row UPDATE). The audit's
        # live evidence for the finding was exactly this shape: the
        # deactivated probe org still held its UEN.
        from apps.core.services import uen_claim_service

        caller_for_release = caller.id if isinstance(caller, AppUser) else None
        uen_claim_service.release_on_deactivation(org, actor_id=caller_for_release)

        # P106 (audit 1's L-02): a 204 response carries NO body —
        # RFC 9110 §9.3.5; clients and proxies may drop or choke on a
        # body-carrying 204. The deactivated state is the response.
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _get_org(self, org_id: UUID) -> Organisation:
        """Get organisation by ID or raise 404."""
        try:
            return Organisation.objects.get(id=org_id)
        except Organisation.DoesNotExist as exc:
            raise UnauthorizedOrgAccess("Organisation not found") from exc

    def _check_permission(self, request: Request, permission: str) -> bool:
        """Check if user has specific permission."""
        org_role = getattr(request, "org_role", {})
        if org_role.get(permission) or getattr(request.user, "is_superadmin", False):
            return True
        raise UnauthorizedOrgAccess("Insufficient permissions")


class GSTRegistrationView(APIView):
    """
    POST: Register for GST
    DELETE: Deregister from GST
    """

    authentication_classes = [CORSJWTAuthentication]
    # P8/G-1: this view's mutating verbs are POST/DELETE (there is no PATCH)
    # — both change core tax configuration, so the manager gate is
    # class-level. (The P7/F-10 get_permissions() pattern fits the settings
    # views, whose mutation IS PATCH; applying it here loosened these
    # write actions to any member.)
    permission_classes = [IsAuthenticated, IsOrgMember, CanManageOrg]

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Register organisation for GST.

        P194 (audit 2's M-08): the GST registration toggle joins the
        step-up-gated family (the tax-registration state is a
        comparably-sensitive statutory mutation).
        """
        org = self._get_org(org_id)

        serializer = GSTRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # P194/M-08: the step-up gate — AFTER the payload's own typed
        # validation, BEFORE the mutation
        from apps.core.services import mfa_service

        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        mfa_service.require_step_up(
            caller.id, scope="gst_registration", sid=mfa_service.actor_sid(request)
        )

        org = organisation_service.toggle_gst_registration(
            org,
            registered=True,
            reg_number=serializer.validated_data["gst_reg_number"],
            reg_date=serializer.validated_data["gst_reg_date"],
        )

        return Response(OrganisationSerializer(org).data)

    @wrap_response
    def delete(self, request: Request, org_id: UUID) -> Response:
        """Deregister from GST (the same step-up gate — P194/M-08)."""
        org = self._get_org(org_id)

        from apps.core.services import mfa_service

        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        mfa_service.require_step_up(
            caller.id, scope="gst_registration", sid=mfa_service.actor_sid(request)
        )

        org = organisation_service.toggle_gst_registration(org, registered=False)

        return Response(OrganisationSerializer(org).data)

    def _get_org(self, org_id: UUID) -> Organisation:
        """Get organisation by ID or raise 404."""
        try:
            return Organisation.objects.get(id=org_id)
        except Organisation.DoesNotExist as exc:
            raise UnauthorizedOrgAccess("Organisation not found") from exc


class FiscalYearListView(APIView):
    """
    GET: List fiscal years

    P210/X-2 (the external API authorization audit's finding 2): the
    class-level CanCreateJournals gate is RETIRED — the view is
    GET-only (the docstring's stale "POST: Create new fiscal year"
    named a method that never existed; the org-creation bootstrap mints
    the fiscal years), so the write gate gated nothing but the read —
    the spill that 403'd the read-only Viewer on a read surface. The
    read joins the sibling FiscalPeriodListView posture: member-open.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """List fiscal years for organisation."""
        fiscal_years = FiscalYear.objects.filter(org_id=org_id).order_by("-start_date")

        serializer = FiscalYearSerializer(fiscal_years, many=True)
        # P21/BE-M6: the list-envelope unification ({results, count}).
        return Response({"results": serializer.data, "count": len(serializer.data)})


class UENClaimPositionView(APIView):
    """
    P240/M06-deeper (ADR-P240): the claim-then-verify lifecycle's
    member-visible read — the org's own claim position (the state,
    the window's days remaining, the evidence, the releases, the
    LEGACY/NONE shapes). The P210 read doctrine: member-open reads
    (IsOrgMember), the typed 403s stay on the write family; the
    privileged lifecycle actions (verify/transfer/release) ride the
    operator shell, never an HTTP surface.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Read the org's UEN claim position (the lazy expiry
        materialises first — the read is the state machine's own
        truth)."""
        org = self._get_org(org_id)

        from apps.core.services.uen_claim_service import (
            get_uen_claim_position,
        )

        position = get_uen_claim_position(org)

        def _iso(value: object) -> str | None:
            from datetime import datetime as _dt

            from django.utils import timezone as _tz

            if value is None:
                return None
            if isinstance(value, _dt):
                if value.tzinfo is not None:
                    return _tz.localtime(value).isoformat()
                return value.isoformat()
            return str(value)

        claim_id = position["claim_id"]
        envelope = {
            "claim_id": str(claim_id) if claim_id is not None else None,
            "claim_status": position["claim_status"],
            "uen": position["uen"],
            "claim_uen": position.get("claim_uen"),
            "entity_name": position["entity_name"],
            "claimed_at": _iso(position["claimed_at"]),
            "expires_at": _iso(position["expires_at"]),
            "days_remaining": position["days_remaining"],
            "evidence_reference": position["evidence_reference"],
            "verified_at": _iso(position["verified_at"]),
            "released_at": _iso(position["released_at"]),
            "window_days": position["window_days"],
            "legacy_reservation": position["legacy_reservation"],
        }
        return Response({"uen_claim": envelope})

    def _get_org(self, org_id: UUID) -> Organisation:
        """Get organisation by ID or raise 404 (the family's own
        honest-miss shape)."""
        try:
            return Organisation.objects.get(id=org_id)
        except Organisation.DoesNotExist as exc:
            raise UnauthorizedOrgAccess("Organisation not found") from exc


class FilingBreakGlassView(APIView):
    """
    P241/M07-deeper (ADR-P241): the sole-filer break-glass record's
    member surface — the explicit, time-limited, expiring, audited,
    operator-reviewed emergency grant for the sole-filer
    strict-four-eyes shape (the four reports' own remedy).

    GET reads the org's emergency posture (member-open, the P210 read
    doctrine: the org's members SEE the break-glass state); POST
    records the explicit emergency (CanFileGST + the "filing" step-up
    window — the P194 central policy reuses the filing family's own
    scope: one 5-minute window covers create-the-record and file-the-
    return). The review/revocation ride the operator shell
    (manage.py filing_break_glass_admin) — NO HTTP surface for the
    privileged actions: the org has no second reviewer BY CONSTRUCTION,
    the operator shell IS the independent-review channel (the
    mfa_unlock_totp_device / uen_claim_admin convention).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get_permissions(self) -> Sequence[_SupportsHasPermission]:
        """POST is the filer's own deliberate act — CanFileGST (the
        write family's typed floor); GET stays member-readable (the
        P7/F-10 per-method pattern)."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsOrgMember(), CanFileGST()]
        return super().get_permissions()

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Read the org's break-glass posture (the lazy expiry
        materialises first — the read is the state machine's own
        truth)."""
        org = self._get_org(org_id)

        from apps.core.services.filing_break_glass_service import (
            get_break_glass_position,
        )

        position = get_break_glass_position(org)
        return Response({"filing_break_glass": self._envelope(position)})

    @wrap_response
    def post(self, request: Request, org_id: UUID) -> Response:
        """Record the explicit emergency: the reason is required (the
        service's typed refusals carry the honesty gates — the knob
        must be on, the org census must be the sole-filer shape, one
        live record per org)."""
        from apps.core.services import mfa_service
        from apps.core.services.filing_break_glass_service import (
            create_break_glass,
            get_break_glass_position,
        )

        org = self._get_org(org_id)
        caller = request.user
        if not isinstance(caller, AppUser) or caller.id is None:
            raise UnauthorizedOrgAccess("Authentication required.")
        # the filing family's own scope — the fresh window covers the
        # create and the filing it enables (the P194 central policy;
        # no new scope, the 12-scope registry holds).
        mfa_service.require_step_up(
            caller.id, scope="filing", sid=mfa_service.actor_sid(request)
        )
        raw_reason = (
            request.data.get("reason")
            if isinstance(request.data, dict)
            else None
        )
        reason = str(raw_reason).strip() if raw_reason is not None else ""
        create_break_glass(org=org, user=caller, reason=reason)
        position = get_break_glass_position(org)
        return Response(
            {"filing_break_glass": self._envelope(position)},
            status=status.HTTP_201_CREATED,
        )

    def _envelope(self, position: dict[str, object]) -> dict[str, object]:
        """The honest position envelope (UUID/datetime → wire)."""
        from datetime import datetime as _dt

        from django.utils import timezone as _tz

        def _iso(value: object) -> str | None:
            if value is None:
                return None
            if isinstance(value, _dt):
                if value.tzinfo is not None:
                    return _tz.localtime(value).isoformat()
                return value.isoformat()
            return str(value)

        record_id = position["record_id"]
        created_by = position["created_by"]
        reviewed_by = position["reviewed_by"]
        return {
            "record_id": str(record_id) if record_id is not None else None,
            "record_status": position["record_status"],
            "reason": position["reason"],
            "created_by": str(created_by) if created_by is not None else None,
            "expires_at": _iso(position["expires_at"]),
            "days_remaining": position["days_remaining"],
            "reviewed_by": str(reviewed_by) if reviewed_by is not None else None,
            "reviewed_at": _iso(position["reviewed_at"]),
            "review_note": position["review_note"],
            "revoked_at": _iso(position["revoked_at"]),
            "window_days": position["window_days"],
        }

    def _get_org(self, org_id: UUID) -> Organisation:
        """Get organisation by ID or raise 404 (the family's own
        honest-miss shape)."""
        try:
            return Organisation.objects.get(id=org_id)
        except Organisation.DoesNotExist as exc:
            raise UnauthorizedOrgAccess("Organisation not found") from exc


class OrganisationSummaryView(APIView):
    """
    GET: Get organisation summary/dashboard data
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanViewReports]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get organisation summary."""
        org = Organisation.objects.get(id=org_id)

        # Get current fiscal year
        current_fy = (
            FiscalYear.objects.filter(org_id=org_id, is_closed=False).order_by("start_date").first()
        )

        # Get open periods count
        open_periods = FiscalPeriod.objects.filter(org_id=org_id, is_open=True).count()

        # Get account counts
        total_accounts = Account.objects.filter(org_id=org_id).count()
        active_accounts = Account.objects.filter(org_id=org_id, is_active=True).count()

        # Get member count
        member_count = org.user_memberships.count()

        return Response(
            {
                "organisation": OrganisationSerializer(org).data,
                "current_fiscal_year": FiscalYearSerializer(current_fy).data
                if current_fy
                else None,
                "open_periods": open_periods,
                "total_accounts": total_accounts,
                "active_accounts": active_accounts,
                "member_count": member_count,
            }
        )


class OrganisationSettingsView(APIView):
    """
    GET / PATCH: Organisation settings.

    Returns or updates organisation configuration settings.
    P7/F-10: PATCH is typed (entity_type from the model vocabulary,
    fy_start_month 1-12, 3-char currency) and gated on can_manage_org —
    the pre-P7 raw setattr crashed on invalid values (DB CHECK
    IntegrityError -> 500) and any member could change the base currency.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get_permissions(self) -> Sequence[_SupportsHasPermission]:
        """PATCH changes core organisation configuration (base currency,
        GST, fiscal year) — manager-only (P7/F-10); GET stays
        member-readable."""
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsOrgMember(), CanManageOrg()]
        return super().get_permissions()

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        """Get organisation settings."""
        try:
            org = Organisation.objects.get(id=org_id)
            return Response(
                {
                    "id": str(org.id),
                    "name": org.name,
                    "legal_name": org.legal_name,
                    "uen": org.uen,
                    "entity_type": org.entity_type,
                    "base_currency": org.base_currency,
                    "timezone": org.timezone,
                    "fy_start_month": org.fy_start_month,
                    "gst_registered": org.gst_registered,
                    # P217 (LSG-M02): the deregistration date surfaces in
                    # the settings GET (the F8 creation's dependency).
                    "gst_dereg_date": org.gst_dereg_date,
                    "gst_reg_number": org.gst_reg_number,
                    "gst_scheme": org.gst_scheme,
                    "gst_filing_frequency": org.gst_filing_frequency,
                    # P207 (F-02): the IGDS approval surfaces in the
                    # settings GET envelope (the onboarding seam's
                    # visibility row). P221: the honest label + the
                    # evidence read-back (the declaration is the
                    # operator own claim — declared, not IRAS-verified).
                    "igds_approved": org.igds_approved,
                    # P223 (report 6's LSG8-L01): the truthful label —
                    # "declared" ONLY on an approved org; an
                    # unapproved/withdrawn org reads "none" (the
                    # hard-coded "declared" lied on every read)
                    "igds_verification": (
                        "declared" if org.igds_approved else "none"
                    ),
                    "igds_approval_reference": org.igds_approval_reference,
                    "igds_approval_date": org.igds_approval_date,
                    "igds_attestation_text": org.igds_attestation_text,
                    "peppol_participant_id": org.peppol_participant_id,
                    "invoicenow_enabled": org.invoicenow_enabled,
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
        """Update organisation settings (typed + allowlisted, P7/F-10)."""
        from apps.core.serializers.organisation import OrganisationSettingsSerializer

        try:
            org = Organisation.objects.get(id=org_id)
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

        # P11/M-5: the instance is bound BEFORE validation so the
        # GST-consistency pair (and any instance-aware check) reads the
        # instance-merged effective values instead of the payload alone.
        # P223 (LSG8-M03): the settings_patch context flag arms the
        # serializer's unknown-key refusal on THIS surface (the
        # settings PATCH is the false-success surface the audit
        # probed; other consumers of the serializer stay permissive).
        serializer = OrganisationSettingsSerializer(
            org,
            data=request.data,
            context={"settings_patch": True},
        )
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        # P194 (audit 2's M-08): the CONDITIONAL step-up gate — only a
        # PATCH touching the GST-critical subset demands the fresh
        # window (the tax-registration/filing shape is the sensitive
        # mutation; a profile-only PATCH stays ungated — the
        # proportionality the audit's "tax-critical settings" asks
        # for). AFTER the payload's own typed validation, BEFORE the
        # mutation.
        if _GST_CRITICAL_SETTINGS.intersection(validated):
            from apps.core.services import mfa_service

            caller = request.user
            if not isinstance(caller, AppUser) or caller.id is None:
                raise UnauthorizedOrgAccess("Authentication required.")
            mfa_service.require_step_up(
                caller.id,
                scope="gst_settings",
                sid=mfa_service.actor_sid(request),
            )

        # P10: DB-level uen UNIQUE must surface as a 400 field error here
        # too (the serializer has no instance context to exclude self).
        if "uen" in validated:
            from apps.core.serializers.organisation import ensure_uen_available

            ensure_uen_available(validated["uen"], exclude_org=org)

        updated_fields = []
        for field, value in validated.items():
            setattr(org, field, value)
            updated_fields.append(field)

        # P221 (A3-M05 "+ audit" arm): the IGDS approval toggle emits
        # its typed critical audit row — the privileged statutory
        # mutation and its audit row commit atomically (the P126
        # doctrine; the evidence triple rides the payload). The
        # emission sits INSIDE the caller's transaction: an emission
        # failure rolls the toggle back with it.
        _igds_flipped = "igds_approved" in validated
        if _igds_flipped:
            from apps.core.models import AuditEventLog

            caller = request.user
            _uid = caller.id if isinstance(caller, AppUser) else None
            AuditEventLog.emit(
                user_id=_uid,
                action=(
                    "IGDS_APPROVAL_DECLARED"
                    if org.igds_approved
                    else "IGDS_APPROVAL_WITHDRAWN"
                ),
                entity_schema="core",
                entity_table="organisation",
                entity_id=org.id,
                new_data={
                    "igds_approved": org.igds_approved,
                    "igds_approval_reference": org.igds_approval_reference,
                    "igds_approval_date": (
                        str(org.igds_approval_date)
                        if org.igds_approval_date
                        else None
                    ),
                    # P223 (LSG8-L01): the audit payload's label rides
                    # the same truthful rule as the read surfaces
                    "igds_verification": (
                        "declared" if org.igds_approved else "none"
                    ),
                },
                critical=True,
            )

        # P11/L-9: the UEN check-then-write is racy — the concurrent loser
        # hits the DB UNIQUE constraint; surface the same 400 field error.
        try:
            org.save()
        except IntegrityError as exc:
            from rest_framework import serializers

            from apps.core.services.organisation_service import (
                _integrity_error_is_uen_unique,
                _integrity_refused,
            )

            if not _integrity_error_is_uen_unique(exc):
                raise _integrity_refused(exc) from exc
            raise serializers.ValidationError(
                {
                    "uen": (
                        "This UEN cannot be registered here — verified "
                        "entity ownership is required. If this is your "
                        "entity's UEN, complete ownership verification "
                        "with the operator."
                    )
                }
            ) from exc
        return Response(
            {
                "message": "Settings updated successfully",
                "id": str(org.id),
                "updated_fields": updated_fields,
            }
        )


class OrganisationPolicyListView(APIView):
    """P157 (audit 1's M-12 + the reg-34 rider): the org's policy rows —
    the FIRST API consumer of ``core.organisation_setting`` (the §3j
    key-value table; the §11a DB trigger lands the evidence row on
    every write automatically).

    GET /api/v1/{org_id}/settings/policies/ — member-readable (the
    roster posture: policy visibility is not admin-gated — the
    management gating stays on the PUT, the P7/F-10 doctrine). The
    P21/BE-M6 list envelope: ``{results, count}``.
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember]

    @wrap_response
    def get(self, request: Request, org_id: UUID) -> Response:
        from apps.core.services import org_policy_service

        org = Organisation.objects.get(id=org_id)
        rows = org_policy_service.list_policies(org)
        return Response({"results": rows, "count": len(rows)})


class OrganisationPolicyPutView(APIView):
    """P157: the per-key policy upsert — the validator registry.

    PUT /api/v1/{org_id}/settings/policies/{key}/ — CanManageOrg-gated
    (the P7/F-10 settings precedent: management mutations are
    manager-only). The body IS the policy value (``{"roles": [...]}``
    for ``require_mfa_for_roles``; ``{"classification": "..."}`` for
    ``gst_org_classification``). An unknown key is the typed 400
    ``unknown_policy_key``; each known key carries its own typed
    validation (the service's registry). The mfa key's save stamps the
    14-day enrolment windows for every covered factor-less member (the
    P150 grandfather shape — the response carries the count; the
    re-save rescue is the locked-out member's remedy).
    """

    authentication_classes = [CORSJWTAuthentication]
    permission_classes = [IsAuthenticated, IsOrgMember, CanManageOrg]

    @wrap_response
    def put(self, request: Request, org_id: str, key: str) -> Response:
        from apps.core.services import mfa_service, org_policy_service

        org = Organisation.objects.get(id=org_id)
        # P336/A2 (the 2026-12-31_1 report's MFA-02): the policy write
        # joins the step-up-gated family — a factor-holding actor needs a
        # window stamped for ``org_policy`` on the calling lineage (the
        # P202 + P149 rules), a factor-less one rides the P150 countdown.
        # Every key rides the gate (one view, one gate): the MFA policy,
        # the GST classification and the four-eyes knob are all
        # management writes of the same weight, and each was reachable
        # with a stolen session alone.
        # (P165: the DRF user union narrowed per the _mfa_caller doctrine —
        # IsAuthenticated guarantees a real AppUser past the gate; the gate
        # takes its id, never the ``UUID | None`` the union types.)
        actor = request.user
        if not isinstance(actor, AppUser):
            raise ValidationError("Authentication required.", code="not_authenticated")
        mfa_service.require_step_up(
            actor.pk, scope="org_policy", sid=mfa_service.actor_sid(request)
        )
        row, stamped = org_policy_service.set_policy(org, key, request.data)
        return Response(
            {
                "setting_key": row.setting_key,
                "setting_value": row.setting_value,
                "description": row.description,
                "updated_at": row.updated_at,
                "stamped_enrolment_windows": stamped,
            }
        )
