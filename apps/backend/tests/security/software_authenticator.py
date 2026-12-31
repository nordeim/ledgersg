"""P139 — the software authenticator (the test-side WebAuthn client).

The probe (this sprint's de-risk leg, run live against
``webauthn==3.0.1``'s real verifier) proved an ES256 software
authenticator satisfies both ceremonies: the ``none``-format
attestation passes ``verify_registration_response``, and the
spec-correct signature — the ES256 assertion signs
``authenticatorData || SHA-256(clientDataJSON)``, in THAT order —
passes ``verify_authentication_response``.

The house doctrine rides here: the tests never hand-roll a fake
"verified" flag — every ceremony in the suite goes through the
library's real verification with a REAL EC key pair (the same
proof shape the CDP virtual authenticator gives the e2e layer).
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
from typing import TYPE_CHECKING, Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

if TYPE_CHECKING:  # pragma: no cover - the annotation-only import
    from apps.core.models import AppUser


def _b64url(raw: bytes) -> str:
    """The unpadded base64url of the raw bytes (the WebAuthn wire shape)."""
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64url_decode(value: str) -> bytes:
    """The inverse of ``_b64url`` (the padding-tolerant read)."""
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def _cose_es256(pub: ec.EllipticCurvePublicKey) -> bytes:
    """The COSE Key EC2 map (RFC 9052): {1:2, 3:-7, -1:1, -2:x, -3:y}.

    The canonical CBOR encoding of the six-integer map — the same
    bytes a browser authenticator ships in the attestation object.
    """
    import cbor2

    nums = pub.public_numbers()
    return cbor2.dumps(
        {
            1: 2,  # kty: EC2
            3: -7,  # alg: ES256
            -1: 1,  # crv: P-256
            -2: nums.x.to_bytes(32, "big"),
            -3: nums.y.to_bytes(32, "big"),
        }
    )


class SoftwareAuthenticator:
    """A deterministic-in-shape, random-in-key WebAuthn client.

    One instance = one credential (the private key + the credential id
    are minted at construction). The registration ceremony:
    ``registration_response(challenge)``; the assertion ceremony:
    ``assertion_response(challenge, sign_count)`` — both return the
    JSON-shaped payload the browser would POST (id/rawId/response
    with the base64url encodings the library's verifiers parse).
    """

    def __init__(self, rp_id: str, origin: str, user_id: bytes | str) -> None:
        self.rp_id = rp_id
        self.origin = origin
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        self.credential_id = os.urandom(32)
        self.user_id = user_id.encode() if isinstance(user_id, str) else user_id

    # -- the shared authenticatorData builder ------------------------------

    def _auth_data(
        self,
        sign_count: int,
        include_credential: bool,
        user_verified: bool = True,
    ) -> bytes:
        """rpIdHash || flags || signCount [|| attestedCredentialData].

        Flags: UP (0x01) + UV (0x04) by default — the probe's shape;
        the registration adds AT (0x40) for the attested credential
        data. P172 (audit 1's M-01): ``user_verified=False`` clears the
        UV bit (flags 0x01) — the UV-less authenticator class the
        refusal tests need (a platform authenticator whose verification
        step was skipped, e.g. an unattended device with UV disabled).
        """
        rp_id_hash = hashlib.sha256(self.rp_id.encode()).digest()
        base = 0x01 if not user_verified else 0x05
        flags = (base | 0x40) if include_credential else base
        data = rp_id_hash + bytes([flags]) + sign_count.to_bytes(4, "big")
        if include_credential:
            aaguid = b"\x00" * 16
            data += aaguid
            data += len(self.credential_id).to_bytes(2, "big")
            data += self.credential_id
            data += _cose_es256(self.private_key.public_key())
        return data

    def _client_data(self, type_: str, challenge: bytes) -> bytes:
        return json.dumps(
            {
                "type": type_,
                "challenge": _b64url(challenge),
                "origin": self.origin,
            },
            separators=(",", ":"),
        ).encode()

    # -- the registration ceremony ----------------------------------------

    def registration_response(self, challenge: bytes) -> dict[str, Any]:
        """The ``none``-format attestation (fmt/attStmt/authData) — the
        payload ``navigator.credentials.create`` resolves to, as the
        browser would serialize it for the finish POST."""
        import cbor2

        client_data = self._client_data("webauthn.create", challenge)
        adata = self._auth_data(0, include_credential=True)
        attestation_object = cbor2.dumps(
            {
                "fmt": "none",
                "attStmt": {},
                "authData": adata,
            }
        )
        return {
            "id": _b64url(self.credential_id),
            "rawId": _b64url(self.credential_id),
            "type": "public-key",
            "response": {
                "clientDataJSON": _b64url(client_data),
                "attestationObject": _b64url(attestation_object),
            },
        }

    # -- the assertion ceremony -------------------------------------------

    def assertion_response(
        self,
        challenge: bytes,
        sign_count: int,
        user_verified: bool = True,
    ) -> dict[str, Any]:
        """The assertion payload — ``navigator.credentials.get``'s
        resolved shape: authenticatorData + the signature over
        ``authenticatorData || SHA-256(clientDataJSON)`` + the
        userHandle (the discoverable-credential marker). P172: the
        ``user_verified`` switch (default True — the probe's shape)
        builds the UV-less assertion the M-01 refusal test needs."""
        client_data = self._client_data("webauthn.get", challenge)
        adata = self._auth_data(
            sign_count, include_credential=False, user_verified=user_verified
        )
        # the assertion signs authenticatorData FIRST, then the
        # clientDataHash (the probe's verified order — reversed at the
        # first attempt, caught by the library's verifier)
        to_sign = adata + hashlib.sha256(client_data).digest()
        signature = self.private_key.sign(to_sign, ec.ECDSA(hashes.SHA256()))
        return {
            "id": _b64url(self.credential_id),
            "rawId": _b64url(self.credential_id),
            "type": "public-key",
            "response": {
                "clientDataJSON": _b64url(client_data),
                "authenticatorData": _b64url(adata),
                "signature": _b64url(signature),
                "userHandle": _b64url(self.user_id),
            },
        }


# the module's own re-exports (the suites import the pair)
b64url = _b64url
b64url_decode = _b64url_decode


# P336/A1 (the 2026-12-31_1 report's MFA-01): a factor-HOLDING actor's
# enrolment — a second passkey, a passkey beside a confirmed TOTP
# device, a TOTP device beside a passkey — needs a ``factor_add``
# step-up window stamped for the calling lineage. The fixture stamps the
# window for ``sid`` and returns the sid to thread through the enrolment
# pair; a factor-less actor's FIRST enrolment ignores it (the exemption
# in ``mfa_service.require_step_up``: the enrolment is the remedy).
FACTOR_ADD_SID = "sid-factor-add-fixture"


def arm_factor_add(user: AppUser, sid: str = FACTOR_ADD_SID) -> str:
    from django.utils import timezone as dj_tz

    # the row class is read off the instance (the module stays importable
    # without Django setup — its standalone-probe contract)
    user.__class__.objects.filter(pk=user.pk).update(
        mfa_step_up_at=dj_tz.now(),
        mfa_step_up_sid=sid,
        mfa_step_up_scope="factor_add",
    )
    return sid
