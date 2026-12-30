"""P136 (audit 2's H-02) — the MFA-secret envelope.

``core.totp_device.secret`` carries the RFC-6238 shared secret — the
one credential that generates every future OTP. The envelope: a
Fernet token under the ``enc:`` prefix, keyed by the
``MFA_ENCRYPTION_KEY`` setting (a Fernet key, env-driven; the
dev/testing profiles set labelled throwaways) — the exact P97/P132
AP-secret doctrine applied to the second credential class.

``MFA_ENCRYPTION_KEY_PREVIOUS`` (decrypt-only, default empty) is the
same rotation window: devices sealed under the OLD key keep verifying
while the operator rotates — ``seal`` always uses the PRIMARY. The
production boot gate (``ledgersg.E098`` in production.py) fail-closes
the missing-key / rotation-drift shapes (the E097 mirror).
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

    primary = getattr(dj_settings, "MFA_ENCRYPTION_KEY", "") or ""
    previous = getattr(dj_settings, "MFA_ENCRYPTION_KEY_PREVIOUS", "") or ""
    return primary, previous


def _fernet(key: str) -> Fernet:
    if not key:
        raise ValidationError(
            "MFA_ENCRYPTION_KEY is not set — the TOTP secret cannot be "
            "sealed without the envelope key (set it in the environment; "
            "never store MFA secrets unsealed).",
            code="mfa_encryption_key_missing",
        )
    try:
        return Fernet(key.encode() if isinstance(key, str) else key)
    except (ValueError, TypeError) as exc:
        raise ValidationError(
            "MFA_ENCRYPTION_KEY is not a valid Fernet key (generate one with "
            ' `python -c "from cryptography.fernet import Fernet; '
            'print(Fernet.generate_key().decode())"`).',
            code="mfa_encryption_key_invalid",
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
    """Wrap the TOTP secret in the envelope: ``enc:<fernet token>``.

    The PRIMARY key only — new writes rotate forward (the previous key
    is decrypt-only by design).
    """
    if plaintext.startswith(_ENC_PREFIX):
        # P161 (audit 2's L-05): the re-seal observability — the
        # idempotent return is convenient BY DESIGN, but a SILENT
        # double-seal can mask a caller bug (the caller may be
        # re-saving an already-sealed secret); the debug record is
        # the observable, the return is UNCHANGED.
        logger.debug(
            "seal(): re-seal of an already-sealed value "
            "(the caller may be double-saving — the idempotent "
            "return is intentional)"
        )
        return plaintext  # already sealed (an idempotent re-save)
    primary, _ = _keys_from_settings()
    fernet = _fernet(primary)  # the typed missing/invalid error (fail closed)
    token = fernet.encrypt(plaintext.encode()).decode()
    return f"{_ENC_PREFIX}{token}"


def unseal(stored: str | None) -> str:
    """Recover the secret: a sealed token decrypts (the primary key
    first, then the previous key — the dual-read rotation window).

    A legacy plaintext value is a HARD failure for the MFA class (there
    are no pre-envelope rows — the table ships WITH the envelope; a
    plaintext secret at rest is exactly the defect the envelope exists
    to prevent, so it is never passed through silently)."""
    if not stored:
        return ""
    if not stored.startswith(_ENC_PREFIX):
        raise ValidationError(
            "The stored TOTP secret is not sealed — refusing to use a "
            "plaintext secret at rest (re-enroll the device; the envelope "
            "is the P136 contract).",
            code="mfa_secret_not_sealed",
        )
    primary, previous = _fernet_pair()
    token = stored[len(_ENC_PREFIX) :].encode()
    for fernet in (primary, previous):
        if fernet is None:
            continue
        try:
            return fernet.decrypt(token).decode()
        except InvalidToken:
            continue
    # P331 (r4's I-01): the client body is GENERIC and typed — the
    # operator detail (the key names, the runbook section) is on the
    # server log, never in a 400 the browser renders.
    logger.error(
        "mfa secret undecryptable: the MFA_ENCRYPTION_KEY (and "
        "MFA_ENCRYPTION_KEY_PREVIOUS, if set in the rotation window) does "
        "not match the sealed value — a rotated key needs re-sealing the "
        "devices (see DEPLOYMENT §12.9; scripts/mfa_reseal_devices.py)"
    )
    raise ValidationError(
        "The stored MFA secret cannot be decrypted — contact your "
        "administrator.",
        code="mfa_secret_undecryptable",
    )


def is_sealed(stored: str | None) -> bool:
    """Whether a stored value already carries the envelope."""
    return stored is not None and stored.startswith(_ENC_PREFIX)
