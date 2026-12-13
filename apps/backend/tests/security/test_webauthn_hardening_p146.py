"""P146 / Leg C — the WebAuthn hardening triplet (audit report _3's
F-08 + F-09 + F-10).

F-08 (the deferred audit 1's L-02): the challenge lookup does not
filter by kind — ``_live_challenge`` (``webauthn_service.py:144-150``)
returns the freshest row of ANY kind, ``_mint_challenge``
(``:131-133``) supersedes every live row of any kind, and the shared
finish branches on whatever kind the row carries. A ``passwordless``
begin kills an in-flight ``login``/``step_up`` ceremony (cross-kind
DoS); a challenge minted under one ceremony's gates can be finished
under another's endpoint.

F-09 (new): ``finish_assertion`` never re-checks account state — the
``_locked_gate``/``_reset_gate`` pair runs only at the begins
(``:308-390``); a challenge minted inside its 120-second TTL BEFORE the
account locks (or breach-flags) can still be finished into a full JWT
pair.

F-10 (new): the assertion finish + both registration views carry no
``@ratelimit`` (``views/auth.py:944-946``, ``:790-799``, ``:812-814``)
while every begin has a budget.
"""

from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser
from apps.core.services import webauthn_service

WEBAUTHN_SERVICE = Path(webauthn_service.__file__)
VIEWS_AUTH = Path("apps/core/views/auth.py")
RATELIMITS = Path("config/ratelimits.py")
SETTINGS = Path("config/settings/base.py")

RP_ID = "localhost"
ORIGIN = "http://localhost:3000"
PW = "p146-webauthn-fixture-pass"
ASSERTION_KINDS = ("login", "passwordless", "step_up")


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P146 {email}", is_active=True
    )
    user.set_password(PW)
    user.save()
    return user


def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _registered(user: AppUser):
    """One authenticator across register + assert (the module's own
    contract) — returns (authenticator, challenge-raw-decoder)."""
    from tests.security.software_authenticator import b64url_decode

    authenticator = _authenticator(user)
    reg_begin = webauthn_service.begin_registration(user, PW)
    reg_challenge = b64url_decode(reg_begin["public_key"]["challenge"])
    webauthn_service.finish_registration(
        user, authenticator.registration_response(reg_challenge)
    , PW)
    return authenticator, b64url_decode


# ---------------------------------------------------------------------------
# 1. the kind filter (F-08)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestChallengeKindIsolationP146:
    def test_a_registration_challenge_is_not_consumable_by_the_assertion_finish(self) -> None:
        """A registration challenge is invisible to the assertion
        ceremony's live lookup — the typed mismatch refusal (today the
        assertion finish happily consumes a registration challenge)."""
        from common.exceptions import ValidationError

        user = _user("p146-kind-reg@t.sg")
        webauthn_service._mint_challenge(user, "registration")
        with pytest.raises(ValidationError) as err:
            webauthn_service._live_challenge(user, ASSERTION_KINDS)
        assert err.value.code == "webauthn_challenge_mismatch", (
            "the wrong-kind live row is the typed mismatch, never a "
            "consumable challenge (audit report _3's F-08)"
        )

    def test_a_passwordless_begin_does_not_kill_a_login_ceremony(self) -> None:
        """The supersede is kind-scoped: minting a passwordless
        challenge leaves the in-flight login challenge live (today the
        supersede kills it — the cross-kind DoS)."""
        user = _user("p146-kind-dos@t.sg")
        webauthn_service._mint_challenge(user, "login")
        webauthn_service._mint_challenge(user, "passwordless")
        row = webauthn_service._live_challenge(user, "login")
        assert row.kind == "login", (
            "the login ceremony's challenge survives an unrelated "
            "passwordless begin (audit report _3's F-08: the cross-kind "
            "supersede was the DoS)"
        )

    def test_the_kind_predicate_source_gate(self) -> None:
        """The static gate: the live lookup carries the kind predicate
        and the supersede is kind-scoped — structurally, not by
        convention."""
        source = WEBAUTHN_SERVICE.read_text(encoding="utf-8")
        live_body = source.split("def _live_challenge")[1].split("\ndef ")[0]
        assert "kind__in" in live_body or "kind=" in live_body, (
            "the live challenge lookup filters by the ceremony's kind"
        )
        mint_body = source.split("def _mint_challenge")[1].split("\ndef ")[0]
        assert mint_body.count("kind") >= 2, (
            "the supersede filters by the same kind it mints"
        )


# ---------------------------------------------------------------------------
# 2. the finish gates (F-09)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestFinishAccountStateGatesP146:
    def test_the_locked_account_cannot_finish_a_minted_challenge(self) -> None:
        """The full ceremony: register + begin_passwordless (the
        challenge mints), THEN the account locks — the finish must
        refuse account_locked (today it mints the token pair)."""
        from common.exceptions import ValidationError

        user = _user("p146-finish-lock@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        # the lock lands AFTER the mint, INSIDE the challenge's TTL
        AppUser.objects.filter(pk=user.pk).update(
            locked_until=dj_tz.now() + timedelta(minutes=9),
            failed_login_attempts=3,
        )
        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "account_locked", (
            "a challenge minted before the lock must not finish into a "
            "session (audit report _3's F-09)"
        )

    def test_the_breach_flag_cannot_finish_a_minted_challenge(self) -> None:
        """The forced-reset flag: the same mid-ceremony escalation —
        the finish refuses password_reset_required."""
        from common.exceptions import ValidationError

        user = _user("p146-finish-flag@t.sg")
        authenticator, b64url_decode = _registered(user)
        begin = webauthn_service.begin_passwordless(user.email)
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = authenticator.assertion_response(challenge, sign_count=1)
        AppUser.objects.filter(pk=user.pk).update(
            password_reset_required_at=dj_tz.now()
        )
        with pytest.raises(ValidationError) as err:
            webauthn_service.finish_assertion(payload)
        assert err.value.code == "password_reset_required"

    def test_the_finish_gates_source_gate(self) -> None:
        source = WEBAUTHN_SERVICE.read_text(encoding="utf-8")
        body = source.split("def finish_assertion")[1].split("\ndef ")[0]
        assert "_locked_gate" in body and "_reset_gate" in body, (
            "the finish re-runs BOTH account-state gates before the "
            "session mint (the begins' pair, lifted to the finish)"
        )


# ---------------------------------------------------------------------------
# 3. the rate limits (F-10)
# ---------------------------------------------------------------------------


class TestWebauthnRateLimitsP146:
    def test_the_three_views_carry_ratelimits(self) -> None:
        source = VIEWS_AUTH.read_text(encoding="utf-8")
        for view in (
            "def webauthn_register_begin_view",
            "def webauthn_register_finish_view",
            "def webauthn_assertion_finish_view",
        ):
            block = source.split(view)[1]
            decorators = block[: block.index("def ")]
            assert "@ratelimit" in decorators, (
                f"{view} must carry @ratelimit (audit report _3's F-10 — "
                "every begin has a budget; the finish/register surfaces "
                "are the unthrottled error-shape oracles)"
            )

    def test_the_register_pair_exists(self) -> None:
        rl = RATELIMITS.read_text(encoding="utf-8")
        settings_source = SETTINGS.read_text(encoding="utf-8")
        assert "def webauthn_register_ip(" in rl, "the dotted-path callable"
        assert "def webauthn_register_user(" in rl, "the dotted-path callable"
        assert "WEBAUTHN_REGISTER_RATELIMIT_IP" in settings_source, (
            "the settings knob (plain constant, not config()-read — no "
            ".env.example row per the P145 doctrine)"
        )
        assert "WEBAUTHN_REGISTER_RATELIMIT_USER" in settings_source
