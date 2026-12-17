"""
Core URL configuration.

Routes for authentication (non-org-scoped) and organisation management.
"""

from django.urls import include, path

from apps.core.views.audit_log import AuditLogExportView, AuditLogListView  # P105/B + P107/B
from apps.core.views.fiscal import (
    FiscalPeriodCloseView,
    FiscalPeriodListView,
    FiscalPeriodOpenView,
    FiscalYearCloseView,
)
from apps.core.views.members import (
    EmailInvitationWithdrawView,
    MemberDetailView,
    MemberListCreateView,
    MemberUnlockView,
    RoleListView,
)
from apps.core.views.organisations import (
    FilingBreakGlassView,
    FiscalYearListView,
    GSTRegistrationView,
    OrganisationDetailView,
    OrganisationPolicyListView,
    OrganisationPolicyPutView,
    OrganisationSettingsView,
    OrganisationSummaryView,
    UENClaimPositionView,
)
from apps.core.views.pdpa import (  # P102/M-03 + P104/B
    BreachLogDetailView,
    BreachLogListCreateView,
    SubjectAccessView,
)

# Non-org-scoped URLs
urlpatterns = [
    path("auth/", include("apps.core.urls.auth")),
    path("organisations/", include("apps.core.urls.organisation")),
    path("users/", include("apps.core.urls.user")),
    path("fiscal/", include("apps.core.urls.fiscal")),
]

# Org-scoped URLs (mounted under api/v1/<uuid:org_id>/ in config/urls.py)
# DO NOT include org_id in these patterns - it's already in the URL prefix
org_scoped_urlpatterns = [
    # Organisation detail - mounted at api/v1/{org_id}/
    path("", OrganisationDetailView.as_view(), name="org-detail"),
    # GST registration - mounted at api/v1/{org_id}/gst/
    path("gst/", GSTRegistrationView.as_view(), name="org-gst"),
    # Fiscal years - mounted at api/v1/{org_id}/fiscal-years/
    path("fiscal-years/", FiscalYearListView.as_view(), name="org-fiscal-years"),
    # Fiscal periods - mounted at api/v1/{org_id}/fiscal-periods/
    # (P7/F-4: previously only in the shadowed apps/core/urls.py module, so
    # the endpoint 404'd; routed here in the ACTIVE package.)
    path("fiscal-periods/", FiscalPeriodListView.as_view(), name="org-fiscal-periods"),
    # Fiscal year close - api/v1/{org_id}/fiscal-years/{year_id}/close/
    path(
        "fiscal-years/<uuid:year_id>/close/",
        FiscalYearCloseView.as_view(),
        name="fiscal-year-close",
    ),
    # Fiscal period close - api/v1/{org_id}/fiscal-periods/{period_id}/close/
    path(
        "fiscal-periods/<uuid:period_id>/close/",
        FiscalPeriodCloseView.as_view(),
        name="fiscal-period-close",
    ),
    # Fiscal period open - api/v1/{org_id}/fiscal-periods/{period_id}/open/
    # (P10/M-8: the symmetric act — the approval error named it but no
    # endpoint could perform it)
    path(
        "fiscal-periods/<uuid:period_id>/open/",
        FiscalPeriodOpenView.as_view(),
        name="fiscal-period-open",
    ),
    # Organisation summary - mounted at api/v1/{org_id}/summary/
    path("summary/", OrganisationSummaryView.as_view(), name="org-summary"),
    # P240/M06-deeper — the claim-then-verify UEN lifecycle's member-open
    # position read (the P210 read doctrine; the privileged lifecycle
    # actions ride the operator shell, never an HTTP surface).
    path("uen-claim/", UENClaimPositionView.as_view(), name="org-uen-claim"),
    # P241/M07-deeper — the sole-filer break-glass record's member surface:
    # GET the emergency posture (member-open, the P210 read doctrine),
    # POST the explicit record (CanFileGST + the "filing" step-up window);
    # the review/revocation ride the operator shell, never an HTTP
    # surface (the mfa_unlock_totp_device convention).
    path(
        "filing-break-glass/",
        FilingBreakGlassView.as_view(),
        name="org-filing-break-glass",
    ),
    # P102/M-03 — the subject-access export (POST never GET: the
    # individual's identifier never lands in a URL or the audit
    # request_path; can_export_data-gated).
    path("pdpa/subject-access/", SubjectAccessView.as_view(), name="org-pdpa-subject-access"),
    # P104/B — the PDPA s26 breach-record surface: the operator/DPO
    # console (POST the OPEN record; GET the org-scoped list) + the
    # s26B assessment PATCH (can_manage_org-gated in the views)
    path(
        "pdpa/breach-log/",
        BreachLogListCreateView.as_view(),
        name="org-pdpa-breach-log",
    ),
    path(
        "pdpa/breach-log/<uuid:breach_id>/",
        BreachLogDetailView.as_view(),
        name="org-pdpa-breach-log-detail",
    ),
    # P105/B — the audit-log read surface (the FIRST reader of
    # audit.event_log): can_manage_org-gated in the view, the P24
    # pagination contract on the envelope, the action/entity_table
    # filters. No write path (the append-only doctrine).
    path("audit-log/", AuditLogListView.as_view(), name="org-audit-log"),
    # P107/B — the audit-log CSV export (the governance pack,
    # SHA-256-anchored): the same gate + filters as the list view.
    path("audit-log/export/", AuditLogExportView.as_view(), name="org-audit-log-export"),
    # Organisation settings - mounted at api/v1/{org_id}/settings/
    path("settings/", OrganisationSettingsView.as_view(), name="org-settings"),
    # P157 (audit 1's M-12 + the reg-34 rider) — the organisation policy
    # surface: the FIRST API consumer of core.organisation_setting (the
    # §3j key-value table). GET lists the stored rows (member-readable);
    # PUT upserts one key through the validator registry (CanManageOrg).
    path(
        "settings/policies/",
        OrganisationPolicyListView.as_view(),
        name="org-policy-list",
    ),
    path(
        "settings/policies/<str:key>/",
        OrganisationPolicyPutView.as_view(),
        name="org-policy-put",
    ),
    # P87 — the membership-management surface: the roster + invite,
    # role change + revoke (can_manage_users-gated in the views)
    path("members/", MemberListCreateView.as_view(), name="org-members"),
    # P88 — the roles list (the members UI's invite/role-change data source)
    path("roles/", RoleListView.as_view(), name="org-roles"),
    # P89 — withdraw an outstanding email-token invitation (gated in the
    # view; must sit ABOVE the members/<uuid>/ detail pattern — "invitations"
    # does not match the UUID converter, so there is no overlap, but the
    # explicit order documents the intent)
    path(
        "members/invitations/<uuid:invitation_id>/",
        EmailInvitationWithdrawView.as_view(),
        name="org-email-invitation-withdraw",
    ),
    path(
        "members/<uuid:membership_id>/",
        MemberDetailView.as_view(),
        name="org-member-detail",
    ),
    # P104/A — the admin unlock console (can_manage_users-gated in the
    # view; the P101 lockout's operator recourse, the ACCOUNT_UNLOCKED
    # audit row)
    path(
        "members/<uuid:membership_id>/unlock/",
        MemberUnlockView.as_view(),
        name="org-member-unlock",
    ),
]
