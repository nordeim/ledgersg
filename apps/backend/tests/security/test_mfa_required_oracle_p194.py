"""
P194 (report 1's M-2) — the ``mfa_required`` oracle posture: the honest
doc + the device-scoped no-code charge.

The audit's live finding (Verified): a CORRECT password with a confirmed
device and no code answers the typed ``mfa_required`` while a wrong
password answers ``invalid_credentials`` — the response IS a password
verdict oracle, contradicting the module docstring's claim
("``mfa_required`` never leaks the password validity") and the API
guide's P136 addendum. The counter also resets on the correct password
BEFORE the gate, so the account lockout never accumulates on probing.

The P194 decision (the plan §1.2 — the threat-model minute):

* DOC-CORRECT: the two-request login IS the intended universal UX (the
  web login page branches on the code and resubmits; NIST 800-63B
  accepts challenge-after-password). The claim surfaces move to the
  honest wording — ``mfa_required`` FOLLOWS a correct password; the
  second factor then bounds the attacker.
* THE THROTTLE the audit itself suggests ("a per-account throttle for
  correct-password, no-code responses"): the no-code path joins the
  device-scoped 5-strike counter (``_record_wrong_code``'s own
  accounting) — a legitimate two-request login's SUCCESS resets the
  window (zero UX cost); a prober accumulates to the same lock ladder
  as wrong codes (the oracle becomes rate-limited to the P194/M-3
  ladder's budget).
"""

from __future__ import annotations

import pytest

from apps.core.models import AppUser, TotpDevice
from apps.core.services import mfa_service

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
LOGIN = "/api/v1/auth/login/"


def _armed(test_user: AppUser):
    import pyotp

    secret = mfa_service.begin_enrollment(test_user, _OLD_PW)["secret"]
    mfa_service.confirm_enrollment(test_user, pyotp.TOTP(secret).now(), _OLD_PW)
    return secret


def _login(api_client, test_user, *, password: str, totp_code: str | None = None):
    payload = {"email": test_user.email, "password": password}
    if totp_code is not None:
        payload["totp_code"] = totp_code
    return api_client.post(LOGIN, payload, format="json")


def _device(test_user: AppUser) -> TotpDevice:
    row = TotpDevice.objects.filter(user=test_user, revoked_at=None).first()
    assert row is not None
    row.refresh_from_db()
    return row


# ---------------------------------------------------------------------------
# 1. the doc-correct rows (the claim surfaces)
# ---------------------------------------------------------------------------


class TestTheOraclePostureDocP194:
    def test_the_module_docstring_carries_the_honest_wording(self) -> None:
        from pathlib import Path

        text = Path(mfa_service.__file__).read_text(encoding="utf-8")
        assert "never leaks the password validity" not in text, (
            "the false no-oracle claim is gone from the module docstring"
        )
        assert "FOLLOWS a correct password" in text, (
            "the honest posture is documented (the MFA factor bounds the "
            "attacker — the challenge-after-password shape NIST accepts)"
        )

    def test_the_auth_service_comment_carries_the_honest_wording(self) -> None:
        from pathlib import Path

        from apps.core.services import auth_service

        text = Path(auth_service.__file__).read_text(encoding="utf-8")
        assert "the mfa_required refusal never leaks the password validity" not in text
        assert "FOLLOWS a correct password" in text

    def test_the_guide_carries_the_honest_wording(self) -> None:
        from pathlib import Path

        guide = Path(__file__).resolve().parents[4] / "API_CLI_Usage_Guide.md"
        text = guide.read_text(encoding="utf-8")
        assert "the password verdict is never leaked — no oracle" not in text, (
            "the guide's P136 addendum's false claim is gone"
        )


# ---------------------------------------------------------------------------
# 2. the no-code charge (the audit's own throttle suggestion)
# ---------------------------------------------------------------------------


class TestTheNoCodeChargeP194:
    def test_a_correct_password_without_code_charges_the_device(self, api_client, test_user):
        _armed(test_user)
        response = _login(api_client, test_user, password=_OLD_PW)
        assert response.status_code == 401, response.data
        assert response.data["error"]["code"] == "mfa_required", (
            "the two-request login UX is unchanged (the challenge "
            "renders — the legitimate user resubmits with the code)"
        )
        assert _device(test_user).failed_attempts == 1, (
            "the no-code probe joins the device-scoped counter (the "
            "oracle's rate budget)"
        )

    def test_the_two_request_login_still_succeeds_and_resets(self, api_client, test_user) -> None:
        import time

        import pyotp

        secret = _armed(test_user)

        probe = _login(api_client, test_user, password=_OLD_PW)
        assert probe.status_code == 401
        assert probe.data["error"]["code"] == "mfa_required"
        assert _device(test_user).failed_attempts == 1

        # the legitimate second half: the strictly-later-timestep code
        # (the enrollment consumed the current step)
        next_step = (int(time.time() // 30) + 1) * 30
        second = _login(
            api_client, test_user, password=_OLD_PW,
            totp_code=pyotp.TOTP(secret).at(next_step),
        )
        assert second.status_code == 200, second.data
        assert _device(test_user).failed_attempts == 0, (
            "the legitimate two-request login's SUCCESS resets the "
            "window — the charge costs the honest user nothing"
        )

    def test_five_no_code_probes_lock_the_device(self, api_client, test_user) -> None:
        _armed(test_user)
        for _ in range(5):
            response = _login(api_client, test_user, password=_OLD_PW)
        assert response.data["error"]["code"] == "mfa_required", (
            "the fifth probe's own answer is the challenge (the lock "
            "landed mid-charge)"
        )
        assert _device(test_user).lock_count == 1, "the P194/M-3 ladder arms"
        sixth = _login(api_client, test_user, password=_OLD_PW)
        assert sixth.data["error"]["code"] == "mfa_locked", (
            "the locked device answers mfa_locked first — the no-code "
            "oracle is rate-limited by the same 5-strike ladder as "
            "wrong codes"
        )

    def test_a_wrong_password_does_not_charge_the_device(self, api_client, test_user) -> None:
        _armed(test_user)
        response = _login(api_client, test_user, password="definitely-wrong")
        assert response.data["error"]["code"] == "invalid_credentials"
        assert _device(test_user).failed_attempts == 0, (
            "the charge is the MFA-tier's own budget — the account "
            "lockout's counter (the password verdict's own accounting) "
            "stays its own ledger"
        )
