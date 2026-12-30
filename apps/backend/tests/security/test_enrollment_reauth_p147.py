"""P147 / Leg A — the enrollment/passkey re-auth quartet (audit report
_3's F-02, the deferred audit 1's M-05 sharpened).

The finding (confirmed at source at ``4a1d5106``): the four
arming/seeding seams — the TOTP enroll (whose response hands back the
RAW SECRET), the TOTP confirm, and both WebAuthn register endpoints —
are ``IsAuthenticated``-only with NO password re-auth, while the
disarming seams (the TOTP deactivate, the passkey removal) already
require it (the P145 ``verify_password_with_lockout``). A stolen
30-minute access token can therefore (a) read the TOTP secret and arm
an attacker-controlled second factor (bricking the victim's login), or
(b) register an attacker passkey — **permanent passwordless access
that survives a password rotation**.

The v1 design (the P146 plan §9.1's registered recommendation):
password-only re-auth at all four seams, each verifying via the shared
lockout-aware verifier (the deactivate mirror). The UI collects the
password once per flow and sends it with each call. The API break is
deliberate; the API guide carries the 3.80.0 delta.
"""

from pathlib import Path
from uuid import uuid4

import pytest
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import mfa_service, webauthn_service

MFA_SERVICE = Path(mfa_service.__file__)
WEBAUTHN_SERVICE = Path(webauthn_service.__file__)

PW = "p147-reauth-fixture-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P147 {email}", is_active=True
    )
    user.set_password(PW)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


# ---------------------------------------------------------------------------
# 1. the TOTP enroll — the re-auth trio
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestEnrollReAuthP147:
    def test_the_missing_password_is_refused(self) -> None:
        """The enroll POST without the password is the typed refusal —
        the raw secret never rides a bare token."""
        from common.exceptions import ValidationError

        user = _user("p147-enroll-miss@t.sg")
        with pytest.raises(ValidationError) as err:
            mfa_service.begin_enrollment(user, "")
        assert err.value.code in ("invalid_credentials", "reauth_required"), (
            "the enroll seam requires the password re-auth (audit report "
            "_3's F-02: the response hands back the raw secret)"
        )

    def test_the_wrong_password_refuses_and_increments(self) -> None:
        """A wrong password is the lockout-aware refusal — the shared
        verifier's accounting.

        P334/D1 re-aim (report 4's L-02): the token-bearing re-auth
        seam counts on the per-user RE-AUTH LANE (the Redis key), never
        on the account's login counter — five wrong re-auth passwords
        from a stolen session used to lock the real user out of LOGIN.
        The refusal is unchanged; the accounting moved (the P145 rows
        carry the same re-aim)."""
        from common.exceptions import ValidationError

        user = _user("p147-enroll-wrong@t.sg")
        cache.delete(f"reauth:failures:{user.pk}")
        with pytest.raises(ValidationError, match="[Ii]nvalid"):
            mfa_service.begin_enrollment(user, "not-the-password")
        user.refresh_from_db()
        assert user.failed_login_attempts == 0, (
            "the account counter is the LOGIN counter (P334/D1)"
        )
        assert cache.get(f"reauth:failures:{user.pk}") == 1, (
            "the re-auth failure counts — on the lane"
        )

    def test_the_right_password_mints_the_enrollment(self) -> None:
        """The correct password proceeds — the secret + the
        provisioning URI flow (the legitimate user's journey)."""
        user = _user("p147-enroll-right@t.sg")
        payload = mfa_service.begin_enrollment(user, PW)
        assert payload["secret"] and payload["provisioning_uri"].startswith("otpauth://")


# ---------------------------------------------------------------------------
# 2. the TOTP confirm — the re-auth trio
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestConfirmReAuthP147:
    def test_the_missing_password_is_refused(self) -> None:
        from common.exceptions import ValidationError

        user = _user("p147-confirm-miss@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        with pytest.raises(ValidationError):
            mfa_service.confirm_enrollment(user, _totp_for(secret).now(), "")

    def test_the_wrong_password_refuses(self) -> None:
        """P334/D1 re-aim: the confirm's re-auth failure counts on the
        lane (the shared verifier's re-auth accounting) — never on the
        account's login counter."""
        from common.exceptions import ValidationError

        user = _user("p147-confirm-wrong@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        cache.delete(f"reauth:failures:{user.pk}")
        with pytest.raises(ValidationError, match="[Ii]nvalid"):
            mfa_service.confirm_enrollment(
                user, _totp_for(secret).now(), "not-the-password"
            )
        user.refresh_from_db()
        assert user.failed_login_attempts == 0
        assert cache.get(f"reauth:failures:{user.pk}") == 1

    def test_the_right_password_confirms(self) -> None:
        user = _user("p147-confirm-right@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        payload = mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
        assert len(payload["recovery_codes"]) == 8, "the full journey still mints 8"


# ---------------------------------------------------------------------------
# 3. the WebAuthn register pair — the re-auth trio
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestWebauthnRegisterReAuthP147:
    def test_the_begin_without_password_is_refused(self) -> None:
        from common.exceptions import ValidationError

        user = _user("p147-pk-miss@t.sg")
        with pytest.raises(ValidationError):
            webauthn_service.begin_registration(user, "")

    def test_the_begin_wrong_password_refuses(self) -> None:
        """P334/D1 re-aim: the passkey-register begin's re-auth failure
        counts on the lane — never on the account's login counter."""
        from common.exceptions import ValidationError

        user = _user("p147-pk-wrong@t.sg")
        cache.delete(f"reauth:failures:{user.pk}")
        with pytest.raises(ValidationError, match="[Ii]nvalid"):
            webauthn_service.begin_registration(user, "not-the-password")
        user.refresh_from_db()
        assert user.failed_login_attempts == 0
        assert cache.get(f"reauth:failures:{user.pk}") == 1

    def test_the_finish_without_password_is_refused(self) -> None:
        """The finish re-verifies too — a begin-authenticated ceremony
        cannot be completed by a later stolen-token request."""
        from common.exceptions import ValidationError

        user = _user("p147-pk-finish@t.sg")
        with pytest.raises(ValidationError):
            webauthn_service.finish_registration(user, {"id": "x"}, "")

    def test_the_right_password_opens_the_ceremony(self) -> None:
        """The correct password mints the registration challenge (the
        legitimate add-passkey journey)."""
        user = _user("p147-pk-right@t.sg")
        payload = webauthn_service.begin_registration(user, PW)
        assert payload["public_key"]["challenge"], "the options flow"


# ---------------------------------------------------------------------------
# 4. the API shape — the views' typed refusals (the missing password)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestReAuthViewShapeP147:
    def test_the_enroll_post_without_password_is_the_typed_400(self) -> None:
        client = APIClient()
        user = _user("p147-view-enroll@t.sg")
        client.force_authenticate(user=user)
        response = client.post("/api/v1/auth/mfa/", {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data
        # P209 in-step (the unified envelope): the missing field now rides
        # error.details.field_errors like every serializer 400; a WRONG
        # password stays the typed invalid_credentials envelope
        assert "password" in response.data["error"]["details"][
            "field_errors"
        ], "the missing-field refusal names the field"

    def test_the_confirm_post_without_password_is_the_typed_400(self) -> None:
        client = APIClient()
        user = _user("p147-view-confirm@t.sg")
        client.force_authenticate(user=user)
        response = client.post(
            "/api/v1/auth/mfa/confirm/", {"code": "123456"}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data

    def test_the_webauthn_register_begin_without_password_is_the_typed_400(self) -> None:
        client = APIClient()
        user = _user("p147-view-pk@t.sg")
        client.force_authenticate(user=user)
        response = client.post(
            "/api/v1/auth/webauthn/register/begin/", {}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data


# ---------------------------------------------------------------------------
# 5. the source gate — all four seams ride the shared verifier
# ---------------------------------------------------------------------------


class TestReAuthSourceGateP147:
    def test_all_four_seams_call_the_lockout_verifier(self) -> None:
        mfa = MFA_SERVICE.read_text(encoding="utf-8")
        enroll_body = mfa.split("def begin_enrollment")[1].split("\ndef ")[0]
        confirm_body = mfa.split("def confirm_enrollment")[1].split("\ndef ")[0]
        assert "verify_password_with_lockout" in enroll_body, (
            "the enroll seam rides the shared lockout-aware verifier"
        )
        assert "verify_password_with_lockout" in confirm_body, (
            "the confirm seam rides the shared lockout-aware verifier"
        )
        webauthn = WEBAUTHN_SERVICE.read_text(encoding="utf-8")
        begin_body = webauthn.split("def begin_registration")[1].split("\ndef ")[0]
        finish_body = webauthn.split("def finish_registration")[1].split("\ndef ")[0]
        assert "verify_password_with_lockout" in begin_body, (
            "the passkey register begin rides the shared verifier"
        )
        assert "verify_password_with_lockout" in finish_body, (
            "the passkey register finish rides the shared verifier"
        )
