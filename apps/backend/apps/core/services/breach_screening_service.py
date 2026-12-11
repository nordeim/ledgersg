"""P137/P138 (audit 2's H-02, the second leg) — the breach-corpus
screening service.

The NIST-800-63B breached-password rejection + the login-path email
screen + the security-alert email + the daily sweep — the availability
doctrine throughout: a corpus file that is unset or missing means
screening is OFF (``False``), never a boot gate, never a login blocker.
The alert email + the ``BREACH_ALERT`` audit row are the observability;
the once-stamp on ``core.app_user.breach_alerted_at`` is the dedup.
P141 (the register row 1) escalates the trio: the
``password_reset_required_at`` demand rides the same atomic write, and
``login_user`` refuses a flagged user with the typed
``password_reset_required`` (until a password change clears it).

The corpus shapes (the HIBP export convention): passwords are
sha1-hex-per-line; emails are sha256-hex-of-the-trimmed-lowercased-
address-per-line. Both readers share a small mtime cache — a corpus
file is read once per mtime generation, not per call (a login-path
screen never re-reads a static file).
"""

from __future__ import annotations

import hashlib
import logging
import os
from typing import Any

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger("ledgersg.security")

# the mtime cache: {(path, purpose): (mtime_ns, set-of-hexes)} — a file
# is read once per mtime generation
_CORPUS_CACHE: dict[tuple[str, str], tuple[int, frozenset[str]]] = {}


def _read_corpus(path: str, purpose: str) -> frozenset[str]:
    """The corpus reader: hex digests per line (comments + blanks
    tolerated), mtime-cached; an unset knob or a missing/failed file
    reads as the EMPTY set (screening off — the availability doctrine).
    """
    if not path:
        return frozenset()
    try:
        stat = os.stat(path)
        mtime_ns = stat.st_mtime_ns
    except OSError:
        return frozenset()

    cached = _CORPUS_CACHE.get((path, purpose))
    if cached is not None and cached[0] == mtime_ns:
        return cached[1]

    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        logger.warning("breach corpus %s unreadable — screening off", path)
        return frozenset()

    digests = frozenset(
        line.strip().lower()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    )
    _CORPUS_CACHE[(path, purpose)] = (mtime_ns, digests)
    return digests


def corpus_status(purpose: str) -> dict[str, Any]:
    """P153/M-06 (audit 2's M-06): the corpus gauge — the screening's
    silent-off state made VISIBLE. ``{loaded, corpus_entries}`` — the
    booleans-and-integers-only shape (the unauthenticated health
    surface's hygiene: no paths, no payloads). The availability
    doctrine is UNCHANGED (fail-open at request time stays); this is
    the pager's view, not a gate.
    """
    if purpose not in ("password", "email"):
        raise ValueError(f"unknown corpus purpose: {purpose}")
    path = (
        settings.BREACH_PASSWORD_CORPUS_FILE
        if purpose == "password"
        else settings.BREACH_EMAIL_CORPUS_FILE
    )
    digests = _read_corpus(path, purpose)
    return {
        "loaded": bool(digests),
        "corpus_entries": len(digests),
    }


def is_breached_password(password: str) -> bool:
    """The NIST-800-63B rejection probe: the password's sha1 against the
    password corpus (HIBP export shape)."""
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest()  # noqa: S324 — the HIBP k-anonymity export shape is sha1 by design
    return digest in _read_corpus(
        settings.BREACH_PASSWORD_CORPUS_FILE, "password"
    )


def is_breached_email(email: str) -> bool:
    """The login-screen probe: the trimmed-lowercased address's sha256
    against the email corpus."""
    digest = hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()
    return digest in _read_corpus(settings.BREACH_EMAIL_CORPUS_FILE, "email")


# ---------------------------------------------------------------------------
# the alert trio (the email + the audit row + the once-stamp)
# ---------------------------------------------------------------------------


def _deliver_breach_alert_email(user: Any) -> None:
    """The security-alert email (the ``_deliver_reset_email`` pattern:
    the plain-text template, the DEFAULT_FROM sender, the calm
    doctrine — the caller swallows a delivery failure)."""
    from django.conf import settings as django_settings
    from django.core.mail import EmailMessage
    from django.template.loader import render_to_string

    body = render_to_string(
        "core/email/breach_alert_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "reset_link": f"{django_settings.INVITATION_WEB_URL}/forgot-password",
        },
    )
    message = EmailMessage(
        subject="Security alert: your LedgerSG email address appeared in a data breach",
        body=body,
        from_email=django_settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    message.send()


def _emit_breach_alert_audit(user: Any) -> None:
    """The BREACH_ALERT audit row (auth-shape on core.app_user — the
    P101 precedent; the vocabulary word landed with the v1.2.32
    rung)."""
    from apps.core.models import AuditEventLog

    AuditEventLog.emit(
        user_id=user.id,
        action="BREACH_ALERT",
        entity_schema="core",
        entity_table="app_user",
        entity_id=user.id,
        new_data={"email": user.email},
    )


def _alert_user(user: Any) -> None:
    """The alert trio: the stamps + the email + the audit row (the
    sweep's and the login screen's shared core). P141 escalates the
    trio: the forced-reset demand rides the same atomic write — a
    corpus-hit user's password is presumed compromised (NIST 800-63B
    §5.1.1.2) and the next login is refused with the typed
    ``password_reset_required`` until a password change clears it.

    P179 (audit report 2's H-05): the STAMPS land FIRST — the security
    state (the forced-reset flag + the once-stamp) must never depend on
    notification delivery. The pre-P179 ordering (email → audit →
    stamp) failed OPEN: an SMTP/audit outage skipped the flag entirely
    while the calm catch-all let the login proceed — a presumed
    compromised user logged in without the forced reset, forever. The
    email and the audit row ride the calm doctrine AFTER the state:
    each failure logs a warning, never propagates, never skips."""
    user.breach_alerted_at = timezone.now()
    user.password_reset_required_at = timezone.now()
    user.save(
        update_fields=[
            "breach_alerted_at",
            "password_reset_required_at",
            "updated_at",
        ]
    )
    try:
        _deliver_breach_alert_email(user)
    except Exception:  # noqa: BLE001 — the calm doctrine: the email is a courtesy
        logger.warning(
            "breach alert email failed for user=%s — the forced-reset stamp stands",
            getattr(user, "id", "?"),
            exc_info=True,
        )
    try:
        _emit_breach_alert_audit(user)
    except Exception:  # noqa: BLE001 — the calm doctrine: the evidence is best-effort
        logger.warning(
            "breach alert audit emit failed for user=%s — the forced-reset stamp stands",
            getattr(user, "id", "?"),
            exc_info=True,
        )


# ---------------------------------------------------------------------------
# the login-path screen
# ---------------------------------------------------------------------------


def screen_login(user: Any) -> None:
    """The login path's calm rider: a corpus-hit user who has not yet
    been alerted gets the alert trio. NEVER blocks the login — an email
    failure or the screen's own failure logs and the login response is
    identical either way (the availability doctrine, pinned by test).
    """
    try:
        if user.breach_alerted_at is not None:
            return
        if not is_breached_email(user.email):
            return
        _alert_user(user)
    except Exception:  # noqa: BLE001 — the calm doctrine: the screen must never break the login
        logger.warning(
            "breach screen failed for user=%s — the login proceeds",
            getattr(user, "id", "?"),
            exc_info=True,
        )


# ---------------------------------------------------------------------------
# the daily sweep (the beat task's core)
# ---------------------------------------------------------------------------


def sweep_corpus() -> dict[str, int]:
    """The sweep's core: every not-yet-alerted user whose email hits the
    corpus gets the alert trio; the once-stamp dedups. No corpus → the
    quiet zero."""
    from apps.core.models import AppUser

    corpus_path = settings.BREACH_EMAIL_CORPUS_FILE
    if not corpus_path:
        return {"screened": 0, "alerted": 0}

    corpus = _read_corpus(corpus_path, "email")
    if not corpus:
        return {"screened": 0, "alerted": 0}

    alerted = 0
    for user in AppUser.objects.filter(is_active=True, breach_alerted_at=None):
        digest = hashlib.sha256(
            user.email.strip().lower().encode("utf-8")
        ).hexdigest()
        if digest in corpus:
            try:
                _alert_user(user)
                alerted += 1
            except Exception:  # noqa: BLE001 — the calm doctrine holds per user
                logger.warning(
                    "breach sweep failed for user=%s — skipped",
                    user.id,
                    exc_info=True,
                )
    # screened: 1 when a corpus was actually screened this run (the
    # quiet-zero shape is the no-corpus early return above)
    return {"screened": 1, "alerted": alerted}
