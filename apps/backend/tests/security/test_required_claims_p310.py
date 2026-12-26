"""P310 (Wave A) — the required-claims doctrine (the 2026-12-26 audit
reports 4/5's H-01, verified at source + on a local stack by report 4:
a token with ``tv``/``sid`` OMITTED passes /auth/me/ and org creation
while a wrong-``tv`` token is refused — the revocation backstop's own
bypass lane).

The fix re-aims the P243/P251 "a missing claim keeps the legacy
semantics" doctrine (both docstrings name it deliberate compatibility
with pre-rung mints): the platform's EVERY mint stamps both claims
(``generate_tokens`` — the login + the refresh rotation preserve them),
so a claimless access token is either a pre-rung mint long past its
hour TTL or a foreign coin — neither is a working session. The audits'
own counter: the compatibility is not needed. This file pins the new
shape: a validated token missing either claim answers the typed 401 at
every authenticated endpoint.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import jwt
import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import auth_service

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
PW = "p310-required-claims-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P310 {email}", is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _call_me(token: str) -> Any:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(ME)


def _decode(token: str) -> dict[str, Any]:
    return jwt.decode(token, options={"verify_signature": False})


def _raw_mint(user: AppUser, claims: dict[str, Any] | None = None) -> str:
    """A raw SimpleJWT mint with EXACTLY the caller's extra claims (the
    pre-rung/foreign shape under test — never the platform's own mint)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    for key in ("sid", "tv"):
        refresh.payload.pop(key, None)
    if claims:
        refresh.payload.update(claims)
    return str(refresh.access_token)


class TestTheRequiredClaimsP310:
    def test_a1_a_claimless_token_is_refused(self) -> None:
        """RED at HEAD (the legacy lane answers 200): a raw mint with
        NEITHER claim answers the typed 401 — the epoch and the logout
        lineage are no longer optional arms."""
        user = _user("p310-a1@ledgersg.example.sg")
        claimless = _raw_mint(user)
        payload = _decode(claimless)
        assert "tv" not in payload and "sid" not in payload
        response = _call_me(claimless)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
            "a claimless access token must never reach the resource layer"
        )

    def test_a2_a_tv_less_token_is_refused(self) -> None:
        """A token carrying ``sid`` but NOT ``tv`` answers 401 (the
        epoch arm is a required claim, not a conditional one)."""
        user = _user("p310-a2@ledgersg.example.sg")
        tv_less = _raw_mint(user, {"sid": uuid4().hex})
        assert "tv" not in _decode(tv_less)
        response = _call_me(tv_less)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_a3_a_sid_less_token_is_refused(self) -> None:
        """A token carrying ``tv`` but NOT ``sid`` answers 401 (the
        logout lineage is a required claim, not a conditional one)."""
        user = _user("p310-a3@ledgersg.example.sg")
        sid_less = _raw_mint(user, {"tv": 0})
        assert "sid" not in _decode(sid_less)
        response = _call_me(sid_less)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_a4_the_platform_mint_still_works(self) -> None:
        """The inertness control: the platform's own mint (both claims
        stamped by ``generate_tokens``) answers 200 — the doctrine change
        is invisible to every platform-minted session."""
        user = _user("p310-a4@ledgersg.example.sg")
        tokens = auth_service.generate_tokens(user)
        access = tokens["access"]
        payload = _decode(access)
        assert "tv" in payload and "sid" in payload
        assert _call_me(access).status_code == status.HTTP_200_OK

    def test_a5_the_platform_mint_survives_the_epoch_bump_inertness(
        self,
    ) -> None:
        """The epoch machinery itself is unchanged: a platform mint
        carries the CURRENT epoch and passes; the pre-P243 sleep-based
        boundary is not this wave's surface."""
        user = _user("p310-a5@ledgersg.example.sg")
        tokens = auth_service.generate_tokens(user)
        assert _call_me(tokens["access"]).status_code == status.HTTP_200_OK
