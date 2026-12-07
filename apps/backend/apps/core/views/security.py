"""
Security-related views for CSP violation reporting (SEC-003).

This module provides endpoints for monitoring Content Security Policy violations
reported by browsers. Violations are logged for security analysis.

Reference: REMEDIATION_PLAN.md - Phase 1, Step 1.3
"""

import logging

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request

logger = logging.getLogger(__name__)


@api_view(["POST"])
@permission_classes([AllowAny])  # Allow anonymous CSP reports from browsers
@csrf_exempt
@require_POST
def csp_report_view(request: Request) -> HttpResponse:
    """
    Handle CSP violation reports from browsers.

    Browsers send violation reports to this endpoint when CSP policies are violated.
    Reports are logged for security monitoring and analysis.

    Args:
        request: Django REST Framework request containing CSP violation data

    Returns:
        HttpResponse: 204 No Content (standard CSP report response)

    Security Notes:
        - Endpoint is CSRF-exempt (browsers don't send CSRF tokens with CSP reports)
        - Returns 204 even on error (fail silently for security)
        - Logs violations for monitoring and analysis
        - P106 (audit 1's L-01): the body is size-capped (8 KB — an
          oversized payload is dropped, never logged) and the log line
          carries a WHITELISTED field subset only; the full
          attacker-controlled JSON never reaches the log (log-flooding
          and log-forging surface).

    Example CSP Report Payload:
        {
            "csp-report": {
                "document-uri": "http://example.com/",
                "referrer": "",
                "violated-directive": "script-src",
                "effective-directive": "script-src",
                "original-policy": "default-src 'self'",
                "blocked-uri": "http://evil.com/script.js",
                "status-code": 200
            }
        }
    """
    # P106/L-01: bound the raw body BEFORE parsing — the pre-P106 view
    # parsed and logged the full attacker-controlled JSON with no cap.
    max_report_bytes = 8 * 1024
    try:
        raw_body = request.body
    except Exception:  # noqa: BLE001 — the endpoint is 204-calm by contract
        raw_body = b""
    if len(raw_body) > max_report_bytes:
        # an oversized report is dropped whole: nothing parsed, nothing
        # logged, the same calm 204 (the endpoint's own contract)
        return HttpResponse(status=204)

    try:
        violation_data = request.data

        # P106/L-01: the whitelisted subset — the fields a security
        # analyst needs, never the raw payload (a forged report can
        # carry arbitrary keys; they must not reach the log line).
        report = violation_data.get("csp-report", {}) if isinstance(violation_data, dict) else {}
        whitelisted = {
            key: report.get(key)
            for key in (
                "document-uri",
                "violated-directive",
                "effective-directive",
                "blocked-uri",
                "status-code",
            )
            if isinstance(report, dict) and report.get(key) is not None
        }

        logger.warning(
            "CSP Violation Detected: %s",
            whitelisted,
            extra={
                "user_agent": str(request.META.get("HTTP_USER_AGENT", ""))[:200],
                "ip_address": request.META.get("REMOTE_ADDR", ""),
                "path": str(request.META.get("PATH_INFO", ""))[:200],
            },
        )

    except Exception as e:  # noqa: BLE001 — a malformed CSP report answers 204 (the browser contract); the error is logged, never surfaced
        logger.error("Error processing CSP report: %s", e)

    return HttpResponse(status=204)
