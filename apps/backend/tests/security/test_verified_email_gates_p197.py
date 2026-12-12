"""P197 — the verified-email gates at the mint sites (Leg C: the
register→login chain oracle's full closure, forward-registered by P196
§3 — "the register→login chain oracle closes only here").

The P196 residual this module kills: register (the calm, enumeration-
blind 201) → login with the chosen password — a FRESH address logged
in (the account was just minted), a TAKEN one 401'd: free-vs-taken
distinguishable through the login ceremony, bounded only by the
5/hour/IP register limit + the account-creation trail.

The closure (docs/REMEDIATION_PLAN_2026-12-12_P197.md §1):

- **the login gate is STATE-BLIND** (the M-04/P142 doctrine, not a
  typed refusal — a typed ``email_verification_required`` would
  RE-OPEN the oracle: the attacker distinguishes the fresh account
  from the taken one by WHICH refusal they get). An unverified
  account with a CORRECT password answers the SAME generic 401
  ``invalid_credentials`` as a wrong password, byte-identical, and
  the lockout counter stays untouched (the password was right);
- **the calm re-mint** — the refusal's side effect is the P101
  verification email re-minted calmly (best-effort, never blocking;
  the latest-token age guard ≥ 15 min keeps a login flood from
  becoming an email flood). The EMAIL channel is the legitimate
  user's path — and it is the one channel the attacker cannot read
  without being the verified owner;
- **the ladder placement** — AFTER the breach screen (the P141/P143
  corpus-hit journey is preserved: the trio fires mid-first-login,
  the flag sets, the NEXT login answers ``password_reset_required``
  at the P141 gate which precedes the verified gate);
- **the refresh re-check** — typed ``email_verification_required``,
  the presented token NOT blacklisted (the M-05 blacklist is the
  retire-password doctrine; an unverified token is PREMATURE, not
  compromised — after the verify confirm the same token rotates
  again). The pre-wave refresh lineage (every pre-P196 register
  minted a full pair with ``email_verified: false``) dies here;
- **the webauthn finishes** — the login/passwordless finish mints a
  session; the same state-blind refusal fires after the assertion
  proof (the M-04 begin's state-blind set already covers the
  challenge mint — no begin change);
- **the register copy** — the calm 201's message names the verify
  step (the honest post-register journey: check the email, follow
  the link, sign in).

The rows: the state-blind pair · the re-mint + the guard · the
counter · the P141/P143 ordering · the verified control · the
refresh re-check · the register copy.
"""

from __future__ import annotations

import hashlib
import uuid

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework import status

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
REGISTER = "/api/v1/auth/register/"
REFRESH = "/api/v1/auth/refresh/"
ME = "/api/v1/auth/me/"

PW = "p197-verified-gate-pass-1"


def _user(email: str, *, verified: bool = False) -> object:
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P197 {email}",
        is_active=True,
        email_verified_at=timezone.now() if verified else None,
    )
    user.set_password(PW)
    user.save()
    return user


def _register(client, email: str, password: str = PW) -> object:
    return client.post(
        REGISTER,
        {"email": email, "password": password, "full_name": "P197 Register"},
        format="json",
    )


class TestTheStateBlindLoginGate:
    def test_an_unverified_correct_password_answers_the_generic_401(
        self, api_client
    ) -> None:
        """The gate: a CORRECT password on an unverified account answers
        the SAME generic invalid_credentials as a wrong password —
        never a typed differential (RED at base: the login mints)."""
        user = _user("unverified@example.com")
        response = api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
            f"the unverified login must refuse — got {response.status_code}"
        )
        body = response.json()
        assert body["error"]["code"] == "invalid_credentials"
        assert body["error"]["message"] == "Invalid email or password."

    def test_the_chain_oracle_is_dead_the_pair_is_byte_identical(
        self, api_client
    ) -> None:
        """The P196-documented residual closes HERE: register (calm) →
        login — the fresh-account refusal and the wrong-password
        refusal are byte-identical (no free-vs-taken differential in
        the response)."""
        fresh = f"chain-{uuid.uuid4().hex[:8]}@example.com"
        taken = f"taken-{uuid.uuid4().hex[:8]}@example.com"
        taken_user = _user(taken)  # the account exists with its own password

        # the chain on the FRESH address: register (calm 201) → login
        registered = _register(api_client, fresh)
        assert registered.status_code == status.HTTP_201_CREATED
        fresh_login = api_client.post(
            LOGIN, {"email": fresh, "password": PW}, format="json"
        )
        # the chain on the TAKEN address: register (the silent calm
        # no-op — nothing was minted) → login with the same wrong password
        calm_noop = _register(api_client, taken_user.email)
        assert calm_noop.status_code == status.HTTP_201_CREATED
        taken_login = api_client.post(
            LOGIN, {"email": taken_user.email, "password": PW}, format="json"
        )

        assert fresh_login.status_code == taken_login.status_code == 401
        assert fresh_login.json() == taken_login.json(), (
            "the register→login chain oracle is dead — the two refusals "
            "are byte-identical"
        )

    def test_a_verified_user_logs_in_unchanged(self, api_client) -> None:
        """The control: the gate never touches a verified account (the
        P194 browser envelope shape stands)."""
        user = _user("verified@example.com", verified=True)
        response = api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "tokens" in response.data

    def test_the_lockout_counter_stays_untouched(self, api_client) -> None:
        """The password was RIGHT — the refusal is not a password
        failure; the counter must not accumulate (a fleet of unverified
        probes never locks the account)."""
        user = _user("counter@example.com")
        for _ in range(3):
            api_client.post(
                LOGIN, {"email": user.email, "password": PW}, format="json"
            )
        user.refresh_from_db()
        assert user.failed_login_attempts == 0, (
            "the unverified refusal never charges the lockout counter"
        )


class TestTheCalmRemint:
    def test_the_refusal_re_mints_the_verification_email_calmly(
        self, api_client
    ) -> None:
        """The legitimate user's path: the login attempt re-sends the
        verification email (the P101 always-calm machinery, best-effort,
        never blocking — the inbox is the channel)."""
        from apps.core.models import EmailOutbox

        user = _user("remint@example.com")
        mail.outbox.clear()
        api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_VERIFICATION_EMAIL,
            recipient_email="remint@example.com",
        ).first()
        assert row is not None, "the unverified login re-minted the email"
        assert len(mail.outbox) == 1

    def test_the_guard_bounds_the_re_mint(self, api_client) -> None:
        """A login flood must not become an email flood: within the
        15-minute guard window a second attempt does NOT re-mint (the
        single-live-token rotation makes the flood one live token
        anyway — the guard saves the mailbox)."""
        user = _user("guard@example.com")
        mail.outbox.clear()
        api_client.post(LOGIN, {"email": user.email, "password": PW}, format="json")
        assert len(mail.outbox) == 1
        api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        assert len(mail.outbox) == 1, (
            "the guard: no re-mint within 15 minutes of the last mint"
        )


class TestTheP141P143Ordering:
    def test_the_forced_reset_gate_precedes_the_verified_gate(
        self, api_client
    ) -> None:
        """The P141 doctrine survives: a flagged user's NEXT login
        answers password_reset_required (the P141 gate fires at the
        ladder's position 4, BEFORE the verified gate) — the
        forced-reset ceremony keeps its exact shape."""
        user = _user("flagged@example.com")
        user.password_reset_required_at = timezone.now()
        user.save()
        response = api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        body = response.json()
        assert body["error"]["code"] == "password_reset_required", (
            "the P141 gate precedes the verified gate — the corpus "
            "journey's shape is unchanged"
        )

    def test_the_breach_trio_fires_before_the_refusal(
        self, api_client, settings, tmp_path
    ) -> None:
        """The P143 sequencing: a fresh corpus hit's FIRST login
        completes the breach trio (the flag sets, the alert queues)
        BEFORE the verified gate refuses — the corpus-hit journey is
        unchanged; the NEXT login answers password_reset_required."""
        from apps.core.models import AppUser, EmailOutbox

        user = _user("breached@example.com")
        digest = hashlib.sha256(
            "breached@example.com".strip().lower().encode()
        ).hexdigest()
        corpus = tmp_path / "corpus.txt"
        corpus.write_text(digest + "\n")
        settings.BREACH_EMAIL_CORPUS_FILE = str(corpus)

        response = api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        # the refusal fired (the gate) — but the trio fired FIRST
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["error"]["code"] == "invalid_credentials"
        flagged = AppUser.objects.get(pk=user.pk)
        assert flagged.password_reset_required_at is not None, (
            "the breach trio fired mid-first-login (the P141/P143 "
            "doctrine) — the flag set BEFORE the verified gate refused"
        )
        alert = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_BREACH_ALERT,
            recipient_email="breached@example.com",
        ).first()
        assert alert is not None, "the breach alert queued through the outbox"
        # the NEXT login: the P141 gate answers first
        response2 = api_client.post(
            LOGIN, {"email": user.email, "password": PW}, format="json"
        )
        assert response2.json()["error"]["code"] == "password_reset_required"


class TestTheRefreshRecheck:
    def _refresh_token_for(self, user) -> str:
        from rest_framework_simplejwt.tokens import RefreshToken

        return str(RefreshToken.for_user(user))

    def test_an_unverified_refresh_answers_typed_and_never_blacklists(
        self, api_client
    ) -> None:
        """The M-05 mirror WITHOUT the blacklist: an unverified user's
        refresh answers the typed 401 email_verification_required —
        the token is PREMATURE, not compromised (after the verify
        confirm the SAME token rotates again)."""
        user = _user("refresh@example.com")
        token = self._refresh_token_for(user)
        response = api_client.post(
            REFRESH,
            {"refresh": token},
            format="json",
            HTTP_X_LEDGERSG_API_CLIENT="v1",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
            f"the unverified refresh must refuse — got {response.status_code}"
        )
        body = response.json()
        assert body["error"]["code"] == "email_verification_required"
        # the token is NOT blacklisted: verify the address, then the
        # SAME token rotates
        user.email_verified_at = timezone.now()
        user.save()
        response2 = api_client.post(
            REFRESH,
            {"refresh": token},
            format="json",
            HTTP_X_LEDGERSG_API_CLIENT="v1",
        )
        assert response2.status_code == status.HTTP_200_OK, (
            "after the verify confirm the SAME refresh token rotates — "
            "the premature token was never revoked"
        )

    def test_a_verified_refresh_rotates_unchanged(self, api_client) -> None:
        """The control: the re-check never touches a verified user's
        rotation (the P194 header-gated split stands)."""
        user = _user("verified-refresh@example.com", verified=True)
        token = self._refresh_token_for(user)
        response = api_client.post(
            REFRESH,
            {"refresh": token},
            format="json",
            HTTP_X_LEDGERSG_API_CLIENT="v1",
        )
        assert response.status_code == status.HTTP_200_OK


class TestTheRegisterCopy:
    def test_the_calm_body_names_the_verify_step(self, api_client) -> None:
        """The honest post-register journey: the 201's message tells
        the registrant to verify the emailed link before signing in
        (the register page's own copy mirrors it)."""
        fresh = f"copy-{uuid.uuid4().hex[:8]}@example.com"
        response = _register(api_client, fresh)
        assert response.status_code == status.HTTP_201_CREATED
        message = response.data.get("message", "")
        assert "verify" in message.lower(), (
            f"the calm body names the verify step — got {message!r}"
        )
        assert "tokens" not in response.data, "register never mints (P196)"
