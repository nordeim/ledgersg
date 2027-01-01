"""
LedgerSG API URL Configuration.

Root URL configuration. Mounts API version namespace /api/v1/,
health check endpoint, admin (development only).
"""

import logging
from typing import TYPE_CHECKING

from django.conf import settings
from django.contrib import admin
from django.db import connection, transaction
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.urls import include, path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request

if TYPE_CHECKING:  # P229: the include-seam return annotations (URLPattern | URLResolver | None)
    from django.urls.resolvers import URLPattern, URLResolver

logger = logging.getLogger("ledgersg")

# CSP violation reporting endpoint (SEC-003)
from apps.core.views.security import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    csp_report_view,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)

# Debug toolbar URLs — P11/H-5: gated on INSTALLED_APPS membership, the
# SAME knob development.py uses (the DEBUG_TOOLBAR env). The old
# settings.DEBUG gate crashed the documented DEBUG=true +
# DEBUG_TOOLBAR=false combination: the toolbar URLconf imported while
# the app was absent from INSTALLED_APPS ("Model class ... isn't in an
# application in INSTALLED_APPS" on every manage.py command).
if "debug_toolbar" in settings.INSTALLED_APPS:
    import debug_toolbar

    debug_urlpatterns = [path("__debug__/", include(debug_toolbar.urls))]
else:
    debug_urlpatterns = []


def _api_version() -> str:
    """P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01): the build's
    version derived from the INSTALLED PACKAGE (pyproject's single
    source of truth) — the pre-fix shape hardcoded "1.0.0" at two
    sites, a literal that attests nothing about the shipped build and
    drifts silently with every release. The degradation path: any
    resolution failure answers the honest ``0.0.0+unknown`` marker,
    never a fabricated number."""
    try:
        from importlib.metadata import PackageNotFoundError, version

        try:
            return version("ledgersg-api")
        except PackageNotFoundError:
            return "0.0.0+unknown"
    except ImportError:  # the importlib surface itself degraded (never a fabricated number)
        return "0.0.0+unknown"


def _build_provenance(
    healthy_body: dict[str, object], detail_allowed: bool = True
) -> None:
    """P201: the ``LEDGERSG_BUILD_SHA`` knob — the CI/image build
    injects the commit SHA it built from; when present it surfaces as
    ``build_sha`` on the health body (the deploy-provenance surface
    LSG-L-01 named). Absent (the local/dev default) the key is
    absent too — the additive contract, every standing pin intact.

    P236/V11 (LSG11-I01/LSG14-L02): the UNGATED public body carries
    the 8-char short form; the detail-gated body (the matching
    X-Health-Token) keeps the FULL SHA — the in-network healthcheck's
    own channel. The unauthenticated surface stops publishing the
    full 40-char commit identity.
    """
    from django.conf import settings as dj_settings

    build_sha = getattr(dj_settings, "LEDGERSG_BUILD_SHA", "")
    if build_sha:
        healthy_body["build_sha"] = (
            build_sha if detail_allowed else build_sha[:8]
        )


# P340 (audit 2026-12-31_2 C-02): the per-request ``ATOMIC_REQUESTS``
# wrapper opens its transaction BEFORE the view, so a dead database failed
# the wrapper's own SAVEPOINT and the 503 handler below never ran (a 500
# answered instead). Django's handler honours ``non_atomic_requests`` only
# on the callable ``as_view()`` returns, so the decorator sits OUTSIDE
# ``@api_view``. The tenant middleware already exempts this path.
@transaction.non_atomic_requests
@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request: Request) -> HttpResponse:
    """
    Health check endpoint.

    Returns:
        200 OK if database and services are healthy
        503 Service Unavailable if any dependency is down

    P134 (audit 2's M-02 rider): both bodies carry the additive
    ``audit_emit`` block — the process-local emission counters
    (total / failed / failed_critical). The counts are meaningful
    EXACTLY when the DB is down (the outage class they measure — a
    DB-backed metric would die with it); the operator / Docker
    healthcheck / uptime poller alarms on ``emit_failed`` growth.
    Aggregate integers only (the P13/B-14 unauthenticated hygiene:
    no payloads, no org identifiers).
    """
    # P193 (report 1's L-2): the detail gate. UNSET token (the
    # default) keeps the full body — every standing pin (P134's
    # audit_emit block, P153's breach_corpus gauge), the Docker
    # healthcheck and the sandbox readiness gates read it. SET token:
    # the detail blocks render only for the matching X-Health-Token
    # header (the in-network healthcheck's channel); the public body
    # shrinks to the status/connectivity/version trio.
    from django.conf import settings as dj_settings

    detail_token = getattr(dj_settings, "HEALTH_DETAIL_TOKEN", "")
    detail_allowed = (
        not detail_token
        or request.headers.get("X-Health-Token", "") == detail_token
    )

    # P134: read ONCE, outside the try — the unhealthy body must
    # carry the block too (the DB-down world is when it matters most).
    from apps.core.services.breach_screening_service import corpus_status
    from common.audit_metrics import snapshot

    # P193 typing rider (the mypy ratchet's own catch): the detail
    # blocks are RENDERED once, outside the try — never re-indexed
    # from a nullable (the pre-fix except-branch indexed the None
    # audit_emit under the gate, turning a DB outage into a 500
    # crash). detail_allowed implies non-None blocks; each body
    # consults the blocks' own None-ness, so the correlation never
    # rides a second variable.
    audit_emit_block: dict[str, int] | None = None
    breach_corpus_block: dict[str, object] | None = None
    if detail_allowed:
        raw = snapshot()
        audit_emit_block = {
            "emit_total": raw["emit_total"],
            "emit_failed": raw["emit_failed"],
            "emit_failed_critical": raw["emit_failed_critical"],
        }
        # P153/M-06: the breach-corpus gauge block (the additive P134
        # precedent — booleans + integers only, the unauthenticated
        # hygiene; the screening's off-state is VISIBLE, never a page)
        breach_corpus_block = {
            "password": corpus_status("password"),
            "email": corpus_status("email"),
        }
    try:
        # Test database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        healthy_body: dict[str, object] = {
            "status": "healthy",
            "database": "connected",
            "version": _api_version(),
        }
        _build_provenance(healthy_body, detail_allowed=detail_allowed)
        if audit_emit_block is not None:
            healthy_body["audit_emit"] = audit_emit_block
        if breach_corpus_block is not None:
            healthy_body["breach_corpus"] = breach_corpus_block
        return JsonResponse(healthy_body, status=200)
    except Exception:  # noqa: BLE001 — URL-pattern loading must degrade to the plain list (a bad app import is a startup-time concern, the URLconf must still import)
        # P13/B-14: the operational detail goes to the log; the
        # unauthenticated 503 body carries only the generic status +
        # the detail blocks when the gate allows them (the P134
        # read-once-outside-the-try doctrine; the gated body shrinks
        # in the DB-down world exactly as it does in the healthy one).
        logger.exception("Health check failed")
        unhealthy_body: dict[str, object] = {
            "status": "unhealthy",
            "database": "disconnected",
            "error": "A database error occurred. Check server logs for details.",
        }
        if breach_corpus_block is not None:
            unhealthy_body["breach_corpus"] = breach_corpus_block
        if audit_emit_block is not None:
            unhealthy_body["audit_emit"] = audit_emit_block
        return JsonResponse(unhealthy_body, status=503)


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request: Request) -> HttpResponse:
    """
    API root endpoint.

    Returns available API endpoints.
    """
    return JsonResponse(
        {
            "name": "LedgerSG API",
            "version": _api_version(),
            "endpoints": {
                "health": "/api/v1/health/",
                "auth": "/api/v1/auth/",
                "organisations": "/api/v1/organisations/",
                "docs": "https://docs.ledgersg.sg/api",
            },
        }
    )


# P209 (audit report 2's R9-L1, the envelope unification family): the
# JSON 404/500 fallback handlers for /api/ — the production surface the
# audit flagged live (unknown sub-routes and malformed-UUID paths
# answered Django's HTML page; a JSON API answering HTML breaks every
# scripted consumer). Every /api/ path answers the typed
# {"error": {code, message, details}} envelope; every non-API path
# keeps Django's default HTML behaviour (the web's own routes are the
# frontend's). The DEBUG=True technical page in the z_sandbox dev
# profile stays IGNORED per the owner's standing instruction (the
# R9-H2 dev-profile rider: with DEBUG=True Django short-circuits the
# handlers and shows the debug page — never touched here).
def _api_path_wants_json(request: HttpRequest) -> bool:
    """The /api/ namespace answers the JSON envelope; everything else
    keeps Django's default HTML (the passthrough contract)."""
    return request.path.startswith("/api/")


def api_json_404(request: HttpRequest, exception: Exception | None = None) -> HttpResponse:
    """handler404 — the JSON envelope for /api/ misses (unknown
    sub-routes, malformed-UUID converter misses); HTML elsewhere."""
    if _api_path_wants_json(request):
        return JsonResponse(
            {
                "error": {
                    "code": "not_found",
                    "message": "Resource not found",
                    "details": {},
                }
            },
            status=404,
        )
    from django.views.defaults import page_not_found

    return page_not_found(request, exception)


def api_json_500(request: HttpRequest) -> HttpResponse:
    """handler500 — the JSON envelope for /api/ (the non-DRF 500 class:
    the DRF-level unhandled exceptions already envelope through
    custom_exception_handler; this is the Django-level net); HTML
    elsewhere."""
    if _api_path_wants_json(request):
        return JsonResponse(
            {
                "error": {
                    "code": "internal_error",
                    "message": "An internal server error occurred",
                    "details": {},
                }
            },
            status=500,
        )
    from django.views.defaults import server_error

    return server_error(request)


# The ROOT urlconf handler registrations (Django resolves these when
# DEBUG=False — the production and testing profiles).
handler404 = "config.urls.api_json_404"
handler500 = "config.urls.api_json_500"


# Org-scoped URLs - will be expanded as modules are built
org_scoped_urlpatterns = []


def _include_org_module(
    prefix: str, module_urls: str
) -> "URLPattern | URLResolver | None":
    """P226 (LSG10-L05, the 2026-12-16 report 2): the module include
    seam — a broken import is an ERROR log + a LOUD boot failure
    outside the tolerant profile, never a silent partial outage.

    The pre-P226 ``with suppress(ImportError)`` blocks removed the
    WHOLE module's API while ``/health/`` stayed green (the audit's
    silent-partial-outage finding). The tolerant profile
    (``URLCONF_TOLERANT_IMPORTS``, True only in
    ``config.settings.testing``) keeps the suite's own module-
    swapping patterns working — but still logs at ERROR.

    Returns the ``path()`` entry on success; ``None`` in the tolerant
    profile's failure arm (the caller skips the append).
    """
    try:
        return path(prefix, include(module_urls))
    except ImportError as exc:
        logger.error(
            "org-scoped module include FAILED for %s (%s) — the "
            "module's API is NOT mounted%s",
            module_urls,
            exc,
            " (tolerant profile: continuing — the boot stays up)"
            if getattr(settings, "URLCONF_TOLERANT_IMPORTS", False)
            else "",
        )
        if not getattr(settings, "URLCONF_TOLERANT_IMPORTS", False):
            raise
        return None


def _append_include(prefix: str, module_urls: str) -> None:
    """The suppress-block replacement: include + append, tolerating
    the tolerant profile's None arm."""
    entry = _include_org_module(prefix, module_urls)
    if entry is not None:
        org_scoped_urlpatterns.append(entry)


# Core module org-scoped URLs (org detail, gst, fiscal-years, summary)
# P227 (V5): the core include rides the SAME loud/tolerant seam as the
# seven module includes — the pre-P227 shape (a bare
# ``except ImportError: logger.exception`` swallow) left the whole
# core org-scoped API (org-detail/settings/policies/members/pdpa/
# audit-log/fiscal) unmountable behind a green /health/ if a refactor
# lost the ``org_scoped_urlpatterns`` name — the residual of the exact
# silent-partial-outage class LSG10-L05 targeted. Outside tests the
# failure re-raises (a loud boot); the tolerant profile logs at ERROR
# and continues.
def _load_core_org_patterns() -> "URLPattern | URLResolver | None":
    try:
        from apps.core.urls import org_scoped_urlpatterns as core_org_urls
    except ImportError as exc:
        logger.error(
            "org-scoped core module include FAILED (%s) — the core API "
            "is NOT mounted%s",
            exc,
            " (tolerant profile: continuing — the boot stays up)"
            if getattr(settings, "URLCONF_TOLERANT_IMPORTS", False)
            else "",
        )
        if not getattr(settings, "URLCONF_TOLERANT_IMPORTS", False):
            raise
        return None
    return path("", include(core_org_urls))


_core_entry = _load_core_org_patterns()
if _core_entry is not None:
    org_scoped_urlpatterns.append(_core_entry)

# The module includes (P226/LSG10-L05: the suppress blocks became the
# logging + fail-loud seam above — a broken module import now fails the
# boot outside tests instead of silently serving a partial API)
_append_include("accounts/", "apps.coa.urls")
_append_include("journal-entries/", "apps.journal.urls")
_append_include("peppol/", "apps.peppol.urls")
_append_include("reports/", "apps.reporting.urls")
_append_include("gst/", "apps.gst.urls")
_append_include("invoicing/", "apps.invoicing.urls")
_append_include("banking/", "apps.banking.urls")


urlpatterns = debug_urlpatterns + [
    # Health check
    path("health/", health_check, name="health"),
    # API v1
    path("api/v1/", api_root, name="api-root"),
    path("api/v1/health/", health_check, name="api-health"),
    # CSP violation reporting (SEC-003)
    path("api/v1/security/csp-report/", csp_report_view, name="csp-report"),
    # Core module (auth + organisations)
    path("api/v1/", include("apps.core.urls")),
    # Org-scoped modules (handled by tenant middleware)
    path("api/v1/<uuid:org_id>/", include(org_scoped_urlpatterns)),
]


# Admin — gated (P17/BE-L3): the comment said "development only in
# production" for three sprints while the route mounted unconditionally
# in every mode (a session-auth + password-reset attack surface in
# production). ENABLE_ADMIN=true opts in explicitly (e.g. a private ops
# network); production and testing boot with it OFF.
if getattr(settings, "ENABLE_ADMIN", False):
    urlpatterns.append(path("admin/", admin.site.urls))
