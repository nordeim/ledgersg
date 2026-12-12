"""
P194 (report 2's H-05) — the token-envelope channel split.

The audit's live finding: every token-minting surface returned
``tokens`` with BOTH access and refresh in the JSON body while also
setting the HttpOnly cookie — the browser received the reusable
refresh credential in JavaScript at issuance and every rotation,
bypassing the principal benefit of HttpOnly (a same-origin XSS
exfiltrates a long-lived credential instead of a 15-minute one).

The split (the design minuted in P193 §1):

  * the BROWSER envelope (no API-client header) carries ``access`` +
    ``access_expires`` only — the refresh secret NEVER renders in a
    browser-shaped body;
  * the API-CLIENT envelope (``X-LedgerSG-API-Client: v1``) keeps the
    full ``{access, refresh, access_expires}`` — the CLI/script
    contract the API guide documents;
  * the cookie channel serves BOTH (the browser's P4/E-1 channel);
  * the body-refresh INPUT channel moves with it
    (``body_refresh_channel``): the refresh and logout views honour
    the body ``refresh`` field ONLY for the explicit API-client — a
    browser is the cookie channel by contract, and a header-less body
    refresh falls to the cookie (the standing missing-token 401 when
    no cookie exists).

One helper, four mint sites (register, login, refresh, the webauthn
login finish) — the single-source doctrine.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from rest_framework.response import Response

if TYPE_CHECKING:  # the annotation-only seam (the runtime reads request.headers)
    from collections.abc import Callable

    from django.http import HttpRequest

API_CLIENT_HEADER = "X-LedgerSG-API-Client"
API_CLIENT_VALUE = "v1"

# The non-secret metadata every channel receives: the access token +
# its aware expiry (the P193/Leg-B config-derived stamp).
BROWSER_TOKEN_FIELDS = ("access", "access_expires")


def is_api_client(request: HttpRequest) -> bool:
    """The explicit machine-channel marker: the request must carry the
    API-client header with the exact version value. Browsers never set
    it (no fetch wrapper in the web app adds custom cross-origin
    headers), so its presence is the caller's own declaration that the
    body IS their credential store (the CLI/script posture)."""
    return request.headers.get(API_CLIENT_HEADER, "").strip() == API_CLIENT_VALUE


def render_tokens(request: HttpRequest, tokens: dict[str, Any]) -> dict[str, Any]:
    """The envelope gate (P194/H-05): the browser shape drops the
    refresh secret from the body; the cookie is the browser's channel
    (the caller sets it from the UNFILTERED pair — the secret never
    transits the JSON)."""
    if is_api_client(request):
        return tokens
    return {field: tokens[field] for field in BROWSER_TOKEN_FIELDS}


def body_refresh_channel(request: HttpRequest) -> bool:
    """The input gate (P194/H-05): the body ``refresh`` field is a
    channel ONLY for the explicit API client. A browser-shaped caller
    presenting a body refresh falls back to the cookie — the header-less
    body was never its credential (a browser cannot even READ the
    cookie channel's secret to put it in a body)."""
    return is_api_client(request)


def response_with_tokens(
    request: HttpRequest,
    body: dict[str, Any],
    tokens: dict[str, Any],
    *,
    cookie_setter: Callable[[Response, str], None] | None = None,
    status_code: int | None = None,
) -> Response:
    """The mint sites' shared tail: build the response with the
    CHANNEL-SHAPED envelope, then set the session cookies from the
    UNFILTERED pair (the cookie channel serves both callers).

    ``body`` carries the envelope's key (``tokens``) plus any siblings
    (``user``, …); ``cookie_setter`` is the ``_refresh_cookie`` module's
    ``set_session_cookies`` (imported lazily by the caller to keep this
    module import-cycle-free).
    """
    rendered = dict(body)
    rendered["tokens"] = render_tokens(request, tokens)
    response = Response(rendered, status=status_code) if status_code else Response(rendered)
    if cookie_setter is not None:
        cookie_setter(response, tokens["refresh"])
    return response
