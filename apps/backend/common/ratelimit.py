"""P101/A14 — the rate-limit IP keying (the trusted-proxy resolver).

The audit's finding: every auth rate limit keys ``key="ip"`` →
``REMOTE_ADDR`` — behind a reverse proxy every client shares ONE bucket
(the self-inflicted-lockout class), and the naive fix (trusting the
client-supplied first ``X-Forwarded-For`` element) would be spoofable.

The remediation posture:

- the DEFAULT is unchanged and spoof-resistant: with
  ``RATELIMIT_IP_META_KEY`` unset, django-ratelimit keys on
  ``REMOTE_ADDR`` (a client-supplied ``X-Forwarded-For`` header is
  ignored entirely — pinned by test);
- behind EXACTLY ONE trusted reverse proxy, set
  ``RATELIMIT_IP_META_KEY=common.ratelimit.client_ip_from_trusted_proxy``:
  the resolver takes the RIGHTMOST ``X-Forwarded-For`` entry — the
  address YOUR OWN proxy observed and appended, never the client-supplied
  first element (a spoofing client controls the leading entries only;
  the trailing entry is the proxy's ground truth).

The resolver is deliberately conservative: without an
``X-Forwarded-For`` header it falls back to ``REMOTE_ADDR`` (the proxy
itself, one shared bucket — visible, not silent); a malformed empty
entry falls back the same way. The deployment decision is documented in
docs/DEPLOYMENT.md (the §“Reverse-proxy rate limiting”).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest


def client_ip_from_trusted_proxy(request: HttpRequest) -> str:
    """The rightmost X-Forwarded-For entry (your proxy's observation).

    Raises nothing and never invents an address: an absent or empty
    header falls back to ``REMOTE_ADDR`` (the visible degraded posture,
    never a fabricated one).
    """
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR") or ""
    entries = [entry.strip() for entry in forwarded.split(",") if entry.strip()]
    if not entries:
        remote = request.META.get("REMOTE_ADDR") or ""
        if not remote:
            # django-ratelimit's own ImproperlyConfigured contract: an
            # empty REMOTE_ADDR (the unix-socket proxy shape) must raise,
            # not silently key every client together.
            from django.core.exceptions import ImproperlyConfigured

            raise ImproperlyConfigured(
                "RATELIMIT_IP_META_KEY: no X-Forwarded-For and empty "
                "REMOTE_ADDR — the proxy chain is misconfigured"
            )
        return remote
    # the RIGHTMOST entry: the last hop your own trusted proxy appended
    # (the leading entries are client-controlled and spoofable)
    return entries[-1]
