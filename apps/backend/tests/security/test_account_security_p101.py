"""P101/A14 — the account-security batch.

The independent audit's A14 ("Account-security gaps", Medium/Verified):
no password-reset, no email-verification, no account-lockout code in the
backend, and every auth rate limit keyed on bare ``REMOTE_ADDR`` (behind
a reverse proxy every client shares one bucket; the naive later fix —
trusting the first X-Forwarded-For element — would be spoofable).

The contract this file pins (RED first, then GREEN):

- **Password reset**: ``POST /auth/password-reset/`` is ALWAYS-CALM 200
  (identical shape for registered and unregistered emails — no user
  enumeration); the raw token is delivered by email ONLY (the locmem
  outbox under pytest, the console log in dev); the confirm consumes a
  single-use 30-minute token, changes the password, stamps
  ``password_changed_at``, REVOKES every outstanding refresh token (the
  H-05 doctrine), and clears the lockout state; a second request for the
  same user revokes the first token (one live token per user).
- **Email verification**: registration mints the first verification
  email; ``POST /auth/verify-email/confirm/`` sets ``email_verified_at``
  (single-use, 24h TTL); ``/auth/me`` carries ``email_verified``;
  re-sends for an already-verified user stay calm and silent.
- **Account lockout**: five consecutive failed logins lock the account
  for fifteen minutes (the typed ``account_locked`` error carrying the
  minutes); a success resets the window; the lock expires into a fresh
  window; a locked account refuses even the CORRECT password (the gate
  precedes the password check); the lock emits the ``ACCOUNT_LOCKED``
  audit row.
- **The rate-limit keying**: with ``RATELIMIT_IP_META_KEY`` unset the
  ip key is ``REMOTE_ADDR`` (an X-Forwarded-For header is IGNORED — the
  spoof-resistant default); the trusted-proxy resolver takes the
  RIGHTMOST XFF entry (the one YOUR proxy observed), never the
  client-supplied first element.
- **The DB truth (schema v1.2.10)**: ``core.app_user`` gains
  ``failed_login_attempts`` / ``locked_until`` / ``email_verified_at``;
  ``core.password_reset_token`` + ``core.email_verification_token`` (the
  P89 invitation shape) with one-live-token partial unique indexes; the
  ``audit.event_log`` action vocabulary admits ``PASSWORD_RESET``,
  ``EMAIL_VERIFIED``, ``ACCOUNT_LOCKED`` and ``append_event``'s auth
  shape accepts them on ``core.app_user`` while still refusing a
  non-vocabulary action (the 42501 pin).
"""

from __future__ import annotations

import re
import uuid
from datetime import timedelta

import pytest
from django.db import connection
from django.test import RequestFactory
from rest_framework import status

from apps.core.models import AppUser
from apps.core.services import auth_service  # noqa: F401 — the service seam under test

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
RESET = "/api/v1/auth/password-reset/"
RESET_CONFIRM = "/api/v1/auth/password-reset/confirm/"
VERIFY = "/api/v1/auth/verify-email/"
VERIFY_CONFIRM = "/api/v1/auth/verify-email/confirm/"
ME = "/api/v1/auth/me/"

_OLD_PW = "testpassword123"
_NEW_PW = "Reset-Password-456-xyz"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P101 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _token_from_outbox(email: str) -> str:
    """The raw token parsed from the LATEST delivered email for the
    address (the locmem outbox — a second request delivers a second
    email; the freshest token is the live one)."""
    from django.core.mail import outbox

    latest = None
    for message in outbox:
        if email in (message.to or []):
            match = re.search(r"token=([A-Za-z0-9_\-]{20,})", message.body)
            if match:
                latest = match.group(1)
    if latest is None:
        pytest.fail(f"no delivered token email for {email} in the outbox")
    return latest


def _fail_login(api_client, email: str):
    return api_client.post(LOGIN, {"email": email, "password": "definitely-wrong"}, format="json")


def _ok_login(api_client, email: str, password: str):
    # P194/H-05: the API-client header — this suite reads the body's
    # refresh token (the machine channel); the browser envelope drops it.
    return api_client.post(
        LOGIN,
        {"email": email, "password": password},
        format="json",
        HTTP_X_LEDGERSG_API_CLIENT="v1",
    )


def _refresh(api_client, refresh_token: str):
    # P194/H-05: the body ``refresh`` field is a channel only with the
    # explicit API-client header.
    return api_client.post(
        "/api/v1/auth/refresh/",
        {"refresh": refresh_token},
        format="json",
        HTTP_X_LEDGERSG_API_CLIENT="v1",
    )


# ---------------------------------------------------------------------------
# 1. the password-reset contract
# ---------------------------------------------------------------------------


class TestPasswordReset:
    def test_request_delivers_the_token_by_email_only(self, api_client, test_user) -> None:
        response = api_client.post(RESET, {"email": test_user.email}, format="json")
        assert response.status_code == status.HTTP_200_OK
        token = _token_from_outbox(test_user.email)
        assert re.fullmatch(r"[A-Za-z0-9_\-]{32,}", token)
        # the hash, never the raw token, is what the row carries
        from apps.core.models import PasswordResetToken

        row = PasswordResetToken.objects.get(user=test_user)
        import hashlib

        assert row.token_hash == hashlib.sha256(token.encode("ascii")).hexdigest()
        assert row.used_at is None and row.revoked_at is None

    def test_request_is_calm_for_an_unregistered_email(self, api_client) -> None:
        response = api_client.post(RESET, {"email": "stranger@example.com"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert set(response.data.keys()) == {"message"}

    def test_request_identical_shape_registered_vs_not(self, api_client, test_user) -> None:
        registered = api_client.post(RESET, {"email": test_user.email}, format="json")
        stranger = api_client.post(RESET, {"email": "stranger@example.com"}, format="json")
        assert registered.status_code == stranger.status_code
        assert set(registered.data.keys()) == set(stranger.data.keys())
        assert list(registered.data.values())[0] == list(stranger.data.values())[0]

    def test_confirm_changes_the_password(self, api_client, test_user) -> None:
        api_client.post(RESET, {"email": test_user.email}, format="json")
        token = _token_from_outbox(test_user.email)
        response = api_client.post(
            RESET_CONFIRM,
            {"token": token, "new_password": _NEW_PW},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK

        assert _fail_login(api_client, test_user.email).status_code == 401
        ok = _ok_login(api_client, test_user.email, _NEW_PW)
        assert ok.status_code == status.HTTP_200_OK
        test_user.refresh_from_db()
        assert test_user.password_changed_at is not None

    def test_confirm_refuses_a_replayed_token(self, api_client, test_user) -> None:
        api_client.post(RESET, {"email": test_user.email}, format="json")
        token = _token_from_outbox(test_user.email)
        first = api_client.post(
            RESET_CONFIRM, {"token": token, "new_password": _NEW_PW}, format="json"
        )
        assert first.status_code == status.HTTP_200_OK
        replay = api_client.post(
            RESET_CONFIRM, {"token": token, "new_password": "Another-Password-789"}, format="json"
        )
        assert replay.status_code == status.HTTP_400_BAD_REQUEST
        assert replay.data["error"]["code"] == "token_used"

    def test_confirm_refuses_an_expired_token(self, api_client, test_user) -> None:
        api_client.post(RESET, {"email": test_user.email}, format="json")
        from django.utils import timezone as tz

        from apps.core.models import PasswordResetToken

        PasswordResetToken.objects.filter(user=test_user).update(
            expires_at=tz.now() - timedelta(minutes=1)
        )
        token = _token_from_outbox(test_user.email)
        response = api_client.post(
            RESET_CONFIRM, {"token": token, "new_password": _NEW_PW}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "token_expired"

    def test_confirm_refuses_a_stranger_token(self, api_client, test_user) -> None:
        response = api_client.post(
            RESET_CONFIRM,
            {"token": "A" * 43, "new_password": _NEW_PW},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_second_request_revokes_the_first_token(self, api_client, test_user) -> None:
        api_client.post(RESET, {"email": test_user.email}, format="json")
        first_token = _token_from_outbox(test_user.email)
        api_client.post(RESET, {"email": test_user.email}, format="json")
        second_token = _token_from_outbox(test_user.email)
        assert first_token != second_token
        stale = api_client.post(
            RESET_CONFIRM, {"token": first_token, "new_password": _NEW_PW}, format="json"
        )
        assert stale.status_code == status.HTTP_400_BAD_REQUEST
        live = api_client.post(
            RESET_CONFIRM, {"token": second_token, "new_password": _NEW_PW}, format="json"
        )
        assert live.status_code == status.HTTP_200_OK

    def test_confirm_revokes_every_outstanding_session(self, api_client, test_user) -> None:
        ok = _ok_login(api_client, test_user.email, _OLD_PW)
        refresh_token = ok.data["tokens"]["refresh"]
        api_client.post(RESET, {"email": test_user.email}, format="json")
        token = _token_from_outbox(test_user.email)
        api_client.post(RESET_CONFIRM, {"token": token, "new_password": _NEW_PW}, format="json")
        assert _refresh(api_client, refresh_token).status_code == 401

    def test_confirm_clears_the_lockout_state(self, api_client, test_user) -> None:
        for _ in range(5):
            _fail_login(api_client, test_user.email)
        locked = _ok_login(api_client, test_user.email, _OLD_PW)
        assert locked.data["error"]["code"] == "account_locked"
        api_client.post(RESET, {"email": test_user.email}, format="json")
        token = _token_from_outbox(test_user.email)
        api_client.post(RESET_CONFIRM, {"token": token, "new_password": _NEW_PW}, format="json")
        fresh = _ok_login(api_client, test_user.email, _NEW_PW)
        assert fresh.status_code == status.HTTP_200_OK

    def test_confirm_refuses_a_weak_new_password(self, api_client, test_user) -> None:
        api_client.post(RESET, {"email": test_user.email}, format="json")
        token = _token_from_outbox(test_user.email)
        response = api_client.post(
            RESET_CONFIRM, {"token": token, "new_password": "short"}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# 2. the account-lockout contract
# ---------------------------------------------------------------------------


class TestAccountLockout:
    def test_five_consecutive_failures_lock_the_account(self, api_client, test_user) -> None:
        for _ in range(4):
            response = _fail_login(api_client, test_user.email)
            assert response.status_code == 401
            assert response.data["error"]["code"] == "invalid_credentials"
        fifth = _fail_login(api_client, test_user.email)
        assert fifth.status_code == 401
        assert fifth.data["error"]["code"] == "account_locked"
        assert re.search(r"\d+\s+minute", fifth.data["error"]["message"])

    def test_a_locked_account_refuses_even_the_correct_password(self, api_client, test_user):
        for _ in range(5):
            _fail_login(api_client, test_user.email)
        response = _ok_login(api_client, test_user.email, _OLD_PW)
        assert response.status_code == 401
        assert response.data["error"]["code"] == "account_locked"

    def test_a_success_resets_the_window(self, api_client, test_user) -> None:
        for _ in range(4):
            _fail_login(api_client, test_user.email)
        assert _ok_login(api_client, test_user.email, _OLD_PW).status_code == 200
        for _ in range(4):
            assert _fail_login(api_client, test_user.email).data["error"]["code"] == (
                "invalid_credentials"
            )

    def test_the_lock_expires_into_a_fresh_window(self, api_client, test_user) -> None:
        for _ in range(5):
            _fail_login(api_client, test_user.email)
        from django.utils import timezone as tz

        AppUser.objects.filter(id=test_user.id).update(locked_until=tz.now() - timedelta(minutes=1))
        response = _ok_login(api_client, test_user.email, _OLD_PW)
        assert response.status_code == status.HTTP_200_OK
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0
        assert test_user.locked_until is None

    def test_the_lock_emits_the_audit_row(self, api_client, test_user) -> None:
        for _ in range(5):
            _fail_login(api_client, test_user.email)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log "
                "WHERE action = 'ACCOUNT_LOCKED' AND entity_table = 'app_user' "
                "AND entity_id = %s",
                [str(test_user.id)],
            )
            assert cursor.fetchone()[0] == 1


# ---------------------------------------------------------------------------
# 3. the email-verification contract
# ---------------------------------------------------------------------------


class TestEmailVerification:
    def test_register_mints_the_verification_email(self, api_client) -> None:
        email = f"verify-{uuid.uuid4().hex[:8]}@example.com"
        response = api_client.post(
            "/api/v1/auth/register/",
            {"email": email, "password": _NEW_PW, "full_name": "Verify Me"},
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED
        token = _token_from_outbox(email)
        assert re.fullmatch(r"[A-Za-z0-9_\-]{32,}", token)

    def test_confirm_sets_the_verified_flag(self, api_client) -> None:
        email = f"verify-{uuid.uuid4().hex[:8]}@example.com"
        api_client.post(
            "/api/v1/auth/register/",
            {"email": email, "password": _NEW_PW, "full_name": "Verify Me"},
            format="json",
        )
        token = _token_from_outbox(email)
        response = api_client.post(VERIFY_CONFIRM, {"token": token}, format="json")
        assert response.status_code == status.HTTP_200_OK
        user = AppUser.objects.get(email=email)
        assert user.email_verified_at is not None
        ok = _ok_login(api_client, email, _NEW_PW)
        assert ok.data["user"]["email_verified"] is True

    def test_confirm_refuses_a_replay(self, api_client) -> None:
        email = f"verify-{uuid.uuid4().hex[:8]}@example.com"
        api_client.post(
            "/api/v1/auth/register/",
            {"email": email, "password": _NEW_PW, "full_name": "Verify Me"},
            format="json",
        )
        token = _token_from_outbox(email)
        assert api_client.post(VERIFY_CONFIRM, {"token": token}, format="json").status_code == 200
        replay = api_client.post(VERIFY_CONFIRM, {"token": token}, format="json")
        assert replay.status_code == status.HTTP_400_BAD_REQUEST

    def test_the_flag_lifecycle_rides_the_verify_journey(self, api_client) -> None:
        """P197 in-step re-aim (the verified-email gates): the
        ``email_verified: false`` surface moved — an unverified account
        has NO /me session to read (the state-blind login gate refuses
        it), so the flag's honest lifecycle is the MODEL row pre-verify
        + the verified /me read AFTER the confirm (the register→verify→
        login journey the register page now walks)."""
        from apps.core.models import AppUser

        email = f"flag-{uuid.uuid4().hex[:8]}@example.com"
        api_client.post(
            "/api/v1/auth/register/",
            {"email": email, "password": _NEW_PW, "full_name": "Flag Journey"},
            format="json",
        )
        row = AppUser.objects.get(email=email)
        assert row.email_verified_at is None, (
            "the fresh account row reads unverified (the flag's honest "
            "pre-verify state — the MODEL row, never a session surface)"
        )
        token = _token_from_outbox(email)
        assert (
            api_client.post(VERIFY_CONFIRM, {"token": token}, format="json").status_code
            == 200
        )
        ok = _ok_login(api_client, email, _NEW_PW)
        assert ok.status_code == 200, ok.data
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {ok.data['tokens']['access']}"
        )
        me = api_client.get("/api/v1/auth/me/")
        assert me.data["email_verified"] is True

    def test_resend_for_a_verified_user_stays_silent(self, api_client, test_user) -> None:
        from django.core.mail import outbox
        from django.utils import timezone as tz

        AppUser.objects.filter(id=test_user.id).update(email_verified_at=tz.now())
        before = len(outbox)
        response = api_client.post(VERIFY, {"email": test_user.email}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert len(outbox) == before

    def test_confirm_emits_the_audit_row(self, api_client) -> None:
        email = f"verify-{uuid.uuid4().hex[:8]}@example.com"
        api_client.post(
            "/api/v1/auth/register/",
            {"email": email, "password": _NEW_PW, "full_name": "Verify Me"},
            format="json",
        )
        token = _token_from_outbox(email)
        api_client.post(VERIFY_CONFIRM, {"token": token}, format="json")
        user = AppUser.objects.get(email=email)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log "
                "WHERE action = 'EMAIL_VERIFIED' AND entity_table = 'app_user' "
                "AND entity_id = %s",
                [str(user.id)],
            )
            assert cursor.fetchone()[0] == 1


# ---------------------------------------------------------------------------
# 4. the rate-limit keying fix
# ---------------------------------------------------------------------------


class TestRateLimitKeying:
    def test_default_keying_ignores_the_forwarded_header(self) -> None:
        from django.conf import settings as dj_settings
        from django_ratelimit.core import _get_ip

        assert getattr(dj_settings, "RATELIMIT_IP_META_KEY", None) is None
        request = RequestFactory().post(
            "/x", HTTP_X_FORWARDED_FOR="9.9.9.9", REMOTE_ADDR="127.0.0.1"
        )
        assert _get_ip(request) == "127.0.0.1"

    def test_the_trusted_proxy_resolver_takes_the_rightmost_entry(self) -> None:
        from django.test import override_settings

        from common.ratelimit import client_ip_from_trusted_proxy

        # P130/audit-2 M-04: the rightmost entry is taken only when the
        # request ARRIVES from the trusted proxy — REMOTE_ADDR gates the
        # chain (the spoofed-chain rows live in the P130 suite).
        with override_settings(TRUSTED_PROXIES=["127.0.0.1"]):
            spoofed = RequestFactory().post(
                "/x", HTTP_X_FORWARDED_FOR="9.9.9.9, 1.2.3.4", REMOTE_ADDR="127.0.0.1"
            )
            assert client_ip_from_trusted_proxy(spoofed) == "1.2.3.4"
            single = RequestFactory().post(
                "/x", HTTP_X_FORWARDED_FOR="1.2.3.4", REMOTE_ADDR="127.0.0.1"
            )
            assert client_ip_from_trusted_proxy(single) == "1.2.3.4"
            none = RequestFactory().post("/x", REMOTE_ADDR="127.0.0.1")
            assert client_ip_from_trusted_proxy(none) == "127.0.0.1"


# ---------------------------------------------------------------------------
# 5. the schema shape (v1.2.10)
# ---------------------------------------------------------------------------


class TestSchemaV1210:
    def test_app_user_gains_the_three_columns(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema='core' AND table_name='app_user' "
                "AND column_name IN "
                "('failed_login_attempts','locked_until','email_verified_at')"
            )
            assert cursor.fetchone()[0] == 3

    def test_the_two_token_tables_exist_with_their_live_indexes(self) -> None:
        with connection.cursor() as cursor:
            for table in ("password_reset_token", "email_verification_token"):
                cursor.execute(
                    "SELECT count(*) FROM pg_tables WHERE schemaname='core' AND tablename=%s",
                    [table],
                )
                assert cursor.fetchone()[0] == 1
            cursor.execute(
                "SELECT count(*) FROM pg_indexes WHERE schemaname='core' "
                "AND indexname IN "
                "('uq_password_reset_live','uq_email_verification_live')"
            )
            assert cursor.fetchone()[0] == 2

    def test_the_audit_vocabulary_admits_the_three_new_actions(self) -> None:
        user = AppUser.objects.create(
            id=uuid.uuid4(), email="vocab-probe@example.com", full_name="Probe"
        )
        with connection.cursor() as cursor:
            for action in ("PASSWORD_RESET", "EMAIL_VERIFIED", "ACCOUNT_LOCKED"):
                cursor.execute(
                    "SELECT audit.append_event(%s, %s, 'core', 'app_user', %s, "
                    "NULL, NULL, NULL, NULL, NULL, NULL)",
                    [str(user.id), action, str(user.id)],
                )
                assert cursor.fetchone()[0] > 0

    def test_append_event_refuses_a_non_vocabulary_action(self) -> None:
        from django.db.utils import ProgrammingError

        user = AppUser.objects.create(
            id=uuid.uuid4(), email="vocab-refuse@example.com", full_name="Probe"
        )
        # Django wraps the SQL RAISE (ERRCODE 42501) as ProgrammingError;
        # the message carries the auth-shape vocabulary contract
        with (
            connection.cursor() as cursor,
            pytest.raises(ProgrammingError, match="auth-shape vocabulary"),
        ):
            cursor.execute(
                "SELECT audit.append_event(%s, 'HACK', 'core', 'app_user', %s)",
                [str(user.id), str(user.id)],
            )
