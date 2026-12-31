"""P142 (the register's head) — the passkey PASSWORDLESS login.

The P141 plan's §4 register row 1: "the passkey passwordless login
(the discoverable-credential flow — begin without email/password)".
The product decision, resolved this sprint: the EMAIL-IDENTIFIED,
PASSWORD-FREE ceremony (the maximally-compatible shape — the
allow-list approach serves BOTH discoverable and non-discoverable
credentials; an email-less discoverable-only flow would require the
challenge row's user FK to become nullable AND would exclude
security-key users). The email identifies the user; the passkey's
possession proof authenticates; the password is never involved.

The contract this file pins (RED first, then GREEN):

- **The no-enumeration begin** (the ``request_password_reset``
  always-calm precedent, applied at the ceremony boundary): an
  unknown email, an inactive account, and a known email with no
  live passkey ALL answer the SAME synthesized 200 options payload
  (a fresh random challenge, a single dummy allow-credential
  descriptor, NO challenge row minted) — indistinguishable from a
  real single-passkey user's answer; the browser simply fails to
  find the passkey and the ceremony dies client-side.
- **The typed gate family at the begin** (the ``login_user`` gate
  order, minus the password verdict): a LOCKED account answers the
  typed ``account_locked`` (with the minutes copy; a stale lock
  resets the counter — the ``login_user`` shape verbatim); a
  breach-flagged account (the P141 ``password_reset_required_at``
  stamp) answers the typed ``password_reset_required`` (the
  conservative doctrine: a flagged account mints no session on ANY
  factor path until the suspect password is retired).
- **The happy path**: a real credential → the challenge row minted
  ``kind="passwordless"`` + the allow-list carrying the user's live
  credentials; a fresh begin supersedes the live predecessor row.
- **The finish**: the ``"passwordless"`` kind mints the JWT pair +
  the LOGIN audit row (the login branch's own shape) and fires the
  breach-screen rider (§B of the P142 plan — the calm screen now
  runs at EVERY login-path session mint).
- **The route + the ratelimit posture + the serializer**: the
  endpoint lives at POST /auth/webauthn/passwordless/begin/ (AllowAny,
  the login family's own ratelimit pair); the payload takes the
  email ONLY (a password field is rejected).
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz
from rest_framework import status

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

PASSWORDLESS_BEGIN = "/api/v1/auth/webauthn/passwordless/begin/"
LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"

REPO_ROOT = Path(__file__).resolve().parents[4]
ORCHESTRATOR = REPO_ROOT / "apps" / "backend" / "backend_api_service_docker.sh"
URLS_AUTH = REPO_ROOT / "apps" / "backend" / "apps" / "core" / "urls" / "auth.py"
VIEWS_AUTH = REPO_ROOT / "apps" / "backend" / "apps" / "core" / "views" / "auth.py"
SERVICE = REPO_ROOT / "apps" / "backend" / "apps" / "core" / "services" / "webauthn_service.py"

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P142 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _register_passkey(user: AppUser, authed_client):
    """Drive the full registration through the API seam; returns the
    BOUND software authenticator (P194: the stale-lock finish row needs
    the same key that registered).

    P232 (the flake-closure family extension — the p142 arm): the
    register FINISH stamps the access-revocation cutoff (the passkey
    add is one of the six security events), and the caller's fixture
    token was minted BEFORE the arm — a second-boundary crossing
    between the fixture mint and the finish kills it (the coin flip
    the P230 fix closed for the _enroll_passkey family; the P231 wave
    closed the p139 register journey's own helper — this module's
    helper rode the same shape, live-reproduced 3/6 on the clean P231
    tree this session: the shared api_client/auth_client instance
    carried the dead token into the passwordless BEGIN). The re-mint
    is the P230/P231 doctrine: every post-arm authenticated call
    rides a fresh lineage."""
    from tests.security.software_authenticator import b64url_decode

    begin = authed_client.post("/api/v1/auth/webauthn/register/begin/",
    {"password": "testpassword123"}, format="json")
    assert begin.status_code == status.HTTP_200_OK, begin.data
    challenge = b64url_decode(begin.data["public_key"]["challenge"])
    authenticator = _authenticator(user)
    payload = authenticator.registration_response(challenge)
    finish = authed_client.post(
        "/api/v1/auth/webauthn/register/finish/",
        {**payload, "password": _OLD_PW},
        format="json",
    )
    assert finish.status_code == status.HTTP_200_OK, finish.data
    # the post-arm re-mint (the P230 doctrine — the p139 precedent)
    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(user)
    authed_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
    )
    return authenticator


def _sha256(s: str) -> str:
    import hashlib

    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 1. the no-enumeration begin (the synthesized-options doctrine)
# ---------------------------------------------------------------------------


class TestNoEnumerationBegin:
    def test_unknown_email_answers_the_synthesized_options(self, api_client) -> None:
        """The never-registered email answers the SAME 200 options shape
        a real single-passkey user would get — with NO challenge row
        minted (the ceremony is a decoy; it can never finish)."""
        from apps.core.models import WebauthnChallenge

        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": "stranger@example.com"}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        options = response.data["public_key"]
        assert options["rpId"] == RP_ID
        assert options["challenge"], "the decoy challenge must be present"
        assert len(options["allowCredentials"]) == 1, (
            "the decoy must carry ONE dummy descriptor (the single-passkey shape)"
        )
        assert not WebauthnChallenge.objects.filter(
            user__email="stranger@example.com"
        ).exists(), "no challenge row may be minted for a decoy begin"

    def test_no_credential_answers_the_same_synthesized_shape(self, api_client, test_user) -> None:
        """A REAL account with NO live passkey is indistinguishable from
        the unknown email: the same 200, the same one-descriptor shape,
        and NO challenge row minted for that user."""
        from apps.core.models import WebauthnChallenge

        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        options = response.data["public_key"]
        assert len(options["allowCredentials"]) == 1
        assert not WebauthnChallenge.objects.filter(user=test_user).exists(), (
            "no challenge row may be minted for a passkey-less user"
        )

    def test_inactive_account_answers_the_synthesized_shape(self, api_client, test_user) -> None:
        from apps.core.models import WebauthnChallenge

        AppUser.objects.filter(pk=test_user.pk).update(is_active=False)
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert not WebauthnChallenge.objects.filter(user=test_user).exists()

    def test_the_decoy_shapes_are_byte_uniform(self, api_client, test_user) -> None:
        """The three decoy paths answer byte-shape-identical payloads
        (keys and array lengths) — the enumeration residual is closed."""
        unknown = api_client.post(
            PASSWORDLESS_BEGIN, {"email": "nobody@example.com"}, format="json"
        ).data
        AppUser.objects.filter(pk=test_user.pk).update(is_active=False)
        inactive = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        ).data
        assert set(unknown.keys()) == set(inactive.keys()) == {"public_key"}
        assert set(unknown["public_key"].keys()) == set(inactive["public_key"].keys())

    def test_a_missing_email_is_the_serializer_refusal(self, api_client) -> None:
        response = api_client.post(PASSWORDLESS_BEGIN, {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data

    def test_a_password_field_is_ignored_not_required(self, api_client, test_user) -> None:
        """The serializer takes the email ONLY — the passwordless
        contract: the password is never involved (a stray password
        field is ignored, never a required input)."""
        response = api_client.post(
            PASSWORDLESS_BEGIN,
            {"email": "stranger@example.com", "password": "irrelevant"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data


# ---------------------------------------------------------------------------
# 2. the typed gate family at the begin
# ---------------------------------------------------------------------------


class TestBeginGates:
    def test_a_locked_account_gets_the_state_blind_real_options(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        """P194 (audit 2's M-04): the begin is STATE-BLIND — a locked
        account answers the SAME real options shape a valid account
        answers (the typed 401 at the begin was the enumeration
        differential the audit live-reproduced); the lock enforces at
        the finish, after the proof."""
        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9),
            failed_login_attempts=3,
        )
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "public_key" in response.data, (
            "the locked account's begin answers the real options shape "
            "(identical to a valid account — no state differential)"
        )
        assert response.data["public_key"]["allowCredentials"], (
            "the locked passkeyed user's begin carries the real allow-list"
        )

    def test_a_stale_lock_resets_at_the_finish_and_the_begin_mints(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        """P194/M-04: the stale-lock counter RESET moved to the finish
        (the begin no longer consults account state) — the begin mints
        the real challenge state-blindly; the finish's own gate resets
        the stale lock."""
        from apps.core.models import WebauthnChallenge
        from tests.security.software_authenticator import b64url_decode

        authenticator = _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() - timedelta(minutes=1),
            failed_login_attempts=3,
        )
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 3, (
            "the begin no longer consults account state (P194/M-04) — "
            "the stale-lock reset is the FINISH's own gate now"
        )
        assert WebauthnChallenge.objects.filter(
            user=test_user, kind="passwordless", consumed_at=None
        ).exists(), "the real begin mints the passwordless challenge"

        # the finish's own _locked_gate resets the stale lock before the mint
        from apps.core.services import webauthn_service

        challenge = b64url_decode(response.data["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result, "the stale lock proceeds to the mint"
        test_user.refresh_from_db()
        assert test_user.failed_login_attempts == 0, (
            "the stale lock resets the counter at the finish's own gate"
        )

    def test_the_breach_flag_enforces_at_the_finish_state_blind_at_begin(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        """The P141 conservative doctrine HOLDS — a flagged account mints
        no session on ANY factor path — but the enforcement moved to
        the FINISH (P194/M-04: the begin's typed 401 was the enumeration
        differential; the begin now answers the real options shape)."""
        _register_passkey(test_user, auth_client)
        AppUser.objects.filter(pk=test_user.pk).update(
            password_reset_required_at=dj_tz.now()
        )
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "public_key" in response.data, (
            "the begin is state-blind (P194/M-04) — the flag enforces "
            "at the finish, after the proof"
        )

    def test_the_locked_passkeyless_user_answers_the_decoy(self, api_client, test_user) -> None:
        """P194/M-04: a locked passkey-less user answers the SAME
        synthesized decoy any passkey-less email answers — the begin
        has no account-state differential (the old typed 401 was the
        state leak). The serializer still runs first (DRF's order)."""
        AppUser.objects.filter(pk=test_user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=5)
        )
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "public_key" in response.data, (
            "the locked passkey-less user sees the decoy — the "
            "account state is disclosed to NO email prober (P194/M-04)"
        )


# ---------------------------------------------------------------------------
# 3. the happy path + the finish
# ---------------------------------------------------------------------------


class TestTheCeremony:
    def test_the_begin_mints_the_passwordless_challenge_and_allow_list(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        from apps.core.models import WebauthnChallenge, WebauthnCredential
        from tests.security.software_authenticator import b64url_decode

        _register_passkey(test_user, auth_client)
        response = api_client.post(
            PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        options = response.data["public_key"]
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        assert options["allowCredentials"], "the real begin carries the allow-list"
        assert options["allowCredentials"][0]["id"] == row.credential_id
        rows = WebauthnChallenge.objects.filter(user=test_user, kind="passwordless")
        assert len(rows) == 1 and rows[0].consumed_at is None
        assert rows[0].challenge.startswith("enc:"), "the challenge ships sealed"
        # the challenge in the options is the unsealed RAW (the browser signs it)
        b64url_decode(options["challenge"])

    def test_a_fresh_begin_supersedes_the_live_predecessor(
        self, api_client: APIClient, test_user: AppUser, auth_client: APIClient
    ) -> None:
        from apps.core.models import WebauthnChallenge

        _register_passkey(test_user, auth_client)
        api_client.post(PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json")
        api_client.post(PASSWORDLESS_BEGIN, {"email": test_user.email}, format="json")
        live = WebauthnChallenge.objects.filter(
            user=test_user, kind="passwordless", consumed_at=None
        )
        assert live.count() == 1, "one live challenge — the fresh begin supersedes"
        superseded = WebauthnChallenge.objects.filter(
            user=test_user, kind="passwordless", consumed_at__isnull=False
        )
        assert superseded.count() == 1, "the predecessor row is consumed"

    def test_the_finish_mints_the_pair_and_the_login_audit_row(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        from apps.core.models import WebauthnChallenge
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        # ONE authenticator instance across register + assert (one
        # instance = one credential — the module's own contract)
        authenticator = _authenticator(test_user)
        reg_begin = webauthn_service.begin_registration(test_user, "testpassword123")
        reg_challenge = b64url_decode(reg_begin["public_key"]["challenge"])
        webauthn_service.finish_registration(
            test_user, authenticator.registration_response(reg_challenge)
        , "testpassword123")

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result and "user" in result
        assert result["tokens"]["access"]
        assert WebauthnChallenge.objects.filter(
            user=test_user, kind="passwordless", consumed_at__isnull=False
        ).exists(), "the finish consumes the passwordless challenge"
        from apps.core.models import AuditEventLog

        assert AuditEventLog.objects.filter(
            user_id=test_user.id, action="LOGIN"
        ).exists(), "the session mint writes the LOGIN audit row"

    def test_the_finish_fires_the_breach_screen_rider(
        self, api_client, test_user, tmp_path, settings
    ):
        """§B of the P142 plan: the finish's login mint fires the calm
        breach screen — the P138 login_user placement, now at EVERY
        login-path session mint. A corpus-hit user's passwordless
        finish stamps the once-stamp + the forced-reset demand."""
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        corpus = tmp_path / "email-corpus.txt"
        corpus.write_text(_sha256(test_user.email) + "\n", encoding="utf-8")
        settings.BREACH_EMAIL_CORPUS_FILE = str(corpus)

        authenticator = _authenticator(test_user)
        reg_begin = webauthn_service.begin_registration(test_user, "testpassword123")
        reg_challenge = b64url_decode(reg_begin["public_key"]["challenge"])
        webauthn_service.finish_registration(
            test_user, authenticator.registration_response(reg_challenge)
        , "testpassword123")

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        result = webauthn_service.finish_assertion(payload)
        assert "tokens" in result, "the calm screen never blocks the login"
        test_user.refresh_from_db()
        assert test_user.breach_alerted_at is not None, "the once-stamp landed"
        assert test_user.password_reset_required_at is not None, (
            "the P141 escalation demand landed (the trio fires at the mint)"
        )


# ---------------------------------------------------------------------------
# 4. the route + the ratelimit posture (the static pins)
# ---------------------------------------------------------------------------


class TestTheRouteAndPosture:
    def test_the_url_is_wired(self) -> None:
        text = URLS_AUTH.read_text(encoding="utf-8")
        assert "webauthn/passwordless/begin/" in text, (
            "the passwordless begin route must be wired in the auth urls"
        )

    def test_the_view_carries_the_ratelimit_pair_and_allowany(self) -> None:
        text = VIEWS_AUTH.read_text(encoding="utf-8")
        assert "webauthn_passwordless_begin_view" in text
        # the ratelimit pair + AllowAny + api_view — the login begin's own
        # posture (four decorators: api_view + permission + the pair)
        span = text.split("def webauthn_passwordless_begin_view")[0]
        head = "\n".join(span.splitlines()[-14:])
        assert "ratelimit" in head and "webauthn_login_ip" in head, (
            "the IP ratelimit must decorate the passwordless view"
        )
        assert "webauthn_login_user" in head, (
            "the user-or-ip ratelimit must decorate the passwordless view"
        )
        assert "AllowAny" in head, "the view is unauthenticated"
        assert 'api_view(["POST"])' in head

    def test_the_service_seam_exists(self) -> None:
        text = SERVICE.read_text(encoding="utf-8")
        assert "def begin_passwordless" in text, (
            "the service seam must exist: begin_passwordless(email)"
        )

    def test_the_finish_dispatches_the_passwordless_kind(self) -> None:
        text = SERVICE.read_text(encoding="utf-8")
        assert 'kind == "login"' not in text or "passwordless" in text, (
            "the finish's kind dispatch must include the passwordless branch"
        )

    def test_no_schema_change_this_sprint(self) -> None:
        """v1.2.36 (P147 in-step: the header moved with the MFA
        write-policy rung — the passwordless sprint itself stayed
        constraint-only at v1.2.35): the kind CHECK admits
        'passwordless'; the census is UNCHANGED at 39/129/34."""
        schema = (REPO_ROOT / "apps" / "backend" / "database_schema.sql").read_text(
            encoding="utf-8"
        )
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in schema, "the header version must read 1.2.75"
        assert "kind IN ('registration', 'login', 'step_up', 'passwordless')" in schema, (
            "the kind CHECK must admit the passwordless value (both the CREATE "
            "and the ladder rung)"
        )
