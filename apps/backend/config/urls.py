"""
LedgerSG API URL Configuration.

Root URL configuration. Mounts API version namespace /api/v1/,
health check endpoint, admin (development only).
"""

import logging
from contextlib import suppress

from django.conf import settings
from django.contrib import admin
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.urls import include, path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request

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
    # P134: read ONCE, outside the try — the unhealthy body must
    # carry the block too (the DB-down world is when it matters most).
    from apps.core.services.breach_screening_service import corpus_status
    from common.audit_metrics import snapshot

    audit_emit = snapshot()
    # P153/M-06: the breach-corpus gauge block (the additive P134
    # precedent — booleans + integers only, the unauthenticated
    # hygiene; the screening's off-state is VISIBLE, never a page)
    breach_corpus = {
        "password": corpus_status("password"),
        "email": corpus_status("email"),
    }
    try:
        # Test database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        return JsonResponse(
            {
                "status": "healthy",
                "database": "connected",
                "version": "1.0.0",
                "audit_emit": {
                    "emit_total": audit_emit["emit_total"],
                    "emit_failed": audit_emit["emit_failed"],
                    "emit_failed_critical": audit_emit["emit_failed_critical"],
                },
                "breach_corpus": breach_corpus,
            },
            status=200,
        )
    except Exception:  # noqa: BLE001 — URL-pattern loading must degrade to the plain list (a bad app import is a startup-time concern, the URLconf must still import)
        # P13/B-14: the operational detail goes to the log; the
        # unauthenticated 503 body carries only the generic status.
        logger.exception("Health check failed")
        return JsonResponse(
            {
                "status": "unhealthy",
                "database": "disconnected",
                "error": "A database error occurred. Check server logs for details.",
                "breach_corpus": breach_corpus,
                "audit_emit": {
                    "emit_total": audit_emit["emit_total"],
                    "emit_failed": audit_emit["emit_failed"],
                    "emit_failed_critical": audit_emit["emit_failed_critical"],
                },
            },
            status=503,
        )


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
            "version": "1.0.0",
            "endpoints": {
                "health": "/api/v1/health/",
                "auth": "/api/v1/auth/",
                "organisations": "/api/v1/organisations/",
                "docs": "https://docs.ledgersg.sg/api",
            },
        }
    )


# Org-scoped URLs - will be expanded as modules are built
org_scoped_urlpatterns = []

# Core module org-scoped URLs (org detail, gst, fiscal-years, summary)
try:
    from apps.core.urls import org_scoped_urlpatterns as core_org_urls

    # Include core org-scoped URLs at root of org_id path
    org_scoped_urlpatterns.append(path("", include(core_org_urls)))
except ImportError:
    pass

# Try to include app URLs if they exist. The try-imports mirror the
# sibling blocks: include("...") itself raises the ImportError the
# except guards (P30/BE-P30-H1: the redundant availability-probe
# imports — whose names were never used — are gone; behaviour is
# identical).
with suppress(ImportError):
    org_scoped_urlpatterns.append(path("accounts/", include("apps.coa.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("journal-entries/", include("apps.journal.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("peppol/", include("apps.peppol.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("reports/", include("apps.reporting.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("gst/", include("apps.gst.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("invoicing/", include("apps.invoicing.urls")))

with suppress(ImportError):
    org_scoped_urlpatterns.append(path("banking/", include("apps.banking.urls")))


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
