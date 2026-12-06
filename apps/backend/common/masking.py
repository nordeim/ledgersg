"""P102/M-03 — the centralized PDPA masking module.

The H-04b NRIC mask lived file-locally in the bank-account serializer
(one seam, one caller); the M-03 remediation generalises it into the ONE
module every read surface consults:

- ``mask_nric``  — the H-04b shape verbatim (first char + last 3,
  e.g. ``S***67A``), moved here from
  ``apps/banking/serializers/bank_account.py`` (byte-identical — that
  serializer re-exports it, its pins stay green).
- ``mask_email`` — the local-part first char + ``***`` + the domain
  (``ahkow@example.com`` -> ``a***@example.com``); the domain stays
  visible because it is the routing fact, not the identity.
- ``mask_phone`` — the NRIC style applied to digits (first char + last
  3, ``91234567`` -> ``9***567``).

The write-path guard (a masked echo containing ``*`` must never persist
— the H-04b doctrine) is :func:`contains_mask_characters`, enforced by
the contact write serializers the same way the bank serializer enforces
its own.
"""

from __future__ import annotations


def mask_nric(value: str | None) -> str | None:
    """H-04b: mask NRIC-type identifiers on read; others pass through."""
    if value:
        cleaned = str(value)
        if len(cleaned) >= 4:
            return f"{cleaned[0]}{'*' * (len(cleaned) - 4)}{cleaned[-3:]}"
        return "*" * len(cleaned)
    return value


def mask_email(value: str | None) -> str | None:
    """Mask an email for a PII-blind read: keep the local part's first
    character and the domain (the routing fact), star the rest with a
    fixed three stars (the local-part length is itself a leak)."""
    if not value:
        return value
    cleaned = str(value)
    if "@" not in cleaned:
        # not a parseable address (free text never lands here, but the
        # mask degrades safely)
        return "*" * len(cleaned)
    local, domain = cleaned.split("@", 1)
    if not local:
        return f"@{domain}"
    return f"{local[0]}{'*' * 3}@{domain}"


def mask_phone(value: str | None) -> str | None:
    """Mask a phone number the NRIC way: first char + last 3 visible."""
    return mask_nric(value)


def contains_mask_characters(value: str | None) -> bool:
    """The write-path guard: a masked read echoed back through a write
    must never persist the mask characters into the stored identifier."""
    return bool(value) and "*" in str(value)
