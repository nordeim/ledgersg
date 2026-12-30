"""P331 / Wave B — the WebAuthn/MFA hygiene family (the 2026-12-29
audit report 4's I-01 code rows, validated at source).

B1 — ``finish_registration`` reads the client's advisory ``transports``
list straight into ``",".join(...)``: a malformed entry (a number, a
null) raises ``TypeError`` AFTER a successful attestation verification
— a 500 where the ceremony had already succeeded. The transports are
advisory metadata (py_webauthn 3.0.1's parser passes a malformed list
through — proven in-step); the fix keeps the string members only.

B2 — the ``mfa_secret_undecryptable`` / ``ap_credential_undecryptable``
refusals name the envelope KEYS and the runbook section in the
user-facing 400 — operator detail in the client's body. The fix: a
generic message to the client (the typed ``code`` unchanged), the
operator detail on the server log at ERROR (the P184 loud-swallow
contract — never silent, never in the client's body).
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from cryptography.fernet import Fernet
from django.test import override_settings

from common import ap_crypto, mfa_crypto
from common.exceptions import ValidationError as AppValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _fresh_key() -> str:
    return Fernet.generate_key().decode()


class TestTheTransportsAreAdvisoryP331:
    def test_b1_a_malformed_transports_entry_never_500s_the_finish(
        self, test_user: AppUser
    ) -> None:
        """THE row: ``["usb", 7, None, "hybrid"]`` — the string members
        land, the rest is dropped, the credential is registered."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import (
            SoftwareAuthenticator,
            b64url_decode,
        )
        from tests.security.test_webauthn_p139 import ORIGIN, RP_ID

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        options = cast("dict[str, object]", begin["public_key"])
        challenge = b64url_decode(cast("str", options["challenge"]))
        authenticator = SoftwareAuthenticator(
            rp_id=RP_ID, origin=ORIGIN, user_id=test_user.id.bytes
        )
        payload = authenticator.registration_response(challenge)
        response = cast("dict[str, object]", payload["response"])
        response["transports"] = ["usb", 7, None, "hybrid"]
        result = webauthn_service.finish_registration(
            test_user, payload, "testpassword123"
        )
        assert "credential" in result
        row = WebauthnCredential.objects.filter(
            user=test_user, revoked_at=None
        ).first()
        assert row is not None
        assert row.transports == "usb,hybrid"

    def test_b1_b_a_bare_string_is_one_transport(self, test_user: AppUser) -> None:
        """A client that sends ``"usb"`` (a bare string) lands ONE
        transport — never the per-character split a naive ``list()``
        would produce."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import (
            SoftwareAuthenticator,
            b64url_decode,
        )
        from tests.security.test_webauthn_p139 import ORIGIN, RP_ID

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        options = cast("dict[str, object]", begin["public_key"])
        challenge = b64url_decode(cast("str", options["challenge"]))
        authenticator = SoftwareAuthenticator(
            rp_id=RP_ID, origin=ORIGIN, user_id=test_user.id.bytes
        )
        payload = authenticator.registration_response(challenge)
        response = cast("dict[str, object]", payload["response"])
        response["transports"] = "usb"
        webauthn_service.finish_registration(test_user, payload, "testpassword123")
        row = WebauthnCredential.objects.filter(
            user=test_user, revoked_at=None
        ).first()
        assert row is not None and row.transports == "usb"

    def test_b1_c_only_malformed_members_land_null(self, test_user: AppUser) -> None:
        """No string member at all → the nullable column stays NULL
        (the pre-P331 '' shape would have been a non-null empty
        string)."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import (
            SoftwareAuthenticator,
            b64url_decode,
        )
        from tests.security.test_webauthn_p139 import ORIGIN, RP_ID

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        options = cast("dict[str, object]", begin["public_key"])
        challenge = b64url_decode(cast("str", options["challenge"]))
        authenticator = SoftwareAuthenticator(
            rp_id=RP_ID, origin=ORIGIN, user_id=test_user.id.bytes
        )
        payload = authenticator.registration_response(challenge)
        response = cast("dict[str, object]", payload["response"])
        response["transports"] = [7, None, {"x": 1}]
        webauthn_service.finish_registration(test_user, payload, "testpassword123")
        row = WebauthnCredential.objects.filter(
            user=test_user, revoked_at=None
        ).first()
        assert row is not None and row.transports is None


class TestTheUndecryptableRefusalCarriesNoOperatorDetailP331:
    """The two envelopes, one contract: the client body is generic and
    typed; the operator detail is on the server log."""

    @pytest.mark.parametrize("envelope", ["mfa", "ap"])
    def test_b2_the_body_is_generic_the_log_carries_the_detail(
        self,
        envelope: str,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        key_a, key_b = _fresh_key(), _fresh_key()
        if envelope == "mfa":
            with override_settings(
                MFA_ENCRYPTION_KEY=key_a, MFA_ENCRYPTION_KEY_PREVIOUS=""
            ):
                sealed = mfa_crypto.seal("secret-a")
            override = override_settings(
                MFA_ENCRYPTION_KEY=key_b, MFA_ENCRYPTION_KEY_PREVIOUS=""
            )
            expected = ("mfa_secret_undecryptable", "MFA_ENCRYPTION_KEY", "§12.9")
        else:
            with override_settings(
                AP_ENCRYPTION_KEY=key_a, AP_ENCRYPTION_KEY_PREVIOUS=""
            ):
                sealed = ap_crypto.seal("secret-a")
            override = override_settings(
                AP_ENCRYPTION_KEY=key_b, AP_ENCRYPTION_KEY_PREVIOUS=""
            )
            expected = ("ap_credential_undecryptable", "AP_ENCRYPTION_KEY", "§12.6")
        code, key_name, runbook = expected
        module = mfa_crypto if envelope == "mfa" else ap_crypto
        unseal = module.unseal
        # the recording logger: the assertion is about OUR logger.error
        # call, never about the suite's logging config (another test in
        # a selection may reconfigure or disable loggers).
        errors: list[str] = []
        monkeypatch.setattr(
            module,
            "logger",
            SimpleNamespace(error=lambda msg, *a, **k: errors.append(msg % a if a else msg)),
        )
        with override, pytest.raises(AppValidationError) as exc:
            unseal(sealed)
        message = str(exc.value)
        assert exc.value.code == code, "the typed code is the client's contract"
        assert "cannot be decrypted" in message
        for operator_detail in (key_name, "ENCRYPTION_KEY", "DEPLOYMENT", "§"):
            assert operator_detail not in message, (
                f"{operator_detail!r} is operator detail — it must not "
                f"reach the client body: {message!r}"
            )
        assert errors, "the refusal must be LOUD on the server log"
        joined = " ".join(errors)
        assert key_name in joined and runbook in joined, (
            "the operator detail (the key names, the runbook section) "
            "belongs on the server log"
        )
