"""P97 — the AP-secret envelope (audits A15 + report-2's H-02).

``core.organisation_peppol_settings.access_point_api_key`` is the
Access-Point bearer credential. The schema's own comment says "should
be encrypted at application level"; the pre-P97 code stored it
plaintext and read it plaintext at transmission time.

The envelope: a Fernet token under the ``enc:`` prefix, keyed by the
``AP_ENCRYPTION_KEY`` setting (a Fernet key, env-driven; the dev/testing
profiles set labelled throwaways). ``seal`` refuses to run without the
key (fail closed — a credential cannot be stored unsealed silently);
``unseal`` passes legacy plaintext values through unchanged (existing
rows keep transmitting) and raises a typed error on a token it cannot
decrypt (a rotated key without re-sealing — never hand back garbage).
"""

from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken

from common.exceptions import ValidationError

_ENC_PREFIX = "enc:"


def _fernet() -> Fernet:
    from django.conf import settings as dj_settings

    key = getattr(dj_settings, "AP_ENCRYPTION_KEY", "") or ""
    if not key:
        raise ValidationError(
            "AP_ENCRYPTION_KEY is not set — the AP credential cannot be "
            "sealed without the envelope key (set it in the environment; "
            "never store AP keys unsealed).",
            code="ap_encryption_key_missing",
        )
    try:
        return Fernet(key.encode() if isinstance(key, str) else key)
    except (ValueError, TypeError) as exc:
        raise ValidationError(
            "AP_ENCRYPTION_KEY is not a valid Fernet key (generate one with "
            '`python -c "from cryptography.fernet import Fernet; '
            'print(Fernet.generate_key().decode())"`).',
            code="ap_encryption_key_invalid",
        ) from exc


def seal(plaintext: str) -> str:
    """Wrap a credential in the envelope: ``enc:<fernet token>``."""
    if plaintext.startswith(_ENC_PREFIX):
        return plaintext  # already sealed (an idempotent re-save)
    token = _fernet().encrypt(plaintext.encode()).decode()
    return f"{_ENC_PREFIX}{token}"


def unseal(stored: str | None) -> str:
    """Recover the credential: a sealed token decrypts; a legacy
    plaintext value passes through (the pre-envelope rows keep
    transmitting)."""
    if not stored:
        return ""
    if not stored.startswith(_ENC_PREFIX):
        return stored
    try:
        return _fernet().decrypt(stored[len(_ENC_PREFIX) :].encode()).decode()
    except InvalidToken as exc:
        raise ValidationError(
            "The stored AP credential cannot be decrypted — the "
            "AP_ENCRYPTION_KEY does not match the sealed value (a rotated "
            "key needs re-sealing the credential).",
            code="ap_credential_undecryptable",
        ) from exc


def is_sealed(stored: str | None) -> bool:
    """Whether a stored value already carries the envelope."""
    return stored is not None and stored.startswith(_ENC_PREFIX)
