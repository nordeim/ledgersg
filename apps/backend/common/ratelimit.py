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

P130/audit-2 M-04 — the per-request TRUST GATE: the rightmost-XFF
resolution fires ONLY when the request's ``REMOTE_ADDR`` is in
``settings.TRUSTED_PROXIES``. A request from any other address keys on
its own ``REMOTE_ADDR`` — a spoofed chain is ignored — and an empty
list never trusts the chain at all. Production refuses to boot with the
meta key set and the list empty (config/settings/production.py), so
the spoofable "resolver set but no proxy trusted" shape never serves
traffic.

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

    P130/audit-2 M-04: the X-Forwarded-For chain is honoured ONLY when
    the request actually arrives from a trusted proxy
    (``REMOTE_ADDR`` ∈ ``settings.TRUSTED_PROXIES``). Any other source —
    or an empty trust list — keys on its own ``REMOTE_ADDR``: the
    client-supplied chain is never trusted from an untrusted source
    (fail closed, the audit's own remedy).
    """
    from django.conf import settings

    remote = request.META.get("REMOTE_ADDR") or ""
    trusted = list(getattr(settings, "TRUSTED_PROXIES", None) or [])
    if not trusted or remote not in trusted:
        if not remote:
            # django-ratelimit's own ImproperlyConfigured contract: an
            # empty REMOTE_ADDR (the unix-socket proxy shape) must raise,
            # not silently key every client together.
            from django.core.exceptions import ImproperlyConfigured

            raise ImproperlyConfigured(
                "RATELIMIT_IP_META_KEY: the request is not from a trusted "
                "proxy and carries an empty REMOTE_ADDR — the proxy chain "
                "is misconfigured"
            )
        # fail closed: an untrusted source's XFF chain is client-supplied
        # fiction — key on the address the server actually observed.
        return remote

    forwarded = request.META.get("HTTP_X_FORWARDED_FOR") or ""
    entries = [entry.strip() for entry in forwarded.split(",") if entry.strip()]
    if not entries:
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
