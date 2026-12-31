"""P179 / Leg B (audit report 1's AUD-01, the HIGH find — the passkey
login bypass, confirmed by the audit's executed R1 and re-confirmed by
code read at ``auth_service.login_user``'s else-branch):

``if not totp_code and webauthn_service.has_live_credential(user.id):``
— the passkey enforcement depended on what the CLIENT chose to send: a
passkey-only account (no confirmed TOTP device) submitting password +
ANY non-empty ``totp_code`` made the guard False and the flow fell
through to ``generate_tokens()`` — a full JWT pair on password alone.
The passkey factor added no protection at the password-login endpoint
for exactly the population it exists to protect.

The fix (the auditors' own shape): the enforcement must not depend on
the client's payload — the ``not totp_code`` conjunct is removed; the
branch refuses the passkey-only caller with the typed
``webauthn_required`` whatever the payload carried.

Pins the two contract halves:
- the R1 regression row (the audit's own repro: password + junk
  ``totp_code`` on a passkey-only account must answer the typed
  ``webauthn_required``, never mint tokens);
- the sibling-bypass row (``webauthn/login/begin`` — the OTHER door a
  bypass could hide behind — mints assertion options, never tokens).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from tests.security.test_webauthn_p139 import (
    _OLD_PW,
    LOGIN,
    LOGIN_BEGIN,
    _enroll_passkey,
)

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


class TestThePasskeyLoginBypassP179:
    def test_password_plus_junk_totp_code_is_refused_typed(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """R1 (the audit's executed repro, RED at base): a passkey-only
        account submitting the correct password + a junk ``totp_code``
        ("000000") must answer the typed ``webauthn_required`` — the
        enforcement never depended on the client's payload."""
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "000000",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
            "BYPASS: password-only login minted tokens (AUD-01)"
            if response.status_code == status.HTTP_200_OK
            else f"unexpected status {response.status_code}"
        )
        assert response.data["error"]["code"] == "webauthn_required"

    def test_password_plus_junk_totp_code_mints_no_tokens(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """The same attack's payload half: the response never carries the
        token pair (the access/refresh keys are absent)."""
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "000000",
            },
            format="json",
        )
        data = dict(response.data)
        assert "access" not in data and "refresh" not in data, (
            "the bypass minted the token pair (AUD-01's impact half)"
        )

    def test_the_login_begin_sibling_mints_no_tokens(self, api_client, test_user) -> None:
        """The sibling door: ``webauthn/login/begin`` (password-verified)
        mints the assertion options — never the token pair; a bypass
        cannot hide behind the begin endpoint either."""
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, (
            "the begin endpoint itself stays the happy path"
        )
        data = dict(response.data)
        assert "access" not in data and "refresh" not in data, (
            "the begin endpoint minted tokens (the sibling bypass)"
        )

    def test_the_totp_factor_precedence_row_is_untouched(self, api_client, test_user) -> None:
        """The precedence contract (P136/P139): a user with BOTH factors
        submitting password + a TOTP code stays on the TOTP path — the
        webauthn gate never fires for the confirmed-TOTP population."""
        from tests.security.test_webauthn_p139 import _enroll_totp

        _enroll_totp(test_user)
        # P336/A1: the passkey joins a factor-holding account inside a
        # factor_add window (the password lane's precedence is the subject)
        from tests.security.software_authenticator import arm_factor_add

        _enroll_passkey(test_user, sid=arm_factor_add(test_user))
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": "000000",
            },
            format="json",
        )
        # a wrong TOTP code on the TOTP path: the typed invalid_totp
        # (never webauthn_required — the precedence row)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "invalid_totp"
