"""
P193 (report 1's L-5 / report 2's M-06) — the token-expiry metadata must
report the CONFIGURED lifetime, never a hard-coded 15 minutes.

The 2026-12-12 audit's live evidence: registration returned
`access_expires ≈ now + 900s` while the JWT's own `exp-iat` was 3,600s
(development overrides the base 15-min profile to 60 min) — and the
refresh path already reported the configured lifetime correctly. Two
lifetimes for one token: clients schedule re-login on the WRONG clock.

The trap this module closes: under the 15-minute profile the hard-coded
shape is INDISTINGUISHABLE from the configured one (the audit's own
"outside the 15-minute profile" scope) — the rows move the profile to a
7-minute lifetime nobody ships, at BOTH layers (SimpleJWT caches its
`api_settings` at import, so `override_settings` alone cannot move the
minted JWT; the monkeypatch pair moves token and metadata together).
"""

import time
import uuid
from datetime import UTC, timedelta

import pytest
from django.conf import settings as dj_settings
from django.utils import timezone

from apps.core.models import AppUser
from apps.core.services.auth_service import generate_tokens

pytestmark = pytest.mark.django_db

# a profile nobody ships: 7 minutes — the hard-coded 15 cannot collide
_TEST_LIFETIME = timedelta(minutes=7)


@pytest.fixture
def seven_minute_profile(monkeypatch) -> None:
    """Move the access lifetime to 7 minutes at BOTH layers: the
    Django `SIMPLE_JWT` dict (what `generate_tokens`/the refresh path
    read) AND SimpleJWT's cached layers (the import-time
    `api_settings` AND the `AccessToken.lifetime` class attribute
    captured from it at import — the two caches
    `override_settings` cannot reach)."""
    from rest_framework_simplejwt import settings as sj_settings
    from rest_framework_simplejwt.tokens import AccessToken

    monkeypatch.setattr(
        dj_settings,
        "SIMPLE_JWT",
        {**dj_settings.SIMPLE_JWT, "ACCESS_TOKEN_LIFETIME": _TEST_LIFETIME},
        raising=True,
    )
    monkeypatch.setattr(
        sj_settings.api_settings,
        "ACCESS_TOKEN_LIFETIME",
        _TEST_LIFETIME,
        raising=True,
    )
    monkeypatch.setattr(
        AccessToken, "lifetime", _TEST_LIFETIME, raising=True
    )


def _user() -> AppUser:
    # P197 in-step (the verified-email gates): the refresh gate refuses
    # the unverified — VERIFIED (the P150 grandfather).
    from django.utils import timezone as dj_tz

    uid = uuid.uuid4()
    return AppUser.objects.create(
        id=uid,
        email=f"expiry_{uid.hex[:8]}@example.com",
        full_name="Expiry Tester",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )


class TestAccessTokenExpiryMetadataP193:
    def test_access_expires_matches_configured_lifetime(
        self, seven_minute_profile
    ):
        """RED for M-06/L-5: under a NON-15-minute profile,
        `access_expires` must ride the configured
        `ACCESS_TOKEN_LIFETIME` — the pre-fix `generate_tokens`
        returned the hard-coded 15 minutes under every profile."""
        user = _user()

        before = time.monotonic()
        tokens = generate_tokens(user)
        mint_ms = time.monotonic() - before

        expires = tokens["access_expires"]
        delta = timezone.now() - expires

        # mint overhead allowance: the expiry must sit within ~1s of
        # `now + 7 minutes` (the hard-coded shape is 8 minutes off —
        # unmissable). delta ≈ -lifetime; the distance from -lifetime
        # is the drift the row bounds.
        slack_s = 1.0 + mint_ms
        drift = abs(delta.total_seconds() + _TEST_LIFETIME.total_seconds())
        assert drift <= slack_s, (
            f"access_expires must be ~now+lifetime ({_TEST_LIFETIME}) — "
            f"got a delta of {delta} (drift {drift}s; the pre-fix "
            "shape hard-codes 15 minutes under every profile)"
        )

    def test_access_expires_agrees_with_the_jwt_claim(
        self, seven_minute_profile
    ):
        """The metadata and the token itself must agree: the reported
        `access_expires` is within two seconds of the JWT's own `exp`
        (the audit's 'contradictory lifetime contracts' row —
        register reported 900s while the JWT carried 3600s)."""

        import jwt as pyjwt

        user = _user()
        tokens = generate_tokens(user)

        payload = pyjwt.decode(
            tokens["access"], options={"verify_signature": False}
        )
        exp = timezone.datetime.fromtimestamp(
            payload["exp"], tz=UTC
        )
        reported = tokens["access_expires"].astimezone(UTC)

        assert abs((exp - reported).total_seconds()) < 2.0, (
            f"access_expires ({reported}) must match the JWT's exp "
            f"({exp}) — the pre-fix shape reported the hard-coded 15 "
            "minutes while the token carried the configured lifetime"
        )

    def test_refresh_path_shape_is_unchanged(self, seven_minute_profile):
        """The refresh path already derives from config (the P105
        rotation's own line) — pinned under the SAME overridden profile
        so the two paths can never diverge again."""
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services.auth_service import refresh_access_token

        user = _user()
        refresh = RefreshToken.for_user(user)

        rotated = refresh_access_token(str(refresh))
        delta = timezone.now() - rotated["access_expires"]

        drift = abs(delta.total_seconds() + _TEST_LIFETIME.total_seconds())
        assert drift <= 2.0, (
            f"the refresh path's expiry must keep riding the configured "
            f"lifetime ({_TEST_LIFETIME}) — got a delta of {delta} "
            f"(drift {drift}s)"
        )
