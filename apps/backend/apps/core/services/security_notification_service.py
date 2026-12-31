"""P211 — the out-of-band security-notification seam (audit report 1's
F-09, the LOW row that waited on the owner's SMTP side through
P207/P209/P210 — the AgentMail credentials arrived this session).

The audit's finding: "No out-of-band notification for security events …
MFA disable, recovery-code consumption and device lock write audit rows
only. A legitimate user is never told about repeated TOTP failures, a
lock, or a recovery code being burned. Fix: transactional email on
MFA_DEVICE_LOCKED, MFA_DISABLED, recovery-code use (and 'N codes left')."

The seam rides the PROVEN substrate — the P197 generic email outbox
(``email_outbox_service.send_via_outbox``): queue-in-transaction +
best-effort dispatch. The availability doctrine holds end-to-end: a
transport failure NEVER fails the business request (the outbox row
stays PENDING for the ``dispatch_email_outbox`` drain), and this seam
swallows even the queue-write failure (the breach-alert precedent's
calm doctrine — the audit row inside the business transaction is the
fail-closed evidence; the email is the courtesy that must never break
the operation it observes).

The notification sites (each measures its own context):

- ``notify_totp_device_locked(user, locked_until)`` — the TOTP arm's
  lock transition (``mfa_service._record_wrong_code``);
- ``notify_passkey_locked(user, locked_until)`` — the passkey twin's
  lock (``webauthn_service._charge_required_probe``; the arm word carries
  the differentiator);
- ``notify_mfa_disabled(user)`` — the disarm (after ``deactivate``'s
  atomic tail: the audit row is the fail-closed evidence inside the
  transaction; the notification fires after — a courtesy that never
  rolls a completed disarm back);
- ``notify_recovery_code_used(user, remaining)`` — the single-use
  consume with the audit's own "N codes left" count.

P336/A6 (the 2026-12-31_1 report's MFA-05) adds the two factor-ADDED
sites — the disarm's mirror: a user whose stolen session enrolled a new
authenticator or passkey (the P147 password re-auth seam) was never told
a second factor now guards the account.

- ``notify_mfa_enabled(user)`` — the TOTP arming (after
  ``mfa_service.confirm_enrollment``'s atomic tail: the MFA_ENABLED row
  is the fail-closed evidence inside the transaction; the notice is the
  courtesy AFTER it — the ``notify_mfa_disabled`` placement);
- ``notify_passkey_added(user)`` — the planting (after
  ``webauthn_service.finish_registration``'s atomic block — never inside
  the critical re-raise path).
"""

from __future__ import annotations

import logging
from typing import Any

from django.template.loader import render_to_string
from django.utils import timezone

from apps.core.models import EmailOutbox
from apps.core.services import email_outbox_service

logger = logging.getLogger(__name__)


def _minutes_until(locked_until: Any) -> int:
    """The honest window figure — the minutes rounded UP from now (the
    ladder's own rung pick; a '15 minutes' lock reads 14:59 as 15)."""
    delta = locked_until - timezone.now()
    seconds = max(0, int(delta.total_seconds()))
    return max(1, -(-seconds // 60))


def _notify(
    user: Any,
    kind: str,
    subject: str,
    template_name: str,
    context: dict[str, Any],
) -> None:
    """The one seam every site rides: render the plain-text template,
    hand the message to the outbox (queue + best-effort dispatch), and
    swallow ANY failure (the calm doctrine — the audit row inside the
    business transaction is the fail-closed evidence; this email is the
    courtesy)."""
    try:
        body = render_to_string(template_name, context)
    except Exception:  # noqa: BLE001 — the calm doctrine starts at the render
        logger.warning(
            "security notification template render FAILED kind=%s "
            "template=%s — the audit row stands",
            kind,
            template_name,
            exc_info=True,
        )
        return
    try:
        email_outbox_service.send_via_outbox(
            kind,
            user.email,
            subject,
            body,
            user=user,
        )
    except Exception:  # noqa: BLE001 — the calm doctrine: the availability row (the business request never fails on the courtesy)
        logger.warning(
            "security notification send FAILED kind=%s user=%s — the "
            "audit row stands",
            kind,
            getattr(user, "id", "?"),
            exc_info=True,
        )


def notify_totp_device_locked(user: Any, locked_until: Any) -> None:
    """The TOTP lock notice — the body carries the unlock window's
    minutes and the recovery-code escape."""
    _notify(
        user,
        EmailOutbox.KIND_MFA_DEVICE_LOCKED,
        "Security alert: your LedgerSG authenticator is locked",
        "core/email/mfa_device_locked_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "arm": "authenticator app (TOTP)",
            "minutes": _minutes_until(locked_until),
        },
    )


def notify_passkey_locked(user: Any, locked_until: Any) -> None:
    """The passkey twin's lock — the same kind, the arm word carries
    the differentiator (the multi-device doctrine's own vocabulary)."""
    _notify(
        user,
        EmailOutbox.KIND_MFA_DEVICE_LOCKED,
        "Security alert: your LedgerSG passkey sign-in is locked",
        "core/email/mfa_device_locked_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "arm": "passkey",
            "minutes": _minutes_until(locked_until),
        },
    )


def notify_mfa_disabled(user: Any) -> None:
    """The disarm notice — the out-of-band confirmation the audit asked
    for (a legitimate user is told their factor is gone)."""
    _notify(
        user,
        EmailOutbox.KIND_MFA_DISABLED,
        "Security alert: multi-factor authentication was disabled",
        "core/email/mfa_disabled_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
        },
    )


def notify_recovery_code_used(user: Any, remaining: int) -> None:
    """The single-use consume notice — the audit's own 'N codes left'."""
    _notify(
        user,
        EmailOutbox.KIND_RECOVERY_CODE_USED,
        "Security alert: a recovery code was used",
        "core/email/recovery_code_used_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "remaining": remaining,
        },
    )


def notify_mfa_enabled(user: Any) -> None:
    """P336/A6 (MFA-05): the arming notice — the disarm's mirror. A
    confirmed authenticator now guards the account; the body carries the
    NOT-YOU remedy (a confirmed device the user never enrolled means the
    password is compromised)."""
    _notify(
        user,
        EmailOutbox.KIND_MFA_ENABLED,
        "Security alert: multi-factor authentication was enabled",
        "core/email/mfa_enabled_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
        },
    )


def notify_passkey_added(user: Any) -> None:
    """P336/A6 (MFA-05): the planting notice — the passkey's own arming
    row. A new device can now sign in to the account; the body carries
    the NOT-YOU remedy (remove the unrecognised passkey, change the
    password)."""
    _notify(
        user,
        EmailOutbox.KIND_MFA_PASSKEY_ADDED,
        "Security alert: a new passkey was added",
        "core/email/passkey_added_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
        },
    )
