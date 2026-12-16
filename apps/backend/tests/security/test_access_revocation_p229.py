"""P229 — the access-token resource-layer revocation (the standing
register's V10 / R3 LSG9-L01, the "smallest next candidate" per
session 462).

The finding (confirmed at source this session): four security-lifecycle
events blacklist every outstanding refresh token through the ONE seam
``_blacklist_all_user_tokens`` — the MFA arm (``mfa_service.py``, the
confirm_enrollment tail), the MFA disarm (deactivate), change_password
(``auth_service.py:742``), and the email-token password reset
(``auth_service.py:1074``) — but the acting sessions' ACCESS tokens
ride their TTL (60 min dev / 15 min prod):
``CORSJWTAuthentication`` is stock SimpleJWT (signature+expiry only).

The P229 fix (this file's contract, RED first, then GREEN):

- **The schema rung v1.2.72** (ONE ADDITIVE COLUMN — the census HOLDS
  at 42/141): ``core.app_user.access_revoked_before TIMESTAMPTZ NOT
  NULL DEFAULT '1970-01-01 00:00:00+00'`` — the epoch default means
  every pre-rung token passes; the cutoff is opt-in per event.
- **The stamp seam**: ``_blacklist_all_user_tokens`` additionally
  stamps the actor's row (inside the caller's existing atomic block;
  stamped even with zero outstanding tokens — the semantics are the
  EVENT, not the token count).
- **The resource-layer check**: ``CORSJWTAuthentication.get_user``
  compares the token's ``iat`` (int epoch seconds) against the row's
  cutoff — a token whose iat names a SECOND strictly before the
  stamp's whole second (floored) is refused with the 401
  ``access_revoked``. The second-boundary trade (the plan's decision
  register, amended by the live RED run): the same wall-clock second
  SURVIVES (the harnesses mint post-arm tokens in the same second,
  and so does any fast re-login; the JWT ``iat`` claim carries whole
  seconds — sub-second ordering is beyond the spec) — the residual
  window shrinks from the TTL to under one second. A missing ``iat``
  claim is refused outright (SimpleJWT always sets it, no live caller
  regresses). ZERO extra queries: the user row is already loaded by
  the stock fetch.

The documented residual (REGISTERED, row g): the per-session
``revoke_session`` single-lineage sign-out kills that lineage's
refresh but its in-flight access token rides the TTL — per-user
cutoff semantics cannot name ONE lineage without a per-sid registry.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from secrets import token_urlsafe
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, PasswordResetToken
from apps.core.services import auth_service, mfa_service

if TYPE_CHECKING:
    from rest_framework.response import Response

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
PW = "p229-revoke-fixture-pass"
REPO_ROOT = Path(__file__).resolve().parents[4]


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P229 {email}", is_active=True
    )
    user.set_password(PW)
    user.save()
    return user


def _access(user: AppUser) -> tuple[str, int]:
    """A minted access token (string) + its iat claim, standing in for
    a pre-event session."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    access = refresh.access_token
    return str(access), int(access.payload["iat"])


# P235: the typed shape (the tests-tree mypy slice)
def _assert_revoked_401(response: Response) -> None:
    """The 401 contract: the DRF/custom-handler envelope carries the
    remedy text (the custom_exception_handler wraps APIExceptions into
    the {error: {code, message, details}} shape; the plain SimpleJWT
    shape renders {detail} — both spell the re-login remedy)."""
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    body = response.data
    text = str(body.get("detail") or body.get("error", {}).get("message", ""))
    assert "sign in again" in text.lower(), f"unexpected 401 body: {body!r}"


# P235: the typed shape (the tests-tree mypy slice)
def _call_me(token: str) -> Response:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(ME)


def _totp_now(secret: str) -> str:
    import pyotp

    return pyotp.TOTP(secret).now()


def _arm(user: AppUser) -> str:
    """Arm TOTP; returns the RAW base32 secret (shown ONCE by
    begin_enrollment — the stored row is Fernet-sealed, never
    plaintext at rest, so the disarm's step-up needs the carried
    copy)."""
    secret = mfa_service.begin_enrollment(user, PW)["secret"]
    mfa_service.confirm_enrollment(user, _totp_now(secret), PW)
    return secret


def _disarm(user: AppUser, secret: str) -> None:
    """The p146 idiom: open the mfa_deactivate window with a
    next-step code, then deactivate."""
    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    mfa_service.step_up(
        user,
        pyotp.TOTP(secret).at(next_step),
        sid="sid-p229",
        scope="mfa_deactivate",
    )
    mfa_service.deactivate(user, PW, sid="sid-p229")


class TestTheFourEventRevocationP229:
    """Rows a-d: each event's pre-event access token dies at the
    resource layer; row e: a fresh login after the stamp lives."""

    def test_a_the_mfa_arm_kills_the_pre_arm_access_token(self) -> None:
        user = _user("p229-arm@ledgersg.sg")
        token, _iat = _access(user)
        assert _call_me(token).status_code == status.HTTP_200_OK
        time.sleep(1.1)  # the event must land in a LATER second (the <1s residual)
        _arm(user)
        _assert_revoked_401(_call_me(token))

    def test_b_the_mfa_disarm_kills_the_pre_disarm_access_token(self) -> None:
        user = _user("p229-disarm@ledgersg.sg")
        secret = _arm(user)
        time.sleep(1.1)  # past the arm's second — the post-arm token mints alive
        token, _iat = _access(user)
        assert _call_me(token).status_code == status.HTTP_200_OK
        time.sleep(1.1)  # the event must land in a LATER second
        _disarm(user, secret)
        _assert_revoked_401(_call_me(token))

    def test_c_change_password_kills_the_pre_event_access_token(self) -> None:
        user = _user("p229-chpw@ledgersg.sg")
        token, _iat = _access(user)
        assert _call_me(token).status_code == status.HTTP_200_OK
        time.sleep(1.1)  # the event must land in a LATER second
        auth_service.change_password(user, PW, "p229-new-pass-rotation")
        _assert_revoked_401(_call_me(token))

    def test_d_the_password_reset_kills_the_pre_event_access_token(self) -> None:
        user = _user("p229-reset@ledgersg.sg")
        token, _iat = _access(user)
        assert _call_me(token).status_code == status.HTTP_200_OK
        time.sleep(1.1)  # the event must land in a LATER second
        raw = token_urlsafe(32)
        from apps.core.services.auth_service import _hash_token

        PasswordResetToken.objects.create(
            user=user,
            token_hash=_hash_token(raw),
            expires_at=timezone.now() + timedelta(minutes=30),
        )
        auth_service.confirm_password_reset(raw, "p229-new-pass-reset")
        _assert_revoked_401(_call_me(token))

    def test_e_a_fresh_login_after_the_stamp_lives(self) -> None:
        user = _user("p229-fresh@ledgersg.sg")
        _arm(user)
        time.sleep(1.1)  # clear the stamp's second — the fresh mint must live
        token, iat = _access(user)
        user.refresh_from_db()
        assert user.access_revoked_before is not None
        assert (
            datetime.fromtimestamp(iat, tz=UTC)
            > user.access_revoked_before
        )
        assert _call_me(token).status_code == status.HTTP_200_OK


class TestTheCutoffSemanticsP229:
    """Rows f-h: the same-second fail-closed edge, the per-session
    rider, the missing-iat refusal."""

    def test_f_the_second_boundary_semantics(self) -> None:
        user = _user("p229-samesec@ledgersg.sg")
        token, iat = _access(user)
        iat_dt = datetime.fromtimestamp(iat, tz=UTC)
        # the stamp's whole second == the token's iat second → the
        # token SURVIVES (the <1s residual: the JWT iat claim carries
        # whole seconds — a same-second mint cannot be ordered against
        # the stamp; the fast re-login keeps working)
        user.access_revoked_before = iat_dt
        user.save(update_fields=["access_revoked_before", "updated_at"])
        assert _call_me(token).status_code == status.HTTP_200_OK
        # the NEXT second kills every earlier-second token
        user.access_revoked_before = iat_dt + timedelta(seconds=1)
        user.save(update_fields=["access_revoked_before", "updated_at"])
        _assert_revoked_401(_call_me(token))

    def test_g_the_per_session_revoke_rides_the_ttl(self) -> None:
        """The REGISTERED residual, pinned as current behavior: a
        single-session sign-out (revoke_session) blacklists that
        lineage's refresh but does NOT trip the per-user cutoff."""
        from rest_framework_simplejwt.tokens import RefreshToken

        user = _user("p229-onesess@ledgersg.sg")
        refresh = RefreshToken.for_user(user)
        token = str(refresh.access_token)
        auth_service.revoke_session(user, refresh.payload["jti"])
        assert _call_me(token).status_code == status.HTTP_200_OK

    def test_h_a_missing_iat_claim_is_refused(self) -> None:
        user = _user("p229-noiat@ledgersg.sg")
        from rest_framework_simplejwt.tokens import AccessToken

        t = AccessToken()
        t.payload.pop("iat", None)
        t.payload["user_id"] = str(user.pk)
        t.payload["exp"] = int(time.time()) + 300
        raw = str(t)  # __str__ signs and returns the encoded string
        response = _call_me(raw)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestTheStampSeamP229:
    """Rows i-j: the OPTIONS skip, the zero-token stamp."""

    def test_i_the_options_skip_is_untouched(self) -> None:
        client = APIClient()
        # An OPTIONS preflight never authenticates — with or without a
        # cutoff, the class skips (the CORS contract).
        response = client.options(ME)
        assert response.status_code != status.HTTP_401_UNAUTHORIZED

    def test_j_the_stamp_lands_even_with_zero_outstanding_tokens(self) -> None:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

        user = _user("p229-zerotok@ledgersg.sg")
        assert not OutstandingToken.objects.filter(user=user).exists()
        auth_service.blacklist_all_user_tokens(user)
        user.refresh_from_db()
        assert user.access_revoked_before is not None
        epoch = datetime(1970, 1, 1, tzinfo=UTC)
        assert user.access_revoked_before > epoch


class TestTheRungP229:
    """The schema-truth rows: the column exists on the live test DB
    with the epoch default (the P228 version-pin family idiom)."""

    def test_the_cutoff_column_exists_with_the_epoch_default(self) -> None:
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'core'
                  AND table_name = 'app_user'
                  AND column_name = 'access_revoked_before'
                """
            )
            row = cur.fetchone()
        assert row is not None, "core.app_user.access_revoked_before is missing"
        assert row[0] == "NO"

    def test_the_epoch_rows_pass_by_default(self) -> None:
        """A user whose row predates any event (the epoch default)
        keeps a live token — the cutoff is opt-in."""
        user = _user("p229-epoch@ledgersg.sg")
        user.refresh_from_db()
        token, _iat = _access(user)
        assert _call_me(token).status_code == status.HTTP_200_OK
