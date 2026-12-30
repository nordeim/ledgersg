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

P132/M-06 — the dual-read rotation window: ``AP_ENCRYPTION_KEY_PREVIOUS``
(decrypt-only, default empty) keeps tokens sealed under the OLD key
transmitting while the operator rotates — ``seal`` always uses the
PRIMARY (new writes rotate forward), ``unseal`` tries the primary and
then the previous key. The rotation runbook is DEPLOYMENT §12.6; the
boot gate (``ledgersg.E097`` in production.py) fail-closes the
missing-key / rotation-drift shapes.
"""

from __future__ import annotations

import logging

from cryptography.fernet import Fernet, InvalidToken

from common.exceptions import ValidationError

logger = logging.getLogger(__name__)

_ENC_PREFIX = "enc:"


def _keys_from_settings() -> tuple[str, str]:
    """The (primary, previous) key pair off the settings (the previous
    key is decrypt-only — the rotation window)."""
    from django.conf import settings as dj_settings

    primary = getattr(dj_settings, "AP_ENCRYPTION_KEY", "") or ""
    previous = getattr(dj_settings, "AP_ENCRYPTION_KEY_PREVIOUS", "") or ""
    return primary, previous


def _fernet(key: str) -> Fernet:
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


def _fernet_pair() -> tuple[Fernet | None, Fernet | None]:
    """The (primary, previous) Fernet pair; the previous key is
    optional (empty = no rotation window)."""
    primary, previous = _keys_from_settings()
    return (
        _fernet(primary) if primary else None,
        _fernet(previous) if previous else None,
    )


def seal(plaintext: str) -> str:
    """Wrap a credential in the envelope: ``enc:<fernet token>``.

    The PRIMARY key only — new writes rotate forward (the previous key
    is decrypt-only by design).
    """
    if plaintext.startswith(_ENC_PREFIX):
        return plaintext  # already sealed (an idempotent re-save)
    primary, _ = _keys_from_settings()
    fernet = _fernet(primary)  # the typed missing/invalid error (fail closed)
    token = fernet.encrypt(plaintext.encode()).decode()
    return f"{_ENC_PREFIX}{token}"


def unseal(stored: str | None) -> str:
    """Recover the credential: a sealed token decrypts (the primary
    key first, then the previous key — the dual-read rotation window);
    a legacy plaintext value passes through (the pre-envelope rows keep
    transmitting)."""
    if not stored:
        return ""
    if not stored.startswith(_ENC_PREFIX):
        return stored
    primary, previous = _fernet_pair()
    token = stored[len(_ENC_PREFIX) :].encode()
    for fernet in (primary, previous):
        if fernet is None:
            continue
        try:
            return fernet.decrypt(token).decode()
        except InvalidToken:
            continue
    # P331 (r4's I-01, the same class as the MFA envelope): the client
    # body is GENERIC and typed — the operator detail is on the log.
    logger.error(
        "ap credential undecryptable: the AP_ENCRYPTION_KEY (and "
        "AP_ENCRYPTION_KEY_PREVIOUS, if set in the rotation window) does "
        "not match the sealed value — a rotated key needs re-sealing the "
        "credential (see DEPLOYMENT §12.6)"
    )
    raise ValidationError(
        "The stored AP credential cannot be decrypted — contact your "
        "administrator.",
        code="ap_credential_undecryptable",
    )


def is_sealed(stored: str | None) -> bool:
    """Whether a stored value already carries the envelope."""
    return stored is not None and stored.startswith(_ENC_PREFIX)
