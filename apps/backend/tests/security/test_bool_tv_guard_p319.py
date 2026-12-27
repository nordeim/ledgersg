"""P319/E1 (r4's L-03, the tv bool edge) — the boolean-tv guard.

``authentication.py`` reads the token-version claim with ``int(tv)`` —
Python's ``bool`` is an ``int`` subclass, so a signed token carrying
``tv: true`` mints ``int(True) == 1`` and reads as token-version 1
(the current epoch): a type-confusion acceptance the auditor named
(only exploitable with the signing key — C-01 stays owner-side, but
the guard is cheap and the class is real).

This file pins the guard: a boolean ``tv`` answers the typed 401
exactly as a wrong-version token does — never the int-coercion lane.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import jwt
import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
PW = "p319-bool-tv-guard"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P319 {email}", is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _raw_mint(user: AppUser, claims: dict[str, Any]) -> str:
    """A raw SimpleJWT mint with EXACTLY the caller's claims (never the
    platform's own mint — the type-confusion tender under test)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    refresh.payload.pop("sid", None)
    refresh.payload.pop("tv", None)
    refresh.payload.update(claims)
    return str(refresh.access_token)


def _call_me(token: str) -> Any:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(ME)


class TestTheBoolTvGuardP319:
    def test_e1_a_boolean_tv_is_refused_not_int_coerced(self) -> None:
        """A token carrying ``tv: true`` answers the typed 401 — the
        int-coercion lane (``int(True) == 1`` == the current epoch) is
        closed; the claim must be an integer (or an integer-shaped
        string), never a JSON boolean."""
        user = _user("p319-bool-tv@ledgersg.example.sg")
        token = _raw_mint(user, {"tv": True, "sid": str(uuid4())})
        payload = jwt.decode(token, options={"verify_signature": False})
        assert payload["tv"] is True, "the tender is a JSON boolean"
        response = _call_me(token)
        assert response.status_code == 401, (
            f"the boolean tv read as token-version 1: {response.status_code}"
        )
        # the wrap_response envelope: {error: {code, details, message}}
        body = response.data.get("error", {}) if hasattr(response, "data") else {}
        code = (body.get("details", {}).get("code", "") or "")
        message = str(body.get("message", ""))
        assert "revoked" in message.lower() or "access_revoked" in str(code), (
            "the refusal is the typed access_revoked lane"
        )

    def test_e1_a_false_tv_is_refused_the_same_way(self) -> None:
        """The false arm: ``int(False) == 0`` would read as version 0 —
        refused too (the bool class is never an epoch)."""
        user = _user("p319-bool-false@ledgersg.example.sg")
        token = _raw_mint(user, {"tv": False, "sid": str(uuid4())})
        response = _call_me(token)
        assert response.status_code == 401

    def test_e1_an_integer_tv_still_authenticates(self) -> None:
        """The control: a genuine integer ``tv`` matching the user's
        epoch is untouched by the guard (the platform's own mint)."""
        user = _user("p319-int-tv@ledgersg.example.sg")
        token = _raw_mint(
            user,
            {"tv": int(user.token_version or 0), "sid": str(uuid4())},
        )
        response = _call_me(token)
        assert response.status_code == 200, (
            f"the integer epoch must keep working: {response.status_code}"
        )
