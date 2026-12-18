"""P231 / Leg C — the seam-hardening family (this session's
fresh-eyes audit findings Z2 + Z3, validated at source).

- **g1 (Z2) — the refresh-rotation mint-time re-read.** The P230
  gate reads the cutoff from the row fetched ONCE at the top of
  ``refresh_access_token``; a six-event stamp committing between
  that read and the successor mint passes the gate and resurrects a
  full lineage (the successor's own next refresh passes: its iat
  exceeds the stamp). The fix: the cutoff is re-read from the row
  immediately before the successor mint (the ``_mint_time_cutoff``
  helper) — the same floored STRICT-< refusal. The row pins the
  consult: a post-iat cutoff surfacing at the re-read refuses the
  rotation even though the FIRST read (the row object) carried the
  pre-stamp value.

- **g2 (Z3) — the tenant-middleware cutoff pin.** The middleware's
  ``_get_authenticated_user`` decoded the Bearer header through
  STOCK ``AccessToken(token)`` and loaded the user row WITHOUT the
  cutoff check — the one in-process seam where a revoked token was
  still honoured (request.user + the RLS GUC). Not a data-path
  bypass today (every DRF view re-authenticates through the project
  class), but the seam class the P230 sweep should pin. The fix: the
  row the middleware ALREADY loads is consulted — a pre-cutoff
  token yields the ANONYMOUS user (fail-closed; the DRF layer owns
  the typed 401s).

- **g3 — the control.** A fresh (post-stamp) token still
  authenticates through the middleware.
"""

from __future__ import annotations

import time
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from django.http import HttpResponse
from django.test import RequestFactory
from django.utils import timezone

from apps.core.models.app_user import AppUser
from apps.core.services import auth_service
from apps.core.services.auth_service import generate_tokens, refresh_access_token
from common.exceptions import ValidationError
from common.middleware.tenant_context import TenantContextMiddleware

pytestmark = pytest.mark.django_db


def _stamp_cutoff(user: AppUser) -> None:
    """Stamp the access-revocation cutoff directly on the row (the
    P229/P230 gate-module shape — the security event's own seam
    minus the ceremony)."""
    AppUser.objects.filter(pk=user.pk).update(
        access_revoked_before=timezone.now()
    )


# ---------------------------------------------------------------------------
# g1 — the refresh-rotation mint-time re-read
# ---------------------------------------------------------------------------


class TestTheMintTimeRereadP231:
    def test_g1_a_stamp_landing_before_the_mint_refuses(
        self, test_user: AppUser
    ) -> None:
        """The TOCTOU pin (P243 re-aim — the unlocked re-read became
        the LOCKED read under ``select_for_update``): a security
        event's stamp landing between the mint and the rotation
        refuses the successor — the rotation consults the CURRENT
        cutoff under the AppUser row lock, never the caller's stale
        snapshot."""
        tokens = generate_tokens(test_user)
        # the concurrent stamp, committed between the mint and this
        # rotation (the locked read surfaces it; the stale first-gate
        # row never matters)
        AppUser.objects.filter(pk=test_user.pk).update(
            access_revoked_before=timezone.now() + timedelta(seconds=5),
            updated_at=timezone.now(),
        )
        with pytest.raises(ValidationError) as raised:
            refresh_access_token(tokens["refresh"])
        assert raised.value.code == "access_revoked"

    def test_g1b_the_re_read_is_the_locked_row(
        self, test_user: AppUser
    ) -> None:
        """The helper's contract (P243 re-aim): the successor mint
        runs under ``transaction.atomic()`` + ``select_for_update`` on
        the AppUser row — the mint-span race closes by construction
        (the pre-P243 plain row fetch is retired; the lock-order
        matches the event seam's own)."""
        source = Path(auth_service.__file__).read_text(encoding="utf-8")
        rotation = source.split("def refresh_access_token", 1)[1]
        rotation_body = rotation.split("\ndef ", 1)[0]
        assert "select_for_update" in rotation_body, (
            "the rotation must mint under the AppUser row lock"
        )
        assert "_mint_time_cutoff" not in rotation_body, (
            "the unlocked plain re-read is retired (P243/ADR-1b)"
        )


# ---------------------------------------------------------------------------
# g2 + g3 — the tenant-middleware cutoff pin
# ---------------------------------------------------------------------------


class TestTheTenantMiddlewareCutoffP231:
    def _bearer_request(self, token: str) -> Any:
        request = RequestFactory().get(
            "/api/v1/some-org/journal-entries/entries/",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )
        return request

    def test_g2_a_pre_cutoff_token_is_anonymous(
        self, test_user: AppUser
    ) -> None:
        """The revoked-session pin: a token minted strictly before
        the stamp's whole second authenticates as NOBODY through the
        middleware (no request.user, no RLS GUC source)."""
        tokens = generate_tokens(test_user)
        time.sleep(1.1)  # clear the stamp's whole second (the p230 doctrine)
        _stamp_cutoff(test_user)
        middleware = TenantContextMiddleware(lambda request: HttpResponse("ok"))
        user = middleware._get_authenticated_user(
            self._bearer_request(tokens["access"])
        )
        assert user is None, (
            "the middleware must not honour a pre-cutoff token"
        )

    def test_g3_a_fresh_token_still_authenticates(
        self, test_user: AppUser
    ) -> None:
        """The control: a token minted AFTER the stamp passes (the
        honest-living direction — the re-login remedy)."""
        _stamp_cutoff(test_user)
        time.sleep(1.1)  # the fresh mint lands in a LATER whole second
        tokens = generate_tokens(test_user)
        middleware = TenantContextMiddleware(lambda request: HttpResponse("ok"))
        user = middleware._get_authenticated_user(
            self._bearer_request(tokens["access"])
        )
        assert user is not None and user.pk == test_user.pk
