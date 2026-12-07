"""P85/CORE — the membership-cache library seam (F-07's cache fix).

The P85 context (audit report 2's F-07, re-verified live): the
tenant-context middleware cached POSITIVE membership lookups 300s
under ``user_org:{user.id}:{org_id}`` with NO invalidation surface
anywhere in the tree — the registered B-9 window (a revoked member
keeps access up to the TTL). This module is the invalidation seam the
audit prescribed: the verify dance lifted OUT of the middleware into
a typed library, with the delete surfaces the middleware never had.

Design decisions (the P85 plan's own, documented):
- **The key contract**: ``user_org:{user_id}:{org_id}`` — the exact
  key the middleware used, byte-compatible, so the seam and any
  surviving middleware-era keys interoperate.
- **POSITIVE-only caching** (the P17 interim posture, preserved): a
  negative lookup is never cached — a member who just accepted an
  invite is not denied by a stale False.
- **The invalidation trio**: ``invalidate(user_id, org_id)`` for a
  single revoke, ``invalidate_user(user_id)`` for a user-wide sweep
  (deactivate / force-logout), ``invalidate_org(org_id)`` for an
  org-wide sweep. All idempotent — a second call is a no-op.
- **Fail-open on the cache, fail-secure on the DB** (the P20
  posting-side doctrine): if Redis is down, ``verify_membership``
  re-reads the DB on every call (a cache failure never denies a
  member); if the DB check itself raises, the exception propagates —
  the middleware's fail-secure posture (deny on unprovable) is the
  CALLER's, preserved by ``_verify`` never swallowing DB errors.
- **The middleware delegates** (byte-equal behavior for positive
  lookups); future membership-management surfaces (invite accept,
  revoke, role change) call the invalidate trio — the window closes
  by construction instead of being re-discovered per surface.
"""

from __future__ import annotations

import logging
import uuid

from django.core.cache import cache

logger = logging.getLogger(__name__)

# The cache TTL for positive lookups (the P17 interim's 300s, carried
# forward — now safe because the invalidation seam exists).
MEMBERSHIP_CACHE_TTL = 300

# The key contract (byte-compatible with the middleware-era keys).
_KEY_TEMPLATE = "user_org:{user_id}:{org_id}"


def _key(user_id: uuid.UUID | int | str, org_id: uuid.UUID | str) -> str:
    return _KEY_TEMPLATE.format(user_id=user_id, org_id=org_id)


def verify_membership(user_id: uuid.UUID | int | str, org_id: uuid.UUID | str) -> bool:
    """True iff the user is an ACCEPTED member of the org.

    The DB is the source of truth; the cache only accelerates the
    positive case (the P17 posture). Raises nothing on cache failure
    (re-reads the DB); propagates DB errors (the caller's fail-secure
    posture decides).
    """
    key = _key(user_id, org_id)
    try:
        cached = cache.get(key)
    except Exception:  # noqa: BLE001 — any cache-backend failure must fail-open (re-read the DB; never deny a member)
        cached = None  # cache down → re-read (fail-open, never deny a member)
    if cached is not None:
        return bool(cached)

    from apps.core.models import UserOrganisation

    # the FK lookup types are UUID (the model's own column type); the
    # public signature's wider id types normalize through uuid.UUID
    uid = user_id if isinstance(user_id, uuid.UUID) else uuid.UUID(str(user_id))
    oid = org_id if isinstance(org_id, uuid.UUID) else uuid.UUID(str(org_id))
    is_member = UserOrganisation.objects.filter(
        user_id=uid,
        org_id=oid,
        accepted_at__isnull=False,  # must have accepted the invitation
    ).exists()

    if is_member:
        try:
            cache.set(key, True, MEMBERSHIP_CACHE_TTL)
        except Exception:  # noqa: BLE001 — a cache.set failure must never fail the membership answer (the DB truth stands)
            logger.warning("membership_cache: cache.set failed (continuing uncached)")
    return is_member


def invalidate(user_id: uuid.UUID | int | str, org_id: uuid.UUID | str) -> None:
    """Drop ONE membership key (the single revoke seam). Idempotent."""
    try:
        cache.delete(_key(user_id, org_id))
    except Exception:  # noqa: BLE001 — invalidation is idempotent best-effort (the TTL bound backstops a missed delete)
        logger.warning(
            "membership_cache: invalidate failed for %s/%s (the TTL bound applies)",
            user_id,
            org_id,
        )


def invalidate_user(user_id: uuid.UUID | int | str) -> None:
    """Drop EVERY org key a user owns (the user-wide sweep: deactivate,
    password-change force-logout). Idempotent."""
    try:
        keys = _scan_keys(f"user_org:{user_id}:*")
        for key in keys:
            cache.delete(key)
    except Exception:  # noqa: BLE001 — the user-wide sweep is best-effort (the TTL bound backstops a missed delete)
        logger.warning(
            "membership_cache: invalidate_user failed for %s (the TTL bound applies)",
            user_id,
        )


def invalidate_org(org_id: uuid.UUID | str) -> None:
    """Drop EVERY user key an org owns (the org-wide sweep: org
    deactivation). Idempotent."""
    try:
        keys = _scan_keys(f"user_org:*:{org_id}")
        for key in keys:
            cache.delete(key)
    except Exception:  # noqa: BLE001 — the org-wide sweep is best-effort (the TTL bound backstops a missed delete)
        logger.warning(
            "membership_cache: invalidate_org failed for %s (the TTL bound applies)",
            org_id,
        )


def _scan_keys(pattern: str) -> list[str]:
    """The Redis SCAN walk (production) with a graceful miss.

    Django's RedisCache (django.core.cache.backends.redis.RedisCache,
    the backend this repo runs in dev and production) stores keys with
    its own ``:1:`` version+db prefix, so the raw scan must match the
    PREFIXED shape. The raw client lives at
    ``cache._cache.get_client(key, write=True)`` — a plain
    ``redis.Redis`` whose ``scan_iter`` is the non-blocking key walk
    (SCAN, never KEYS). If the backend shape changes (or a non-Redis
    backend is configured), the sweep degrades to the TTL bound: the
    exception is caught by the caller's except clause and logged,
    never raised at a request path.
    """
    backend = getattr(cache, "_cache", None)
    get_client = getattr(backend, "get_client", None)
    if get_client is None:  # non-Redis backend shape — degrade to the TTL bound
        raise NotImplementedError("cache backend lacks get_client()")
    raw = get_client(None, write=True)
    # find the version prefix by asking the backend how it builds a
    # key: make and scan for one sentinel, then reuse the observed prefix.
    sentinel = "user_org:p85-sentinel:probe"
    cache.set(sentinel, True, 5)
    try:
        out: list[str] = []
        for key in raw.scan_iter(match="*user_org:*", count=100):
            name = key.decode() if isinstance(key, bytes) else key
            # normalize to the un-prefixed key the module speaks
            if name.endswith(sentinel):
                continue  # our own probe
            if pattern.startswith("user_org:") and name.split("user_org:", 1)[-1]:
                suffix = name.split("user_org:", 1)[-1]
                # match against the un-prefixed form
                import fnmatch

                if fnmatch.fnmatch("user_org:" + suffix, pattern):
                    out.append("user_org:" + suffix)
        return out
    finally:
        cache.delete(sentinel)
