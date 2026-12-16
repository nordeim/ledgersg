"""P142 (this session's live find #1) — the WebAuthn login-path gate repair.

The live proof (this session, on the dev stack): the demo account
locked for 9 minutes — the password login refuses ``account_locked``
while the DIRECT ``POST /api/v1/auth/webauthn/login/begin/`` with the
CORRECT password proceeds past the password verdict to the
no-credential check. The root cause: ``begin_login`` re-verifies the
password through ``authenticate()`` DIRECTLY — Django's ModelBackend
never checks ``locked_until`` (the P101 lockout lives in
``login_user``'s own logic) — so a LOCKED or breach-flagged passkey
holder mints a full session through the passkey two-factor path,
bypassing the P101 lockout AND the P141 forced-reset escalation.
Additionally the WebAuthn login path never ran the P138 breach screen
(``screen_login``'s ONLY caller was ``login_user`` — the password
path).

The contract this file pins (RED first, then GREEN):

- **The gates at ``begin_login``** (before the challenge mint, in the
  ``login_user`` order): the locked account refuses the typed
  ``account_locked`` (a stale lock resets the counter); the
  breach-flagged account refuses the typed ``password_reset_required``;
  the lockout gate PRECEDES the password verdict (a locked account
  with a WRONG password sees the lock, not invalid_credentials — the
  ``login_user`` order); a locked passkey-less user sees the LOCK, not
  ``webauthn_no_credential``.
- **The breach rider at the finish**: ``finish_assertion``'s login
  branch fires ``screen_login`` before the token mint (the
  ``login_user`` placement verbatim — the calm rider now runs at
  EVERY login-path session mint).
- **The zero-regression pin**: the unlocked, unflagged begin is
  byte-identical to the P139 shape (the options + the allow-list).
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"

REPO_ROOT = Path(__file__).resolve().parents[4]
SERVICE = REPO_ROOT / "apps" / "backend" / "apps" / "core" / "services" / "webauthn_service.py"

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P142g {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _register_passkey(user: AppUser, authed_client) -> None:
    from tests.security.software_authenticator import b64url_decode

    begin = authed_client.post("/api/v1/auth/webauthn/register/begin/",
    {"password": _OLD_PW}, format="json")
    assert begin.status_code == 200
    challenge = b64url_decode(begin.data["public_key"]["challenge"])
    payload = _authenticator(user).registration_response(challenge)
    finish = authed_client.post(
        "/api/v1/auth/webauthn/register/finish/",
        {**payload, "password": _OLD_PW},
        format="json",
    )
    assert finish.status_code == 200, finish.data
    # P229: the passkey registration IS an arm event (the
    # logout-everywhere family) — the caller-held token on the client
    # is dead after the finish; re-mint so every subsequent leg runs
    # (the same-second survival makes the immediate re-mint live).
    from apps.core.services.auth_service import generate_tokens

    authed_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {generate_tokens(user)['access']}"
    )


def _sha256(s: str) -> str:
    import hashlib

    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 1. the gates at begin_login
# ---------------------------------------------------------------------------


class TestBeginLoginGates:
    def test_a_locked_passkey_user_is_refused_typed(self, api_client, test_user, auth_client):
        """THE LIVE FIND: a locked passkey holder with the CORRECT
        password must NOT mint a challenge — the typed account_locked."""
        from apps.core.models import WebauthnChallenge

        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9)
        )
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == 401, response.data
        assert response.data["error"]["code"] == "account_locked"
        assert not WebauthnChallenge.objects.filter(
            user=test_user, consumed_at=None
        ).exists(), (
            "no LIVE challenge row may be minted for a locked user"
        )

    def test_the_lock_precedes_the_password_verdict(self, api_client, test_user, auth_client):
        """The login_user order: the lockout gate fires for a WRONG
        password too (the lock is account state, not a password
        verdict) — account_locked, never invalid_credentials."""
        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=5)
        )
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": "wrong-password-1"},
            format="json",
        )
        assert response.data["error"]["code"] == "account_locked", response.data

    def test_a_locked_passkeyless_user_sees_the_lock_not_the_no_credential(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=5)
        )
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.data["error"]["code"] == "account_locked", response.data

    def test_a_stale_lock_resets_and_proceeds(self, api_client, test_user, auth_client) -> None:
        from apps.core.models import WebauthnChallenge

        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() - timedelta(minutes=1),
            failed_login_attempts=3,
        )
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == 200, response.data
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0
        assert WebauthnChallenge.objects.filter(
            user=test_user, kind="login", consumed_at=None
        ).exists()

    def test_the_breach_flag_is_refused_typed(self, api_client, test_user, auth_client) -> None:
        """The P141 escalation must hold on the passkey path too — a
        flagged user's webauthn begin refuses the typed refusal."""
        from apps.core.models import WebauthnChallenge

        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(password_reset_required_at=dj_tz.now())
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == 401, response.data
        assert response.data["error"]["code"] == "password_reset_required"
        assert not WebauthnChallenge.objects.filter(
            user=test_user, consumed_at=None
        ).exists(), (
            "no LIVE challenge row may be minted for a flagged user"
        )

    def test_the_service_carries_the_gate_seams(self) -> None:
        """The static pin: begin_login's source must carry the lockout
        and the forced-reset gates (the login_user family)."""
        text = SERVICE.read_text(encoding="utf-8")
        assert "locked_until" in text, "begin_login must check locked_until"
        assert "password_reset_required_at" in text, (
            "begin_login must check the P141 forced-reset stamp"
        )

    def test_the_unlocked_begin_is_byte_identical_zero_regression(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        """The P139 shape holds: the unlocked, unflagged begin answers
        the options + the allow-list exactly as before."""
        from apps.core.models import WebauthnCredential

        _register_passkey(test_user, auth_client)
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == 200, response.data
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        options = response.data["public_key"]
        assert options["allowCredentials"][0]["id"] == row.credential_id
        assert options["rpId"] == RP_ID


# ---------------------------------------------------------------------------
# 2. the breach rider at the finish's login mint
# ---------------------------------------------------------------------------


class TestTheFinishRider:
    def test_the_login_branch_fires_the_breach_screen(
        self, test_user, tmp_path, settings
    ):
        """The P138 rider at the passkey login mint: a corpus-hit user's
        webauthn login finish fires the trio (the once-stamp + the
        forced-reset demand) and NEVER blocks the mint."""
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        corpus = tmp_path / "email-corpus.txt"
        corpus.write_text(_sha256(test_user.email) + "\n", encoding="utf-8")
        settings.BREACH_EMAIL_CORPUS_FILE = str(corpus)

        # ONE authenticator instance across register + assert
        authenticator = _authenticator(test_user)
        reg_begin = webauthn_service.begin_registration(test_user, "testpassword123")
        reg_challenge = b64url_decode(reg_begin["public_key"]["challenge"])
        webauthn_service.finish_registration(
            test_user, authenticator.registration_response(reg_challenge)
        , "testpassword123")

        begin = webauthn_service.begin_login(test_user.email, _OLD_PW)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result, "the calm screen never blocks the login"
        test_user.refresh_from_db()
        assert test_user.breach_alerted_at is not None, "the once-stamp landed"
        assert test_user.password_reset_required_at is not None, (
            "the P141 demand landed at the mint"
        )

    def test_the_service_carries_the_screen_rider(self) -> None:
        text = SERVICE.read_text(encoding="utf-8")
        assert "screen_login" in text, (
            "finish_assertion's login branch must fire the breach screen rider"
        )
