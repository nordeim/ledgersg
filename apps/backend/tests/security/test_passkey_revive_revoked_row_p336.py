"""P336 / A5 — re-registering a REMOVED passkey revives its row
(the 2026-12-31_1 report's MFA-04, MEDIUM; re-validated at source this
wave).

The defect: ``finish_registration`` probed LIVE rows only and then
created a new row — so re-registering a passkey the user had removed
left TWO rows with the same ``credential_id`` (one revoked, one live;
the partial unique index ``uq_webauthn_credential_live`` permits it).
``finish_assertion`` then read the row with ``.get(credential_id=…)``
— ``MultipleObjectsReturned``, an unhandled 500 on the user's next
passkey sign-in.

The contract pinned here: a re-registration of the SAME user's removed
credential revives that row (the fresh public key, sign count and
transports replace the stale ones; ``revoked_at`` clears) — one row per
credential per user, ever; the revived passkey signs in; a removed
credential that is NOT re-registered keeps its typed
``webauthn_credential_revoked`` refusal.
"""

from __future__ import annotations

from datetime import timedelta

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, WebauthnCredential
from apps.core.services import webauthn_service
from common.exceptions import ValidationError
from tests.security.software_authenticator import (
    SoftwareAuthenticator,
)
from tests.security.software_authenticator import (
    _b64url_decode as b64url_decode,
)

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _authenticator(user: AppUser) -> SoftwareAuthenticator:
    return SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )


def _challenge_of(begin: dict[str, object]) -> bytes:
    options = begin["public_key"]
    assert isinstance(options, dict)
    return b64url_decode(str(options["challenge"]))


def _register(user: AppUser, authenticator: SoftwareAuthenticator, sid: str | None = None) -> None:
    begin = webauthn_service.begin_registration(user, _PW, sid=sid)
    webauthn_service.finish_registration(
        user, authenticator.registration_response(_challenge_of(begin)), _PW, sid=sid
    )


def _remove(user: AppUser, authenticator: SoftwareAuthenticator, sid: str) -> None:
    from tests.security.software_authenticator import b64url

    # the removal is step-up-gated (P194/M-08): the fixture stamps the
    # window for the calling lineage
    AppUser.objects.filter(pk=user.pk).update(
        mfa_step_up_at=dj_tz.now(), mfa_step_up_sid=sid, mfa_step_up_scope="passkey_removal"
    )
    webauthn_service.remove_credential(user, b64url(authenticator.credential_id), _PW, sid=sid)


class TestReRegisteringARemovedPasskeyRevivesItsRow:
    def test_one_row_per_credential_after_removal_and_re_registration(
        self, test_user: AppUser
    ) -> None:
        authenticator = _authenticator(test_user)
        _register(test_user, authenticator)
        _remove(test_user, authenticator, sid="sid-p336-remove")
        assert WebauthnCredential.objects.filter(user=test_user).count() == 1

        _register(test_user, authenticator)

        rows = list(WebauthnCredential.objects.filter(user=test_user))
        assert len(rows) == 1, "the removed credential's row is REVIVED, never duplicated"
        assert rows[0].revoked_at is None

    def test_the_revived_row_carries_the_fresh_attestation(
        self, test_user: AppUser
    ) -> None:
        """P337 (L7a): NON-VACUOUS — the software authenticator re-attests
        the SAME key, so a plain before/after comparison could never fail.
        The removed row carries planted STALE values (a sentinel key, a
        used counter, an old transport list); the revival must replace
        each with what the NEW ceremony verified."""
        authenticator = _authenticator(test_user)
        _register(test_user, authenticator)
        before = WebauthnCredential.objects.get(user=test_user)
        _remove(test_user, authenticator, sid="sid-p336-remove")
        WebauthnCredential.objects.filter(pk=before.pk).update(
            public_key="STALE-SENTINEL-KEY-NOT-A-COSE-KEY",
            sign_count=41,
            transports="usb",
        )

        _register(test_user, authenticator)

        after = WebauthnCredential.objects.get(user=test_user)
        assert after.pk == before.pk, "the same row, revived"
        assert after.public_key != "STALE-SENTINEL-KEY-NOT-A-COSE-KEY", (
            "the stale planted key is REPLACED by the fresh attestation"
        )
        assert after.public_key == before.public_key, (
            "the software authenticator re-attests the same key; the row "
            "stores what the NEW ceremony verified"
        )
        assert after.sign_count == 0, "the used counter is reset by the fresh attestation"
        assert after.transports is None, (
            "the stale transport list is replaced by the fresh ceremony's "
            "(the software authenticator offers none)"
        )

    def test_a_locked_removed_passkey_comes_back_unlocked(
        self, test_user: AppUser
    ) -> None:
        """P337 (L1): the removal left the probe ladder on the row — a
        passkey that was probe-locked when it was removed came back
        STILL LOCKED after re-registration (the pre-P337 revival replaced
        the key and the counter only), so the freshly enrolled passkey
        answered ``webauthn_locked`` until the old window lapsed. The
        revival resets the ladder (``_reset_live_set_ladder``'s triple)
        and the last-use stamp: the new enrolment starts clean."""
        authenticator = _authenticator(test_user)
        _register(test_user, authenticator)
        WebauthnCredential.objects.filter(user=test_user).update(
            failed_attempts=5,
            locked_until=dj_tz.now() + timedelta(hours=1),
            lock_count=3,
            last_used_at=dj_tz.now(),
        )
        _remove(test_user, authenticator, sid="sid-p337-remove")

        _register(test_user, authenticator)

        row = WebauthnCredential.objects.get(user=test_user)
        assert row.revoked_at is None
        assert row.locked_until is None, "the lock the removal left behind is cleared"
        assert row.lock_count == 0
        assert row.failed_attempts == 0
        assert row.last_used_at is None, "the stale last-use stamp dies with the old enrolment"

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        result = webauthn_service.finish_assertion(
            authenticator.assertion_response(challenge, sign_count=1)
        )
        tokens = result["tokens"]
        assert isinstance(tokens, dict) and tokens["access"], (
            "the re-registered passkey signs in IMMEDIATELY — no inherited lock"
        )

    def test_the_revived_passkey_signs_in(self, test_user: AppUser) -> None:
        """The 500 the audit found: ``.get(credential_id=…)`` under two
        rows. The revived credential completes the assertion."""
        authenticator = _authenticator(test_user)
        _register(test_user, authenticator)
        _remove(test_user, authenticator, sid="sid-p336-remove")
        _register(test_user, authenticator)

        begin = webauthn_service.begin_passwordless(test_user.email)
        challenge = _challenge_of(begin)
        result = webauthn_service.finish_assertion(
            authenticator.assertion_response(challenge, sign_count=1)
        )
        tokens = result["tokens"]
        assert isinstance(tokens, dict) and tokens["access"]

    def test_a_removed_credential_still_refuses_typed_when_not_re_registered(
        self, test_user: AppUser
    ) -> None:
        authenticator = _authenticator(test_user)
        _register(test_user, authenticator)
        _remove(test_user, authenticator, sid="sid-p336-remove")

        begin = webauthn_service.begin_passwordless(test_user.email)
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.finish_assertion(
                authenticator.assertion_response(_challenge_of(begin), sign_count=1)
            )
        assert excinfo.value.code == "webauthn_credential_revoked"
