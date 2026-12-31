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

P335/B — the narrow Origin arm (closes the residual the P334 §3
register named): the exact-token rule let two shapes through — a
``same-site`` SIBLING origin (any subdomain of the registrable domain,
where SameSite cookies ARE sent) and a browser without Fetch Metadata.
When ``Origin`` is present and the browser did not report
``same-origin``, the origin must be the API's own host or CORS-allowed
(django-cors-headers' own verdict — the ``conf`` singleton the
middleware reads — so the two can never disagree); otherwise the same
typed 403. Every legitimate browser caller is covered by construction:
the client calls with ``credentials: "include"``, so its origin is the
API's host, the CORS allowlist, or the deployment is allow-all (which
never refuses). Non-browser callers send no ``Origin`` and are
untouched; an opaque ``Origin: null`` is refused.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from django.core.exceptions import DisallowedHost, SuspiciousOperation
from rest_framework import status
from rest_framework.response import Response

if TYPE_CHECKING:
    from django.http import HttpRequest

#: the browser-reported Fetch Metadata header (META: HTTP_SEC_FETCH_SITE)
SEC_FETCH_SITE_HEADER = "Sec-Fetch-Site"

#: the one value the guard refuses — exact, case-insensitive
CROSS_SITE = "cross-site"

#: the browser's own Origin header (META: HTTP_ORIGIN)
ORIGIN_HEADER = "Origin"

#: the browser's "same as the initiator" verdict — authoritative: an
#: Origin check behind it could only ever flag a forged pair
SAME_ORIGIN = "same-origin"

#: the typed refusal's error code (the ``{"error": {"code", "message"}}`` envelope)
CROSS_SITE_REQUEST_REFUSED = "cross_site_request_refused"

_REFUSAL_MESSAGE = (
    "Cross-site requests are not allowed on the sign-in and session endpoints."
)


def _cors_allows(origin: str) -> bool:
    """django-cors-headers' verdict on an Origin — the knobs its
    middleware reads (allow-all, the explicit scheme+netloc list, the
    regexes with ``re.match``), through the library's settings
    singleton so the guard and the middleware never disagree."""
    from corsheaders.conf import conf

    if conf.CORS_ALLOW_ALL_ORIGINS:
        return True
    url = urlsplit(origin)
    if any(
        allowed.scheme == url.scheme and allowed.netloc == url.netloc
        for allowed in (urlsplit(entry) for entry in conf.CORS_ALLOWED_ORIGINS)
    ):
        return True
    return any(re.match(pattern, origin) for pattern in conf.CORS_ALLOWED_ORIGIN_REGEXES)


def _is_own_host(request: HttpRequest, origin: str) -> bool:
    """The Origin's ``host:port`` is the host the request was addressed
    to — scheme-agnostic (a TLS-terminating proxy is the norm). An
    unusable Origin (the opaque ``null`` carries no netloc) and a Host
    Django itself disallows both answer False: never fail open."""
    host = urlsplit(origin).netloc.lower()
    if not host:
        return False
    try:
        return host == request.get_host().lower()
    except (DisallowedHost, SuspiciousOperation, ValueError):
        return False


def is_cross_site(request: HttpRequest) -> bool:
    """True when the request is cross-site.

    The exact-token rule: ``Sec-Fetch-Site`` equal to ``cross-site``,
    case-insensitively (surrounding whitespace is HTTP optional
    whitespace, never signal). The narrow Origin arm (P335/B): with an
    ``Origin`` present and no ``same-origin`` verdict, the origin must
    be the request's own host or CORS-allowed. An absent header pair
    (non-browser callers) answers False.
    """
    reported = request.headers.get(SEC_FETCH_SITE_HEADER, "") or ""
    reported = reported.strip().lower()
    if reported == CROSS_SITE:
        return True
    origin = (request.headers.get(ORIGIN_HEADER, "") or "").strip()
    if not origin or reported == SAME_ORIGIN:
        return False
    return not (_is_own_host(request, origin) or _cors_allows(origin))


def refuse_cross_site(request: HttpRequest) -> Response | None:
    """The typed 403 for a cross-site request, or None to proceed.

    ``None`` means "not cross-site — the view continues exactly as
    before"; a Response means the view returns it unmodified (no
    cookie, no token, no side effect precedes it).
    """
    if not is_cross_site(request):
        return None
    return Response(
        {
            "error": {
                "code": CROSS_SITE_REQUEST_REFUSED,
                "message": _REFUSAL_MESSAGE,
                "details": {},
            }
        },
        status=status.HTTP_403_FORBIDDEN,
    )
