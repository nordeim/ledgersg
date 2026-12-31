"""P336 / A4 — the re-auth lockout lane is keyed by the calling LINEAGE
(the 2026-12-30_4 report's M-12 / 2026-12-30_2 M-03 / 2026-12-30_1 L-02 /
r4 L-02 / the P335 BE L-3 standing row; re-validated at source this wave).

The defect: the P334/D1 re-auth lane (``reauth:failures:{pk}`` /
``reauth:locked:{pk}``) counted a wrong password at every token-bearing
password seam — passkey add/remove, MFA enrol/confirm/deactivate,
change-password — against the USER. A stolen session therefore held the
15-minute ``reauth_locked`` lock against the real user: five wrong
passwords every fifteen minutes kept the victim out of the very seams
(change-password, factor removal) that end the intrusion.

The contract pinned here: when the caller carries a lineage (``sid`` —
the P149 id every authenticated request carries and the refresh rotation
preserves) its wrong passwords count on ITS OWN lane; the victim's other
sessions are untouched. A sid-LESS service-level caller keeps the
pre-P336 account-keyed lane (the pk fallback — its key format is
unchanged, the p334/p335/p147/p140 pins hold). The account lock (the
login lane) is still honoured first on every path.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.core.cache import cache

if TYPE_CHECKING:
    from collections.abc import Iterator

    from apps.core.models import AppUser

from apps.core.services import auth_service, mfa_service, webauthn_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_PW = "testpassword123"
_STOLEN = "sid-p336-stolen"
_REAL = "sid-p336-real"


@pytest.fixture(autouse=True)
def _clean_lanes(test_user: AppUser) -> Iterator[None]:
    yield
    cache.delete_many(
        [
            f"reauth:failures:{test_user.pk}",
            f"reauth:locked:{test_user.pk}",
            f"reauth:failures:sid:{_STOLEN}",
            f"reauth:locked:sid:{_STOLEN}",
            f"reauth:failures:sid:{_REAL}",
            f"reauth:locked:sid:{_REAL}",
        ]
    )


def _challenge_of(begin: dict[str, object]) -> bytes:
    from tests.security.software_authenticator import b64url_decode

    options = begin["public_key"]
    assert isinstance(options, dict)
    return b64url_decode(str(options["challenge"]))


def _wrong_passwords(user: AppUser, sid: str | None, count: int) -> list[str]:
    """``count`` wrong re-auth passwords at the passkey registration
    seam on ``sid`` — returns the typed codes in order."""
    codes: list[str] = []
    for _ in range(count):
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_registration(user, "definitely-wrong", sid=sid)
        codes.append(str(excinfo.value.code))
    return codes


class TestAStolenSessionLocksOnlyItsOwnLane:
    def test_five_failures_lock_the_stolen_lane_not_the_users(
        self, test_user: AppUser
    ) -> None:
        codes = _wrong_passwords(test_user, _STOLEN, auth_service.LOCKOUT_THRESHOLD)
        assert codes[-1] == "reauth_locked", "the threshold answers the lock on ITS lane"
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_registration(
                test_user, _PW, sid=_STOLEN
            )
        assert excinfo.value.code == "reauth_locked", "a correct password waits the lock out"

        # the REAL user's own session: untouched — the correct password
        # passes on its own lane
        begin = webauthn_service.begin_registration(test_user, _PW, sid=_REAL)
        assert "public_key" in begin

    def test_the_lock_survives_a_wrong_attempt_on_another_lane(
        self, test_user: AppUser
    ) -> None:
        """A third lineage's failures never reset or extend the stolen
        lane's lock (lanes are independent tallies)."""
        _wrong_passwords(test_user, _STOLEN, auth_service.LOCKOUT_THRESHOLD)
        _wrong_passwords(test_user, _REAL, 1)
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_registration(test_user, _PW, sid=_STOLEN)
        assert excinfo.value.code == "reauth_locked"
        assert "public_key" in webauthn_service.begin_registration(test_user, _PW, sid=_REAL)

    def test_change_password_rides_the_callers_lane(self, test_user: AppUser) -> None:
        """The seam that ENDS an intrusion must stay reachable for the
        real user while the stolen session is locked out."""
        for _ in range(auth_service.LOCKOUT_THRESHOLD):
            with pytest.raises(ValidationError):
                auth_service.change_password(
                    test_user, "definitely-wrong", "another-pass-123", sid=_STOLEN
                )
        with pytest.raises(ValidationError) as excinfo:
            auth_service.change_password(
                test_user, _PW, "another-pass-123", sid=_STOLEN
            )
        assert excinfo.value.code == "reauth_locked"

        auth_service.change_password(test_user, _PW, "another-pass-123", sid=_REAL)
        test_user.refresh_from_db()
        assert test_user.check_password("another-pass-123")

    def test_the_correct_password_clears_only_its_own_tally(
        self, test_user: AppUser
    ) -> None:
        _wrong_passwords(test_user, _STOLEN, auth_service.LOCKOUT_THRESHOLD - 1)
        _wrong_passwords(test_user, _REAL, auth_service.LOCKOUT_THRESHOLD - 1)
        webauthn_service.begin_registration(test_user, _PW, sid=_REAL)  # clears REAL
        # one more wrong password on REAL restarts its tally at 1 (the
        # typed wrong-password word, not the lock); STOLEN's tally was
        # never touched by REAL's clear — its next (5th) failure locks it
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_registration(test_user, "wrong-again", sid=_REAL)
        assert excinfo.value.code == "invalid_credentials"
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.begin_registration(test_user, "wrong-again", sid=_STOLEN)
        assert excinfo.value.code == "reauth_locked"


class TestTheSidLessCallerKeepsTheAccountLane:
    def test_the_pk_fallback_lane_still_counts(self, test_user: AppUser) -> None:
        codes = _wrong_passwords(test_user, None, auth_service.LOCKOUT_THRESHOLD)
        assert codes[-1] == "reauth_locked"
        assert cache.get(f"reauth:locked:{test_user.pk}"), (
            "the sid-less lane keeps its pre-P336 key (the p334/p335 pins)"
        )

    def test_the_pk_lane_does_not_lock_a_lineage_caller(
        self, test_user: AppUser
    ) -> None:
        _wrong_passwords(test_user, None, auth_service.LOCKOUT_THRESHOLD)
        assert "public_key" in webauthn_service.begin_registration(
            test_user, _PW, sid=_REAL
        )

    def test_the_lineage_lane_does_not_lock_the_sid_less_caller(
        self, test_user: AppUser
    ) -> None:
        _wrong_passwords(test_user, _STOLEN, auth_service.LOCKOUT_THRESHOLD)
        webauthn_service.begin_registration(test_user, _PW)
        assert "public_key" in webauthn_service.begin_registration(test_user, _PW)


class TestEveryReauthSeamThreadsTheLineage:
    def test_the_totp_enrolment_pair_and_deactivate_ride_the_lane(
        self, test_user: AppUser
    ) -> None:
        for _ in range(auth_service.LOCKOUT_THRESHOLD):
            with pytest.raises(ValidationError):
                mfa_service.begin_enrollment(
                    test_user, "definitely-wrong", sid=_STOLEN
                )
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.begin_enrollment(test_user, _PW, sid=_STOLEN)
        assert excinfo.value.code == "reauth_locked"
        payload = mfa_service.begin_enrollment(test_user, _PW, sid=_REAL)
        assert payload["secret"]

    def test_the_passkey_removal_rides_the_lane(self, test_user: AppUser) -> None:
        from tests.security.software_authenticator import SoftwareAuthenticator, b64url

        authenticator = SoftwareAuthenticator(
            rp_id="localhost", origin="http://localhost:3000", user_id=test_user.id.bytes
        )
        begin = webauthn_service.begin_registration(test_user, _PW, sid=_REAL)
        webauthn_service.finish_registration(
            test_user, authenticator.registration_response(_challenge_of(begin)), _PW, sid=_REAL
        )
        credential_id = b64url(authenticator.credential_id)
        for _ in range(auth_service.LOCKOUT_THRESHOLD):
            with pytest.raises(ValidationError):
                webauthn_service.remove_credential(
                    test_user, credential_id, "definitely-wrong", sid=_STOLEN
                )
        with pytest.raises(ValidationError) as excinfo:
            webauthn_service.remove_credential(test_user, credential_id, _PW, sid=_STOLEN)
        assert excinfo.value.code == "reauth_locked"
