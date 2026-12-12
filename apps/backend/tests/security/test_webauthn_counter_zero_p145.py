"""P145 — the WebAuthn counter-0 rule (audit 1's H-04).

The 2026-12-09 independent audit (finding H-04, High, Verified
against the pinned library source): the sign-count pre-check at
``webauthn_service.finish_authentication`` fires for EVERY
non-increasing counter — including ``0 <= 0``, the shape every
synced platform passkey (iCloud Keychain, Google Password
Manager) reports. The WebAuthn spec and the pinned
``webauthn==3.0.1`` only treat a non-increasing counter as clone
evidence when EITHER the stored or the new counter is non-zero;
the repo's stricter pre-check rejects every counter-0 assertion
BEFORE the library's own rule is ever reached. Combined with the
``webauthn_required`` login gate (a passkey-only user is forced
into the ceremony), a counter-0 authenticator is a self-inflicted
account lock-out: the ceremony can never succeed.

The fix — the spec-correct guard: the pre-check only fires when
either counter is non-zero:

    (counter > 0 or row.sign_count > 0) and counter <= row.sign_count

This suite pins the rule with the software authenticator:

- a counter-0 assertion against a counter-0 credential is
  ACCEPTED (the synced-passkey shape — the H-04 lock-out closed);
- a counting authenticator's replay (5 after 5) is still REFUSED
  with the typed ``webauthn_sign_count_stale`` (clone detection
  intact);
- a counting authenticator's increment (6 after 5) is ACCEPTED
  (the monotonic contract unchanged).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.core.models import AppUser  # noqa: TC001 — the runtime import mirrors the P139 suite
from tests.security.software_authenticator import SoftwareAuthenticator, b64url_decode

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"
_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


def _enrolled(api_client, user: AppUser):
    """Enroll a passkey through the service seam (registration
    stores sign_count = 0 — the audit's premise) and mint a fresh
    assertion challenge; returns (authenticator, challenge)."""
    from apps.core.services import webauthn_service

    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, "testpassword123")
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, "testpassword123")

    login_begin = api_client.post(
        LOGIN_BEGIN, {"email": user.email, "password": _OLD_PW}, format="json"
    )
    assert login_begin.status_code == status.HTTP_200_OK, login_begin.data
    return authenticator, b64url_decode(login_begin.data["public_key"]["challenge"])


def _authenticator(user: AppUser):
    """The software authenticator bound to the test posture."""
    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


class TestCounterZeroRuleP145:
    def test_a_counter_zero_assertion_against_a_counter_zero_credential_passes(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """H-04's own shape: registration stores sign_count = 0 and a
        synced platform passkey ALWAYS reports 0 — the assertion must
        be accepted (the pre-P145 tree refuses it: 0 <= 0 raises
        webauthn_sign_count_stale, the self-inflicted lock-out)."""
        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        authenticator, challenge = _enrolled(api_client, test_user)
        assertion = authenticator.assertion_response(challenge, sign_count=0)
        response = api_client.post(ASSERTION_FINISH, assertion, format="json")
        assert response.status_code == status.HTTP_200_OK, response.data
        assert "access" in response.data["tokens"], "the JWT pair lands"

    def test_a_counting_authenticators_replay_is_still_refused(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The clone-detection contract is intact: after a
        sign_count=5 assertion, a fresh challenge answered with 5
        again is the typed ``webauthn_sign_count_stale`` refusal."""
        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        authenticator, challenge = _enrolled(api_client, test_user)
        first = authenticator.assertion_response(challenge, sign_count=5)
        first_response = api_client.post(ASSERTION_FINISH, first, format="json")
        assert first_response.status_code == status.HTTP_200_OK, first_response.data

        second_begin = api_client.post(
            LOGIN_BEGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        challenge2 = b64url_decode(second_begin.data["public_key"]["challenge"])
        replay = authenticator.assertion_response(challenge2, sign_count=5)
        response = api_client.post(ASSERTION_FINISH, replay, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "webauthn_sign_count_stale"

    def test_a_counting_authenticators_increment_is_accepted(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The monotonic contract unchanged: 6 after 5 passes."""
        test_user.set_password(_OLD_PW)
        test_user.save(update_fields=["password"])
        authenticator, challenge = _enrolled(api_client, test_user)
        first = authenticator.assertion_response(challenge, sign_count=5)
        assert (
            api_client.post(ASSERTION_FINISH, first, format="json").status_code
            == status.HTTP_200_OK
        )
        second_begin = api_client.post(
            LOGIN_BEGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert second_begin.status_code == status.HTTP_200_OK, second_begin.data
        challenge2 = b64url_decode(second_begin.data["public_key"]["challenge"])
        increment = authenticator.assertion_response(challenge2, sign_count=6)
        response = api_client.post(ASSERTION_FINISH, increment, format="json")
        assert response.status_code == status.HTTP_200_OK, response.data
