"""P202 / Leg A — the scope-stamped step-up windows (report 7's R5-I2,
the P201 forward register's first actionable row).

The finding (confirmed at source at ``b60430b3``): the step-up window
is USER+SESSION-level, never scope-bound — ``require_step_up(user_id,
scope, sid)`` reads ``(mfa_step_up_at, mfa_step_up_sid)`` only; the
``scope`` argument serves registry membership and the 403 disclosure
and NOTHING else. One fresh code therefore opens EVERY gated seam
(filing, role grants, MFA deactivation, GST settings…) for 300 s —
the GitHub-sudo model the report called "acceptable" while asking
for the high-value seam to demand a window stamped for its scope.

The fix (the register's own shape): the window key gains the scope
the ceremony was opened FOR — ``core.app_user.mfa_step_up_scope``
(schema rung v1.2.59, ADD COLUMN ONLY — the census HOLDS at 42/141).
A window covers its OWN scope plus every NON-stamped scope; the two
crown jewels — ``filing`` and ``role_grants`` — demand a window
stamped for themselves. Both factor arms (the TOTP confirm and the
webauthn step-up finish) accept the optional registry-validated
scope; the client threads the 403's own scope into the ceremony.
A NULL stamp (a pre-change window, an unstamped ceremony) keeps the
shared model for ordinary scopes and simply re-steps-up for the two
stamped ones — fail-closed, additive, non-breaking.

The contract this file pins (RED first, then GREEN):

- **The stamped demand**: ``filing``/``role_grants`` REFUSE a fresh
  unstamped window; a window stamped for the demanded scope passes.
- **The shared model holds**: an ordinary scope still accepts ANY
  fresh window; a ``filing``-stamped window still covers every
  ordinary scope (one ceremony, many ordinary seams).
- **The cross-jewel refusal**: a window stamped for one crown jewel
  never covers the other.
- **The loud registry**: an unregistered scope answers the
  ``ValueError`` at the service seam and the typed
  ``invalid_step_up_scope`` 400 at both API seams — fail-closed on
  drift, the L896 precedent.
- **The lineage guard rides**: the sid equality check stays the
  first guard — a scope stamp from another session's lineage never
  leaks across.
- **The webauthn mirror**: the passkey step-up finish stamps the
  scope identically (the P149 lineage pair becomes a triple).
"""

from __future__ import annotations

import time
import uuid

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired

pytestmark = pytest.mark.django_db

ASSERTION_BEGIN = "/api/v1/auth/webauthn/assertion/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"
MFA_STEP_UP = "/api/v1/auth/mfa/step-up/"

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P202 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: AppUser) -> str:
    """The enrollment + activation through the service seam — returns
    the secret (the P149 helper's own shape)."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    mfa_service.confirm_enrollment(user, _totp_for(secret).now(), _OLD_PW)
    return secret


def _fresh_step_code(secret: str) -> str:
    """A code from the NEXT timestep — deterministic under the shared
    anti-replay counter (the P149 helper's own shape)."""
    next_step = (int(time.time() // 30) + 1) * 30
    return _totp_for(secret).at(next_step)


def _sid_client(user: AppUser) -> APIClient:
    """The sid-carrying client (the P149 convention): minted through
    the REAL token seam (``generate_tokens`` — the sid rides),
    bypassing the login ceremony (an MFA-enabled user's plain login
    demands the totp — these rows exercise the step-up, not the
    login)."""
    from apps.core.services.auth_service import generate_tokens

    client = APIClient()
    tokens = generate_tokens(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


def _stamp(user: AppUser, scope: str | None, sid: str = "sid-session-a") -> None:
    """The pre-change migration shape: a direct row write of the
    lineage pair (+ the scope once the column exists)."""
    from django.utils import timezone as dj_tz

    AppUser.objects.filter(pk=user.pk).update(
        mfa_step_up_at=dj_tz.now(), mfa_step_up_sid=sid,
        **({"mfa_step_up_scope": scope} if scope is not None else {}),
    )


# ---------------------------------------------------------------------------
# 1. the stamped demand (RED first — the R5-I2 shape)
# ---------------------------------------------------------------------------


class TestTheStampedScopesDemandTheirOwnStampP202:
    def test_filing_refuses_a_fresh_unstamped_window(self) -> None:
        """THE fix: an unstamped window (the R5-I2 status quo) no
        longer covers the filing seam — one fresh code must not open
        the statutory filing path."""
        user = _user("a@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(user, _fresh_step_code(secret), sid="sid-session-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_role_grants_refuses_a_fresh_unstamped_window(self) -> None:
        user = _user("b@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(user, _fresh_step_code(secret), sid="sid-session-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(
                user.id, scope="role_grants", sid="sid-session-a"
            )

    def test_a_null_scope_stamped_row_never_covers_a_stamped_seam(self) -> None:
        """The migration honesty: a pre-change window (scope NULL, the
        direct-row shape the corpus primes) covers ordinary seams only
        — the stamped pair re-steps-up."""
        user = _user("c@p202.test")
        _enabled_device(user)
        _stamp(user, None)
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_the_filing_stamped_window_passes_filing(self) -> None:
        user = _user("d@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="filing"
        )
        mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_the_role_grants_stamped_window_passes_role_grants(self) -> None:
        user = _user("e@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="role_grants"
        )
        mfa_service.require_step_up(
            user.id, scope="role_grants", sid="sid-session-a"
        )


# ---------------------------------------------------------------------------
# 2. the shared model holds (the ordinary-seam UX is unchanged)
# ---------------------------------------------------------------------------


class TestTheSharedModelHoldsP202:
    def test_an_ordinary_scope_accepts_the_unstamped_window(self) -> None:
        """P218 re-aim: the shared model is RETIRED — the whole registry
        is stamped (an unstamped window covers NOTHING; the ordinary
        seam re-ceremonies for its own scope, exactly like the crown
        jewels)."""
        from common.exceptions import MfaStepUpRequired

        user = _user("f@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(user, _fresh_step_code(secret), sid="sid-session-a")
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(
                user.id, scope="gst_settings", sid="sid-session-a"
            )

    def test_a_filing_stamped_window_still_covers_ordinary_scopes(self) -> None:
        """P218 re-aim: the cross-walk is refused BOTH ways — a
        filing-stamped window covers NOTHING else (the whole registry
        is stamped; one ceremony, ONE seam)."""
        from common.exceptions import MfaStepUpRequired

        user = _user("g@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="filing"
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(
                user.id, scope="gst_settings", sid="sid-session-a"
            )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(
                user.id, scope="payments", sid="sid-session-a"
            )

    def test_a_role_grants_stamp_does_not_cover_filing(self) -> None:
        """The cross-jewel refusal: the two crown jewels never cover
        each other."""
        user = _user("h@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="role_grants"
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-a")

    def test_a_filing_stamp_does_not_cover_role_grants(self) -> None:
        user = _user("i@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="filing"
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(
                user.id, scope="role_grants", sid="sid-session-a"
            )

    def test_a_scope_stamp_from_another_lineage_never_leaks(self) -> None:
        """The lineage guard rides FIRST: session B cannot ride session
        A's stamped window (the P149 sid equality + the scope)."""
        user = _user("j@p202.test")
        secret = _enabled_device(user)
        mfa_service.step_up(
            user, _fresh_step_code(secret), sid="sid-session-a", scope="filing"
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-session-b")


# ---------------------------------------------------------------------------
# 3. the loud registry (fail-closed on drift — the L896 precedent)
# ---------------------------------------------------------------------------


class TestTheLoudRegistryP202:
    def test_an_unregistered_scope_is_refused_loud_at_the_service(self) -> None:
        user = _user("k@p202.test")
        secret = _enabled_device(user)
        with pytest.raises(ValueError, match="unregistered step-up scope"):
            mfa_service.step_up(
                user, _fresh_step_code(secret), sid="sid-session-a", scope="bogus"
            )

    def test_the_totp_view_refuses_an_unregistered_scope_typed(self) -> None:
        """The API seam answers the typed 400 ``invalid_step_up_scope``
        — never a silent ignore, never a 500."""
        user = _user("l@p202.test")
        secret = _enabled_device(user)
        client = _sid_client(user)
        response = client.post(
            MFA_STEP_UP,
            {"totp_code": _fresh_step_code(secret), "scope": "bogus"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data
        assert response.data["error"]["code"] == "invalid_step_up_scope", (
            response.data
        )

    def test_the_totp_view_stamps_the_registered_scope(self) -> None:
        user = _user("m@p202.test")
        secret = _enabled_device(user)
        client = _sid_client(user)
        response = client.post(
            MFA_STEP_UP,
            {"totp_code": _fresh_step_code(secret), "scope": "filing"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        row = AppUser.objects.filter(pk=user.pk).first()
        assert getattr(row, "mfa_step_up_scope", None) == "filing", (
            "the API seam stamps the scope beside the lineage pair"
        )
        mfa_service.require_step_up(user.id, scope="filing", sid=row.mfa_step_up_sid)


# ---------------------------------------------------------------------------
# 4. the webauthn mirror (the lineage pair becomes a triple)
# ---------------------------------------------------------------------------


# P235: the typed shape (the tests-tree mypy slice — the P230
# re-mint param; the return row stays the P199-era pin's own)
def _enroll_passkey(user: AppUser, client: APIClient | None = None):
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

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


class TestTheWebauthnMirrorP202:
    def test_the_passkey_finish_stamps_the_scope(self, auth_client, test_user) -> None:
        """The P149 lineage pair becomes a triple: the passkey arm's
        step-up finish stamps the scope beside the stamp + sid."""
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        assert begin.status_code == status.HTTP_200_OK, begin.data
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)
        assertion["scope"] = "filing"

        finish = auth_client.post(ASSERTION_FINISH, assertion, format="json")
        assert finish.status_code == status.HTTP_200_OK, finish.data

        row = AppUser.objects.filter(pk=test_user.pk).first()
        assert getattr(row, "mfa_step_up_scope", None) == "filing", (
            "the passkey finish stamps the scope"
        )
        mfa_service.require_step_up(
            test_user.id, scope="filing", sid=row.mfa_step_up_sid
        )

    def test_the_passkey_finish_refuses_an_unregistered_scope_typed(
        self, auth_client, test_user
    ) -> None:
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)
        assertion["scope"] = "bogus"

        finish = auth_client.post(ASSERTION_FINISH, assertion, format="json")
        assert finish.status_code == status.HTTP_400_BAD_REQUEST, finish.data
        assert finish.data["error"]["code"] == "invalid_step_up_scope", (
            finish.data
        )
