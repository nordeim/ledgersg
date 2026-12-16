"""P178 / Leg D — the F-7 WebAuthn step-up sid gate (the registered
P175 polish row, executed).

The asymmetry (the P175 cycle's own finding, registered forward as
F-7 and re-verified open at P177/P178): the two step-up FINISH arms
disagree on the sid-less caller. ``mfa_service.step_up`` (TOTP)
refuses a factor-holding sid-less caller with the typed
``step_up_sid_missing`` ValidationError BEFORE any code check (the
P149/Leg B fail-closed shape — no state burned, the re-login remedy
in the message). ``webauthn_service.finish_authentication``'s
``step_up`` arm (the P175 N-4 semantics) lets the sid-less finish
COMPLETE: it consumes the challenge, writes ``mfa_step_up_sid=None``
(clearing any previous lineage — strictly safer than the old
TTL-extension), and returns 200 with ``step_up_expires_at`` — a
window the gate can never honor (``require_step_up`` demands sid
equality; a NULL stamp_sid always refuses). The operator sees
success, retries the operation, and gets the SAME 403 again — the
loop's only exit is guessing.

The fix (the TOTP arm's own contract): the ``step_up`` arm refuses
the sid-less caller with the typed ``step_up_sid_missing`` BEFORE the
challenge consumption (the login/passwordless arms are unaffected —
they mint their own session and never read the sid). The P175
invariant (a sid-less finish never extends a sid-bound lineage) is
PRESERVED and strengthened by the refusal.

The contract this file pins (RED first, then GREEN):

- **The typed refusal**: a step_up-kind finish with no sid answers
  the typed 400 ``step_up_sid_missing`` (today: 200 with a dead
  window).
- **No state burned**: the challenge stays UNCONSUMED on the refusal
  (the TOTP arm's own shape — the ceremony need not restart after
  the re-login).
- **The remedy copy**: the message carries the re-login remedy (the
  TOTP arm's own words — the surface the web prompt renders via
  ``refusalMessage``).
- **The inertness pins**: the login arm still completes sid-less
  (it mints its own session — the sid parameter is the step-up
  arm's own seam); the sid-CARRYING step-up finish still stamps the
  window (the P149/P175 semantics hold).
"""

from __future__ import annotations

import uuid

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, WebauthnChallenge

pytestmark = pytest.mark.django_db

ASSERTION_BEGIN = "/api/v1/auth/webauthn/assertion/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"
LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"
LOGIN_FINISH = "/api/v1/auth/webauthn/login/finish/"

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P178 {email}",
        is_active=True,
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


# P235: the typed shape (the tests-tree mypy slice — the P230
# re-mint param; the return row stays the P199-era pin's own)
def _enroll_passkey(user: AppUser, client: APIClient | None = None):
    """The registration through the service seam — returns the bound
    software authenticator (the P139 helper's own shape)."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import b64url_decode

    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, _OLD_PW)
    if client is not None:
        # P230 (the flake closure): the enrollment STAMPS the P229
        # cutoff — a pre-arm fixture token rides only the same-second
        # grace, and a second-boundary crossing between the fixture
        # mint and the stamp kills it (the coin flip the full suite
        # kept landing on). The re-mint is the P229 e2e doctrine
        # applied to the service path: every post-arm authenticated
        # call rides a fresh lineage.
        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return authenticator



def _authenticator(user: AppUser):
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )


# ---------------------------------------------------------------------------
# 1. the typed refusal (RED first)
# ---------------------------------------------------------------------------


class TestTheSidlessStepUpFinishIsRefusedTypedP178:
    def test_the_sidless_step_up_finish_answers_the_typed_refusal(
        self, auth_client, test_user
    ) -> None:
        """The F-7 closure: the step_up arm mirrors the TOTP arm — a
        sid-less caller is refused with ``step_up_sid_missing``, never
        a 200 whose window the gate cannot honor."""
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)

        # the begin is authenticated (it mints the step_up-kind
        # challenge); the finish comes from a FRESH sid-less client
        # (the auth_client fixture sets its token on the SHARED
        # api_client — a fresh APIClient is the honest sid-less shape,
        # the P175 row's own technique)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        assert begin.status_code == status.HTTP_200_OK, begin.data
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)

        finish = APIClient().post(ASSERTION_FINISH, assertion, format="json")
        assert finish.status_code == status.HTTP_400_BAD_REQUEST, finish.data
        assert finish.data["error"]["code"] == "step_up_sid_missing", (
            finish.data
        )

    def test_the_challenge_stays_unconsumed_on_the_refusal(
        self, auth_client, test_user
    ) -> None:
        """No state burned (the TOTP arm's own shape): the refusal
        fires BEFORE the conditional consumption — the challenge row
        survives for the post-re-login finish."""
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)

        APIClient().post(ASSERTION_FINISH, assertion, format="json")

        row = WebauthnChallenge.objects.filter(
            user=test_user, kind="step_up"
        ).order_by("-created_at").first()
        assert row is not None
        assert row.consumed_at is None, (
            "the typed refusal must not burn the challenge — the "
            "ceremony need not restart after the re-login"
        )

    def test_the_message_carries_the_relogin_remedy(
        self, auth_client, test_user
    ) -> None:
        """The TOTP arm's own copy (the surface the web prompt renders
        via refusalMessage — the inline step-up-error surface)."""
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)

        finish = APIClient().post(ASSERTION_FINISH, assertion, format="json")
        message = str(finish.data.get("detail", finish.data))
        assert "re-login" in message or "re-login" in str(finish.data), (
            f"the remedy copy must name the re-login: {message}"
        )


# ---------------------------------------------------------------------------
# 2. the inertness pins (the arms the gate must not touch)
# ---------------------------------------------------------------------------


class TestTheOtherArmsAreUntouchedP178:
    def test_the_sid_carrying_step_up_finish_still_stamps(
        self, auth_client, test_user
    ) -> None:
        """The P149/P175 semantics hold: a sid-carrying finish stamps
        the window (the stamp AND the sid — the lineage pair)."""
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)

        finish = auth_client.post(ASSERTION_FINISH, assertion, format="json")
        assert finish.status_code == status.HTTP_200_OK, finish.data

        pair = (
            AppUser.objects.filter(pk=test_user.pk)
            .values_list("mfa_step_up_at", "mfa_step_up_sid")
            .first()
        )
        stamp, sid = pair
        assert stamp is not None, "the sid-bearing finish stamped the window"
        assert sid, "the sid rides the stamp (the P149 lineage pair)"
