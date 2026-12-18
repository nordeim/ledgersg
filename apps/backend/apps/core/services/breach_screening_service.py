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
address-per-line.

P188 (audit 2's M-07): the reader is FULLY STREAMING — no set is ever
built. The probe walks the file line-by-line and compares against the
ONE probe digest (a login-path screen against a local file is
microseconds of page-cache IO); the gauge counts lines without
materialising digests (health traffic can never force a large load).
``BREACH_CORPUS_MAX_BYTES`` (default 256 MiB, 0 = unbounded) is the
resource ceiling: a corpus over it reads as the EMPTY set — the
availability doctrine's own arm (an operator-side corpus problem is
screening-OFF, never a boot gate, never a login blocker) — but
LOUDLY (``logger.error``). The P137-era mtime cache is retired with
the set it held: its value was amortising the set-build that no
longer exists; its cost was the O(N) memory the audit named.
"""

from __future__ import annotations

import hashlib
import logging
import os
from typing import Any

from django.conf import settings
from django.db.models import F
from django.utils import timezone

logger = logging.getLogger("ledgersg.security")


def _over_ceiling(path: str) -> bool:
    """The resource-limit guard (audit 2's M-07): a corpus larger than
    ``BREACH_CORPUS_MAX_BYTES`` is an operator misconfiguration — it
    reads as OFF (the availability doctrine's own arm) but LOUDLY."""
    ceiling = getattr(settings, "BREACH_CORPUS_MAX_BYTES", 0)
    if not path or not ceiling:
        return False
    try:
        size = os.path.getsize(path)
    except OSError:
        return False
    if size <= ceiling:
        return False
    logger.error(
        "breach corpus %s is %d bytes — over BREACH_CORPUS_MAX_BYTES "
        "(%d): screening is OFF until the corpus shrinks or the knob "
        "is raised (the availability doctrine: never a login blocker)",
        path,
        size,
        ceiling,
    )
    return True


def _probe_corpus(path: str, digest: str) -> bool:
    """The streaming membership probe: hex digests per line (comments +
    blanks tolerated — malformed/partial lines are simply never hits),
    O(1) memory, no set built. An unset knob, a missing file, an
    unreadable file, or an over-ceiling corpus reads as NO HIT
    (screening off — the availability doctrine)."""
    if not path or _over_ceiling(path):
        return False
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                entry = line.strip()
                if entry and not entry.startswith("#") and entry == digest:
                    return True
    except OSError:
        logger.warning("breach corpus %s unreadable — screening off", path)
        return False
    return False


def _count_corpus(path: str) -> int:
    """The metadata-only count (the gauge's walk): the honest entry
    total — comments + blanks excluded, every other non-blank line
    counted — without materialising a single digest. Health traffic
    costs O(1) memory, whatever the corpus size."""
    if not path or _over_ceiling(path):
        return 0
    try:
        with open(path, encoding="utf-8") as fh:
            return sum(
                1
                for line in fh
                if line.strip() and not line.strip().startswith("#")
            )
    except OSError:
        logger.warning("breach corpus %s unreadable — screening off", path)
        return 0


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
    entries = _count_corpus(path)
    return {
        "loaded": bool(entries),
        "corpus_entries": entries,
    }


def is_breached_password(password: str) -> bool:
    """The NIST-800-63B rejection probe: the password's sha1 against the
    password corpus (HIBP export shape) — the streaming walk."""
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest()  # noqa: S324 — the HIBP k-anonymity export shape is sha1 by design
    return _probe_corpus(settings.BREACH_PASSWORD_CORPUS_FILE, digest)


def is_breached_email(email: str) -> bool:
    """The login-screen probe: the trimmed-lowercased address's sha256
    against the email corpus — the streaming walk."""
    digest = hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()
    return _probe_corpus(settings.BREACH_EMAIL_CORPUS_FILE, digest)


# ---------------------------------------------------------------------------
# the alert trio (the email + the audit row + the once-stamp)
# ---------------------------------------------------------------------------


def _deliver_breach_alert_email(user: Any) -> None:
    """The security-alert email (the ``_deliver_reset_email`` pattern:
    the plain-text template, the DEFAULT_FROM sender, the calm
    doctrine — the caller swallows a delivery failure). P197: the
    send rides the generic outbox (the NULL-namespace transport row —
    the screen fires on the auth routes)."""
    from django.conf import settings as django_settings
    from django.template.loader import render_to_string

    body = render_to_string(
        "core/email/breach_alert_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "reset_link": f"{django_settings.INVITATION_WEB_URL}/forgot-password",
        },
    )
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

    email_outbox_service.send_via_outbox(
        EmailOutbox.KIND_BREACH_ALERT,
        user.email,
        "Security alert: your LedgerSG email address appeared in a data breach",
        body,
        user=user,
    )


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
    each failure logs a warning, never propagates, never skips.

    P242/RB2 (the Y18 residual, closed — the seventh lifecycle event):
    the ``access_revoked_before`` cutoff rides the SAME atomic write.
    The P194 doctrine deliberately left the already-minted access
    token alive ("lives out its life"); P229/P230 then landed the
    cutoff tool for the SIX events (TOTP arm/disarm, passkey
    arm/remove, password change, email-token reset) — and a
    presumed-compromised credential is the same class. The placement
    semantics hold BY CONSTRUCTION: ``login_user`` screens BEFORE the
    mint, so the discovery login's fresh token post-dates the stamp's
    second and SURVIVES (the P137 availability doctrine), while every
    OTHER device's pre-flag token dies at its next request with the
    typed 401 ``access_revoked``; the sweep's flag (no login in
    flight) kills every outstanding pre-flag token.

    P243 (v1.2.82): the EPOCH bumps in the same atomic write — the
    same-second residual of the cutoff's floored strict-< comparison
    closes by construction (the tv claim exact-match at the resource
    layer); the discovery login's mint re-reads the post-bump epoch
    and survives."""
    now = timezone.now()
    user.breach_alerted_at = now
    user.password_reset_required_at = now
    user.access_revoked_before = now
    user.token_version = F("token_version") + 1
    user.save(
        update_fields=[
            "breach_alerted_at",
            "password_reset_required_at",
            "access_revoked_before",
            "token_version",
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

    # P188: the streaming era — the sweep probes per user (the same
    # O(1)-memory walk), never a set build; an empty/missing/over-
    # ceiling corpus screens nobody (the quiet-zero shape)
    if _count_corpus(corpus_path) == 0:
        return {"screened": 0, "alerted": 0}

    alerted = 0
    for user in AppUser.objects.filter(is_active=True, breach_alerted_at=None):
        digest = hashlib.sha256(
            user.email.strip().lower().encode("utf-8")
        ).hexdigest()
        if _probe_corpus(corpus_path, digest):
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
