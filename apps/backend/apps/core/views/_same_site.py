"""P333/C2 — the cross-site request guard on the cookie-bearing auth
endpoints.

The registered finding: the refresh token is an HttpOnly SameSite=Lax
cookie scoped to ``/api/v1/auth/`` (``_refresh_cookie``), yet nothing
read the browser's own cross-site signal — DRF ``@api_view`` views are
CSRF-exempt and no ``SessionAuthentication`` is configured. A cross-site
HTML form POST to the login endpoint therefore planted the ATTACKER's
session cookie in a victim's browser (login CSRF); refresh and logout
are the same class (the cookie rides the request).

The guard reads ``Sec-Fetch-Site`` — a Fetch Metadata header the
BROWSER sets (a page cannot forge it; non-browser clients simply do not
send it). ``cross-site`` is refused with the typed 403 envelope; every
other value — ``same-origin``, ``same-site``, ``none``, or an absent
header (curl, API clients, the Django test client) — passes through
untouched, so the single-site deployments are unaffected:

  * localhost:3000 -> localhost:8000 (the dev/e2e pair): the site is
    the registrable domain + scheme, the port is not part of it;
  * the split-host mirror ledgersg.jesspete.shop ->
    ledgersg-api.jesspete.shop: both https, one registrable domain
    (jesspete.shop) — the browser reports ``same-site``.

Callers place ``refuse_cross_site(request)`` as the view's FIRST
statement, before any serializer, credential or cookie work: the
refusal mints nothing, rotates nothing and carries no Set-Cookie.

The guarded sites (P334/C1 completes the set): login, refresh, logout
and the WebAuthn assertion finish (the login-kind challenge mints the
session cookies there). Register mints no cookie and is unguarded.
Named residual (registered, not closed): only the exact ``cross-site``
token is refused — a ``same-site`` sibling origin and a browser without
Fetch Metadata pass; the narrow Origin arm that would close both is
recorded in docs/REMEDIATION_PLAN_2026-12-30_P334.md §3.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework import status
from rest_framework.response import Response

if TYPE_CHECKING:
    from django.http import HttpRequest

#: the browser-reported Fetch Metadata header (META: HTTP_SEC_FETCH_SITE)
SEC_FETCH_SITE_HEADER = "Sec-Fetch-Site"

#: the one value the guard refuses — exact, case-insensitive
CROSS_SITE = "cross-site"

#: the typed refusal's error code (the ``{"error": {"code", "message"}}`` envelope)
CROSS_SITE_REQUEST_REFUSED = "cross_site_request_refused"

_REFUSAL_MESSAGE = (
    "Cross-site requests are not allowed on the sign-in and session endpoints."
)


def is_cross_site(request: HttpRequest) -> bool:
    """True when the browser reports the request as ``cross-site``.

    The comparison is on the whole header value, case-insensitively;
    surrounding whitespace is HTTP optional whitespace, never signal.
    An absent header (non-browser callers) and every other token
    (``same-origin`` / ``same-site`` / ``none``) answer False.
    """
    reported = request.headers.get(SEC_FETCH_SITE_HEADER, "") or ""
    return reported.strip().lower() == CROSS_SITE


def refuse_cross_site(request: HttpRequest) -> Response | None:
    """The typed 403 for a cross-site request, or None to proceed.

    ``None`` means "not cross-site — the view continues exactly as
    before"; a Response means the view returns it unmodified (no
    cookie, no token, no side effect precedes it).
    """
    if not is_cross_site(request):
        return None
    return Response(
        {"error": {"code": CROSS_SITE_REQUEST_REFUSED, "message": _REFUSAL_MESSAGE}},
        status=status.HTTP_403_FORBIDDEN,
    )
