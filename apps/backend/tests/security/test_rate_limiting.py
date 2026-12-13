"""
Test rate limiting for authentication and banking endpoints.

SEC-002 Remediation: Security tests for rate limit enforcement.

P66: the three behavioral tests in this module were hard-skipped since
their writing ("Requires Redis running") and NEVER executed — while Redis
is the testing cache backend itself (`config/settings/testing.py:84` →
redis://localhost:6379/1, up in the sandbox and as the ci.yml redis:7
service). The register/login bodies pass unchanged once run; the DRF
throttle test needed its four latent defects fixed (the wrong URL shape,
the pre-constraint BankAccount payload, the DRF import-time
class-attribute binding that `override_settings(REST_FRAMEWORK=...)`
cannot rebind, and the counter isolation). The standing gate
`tests/security/test_no_dead_skips_p66.py` now pins the class-level
lesson: no unconditional @pytest.mark.skip may land again.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import pytest
from django.core.cache import cache
from django.test import override_settings
from rest_framework import status
from rest_framework.throttling import UserRateThrottle

from apps.banking.views import BankAccountListView
from apps.core.models import BankAccount

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, Organisation

pytestmark = pytest.mark.django_db


def _redis_cache_client():
    """The raw Redis client behind the default (testing) cache, or None."""
    try:
        return cache._cache.get_client(write=False)  # type: ignore[attr-defined]
    except AttributeError:
        return None


def _redis_cache_available() -> bool:
    """P66: skip only when Redis is actually unreachable (CI runs it)."""
    client = _redis_cache_client()
    if client is None:
        return False
    try:
        return bool(client.ping())
    except Exception:
        return False


# The Redis key shapes (measured live, P66): django-ratelimit writes
# `:<db>:ratelimit<md5>` (NO separator after the prefix) and DRF throttling
# writes `:<db>:throttle_user_<id>` — the globs must be UNanchored (a
# `ratelimit:*` pattern misses the `:1:` db prefix; caught live).
_RATE_KEY_PATTERNS = ("*ratelimit*", "*throttle*")


def _flush_rate_limit_keys() -> None:
    """Isolate the counters: the register window is 5/hour with TTL=3600s —
    residue from a previous run would 429 request 1 of the next run."""
    client = _redis_cache_client()
    if client is None:
        return
    for pattern in _RATE_KEY_PATTERNS:
        keys = client.keys(pattern)
        if keys:
            client.delete(*keys)


# P66: the conditional shape — the sanctioned skipif (runs wherever the
# cache backend is live, skips only on genuine unreachability).
requires_redis = pytest.mark.skipif(
    not _redis_cache_available(),
    reason="Redis unreachable — the rate-limit counters need the cache backend",
)


class TestRateLimitConfiguration:
    """Test that rate limiting is properly configured."""

    def test_django_ratelimit_installed(self) -> None:
        """django-ratelimit should be in INSTALLED_APPS."""
        from django.conf import settings

        assert "django_ratelimit" in settings.INSTALLED_APPS

    def test_ratelimit_settings_configured(self) -> None:
        """Rate limit settings should be configured."""
        from django.conf import settings

        assert hasattr(settings, "RATELIMIT_ENABLE")
        assert hasattr(settings, "RATELIMIT_CACHE_PREFIX")
        assert hasattr(settings, "RATELIMIT_VIEW")

    def test_login_rate_is_settings_driven_and_resolves(self) -> None:
        """P4: the login IP rate is a settings knob, resolved lazily by
        django-ratelimit's dotted-path loader — production keeps the
        documented default while the development settings raise the budget
        for `test:e2e:full` (~11 login attempts per run vs the old 10/min
        IP limit that the P3-era suite already grazed)."""
        from django.conf import settings
        from django.utils.module_loading import import_string

        assert hasattr(settings, "LOGIN_RATELIMIT_IP"), (
            "settings.LOGIN_RATELIMIT_IP must exist (default '10/minute')"
        )
        assert hasattr(settings, "LOGIN_RATELIMIT_USER"), (
            "settings.LOGIN_RATELIMIT_USER must exist (default '30/minute')"
        )

        # The dotted-path callables the view decorators point at must
        # resolve and return rates django-ratelimit can parse (its own
        # rate_re is a prefix match: '10/minute' == 10/m).
        import re

        for dotted, attr in (
            ("config.ratelimits.login_ip", "LOGIN_RATELIMIT_IP"),
            ("config.ratelimits.login_user", "LOGIN_RATELIMIT_USER"),
        ):
            fn = import_string(dotted)
            rate = fn("auth-login", None)
            assert re.match(r"^\d+/\d*[smhd]", rate), (
                f"{dotted} returned a malformed rate: {rate!r}"
            )
            assert rate == getattr(settings, attr)

        # The production default (base settings) is unchanged — the guard
        # is not weakened, only the development budget is raised.
        from config.settings import base

        assert base.LOGIN_RATELIMIT_IP == "10/minute"
        assert base.LOGIN_RATELIMIT_USER == "30/minute"

    def test_custom_rate_limit_handler_defined(self) -> None:
        """Custom rate limit handler should be defined."""
        from common.exceptions import rate_limit_exceeded_view

        assert callable(rate_limit_exceeded_view)


class TestRateLimitException:
    """Test RateLimitExceeded exception."""

    def test_rate_limit_exceeded_exception_exists(self) -> None:
        """RateLimitExceeded exception should be defined."""
        from common.exceptions import RateLimitExceeded

        assert RateLimitExceeded is not None

    def test_rate_limit_exceeded_status_code(self) -> None:
        """RateLimitExceeded should return 429 status."""
        from common.exceptions import RateLimitExceeded

        exc = RateLimitExceeded()
        assert exc.status_code == 429
        assert exc.code == "rate_limit_exceeded"

    def test_custom_handler_maps_ratelimited_to_429(self) -> None:
        """P10: django-ratelimit's Ratelimited is a bare PermissionDenied
        subclass, so on a DRF view it falls through to DRF's fallback and
        surfaces as 403 "You do not have permission to perform this
        action." — indistinguishable from a real authz failure (the
        frontend api-client treats it as an auth failure and bounces to
        /login). The custom handler must map it to the documented 429
        rate_limit_exceeded contract instead."""
        from django_ratelimit.exceptions import Ratelimited
        from rest_framework.response import Response

        from common.exceptions import custom_exception_handler

        response = custom_exception_handler(Ratelimited(), context={})

        assert isinstance(response, Response)
        assert response.status_code == 429
        assert response.data["error"]["code"] == "rate_limit_exceeded"
        assert response.headers["Retry-After"] == "60"

    def test_dev_settings_raise_login_user_budget_for_e2e(self) -> None:
        """P10: the full e2e suite legitimately issues ~30 logins per run
        against the local dev server; LOGIN_RATELIMIT_USER (30/minute,
        per user_or_ip — the IP for anonymous logins) blocked the tail of
        the suite. The P4/P6 knob pattern applies: raise the development
        budget, keep the production (base) posture unchanged."""
        from config.settings import base, development

        assert base.LOGIN_RATELIMIT_USER == "30/minute"
        assert development.LOGIN_RATELIMIT_USER == "120/minute"


class TestAuthRateLimiting:
    """Test rate limiting on authentication endpoints (P66: executing).

    django-ratelimit consults settings.RATELIMIT_ENABLE at request time
    (django_ratelimit/core.py:166), so the override_settings below is
    effective — these bodies PASS once the counters are isolated.
    """

    @requires_redis
    @override_settings(RATELIMIT_ENABLE=True)
    def test_register_rate_limit_5_per_hour(self, api_client) -> None:
        """Registration is limited to 5 per hour per IP."""
        _flush_rate_limit_keys()
        url = "/api/v1/auth/register/"

        payload = {
            "email": f"ratelimit_{uuid.uuid4().hex[:8]}@example.com",
            "password": "SecurePass123!",
            "full_name": "Test User",
        }

        for i in range(6):
            response = api_client.post(url, payload, format="json")
            if i < 5:
                assert response.status_code in [
                    status.HTTP_201_CREATED,
                    status.HTTP_400_BAD_REQUEST,
                ]
            else:
                assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    @requires_redis
    @override_settings(RATELIMIT_ENABLE=True)
    def test_login_rate_limit_10_per_minute(self, api_client) -> None:
        """Login is limited to 10 per minute per IP."""
        _flush_rate_limit_keys()
        url = "/api/v1/auth/login/"

        payload = {
            "email": "nonexistent@example.com",
            "password": "WrongPass123!",
        }

        for i in range(11):
            response = api_client.post(url, payload, format="json")
            if i < 10:
                assert response.status_code in [
                    status.HTTP_200_OK,
                    status.HTTP_401_UNAUTHORIZED,
                ]
            else:
                assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS


class TestGlobalThrottling:
    """Test DRF throttling on banking endpoints (P66: executing).

    The never-could-pass root cause: DRF binds BOTH throttle_classes
    (rest_framework/views.py:111) and THROTTLE_RATES (throttling.py, read
    by SimpleRateThrottle.get_rate) as IMPORT-TIME class attributes — the
    historical @override_settings(REST_FRAMEWORK={...}) shape reloads
    api_settings but cannot rebind them. The fix patches BOTH class
    attributes directly (pytest.MonkeyPatch auto-restores them).
    """

    @requires_redis
    def test_banking_endpoints_throttled(
        self,
        monkeypatch: pytest.MonkeyPatch,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """Banking endpoints are subject to user throttling (5/minute)."""
        _flush_rate_limit_keys()
        monkeypatch.setattr(BankAccountListView, "throttle_classes", [UserRateThrottle])
        monkeypatch.setattr(UserRateThrottle, "THROTTLE_RATES", {"user": "5/minute"})

        BankAccount.objects.create(
            org=test_organisation,
            gl_account=test_accounts["1200"],
            bank_name="Test Bank",
            account_name="Test Account",
            account_number="1234567890",
            currency="SGD",
            paynow_type=None,
            is_active=True,
        )
        url = f"/api/v1/{test_organisation.id}/banking/bank-accounts/"

        for i in range(6):
            response = auth_client.get(url)
            if i < 5:
                assert response.status_code in [
                    status.HTTP_200_OK,
                    status.HTTP_403_FORBIDDEN,
                ]
            else:
                assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
