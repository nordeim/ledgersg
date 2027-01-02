"""P136 (audit 2's H-02, the first leg) — the MFA/TOTP service.

P257 (report 4's MFA-01 / report 7's M5 — the documented policy row):
ONE clock-tolerance policy governs every TOTP verify arm — the
enrollment confirmation, the login second factor, and the per-operation
step-up all call the shared ``_matched_counter`` (the ±1-step skew
window). There is deliberately no stricter step-up tolerance: a code
accepted at login is accepted at step-up under the same clock (the
availability parity the audits asked to be either unified or
deliberately documented — this is the unified form). The
device/server clock drift beyond ±30 s still answers the typed
``invalid_totp`` (wait ~30 s for the next window, then retry — the
recovery-code path stays available as the escape hatch).

The opt-in TOTP lifecycle: the enrollment (a pending device row whose
Fernet-sealed secret is shown ONCE with the provisioning URI), the
activation (the confirm that marks the row confirmed + mints the 8
single-use recovery codes — raw shown ONCE, sha256 stored), the login
gate (the second factor after the password verdict), the deactivation
(the password re-auth — a stolen access token alone cannot strip the
factor), and — P336/C6 — the recovery-set regeneration (the step-up-gated
re-mint: the live codes revoked, eight fresh ones shown once).

P194 (report 1's M-2 — the honest oracle posture): ``mfa_required``
FOLLOWS a correct password — the two-request login is the universal
UX (the login page branches on the code and resubmits) and the
challenge-after-password shape is the NIST 800-63B-accepted industry
behaviour; the second factor then bounds the attacker. The no-code
probe joins the device-scoped 5-strike counter (the correct-password,
no-code response is an oracle — the P194/M-3 ladder rate-limits it; a
legitimate two-request login's success resets the window, zero UX
cost).

The verify path carries the P101 lockout mirror, DEVICE-scoped: five
consecutive wrong codes lock the device for fifteen minutes (the typed
``mfa_locked`` carrying the minutes); a success resets the window.
The anti-replay pin: the RFC-6238 timestep counter of the last
successful verify persists on the row — a code from a spent counter
is refused (a shoulder-surfed code is dead).

The TOTP arithmetic rides ``pyotp`` (the maintained RFC-6238 library —
no hand-rolled HMAC).
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import uuid

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import (
    Case,
    DateTimeField,
    DurationField,
    ExpressionWrapper,
    F,
    Q,
    Value,
    When,
)
from django.db.models.functions import Now
from django.utils import timezone

from apps.core.models import AppUser, AuditEventLog, TotpDevice, TotpRecoveryCode
from common.exceptions import ValidationError
from common.mfa_crypto import seal, unseal

if TYPE_CHECKING:
    import pyotp

# the P101 account-lockout mirror, DEVICE-scoped

#: P334/D2 — a pending TOTP enrolment older than this (minutes) is
#: revoked on confirm with the typed ``enrolment_expired``.
ENROLMENT_PENDING_MINUTES = 10

DEVICE_LOCKOUT_THRESHOLD = 5
DEVICE_LOCKOUT_MINUTES = 15
RECOVERY_CODE_COUNT = 8
TOTP_STEP = 30  # the RFC-6238 timestep (seconds)

# P253 (audit report _4's LSG18-L06b): the P145 cutover — the mint
# moved from the 40-bit token_hex(5) shape (10 hex chars,
# brute-forceable at rest) to the 128-bit token_hex(16) shape on
# 2026-12-09. A recovery row minted BEFORE this bound is
# legacy-shaped; the force-re-mint revokes the outstanding ones at
# the consume seam (the audit's own named remedy for the
# unre-hashable digests).
_P145_CUTOVER = datetime(2026, 12, 9, tzinfo=UTC)


def _recovery_digest(raw: str) -> str:
    """P254 (report _4's LSG18-L06b hardening half): the recovery
    digest at mint — the server-peppered HMAC-SHA-256 when
    ``MFA_RECOVERY_PEPPER`` is set (the audit's named remedy: a
    leaked ``code_hash`` column alone cannot be brute-forced offline —
    the pepper is not in the database), the standing plain sha256
    when it is not (the dev/testing postures and every pre-existing
    test row byte-identical; the E100 production gate forces the
    pepper in production)."""
    pepper = getattr(settings, "MFA_RECOVERY_PEPPER", "") or ""
    if pepper:
        return hmac.new(
            pepper.encode(), raw.encode("ascii"), hashlib.sha256
        ).hexdigest()
    return hashlib.sha256(raw.encode("ascii")).hexdigest()

def _gate_mint_pepper() -> None:
    """P350 (the register's MFAA-01): the serving postures refuse an
    un-peppered recovery-code mint AT THE MINT.

    The E100 boot gate refuses only *rows-present + no-pepper* at the
    next ``check --database`` — the FIRST mint in an un-peppered serving
    deployment was the window (no rows → a clean boot → un-peppered
    rows handed to the user → the next boot refuses). This gate closes
    the runtime half: when ``MFA_RECOVERY_PEPPER_REQUIRED`` (the
    production + service profile literal — never env-driven, so turning
    the protection off is not an operator choice) and no pepper is set,
    BOTH mint sites refuse typed BEFORE anything lands.

    The dev/testing postures keep the documented throwaway default
    (REQUIRED False, the plain rows byte-identical) — the z-sandbox
    mirror's own empty-pepper posture, per the P254 record's
    "no mirror knob change".
    """
    if (
        not getattr(settings, "MFA_RECOVERY_PEPPER", "")
        and getattr(settings, "MFA_RECOVERY_PEPPER_REQUIRED", False)
    ):
        raise ValidationError(
            "Recovery codes cannot be minted without "
            "MFA_RECOVERY_PEPPER (32+ chars) — the digests would be "
            "unsalted at rest. Set the pepper and retry; the "
            "production boot gate is ledgersg.E100.",
            code="mfa_recovery_pepper_required",
        )


# P194 (report 1's M-3, schema rung v1.2.54): the escalating lock
# ladder — every lock increments the cumulative ``lock_count`` and the
# window escalates: #1 the standing 15 minutes, #2 one hour, #3+ the
# 24-hour cap. The audit's arithmetic: the self-clearing 5-attempt
# window every 15 minutes gave an unobserved password-holder ≈ 480
# TOTP guesses/day → ≈ 41 % success per year (NIST SP 800-63B
# recommends a cumulative cap). At ``lock_count ≥ 10`` (≈ 50
# cumulative wrong codes — the NIST ≤ 100 counsel at the conservative
# end) the refusal copy names the recovery-code escape hatch.
DEVICE_LOCK_LADDER_MINUTES = (15, 60, 24 * 60)
DEVICE_LOCK_CAP = 10

# P202 (report 4's N-4 — the copy-only cap becomes real enforcement):
# the TOTP arm's 10th lock lands this window — the device lock never
# self-clears; the recovery-code path (the ladder reset it already is)
# stays the ONLY self-service exit, exactly what the cap copy has
# promised since P194. The PASSKEY arm deliberately does NOT adopt it:
# a passkey-only account carries no recovery codes — hard-locking it
# would brick the account (the asymmetry IS the design; the twin keeps
# the 24-hour wait at its cap rung).
DEVICE_LOCK_CAP_WINDOW = timedelta(days=365 * 100)


def _ladder_window_case(cap_window: timedelta) -> Case:
    """P202 — the escalation window as an in-UPDATE ``Case()`` on the
    row's OWN pre-update ``lock_count`` (report 7's race residue,
    closed): one statement, atomic per-row — PostgreSQL serialises
    same-row UPDATEs, so two concurrent crossings can never again
    both read the same pre-update rung and pick the same window. The
    cap arm comes FIRST (the first matching ``When`` wins — a row at
    the cap-1 rung also matches the ladder default). The parametre:
    the TOTP arm passes ``DEVICE_LOCK_CAP_WINDOW`` (the never-clearing
    cap); the passkey twin passes the rung-3 wait (its honest WAIT —
    no recovery-code exit exists there)."""
    return Case(
        When(
            lock_count__gte=DEVICE_LOCK_CAP - 1,
            then=Value(cap_window),
        ),
        When(lock_count=0, then=Value(timedelta(minutes=DEVICE_LOCK_LADDER_MINUTES[0]))),
        When(lock_count=1, then=Value(timedelta(minutes=DEVICE_LOCK_LADDER_MINUTES[1]))),
        default=Value(timedelta(minutes=DEVICE_LOCK_LADDER_MINUTES[2])),
        output_field=DurationField(),
    )

MFA_REQUIRED_MESSAGE = (
    "Multi-factor authentication is enabled on this account — a "
    "two-factor code is required to sign in (resubmit with totp_code)."
)


def set_login_user_context(user: AppUser) -> None:
    """P160 (audit 1's L-03, the SELECT residual): open the request's
    own transaction and set the user GUC — the pre-auth MFA reads'
    RLS admission.

    The login-class paths carry NO middleware context (the tenant
    middleware returns early for ``/api/v1/auth/`` — its own comment:
    "carries no context at all"), and ATOMIC_REQUESTS means a bare
    SET LOCAL would land in its own autocommit statement and be
    discarded. The organisation-creation flow's own precedent
    (``set_config(..., true)`` inside the flow's transaction) is the
    house pattern; the read's own ``transaction.atomic()`` block is
    the transaction that carries it.

    Every pre-auth MFA-table read is POST-identification (the
    email+password verdict already happened; the user object exists),
    so the owner-conjunct policies admit exactly the caller's own
    rows — the ORM filter is no longer the only guard (the v1.2.51
    POLICY-ONLY rung's own design).
    """
    from django.db import connection, transaction

    # P179 (audit report 1's AUD-02 = report 2's H-04): both branches
    # set at TRANSACTION scope (``true``) — the house pattern every
    # other seam uses (the docstring above has cited it since P160).
    # The pre-P179 shape passed ``false`` (session scope): the value
    # survived the request transaction and stayed on the pooled
    # connection (CONN_MAX_AGE 600/60), so a later request or a
    # worker task on the same connection could read the PREVIOUS
    # user's id through the owner-conjunct RLS policies — the
    # fail-closed doctrine's own exception class. ``true`` keeps the
    # value alive exactly as long as the transaction that needs it.
    if transaction.get_connection().in_atomic_block:
        # already inside a transaction (the service caller's own block)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                [str(user.id)],
            )
    else:
        with (
            transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                [str(user.id)],
            )


def _live_device(user: AppUser) -> TotpDevice | None:
    return TotpDevice.objects.filter(user=user, revoked_at=None).first()


def _confirmed_device(user: AppUser) -> TotpDevice | None:
    """The confirmed (live) device row.

    P146 (audit report _3's F-01): the row is taken FOR UPDATE (the
    file_return house pattern — the ambient transaction holds the
    lock), so the verify + the accounting at the callers run as one
    serialised unit per device."""
    # P340 (audit 2026-12-31_2 M-01): the locking read carries its OWN
    # atomic block. Inside a request (ATOMIC_REQUESTS) it nests as a
    # savepoint and the request transaction keeps the row lock to the
    # end — byte-identical to before; a caller OUTSIDE a request (a
    # management command, a shell) no longer hits Django's
    # "select_for_update cannot be used outside of a transaction".
    with transaction.atomic():
        return (
            TotpDevice.objects.select_for_update()
            .filter(user=user, revoked_at=None, confirmed_at__isnull=False)
            .first()
        )


def _emit_mfa_audit(
    user: AppUser,
    action: str,
    *,
    critical: bool = False,
    new_data_extra: dict[str, object] | None = None,
) -> None:
    """The auth-shape row on core.app_user (the P101 precedent — the
    service-level emission without request context; the MFA lifecycle
    words are in the vocabulary since the v1.2.31 rung).

    P184 (audit 2's M-01): the ``critical`` leg — the lifecycle words
    (MFA_ENABLED / MFA_DISABLED) emit fail-closed. The emit's own
    critical re-raise (the P126 mechanism) propagates to the caller's
    atomic block: the arming/disarm and its audit row commit together
    or not at all (the membership model). The DEFAULT leg keeps the
    loud-swallow contract — the residual-availability minute: a LOGIN
    observability row must never break the operation it observes.

    P336/C6: ``new_data_extra`` — the optional fields a site adds beside
    the standing ``email`` payload (the recovery-code regeneration marks
    its row ``regenerated`` under the shared RECOVERY_CODE_USED word;
    the row stays the one auth-shape emission, the caller's discriminator
    rides the payload, never a new vocabulary word)."""
    payload: dict[str, object] = {"email": user.email}
    if new_data_extra:
        payload.update(new_data_extra)
    if critical:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data=payload,
            critical=True,
        )
        return
    try:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data=payload,
        )
    except Exception:  # noqa: BLE001 — audit emission must not break the MFA flow
        import logging

        logging.getLogger(__name__).warning(
            "audit emission failed for %s user=%s",
            action,
            user.id,
            exc_info=True,
        )


def _totp(secret: str) -> pyotp.TOTP:
    import pyotp

    return pyotp.TOTP(secret)


def _matched_counter(secret: str, code: str) -> int | None:
    """The timestep counter the code matches (the clock-skew window of
    ±1 step), or None for a wrong code."""
    now_counter = int(time.time() // TOTP_STEP)
    for offset in (0, -1, 1):
        candidate = now_counter + offset
        if candidate < 0:
            continue
        # P145 (audit 1's L-01): the constant-time comparison — the
        # code is attacker-influenced input, never == on a secret.
        # P179 (audit report 1's AUD-07): the comparison runs on the
        # ENCODED bytes — ``compare_digest(str, str)`` itself raises
        # TypeError for non-ASCII str inputs (the login serializer
        # accepts any ≤64-char string), so a non-ASCII ``totp_code``
        # crashed the request into a 500 and skipped the device
        # failure accounting. The bytes form never raises; a non-ASCII
        # code simply never matches (the typed invalid_totp path).
        # P346 (the 2027-01-02_1 report's MFAA-03): the STRICT default codec
        # still raises UnicodeEncodeError on a LONE surrogate (it has no
        # UTF-8 form) — a JSON body can carry one ("\ud80023456"), and the
        # 500 skipped the device failure accounting. surrogatepass encodes
        # it as bytes that can never equal the ASCII digits, so the
        # comparator holds its never-raise contract for every str input.
        expected = _totp(secret).at(candidate * TOTP_STEP)
        if hmac.compare_digest(expected.encode(), code.encode("utf-8", "surrogatepass")):
            return candidate
    return None


def _replay_refused(device: TotpDevice, matched: int) -> bool:
    """P253 (audit report _4's LSG18-L06a): the replay refusal with
    the availability exception. The monotonic pin keeps its contract
    for every CONSUMED counter (a consumed window's code never
    verifies twice), but a pin that jumped to the FUTURE (the +1
    skew acceptance) must not refuse the CURRENT window's own code —
    the jumped-over window was never consumed, so the holder's
    current code is legitimate for the window's remainder (the
    pre-fix pin refused it for up to ~30 s, the audit's availability
    nit).

    The exception is deliberately narrow and ONE-SHOT (the v1.2.87
    column): the future-jump acceptance stamps
    ``skipped_window_start`` — the window the pin jumped over; the
    skipped window's own code verifies exactly ONCE (the stamp clears
    at its acceptance — the same window's code cannot verify twice,
    the anti-replay doctrine holds), and the stamp self-expires
    across the window roll (a stale stamp matches no live window, so
    the exception dies with it). The +1 code's own replay stays
    refused (its matched counter equals the pin), and the +1 code's
    natural-window presentation meets the pin equality and refuses
    (the single-use doctrine holds across the window boundary)."""
    if device.last_used_counter is None:
        return False
    if matched > device.last_used_counter:
        return False
    if matched == device.last_used_counter:
        return True
    # matched < the pin: refuse UNLESS this is the ONE-SHOT skipped
    # window's own code (the never-consumed window the +1 acceptance
    # jumped over — the v1.2.87 availability exception).
    if (
        device.skipped_window_start is not None
        and device.last_used_at is not None
    ):
        now_counter = int(time.time() // TOTP_STEP)
        window_start = datetime.fromtimestamp(
            now_counter * TOTP_STEP, tz=UTC
        )
        if (
            device.skipped_window_start == window_start
            and matched == now_counter
        ):
            return False
    return True


def _gate_locked(device: TotpDevice) -> None:
    """The device-lockout gate — the typed refusal carrying the minutes
    (the P101 account-lockout mirror, device-scoped). At the ladder's
    cap rung (P194/M-3, made REAL at P202) the copy names the
    recovery-code escape hatch — the 10th lock never self-clears
    (``DEVICE_LOCK_CAP_WINDOW``), so the minutes are dropped from the
    cap copy (a never-clearing window's minutes are nonsense) and the
    escape is the whole message."""
    now = timezone.now()
    if device.locked_until is not None and device.locked_until > now:
        if device.lock_count >= DEVICE_LOCK_CAP:
            raise ValidationError(
                "Two-factor is locked after repeated failures — use a "
                "recovery code to sign in (the device lock no longer "
                "self-clears).",
                code="mfa_locked",
            )
        minutes = int(max(1, (device.locked_until - now).total_seconds() // 60))
        raise ValidationError(
            f"Two-factor is locked. Try again in {minutes} minutes.",
            code="mfa_locked",
        )


def _record_wrong_code(device: TotpDevice) -> None:
    """The failed-attempt accounting: the counter increments; at the
    threshold the device locks (the counter consumes on lock — the
    P101 reset-on-lock shape) and the P194/M-3 ladder escalates the
    window off the cumulative ``lock_count`` (15 min → 1 h → 24 h —
    the audit's own backoff ladder; the self-clearing fresh-window
    every 15 minutes is dead).

    P146 (audit report _3's F-01a): the increment is the F() expression
    and the lock is the conditional UPDATE — the pre-P146
    read-modify-write LOST increments under concurrency (two
    concurrent wrong codes both read the same counter and one attempt
    vanished, inflating the effective lockout threshold).

    P202 (report 7's race residue): the rung pick moves INTO the UPDATE
    — ``_ladder_window_case(DEVICE_LOCK_CAP_WINDOW)`` derives the
    window from the row's OWN pre-update ``lock_count`` (one
    statement, atomic per-row). The pre-P202 shape read ``lock_count``
    in a SEPARATE query evaluated inside the ``update()`` args, so two
    concurrent crossings could both read the same pre-update rung and
    pick the same window (one rung short — never a bypass, but the
    escalation the ladder promises). At the cap rung the window is
    ``DEVICE_LOCK_CAP_WINDOW`` — the 10th lock never self-clears
    (N-4's real enforcement; the recovery-code path stays the only
    exit)."""
    TotpDevice.objects.filter(pk=device.pk).update(
        failed_attempts=F("failed_attempts") + 1
    )
    # P194/M-3: the lock is the conditional UPDATE's OWN rowcount — the
    # emission fires on the lock TRANSITION (never on the expired-lock
    # reads of a later cycle's mid-count). P202: the window derives
    # from the row's own lock_count INSIDE this one statement.
    locked = (
        TotpDevice.objects.filter(
            pk=device.pk, failed_attempts__gte=DEVICE_LOCKOUT_THRESHOLD
        ).update(
            # the cumulative lock count increments and the window
            # escalates off the row's own pre-update lock_count (the
            # Case(): #1 15 min, #2 60 min, #3+ the 24-hour cap, #10+
            # the never-clearing DEVICE_LOCK_CAP_WINDOW)
            lock_count=F("lock_count") + 1,
            locked_until=ExpressionWrapper(
                Now() + _ladder_window_case(DEVICE_LOCK_CAP_WINDOW),
                output_field=DateTimeField(),
            ),
            failed_attempts=0,
        )
    )
    # P194/M-3: every lock lands the notify-the-user evidence row.
    # P211/F-09: the out-of-band e-mail dispatch the audit asked for
    # rides the P197 outbox (the calm doctrine — never breaks the lock).
    if locked:
        row = TotpDevice.objects.filter(pk=device.pk).first()
        if row is not None:
            _emit_mfa_audit(row.user, "MFA_DEVICE_LOCKED")
            if row.locked_until is not None:
                from apps.core.services import security_notification_service

                security_notification_service.notify_totp_device_locked(
                    row.user, row.locked_until
                )


def _record_success(device: TotpDevice, matched: int) -> bool:
    """The success accounting: the window reset + the anti-replay
    counter pin + the last-used stamp.

    P146 (audit report _3's F-01c): the pin's predicate moves INTO the
    UPDATE's WHERE clause — a second writer presenting the SAME matched
    counter loses (returns False) instead of clobbering, so one TOTP
    code can no longer verify twice concurrently (the pre-P146
    instance save let both concurrent readers pass). The callers treat
    False as the typed invalid_totp refusal.

    P253 (v1.2.87, audit report _4's LSG18-L06a): the ONE-SHOT skip
    stamp rides the same conditional UPDATE — a +1 (future-skew)
    acceptance stamps ``skipped_window_start`` with the window the
    pin jumped over (the never-consumed current window whose code the
    pre-P253 pin refused for up to ~30 s); the skipped window's own
    acceptance CLEARS the stamp (one-shot: the exception fires once)
    and pins its counter below the pin's high-water mark (the pin
    never regresses — the anti-replay predicate
    ``last_used_counter__lt=matched`` would lose the update below
    the pin, so the skipped acceptance is recorded by a targeted
    clearing UPDATE beside the pin's conditional one)."""
    now_counter = int(time.time() // TOTP_STEP)
    window_start = datetime.fromtimestamp(
        now_counter * TOTP_STEP, tz=UTC
    )
    # The one-shot skip stamp: set on a future jump, cleared on the
    # skipped window's own acceptance. P263 (the second consecutive
    # jump): a NEW future jump re-stamps — the stale stamp of an
    # earlier window must not cost the newly jumped-over window its
    # one-shot (the pre-P263 ``is None`` condition made the second
    # jump's skipped window permanently unavailable; a same-window
    # re-stamp stays impossible — that IS the one-shot).
    is_future_jump = matched == now_counter + 1 and (
        device.skipped_window_start is None
        or device.skipped_window_start != window_start
    )
    is_skip_acceptance = (
        matched == now_counter
        and device.skipped_window_start == window_start
        and device.last_used_counter is not None
        and device.last_used_counter > matched
    )
    if is_skip_acceptance:
        # The skipped window's ONE acceptance: clear the stamp (the
        # exception dies), keep the pin's high-water mark (the +1
        # code's replay still meets the pin equality and refuses —
        # the anti-replay doctrine holds), reset the ladder.
        updated = TotpDevice.objects.filter(
            pk=device.pk,
            skipped_window_start=window_start,
        ).update(
            failed_attempts=0,
            locked_until=None,
            lock_count=0,
            skipped_window_start=None,
            last_used_at=timezone.now(),
        )
        return updated == 1
    updated = TotpDevice.objects.filter(pk=device.pk).filter(
        Q(last_used_counter__isnull=True) | Q(last_used_counter__lt=matched)
    ).update(
        failed_attempts=0,
        locked_until=None,
        # P194 (report 1's M-3): a successful code resets the WHOLE
        # ladder — the cumulative lock_count included (the legitimate
        # holder is back; the NIST cumulative cap counts consecutive
        # failures, and a success ends the run)
        lock_count=0,
        last_used_counter=matched,
        last_used_at=timezone.now(),
        skipped_window_start=(
            window_start if is_future_jump else None
        ),
    )
    return updated == 1


def _consume_recovery_code(user: AppUser, code: str) -> bool:
    """The recovery-code fallback: a single-use, un-revoked row whose
    sha256 matches the supplied code. A match consumes the row.

    P145 (audit 1's L-01 + audit 2's M-01): the input is NORMALISED —
    trimmed, spaces and dashes stripped, and case-insensitive (the
    digest candidates cover the raw/upper/lower forms, so codes
    minted by either the pre-P145 10-char shape or the new 128-bit
    shape consume; an uppercase or grouped entry stops failing)."""
    # P160 (L-03's SELECT residual): the fallback's read runs under the
    # user GUC (the v1.2.51 owner-conjunct policy) — idempotent with the
    # verify's own set.
    set_login_user_context(user)
    normalized = code.strip().replace(" ", "").replace("-", "")
    if not normalized:
        return False
    # P254 (L06b): the dual-read migration window — with the pepper
    # set, the candidates probe BOTH forms (the peppered HMAC beside
    # the plain sha256 — the pre-pepper rows keep consuming; the
    # E097/E098 rotation precedent). The legacy probe below rides the
    # MINT TIME, unchanged — the pepper changes the digest BYTES,
    # not the force-re-mint semantics.
    pepper = getattr(settings, "MFA_RECOVERY_PEPPER", "") or ""
    candidates = set()
    for variant in {normalized, normalized.upper(), normalized.lower()}:
        candidates.add(
            hashlib.sha256(variant.encode("ascii", "ignore")).hexdigest()
        )
        if pepper:
            candidates.add(
                hmac.new(
                    pepper.encode(),
                    variant.encode("ascii", "ignore"),
                    hashlib.sha256,
                ).hexdigest()
            )
    row = (
        TotpRecoveryCode.objects.filter(
            user=user,
            code_hash__in=candidates,
            used_at=None,
            revoked_at=None,
        )
        .order_by("created_at")
        .first()
    )
    if row is None:
        return False
    # P253 (audit report _4's LSG18-L06b): the LEGACY-SHAPE probe — a
    # consumed row whose raw code was 10 chars (the pre-P145
    # token_hex(5) shape, brute-forceable at rest per the audit's own
    # reasoning) triggers the force-re-mint: the user's OTHER
    # outstanding legacy-shaped rows are REVOKED in the same consume
    # path (the audit's named remedy — the legacy shape is honoured
    # for the consume itself so the holder is never bricked
    # mid-login, but never survives to the next one). The new 128-bit
    # shape keeps the standing batch semantics (no sibling
    # revocation). The probe reads the SUPPLIED code's length (the
    # row stores only the digest): the normalised form preserves the
    # raw length (strip/dash/space removal touches separators only).
    legacy_shaped = len(normalized) == 10
    # P146 (audit report _3's F-01b): the conditional consume (the
    # P145 L-09 shape) — the rowcount is the single-use proof, closing
    # the check-then-set window two concurrent logins could both pass.
    consumed = TotpRecoveryCode.objects.filter(pk=row.pk, used_at=None).update(
        used_at=timezone.now(), updated_at=timezone.now()
    )
    if consumed == 1:
        if legacy_shaped:
            # P253/L06b: the force-re-mint — revoke every OTHER
            # outstanding legacy-shaped row of this user (the audit's
            # own remedy for the unre-hashable pre-P145 digests; the
            # consume path is atomic with the revocation — the P184
            # doctrine: never half-revoked).
            _revoke_legacy_recovery_siblings(user, exclude_pk=row.pk)
        # P194 (report 1's M-3): the recovery-code escape resets the
        # WHOLE ladder — the 128-bit single-use credential is the
        # legitimate holder's unguessable proof; the cumulative
        # ``lock_count`` (the cap rung's key) clears with it (the
        # audit's "requires recovery-code or email reset after N
        # failures" — the recovery use IS the reset moment).
        TotpDevice.objects.filter(user=user, revoked_at=None).update(
            failed_attempts=0, locked_until=None, lock_count=0
        )
        # P331 (the 2026-12-29 audit report 4's L-06): the burned code
        # leaves its audit row — the vocabulary has named
        # RECOVERY_CODE_USED since the MFA rungs while the consume path
        # never wrote it (the one MFA login lane with no evidence
        # behind it). The DEFAULT leg: a login observability row never
        # breaks the login it observes (the P184 loud-swallow contract).
        _emit_mfa_audit(user, "RECOVERY_CODE_USED")
        # P211/F-09: the single-use consume's out-of-band notice, the
        # audit's own "N codes left" count riding the body (the calm
        # doctrine — the consume stands whatever the send does)
        from apps.core.services import security_notification_service

        remaining = TotpRecoveryCode.objects.filter(
            user=user, used_at=None, revoked_at=None
        ).count()
        security_notification_service.notify_recovery_code_used(
            user, remaining
        )
    return consumed == 1


def _revoke_legacy_recovery_siblings(user: AppUser, exclude_pk: uuid.UUID) -> None:
    """P253 (audit report _4's LSG18-L06b): the force-re-mint's
    revocation — every OTHER outstanding LEGACY-SHAPED recovery row of
    this user flips ``revoked_at`` (the pre-P145 10-char digests
    cannot be re-hashed in place; the audit's remedy is revocation at
    the next use). The 128-bit rows are untouched (the standing batch
    semantics). Rides the caller's transaction (the P184 atomic
    doctrine)."""
    # The legacy rows are identified by their MINT time: the P145
    # cutover (the 128-bit token_hex(16) shape) landed 2026-12-14;
    # a row minted before it that is still outstanding is legacy —
    # the digest's length is the honest second signal, but the
    # supplied-code length already proved THIS consume is legacy, so
    # the sibling sweep keys on the same mint-time bound (every
    # legacy row shares it).
    TotpRecoveryCode.objects.filter(
        user=user,
        used_at=None,
        revoked_at=None,
    ).exclude(pk=exclude_pk).filter(
        created_at__lt=_P145_CUTOVER,
    ).update(revoked_at=timezone.now(), updated_at=timezone.now())


# ---------------------------------------------------------------------------
# the enrollment + activation lifecycle
# ---------------------------------------------------------------------------


def begin_enrollment(user: AppUser, password: str, *, sid: str | None = None) -> dict[str, str]:
    """Start a TOTP enrollment: a PENDING device row (any pending
    predecessor is revoked — one live row), the fresh secret SEALED at
    rest, the provisioning URI + the base32 secret in the response (the
    secret is shown ONCE — the raw value never persists unsealed).

    P147 (audit report _3's F-02): the password re-auth — this response
    hands back the RAW SECRET, so the seam mirrors the deactivate's own
    verifier (a stolen access token alone can no longer read the secret
    or arm a factor).

    P336/A1 (the 2026-12-31_1 report's MFA-01, the symmetric half): a
    PASSKEY-holding actor adding a TOTP device also needs a
    ``factor_add`` step-up window (``sid`` — the caller's lineage): the
    precedence rule makes the new device take over the account's login
    lane, so the password alone no longer arms it. A factor-less actor
    enrols on the password alone (the opt-in contract).

    P185 (audit 2's M-03): the ceremony is serialised per user — the
    AppUser row is taken FOR UPDATE inside ONE atomic block FIRST (the
    P146 per-device doctrine lifted to the user row: the account
    itself is the serialization point), then the live-read /
    revoke-pending / create sequence runs inside the SAME block. Two
    parallel begins (the double-tab race) can no longer interleave the
    read/revoke/create sequence around each other; a raced residue
    answers the typed ``mfa_enrolment_conflict`` when the
    ``uq_totp_device_live`` index catches it (the DDL backstop),
    never an uncontrolled IntegrityError 500."""
    from apps.core.services.auth_service import verify_password_with_lockout

    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the re-auth is required to start "
        "multi-factor enrollment.",
        reauth=True,
        sid=sid,
    )
    import pyotp

    try:
        with transaction.atomic():
            # P185 (M-03): the user-row lock — the account is the
            # ceremony's serialization point (the audit's own fix
            # text); every begin path in both services rides it.
            AppUser.objects.select_for_update().get(pk=user.pk)
            live = _live_device(user)
            if live is not None and live.confirmed_at is not None:
                raise ValidationError(
                    "Multi-factor authentication is already enabled on this "
                    "account — deactivate it before starting a new enrollment "
                    "(MFA is never silently replaced).",
                    code="mfa_already_enabled",
                )
            # P336/A1: the factor_add window — placed AFTER the
            # already-enabled refusal (that word is the typed contract
            # and no factor is added past it) and BEFORE the pending
            # write the enrolment IS.
            require_factor_add_window(user, sid)
            if live is not None:
                live.revoked_at = timezone.now()
                live.save(update_fields=["revoked_at", "updated_at"])

            secret = pyotp.random_base32()
            TotpDevice.objects.create(user=user, secret=seal(secret))
    except IntegrityError as exc:
        raise ValidationError(
            "Another enrollment ceremony is already running on this "
            "account — finish it or start it again.",
            code="mfa_enrolment_conflict",
        ) from exc
    uri = _totp(secret).provisioning_uri(name=user.email, issuer_name="LedgerSG")
    return {"secret": secret, "provisioning_uri": uri}


def confirm_enrollment(
    user: AppUser, code: str, password: str, *, sid: str | None = None
) -> dict[str, list[str]]:
    """Activate the pending enrollment: the code verifies against the
    sealed secret, the row turns confirmed, the 8 single-use recovery
    codes are minted (raw shown ONCE — sha256 stored), the MFA_ENABLED
    audit row lands.

    P147 (audit report _3's F-02): the confirm re-auth — arming the
    factor rides the same verifier as the disarm (the deactivate
    mirror); a blank password is the verifier's typed refusal.

    P336/A1: the confirm re-checks the ``factor_add`` window (the
    begin's own gate — the two legs never diverge)."""
    from apps.core.services.auth_service import verify_password_with_lockout

    # P350 (MFAA-01): the mint-seam pepper gate — a configuration
    # refusal fires BEFORE the password verifier burns any lockout
    # accounting (the caller learns the config is broken first)
    _gate_mint_pepper()
    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the re-auth is required to enable "
        "multi-factor authentication.",
        reauth=True,
        sid=sid,
    )
    # P146 (audit report _3's F-01d): the confirm's device read takes
    # the row FOR UPDATE — the check-then-set on confirmed_at (two
    # concurrent confirms with the same code both minting 8 recovery
    # codes + two MFA_ENABLED audits) is closed structurally.
    # P340 (M-01): the same own-block shape as _confirmed_device — the
    # lock never depends on an ambient transaction (see the helper).
    with transaction.atomic():
        device = (
            TotpDevice.objects.select_for_update()
            .filter(user=user, revoked_at=None)
            .first()
        )
    if device is None:
        raise ValidationError(
            "No pending enrollment — start one first (POST /api/v1/auth/mfa/).",
            code="no_pending_enrollment",
        )
    if device.confirmed_at is not None:
        raise ValidationError(
            "Multi-factor authentication is already enabled on this account.",
            code="mfa_already_enabled",
        )
    # P336/A1: the factor_add window — AFTER the two state words above
    # (a confirmed device answers its own honest refusal; no factor is
    # armed past it) and BEFORE the pending→confirmed write that IS
    # the enrolment.
    require_factor_add_window(user, sid)
    # P334/D2 (report 4's L-06 member): a pending enrolment is a
    # short-lived intent, not a standing state — past the window the
    # stale row is revoked (the status surface stops reporting
    # ``pending``) and the caller starts again. The WebAuthn challenge
    # expiry is the precedent.
    pending_age = timezone.now() - device.created_at
    if pending_age > timedelta(minutes=ENROLMENT_PENDING_MINUTES):
        device.revoked_at = timezone.now()
        # atomic-commit-intent: the stale pending row STAYS revoked behind the
        # typed refusal — the status surface must stop reporting it pending
        device.save(update_fields=["revoked_at"])
        raise ValidationError(
            "This enrollment started too long ago — start it again.",
            code="enrolment_expired",
        )

    _gate_locked(device)
    matched = _matched_counter(unseal(device.secret), code)
    # P201 (audit _7 R5-L5): the unified TOTP refusal word — the
    # pre-fix confirm answered ``invalid_totp_code`` while the login
    # and step-up arms answered ``invalid_totp``; the same failure,
    # two codes. The API guide documents the unified word.
    if matched is None:
        _record_wrong_code(device)
        raise ValidationError("Invalid two-factor code.", code="invalid_totp")
    if device.last_used_counter is not None and matched <= device.last_used_counter:
        raise ValidationError("Invalid two-factor code.", code="invalid_totp")
    # P184 (audit 2's M-01): the arming's mutation tail — the confirm
    # stamp, the recovery-code mint, the session revoke, and the
    # MFA_ENABLED audit row — lands inside ONE atomic block: the
    # emission rides the fail-closed contract (a critical row that
    # cannot land re-raises and rolls the arming back with it — the
    # P126 membership model). The failure-accounting paths above (the
    # wrong-code counter) stay OUTSIDE the block on purpose — the
    # lockout ledger must survive the typed refusals.
    from apps.core.services.auth_service import blacklist_all_user_tokens

    with transaction.atomic():
        # P350 (the register's MFAA-04): the rowcount is HONOURED — the
        # login arm's own treatment (the P146/F-01c conditional pin
        # losing the race to a concurrent same-code writer is the typed
        # invalid_totp refusal, never a silently-armed device with a
        # minted recovery set the loser never proved)
        if not _record_success(device, matched):
            raise ValidationError("Invalid two-factor code.", code="invalid_totp")
        device.confirmed_at = timezone.now()
        device.save(update_fields=["confirmed_at", "updated_at"])

        raw_codes = []
        for _ in range(RECOVERY_CODE_COUNT):
            # P145 (audit 2's M-01): the 128-bit single-use code — the
            # 40-bit token_hex(5) shape moved to token_hex(16); the
            # sha256-at-rest + single-use semantics unchanged (codes
            # minted by the old shape keep consuming — the normalized
            # digest candidates cover both).
            raw = secrets.token_hex(16)
            raw_codes.append(raw)
        TotpRecoveryCode.objects.bulk_create(
            TotpRecoveryCode(
                device=device,
                user=user,
                code_hash=_recovery_digest(raw),
            )
            for raw in raw_codes
        )

        # P146 (audit report _3's F-03): arming a second factor revokes
        # every outstanding refresh token — a stolen session rotating on a
        # refresh token is evicted by the arming itself (the change_password
        # posture; the acting access token rides out its TTL).
        blacklist_all_user_tokens(user)

        _emit_mfa_audit(user, "MFA_ENABLED", critical=True)
    # P336/A6 (the 2026-12-31_1 report's MFA-05): the out-of-band enable
    # notice — AFTER the atomic tail (the disarm's own placement: the
    # audit row is the fail-closed evidence inside the transaction; the
    # e-mail is the courtesy that never rolls a completed arming back,
    # and never rides the critical re-raise path — the calm doctrine).
    from apps.core.services import security_notification_service

    security_notification_service.notify_mfa_enabled(user)
    return {"recovery_codes": raw_codes}


def deactivate(user: AppUser, password: str, sid: str | None = None) -> None:
    """Turn MFA off — the password re-auth required (a stolen access
    token alone cannot strip the factor): the device is revoked, the
    recovery set dies with it, the MFA_DISABLED audit row lands.

    P145 (audit 1's M-03): the re-auth rides the shared
    lockout-aware verifier; P334/D1 moved its accounting onto the
    re-auth lane — a wrong password here counts in the cache (five
    answer the typed ``reauth_locked`` for 15 minutes) and never
    touches the account's login counter (the P140 knob stays as the
    view-level flood guard).

    P190 (audit 1's AUD-08): the disarm joins the step-up-gated seam
    family — a factor-holding caller must ALSO show a fresh
    step-up window (the 5-minute session-lineage-bound pair; the
    ceremony is the factor-possession proof: a totp code or the
    passkey assertion — the audit's "require a fresh step-up (or
    the factor itself) to disable"). The gate sits between the
    device read and the P184 atomic tail: the password gate stays
    FIRST (the lockout counter moves whatever the window state),
    and the factor-less caller keeps the ``mfa_not_enabled`` shape
    (the gate never runs for them — there is nothing to strip). The
    privileged clause ("unless another factor remains") is satisfied
    BY DESIGN either way: TOTP and a passkey CAN coexist (the
    registration seam carries no anti-coexistence guard — the P147
    password re-auth + the factor-add step-up only, and
    uq_totp_device_live constrains TOTP rows alone), so a second
    factor MAY remain through the disarm — but the step-up window is
    the possession proof of the factor BEING disabled, which is the
    stronger demand and holds regardless. (P351/MFAA-09: the earlier
    single-factor justification was factually wrong; the behaviour —
    the stricter posture — never depended on it.)"""
    from apps.core.services.auth_service import verify_password_with_lockout

    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the password re-auth is required to "
        "disable multi-factor authentication.",
        reauth=True,
        sid=sid,
    )

    device = _live_device(user)
    if device is None:
        raise ValidationError(
            "Multi-factor authentication is not enabled on this account.",
            code="mfa_not_enabled",
        )
    # P190/AUD-08: the step-up gate — the disarm's own window demand
    # (the typed MfaStepUpRequired 403 carries the scope + the TTL +
    # the factor; the client renders the ceremony on it)
    require_step_up(user.id, scope="mfa_deactivate", sid=sid)
    now = timezone.now()
    # P184 (audit 2's M-01): the disarm's mutation tail — the revoke,
    # the recovery-set revoke, the session revoke, and the MFA_DISABLED
    # audit row — lands inside ONE atomic block (the arming's mirror:
    # a factor change that cannot be audited does not happen).
    from apps.core.services.auth_service import blacklist_all_user_tokens

    with transaction.atomic():
        device.revoked_at = now
        device.save(update_fields=["revoked_at", "updated_at"])
        TotpRecoveryCode.objects.filter(device=device, revoked_at=None).update(
            revoked_at=now
        )
        # P146 (F-03): the disarm symmetry — a factor change is a security
        # event in both directions
        blacklist_all_user_tokens(user)
        _emit_mfa_audit(user, "MFA_DISABLED", critical=True)
    # P211/F-09: the out-of-band disable notice — AFTER the atomic tail
    # (the audit row is the fail-closed evidence inside the transaction;
    # the e-mail is the courtesy that never rolls a completed disarm
    # back — the breach-alert precedent's own calm doctrine)
    from apps.core.services import security_notification_service

    security_notification_service.notify_mfa_disabled(user)


def regenerate_recovery_codes(
    user: AppUser, *, sid: str | None = None
) -> dict[str, list[str] | int]:
    """P336/C6 (the audit reports' L-02) — mint a fresh recovery set.

    Recovery codes could only be minted at enrolment: a user who burned
    most of the eight had no regeneration path short of disarming and
    re-enrolling the whole factor. This seam revokes every LIVE code of
    the user (unused AND unrevoked — a burned row is already dead and
    keeps its history) and mints ``RECOVERY_CODE_COUNT`` fresh ones the
    ``confirm_enrollment`` way (128-bit ``token_hex(16)``, digest-stored,
    raw shown ONCE in the caller's response).

    The gate (the disarm's own shape): the caller must hold a CONFIRMED
    device (a TOTP-less caller keeps the ``mfa_not_enabled`` word — there
    is no set to regenerate; the gate never runs for them) and a fresh
    step-up window stamped for the ``recovery_codes`` scope on the
    caller's OWN lineage (the P149/P202 rules — a stolen session cannot
    burn the user's escape hatch without the factor).

    P184 (the atomic doctrine): the revocation, the mint and the audit
    row land inside ONE atomic block on the critical leg — a
    regeneration that cannot be audited does not happen (the standing
    set stays live).

    The audit word: the live vocabulary (``audit.append_event``'s
    auth-shape whitelist AND the event_log action CHECK) carries no
    regeneration word — ``RECOVERY_CODES_REGENERATED`` would need a
    schema rung (out of scope here). The row therefore rides the EXISTING
    ``RECOVERY_CODE_USED`` word with ``regenerated: true`` + the counts in
    ``new_data`` as the discriminator (never a CHECK-violating word).

    No out-of-band notice: the consume notice's copy ("a recovery code
    was used to sign in") would be false here, and an honest notice needs
    an outbox kind the CHECK does not carry — the same rung class as the
    audit word. Registered, not sent.

    The factor itself is untouched: the device keeps its identity, its
    lock ladder and its sessions (regeneration is not a re-enrolment —
    the caller proved the factor a moment ago).
    """
    # P146 (F-01d): the device row FOR UPDATE — the regeneration's
    # serialization point (two concurrent mints cannot interleave around
    # the revoke/mint sequence); the caller's transaction holds the lock.
    device = _confirmed_device(user)
    if device is None:
        raise ValidationError(
            "Multi-factor authentication is not enabled on this account — "
            "there is no recovery-code set to regenerate.",
            code="mfa_not_enabled",
        )
    # P350 (MFAA-01): the mint-seam pepper gate (the confirm's own shape)
    _gate_mint_pepper()
    require_step_up(user.id, scope="recovery_codes", sid=sid)
    now = timezone.now()
    with transaction.atomic():
        revoked = TotpRecoveryCode.objects.filter(
            user=user, used_at=None, revoked_at=None
        ).update(revoked_at=now, updated_at=now)
        raw_codes = [secrets.token_hex(16) for _ in range(RECOVERY_CODE_COUNT)]
        TotpRecoveryCode.objects.bulk_create(
            TotpRecoveryCode(
                device=device,
                user=user,
                code_hash=_recovery_digest(raw),
            )
            for raw in raw_codes
        )
        _emit_mfa_audit(
            user,
            "RECOVERY_CODE_USED",
            critical=True,
            new_data_extra={
                "regenerated": True,
                "count": RECOVERY_CODE_COUNT,
                "revoked": revoked,
            },
        )
    # the honest count, the status surface's own predicate
    remaining = TotpRecoveryCode.objects.filter(
        device=device, used_at=None, revoked_at=None
    ).count()
    return {"recovery_codes": raw_codes, "remaining": remaining}


def status(user: AppUser) -> dict[str, bool | int]:
    """The caller's MFA posture (the status surface — one extra COUNT
    only for an enabled device).

    P334/D3 (report 4's L-06 member): ``recovery_codes_remaining`` —
    the unused, unrevoked codes on the live device (the one-time reveal
    shows the full set once; this is the standing count)."""
    device = _live_device(user)
    if device is None:
        return {"enabled": False, "pending": False, "recovery_codes_remaining": 0}
    enabled = device.confirmed_at is not None
    remaining = (
        TotpRecoveryCode.objects.filter(
            device=device, used_at=None, revoked_at=None
        ).count()
        if enabled
        else 0
    )
    pending = device.confirmed_at is None and (
        timezone.now() - device.created_at
    ) <= timedelta(minutes=ENROLMENT_PENDING_MINUTES)
    return {
        "enabled": enabled,
        "pending": pending,
        "recovery_codes_remaining": remaining,
    }


# ---------------------------------------------------------------------------
# the login gate
# ---------------------------------------------------------------------------


def verify_login_code(user: AppUser, code: str) -> None:
    """The second-factor gate for the login path: the confirmed
    device's lockout/verify/anti-replay, with the recovery-code
    fallback (a single-use code consumed in place of a TOTP code).

    Raises the typed errors: ``mfa_locked`` (the device lockout
    carrying the minutes), ``invalid_totp`` (a wrong/spent code — the
    recovery fallback also failed).

    P179 (audit report 1's AUD-03, the reachable half): the NEW-shape
    recovery codes (128-bit, 32-hex — the P145 mint) remain a working
    escape hatch while the device is LOCKED — the lock protects the
    6-digit TOTP space (the brute-force target); the 32-hex space is
    unguessable, so refusing it under the lock only held the
    legitimate holder out of their own account (the DoS shape). The
    legacy 10-char codes and the TOTP arm stay locked out."""
    # P160 (L-03's SELECT residual): the verify's reads run under the
    # user GUC — the caller (the login path) already set it; the direct
    # service-call shape (a caller that skipped the set) sets it here.
    set_login_user_context(user)
    # P146 (F-01): the locked section — _confirmed_device takes the
    # row FOR UPDATE (the house pattern), so the verify + the
    # accounting below run as one serialised unit per device.
    device = _confirmed_device(user)
    if device is None:
        # P274 (the four reports' convergent finding — LSG26-M02 /
        # R16-M04 / LSG27-M02 / AUD-M03): the login GATE read a
        # confirmed device (auth_service calls this verify only when
        # it saw one) — a device that vanished before the verify is
        # ALWAYS the mid-flight change (a concurrent deactivation or
        # revoke racing the password-verified login). The gate fails
        # CLOSED: the typed mfa_state_changed refusal forces a fresh
        # login (the pre-P274 ``return`` completed the login
        # single-factor — the fail-open shape).
        raise ValidationError(
            "Your two-factor setup changed during sign-in — start "
            "the sign-in again (the account's factor state changed "
            "mid-flight; a fresh login re-reads it).",
            code="mfa_state_changed",
        )

    device_locked = (
        device.locked_until is not None and device.locked_until > timezone.now()
    )
    if not device_locked:
        _gate_locked(device)
        matched = _matched_counter(unseal(device.secret), code)
        if matched is None:
            # the recovery-code fallback BEFORE the counter accounting (a
            # recovery code is not a wrong TOTP attempt)
            if _consume_recovery_code(user, code):
                return
            _record_wrong_code(device)
            raise ValidationError("Invalid two-factor code.", code="invalid_totp")

        if _replay_refused(device, matched):
            raise ValidationError("Invalid two-factor code.", code="invalid_totp")
        if not _record_success(device, matched):
            # P146 (F-01c): the conditional pin lost the race — the same
            # code verified concurrently (the anti-replay proof)
            raise ValidationError("Invalid two-factor code.", code="invalid_totp")
        return

    # the locked arm (P179/AUD-03): the NEW-shape recovery codes stay
    # the escape hatch — anything else is the typed mfa_locked refusal.
    normalized = code.strip().replace(" ", "").replace("-", "")
    is_new_shape = len(normalized) == 32 and all(
        c in "0123456789abcdef" for c in normalized.lower()
    )
    if is_new_shape and _consume_recovery_code(user, code):
        return
    # the typed refusal rides the house helper (_gate_locked — the same
    # minutes formula, the narrowing the inline arithmetic could not
    # prove; the unreachable fall-through keeps the refusal typed even
    # if the lock stamp vanished mid-flight)
    _gate_locked(device)
    raise ValidationError("Two-factor is locked.", code="mfa_locked")


# ---------------------------------------------------------------------------
# P137/H-02 (the second leg) — the per-operation step-up window
# ---------------------------------------------------------------------------

# the step-up window's TTL (the P100 numbering doctrine: the window is
# a domain rule, not a knob — the GitHub-sudo / Google-re-auth pattern).
# P173: the citable record is docs/ADR-P172-TTL-doctrine.md — audit 2's
# L-01 ask, delivered: a comment pointing at the ADR if the value is
# ever challenged (any change writes a NEW ADR, threat-model first).
MFA_STEP_UP_TTL_SECONDS = 300


def step_up(
    user: AppUser,
    code: str,
    sid: str | None = None,
    scope: str | None = None,
) -> dict[str, str]:
    """Open the per-operation re-verification window (the second leg of
    audit 2's H-02): a fresh authenticator code stamps the window on
    the device row — every sensitive seam within the window proceeds,
    every seam past it refuses the typed 403.

    P149/Leg B (v1.2.38): the window is SESSION-LINEAGE-BOUND — the sid
    (the caller's login lineage, threaded from the token) is stamped
    beside the timestamp; the gate matches BOTH. A sid-less caller
    (a pre-change lineage) is refused (fail-closed: an unbindable
    window is no window — the re-login mints the sid).

    P202 (report 7's R5-I2, v1.2.59): the window is SCOPE-STAMPED — the
    scope the ceremony was opened FOR rides the stamp beside the
    lineage pair. An unregistered scope is a LOUD programming error
    (the ``require_step_up`` registry precedent — drift can never
    silently ungat a seam); a NULL scope keeps the shared model for
    the ordinary seams and re-steps-up for the stamped pair
    (``filing``/``role_grants``).

    Rides the login gate's machinery verbatim (one shared failure
    budget, one doctrine): ``_gate_locked`` (the device lockout),
    ``_matched_counter`` (the ±1-step skew window), the anti-replay
    counter check, ``_record_success`` — plus the window stamp + the
    MFA_STEP_UP audit row (auth-shape on core.app_user).

    Returns ``{"step_up_expires_at": <iso>}`` — the window's expiry.
    """
    from common.exceptions import ValidationError

    # P202: the scope validates against the SAME registry the gate
    # checks — fail-closed loud on drift (never a silent ungat).
    if scope is not None and scope not in STEP_UP_SCOPES:
        raise ValueError(f"unregistered step-up scope: {scope!r}")

    # P146 (F-01e): the step-up's three writes (the accounting + the
    # device window stamp + the user-level stamp) serialise on the
    # FOR UPDATE device row (_confirmed_device's own lock).
    device = _confirmed_device(user)
    if device is None:
        raise ValidationError(
            "Multi-factor authentication is not enabled on this account — "
            "there is no second factor to verify with.",
            code="mfa_not_enabled",
        )

    # P149/Leg B: the sid requirement AFTER the factor gate (the
    # factor-less actor keeps its mfa_not_enabled shape whatever the
    # token; a factor-holding actor without a lineage sid is refused —
    # fail-closed: an unbindable window is no window)
    if not sid:
        raise ValidationError(
            "This session's token carries no sid claim — re-login to "
            "mint the session lineage, then step up (the step-up window "
            "is bound to the session, never the user).",
            code="step_up_sid_missing",
        )

    _gate_locked(device)
    matched = _matched_counter(unseal(device.secret), code)
    if matched is None:
        _record_wrong_code(device)
        raise ValidationError("Invalid two-factor code.", code="invalid_totp")
    # P263 (the audits' MFA-01/AUDIT-M05/L01 family): the SAME replay
    # decision as the login arm — ``_replay_refused`` carries the P253
    # one-shot skipped-window availability exception. The pre-P263
    # raw counter pre-check refused the current-window code for up to
    # ~30 s after a +1-skew login (the "ONE clock-tolerance policy"
    # docstring's promise the code did not keep).
    if _replay_refused(device, matched):
        raise ValidationError("Invalid two-factor code.", code="invalid_totp")
    if not _record_success(device, matched):
        # P146 (F-01c): the raced pin — the same code stepped up
        # concurrently
        raise ValidationError("Invalid two-factor code.", code="invalid_totp")

    now = timezone.now()
    device.last_step_up_at = now
    # P146 (F-01): failed_attempts/locked_until are owned by the
    # conditional _record_success UPDATE — this save must not clobber
    # them with the stale in-memory values
    device.save(update_fields=["last_step_up_at", "updated_at"])
    # P139/H-02 (the third leg) + P149/Leg B: the user-level stamp AND
    # the sid — the gate matches BOTH (the passkey-only actor has no
    # device row; the device stamp stays as the diagnostic write, it
    # retired from the gate — it cannot be token-bound)
    AppUser.objects.filter(pk=user.pk).update(
        mfa_step_up_at=now,
        mfa_step_up_sid=sid,
        mfa_step_up_scope=scope,
        updated_at=now,
    )
    _emit_mfa_audit(user, "MFA_STEP_UP")
    from datetime import timedelta

    return {
        "step_up_expires_at": (
            now + timedelta(seconds=MFA_STEP_UP_TTL_SECONDS)
        ).isoformat()
    }


def actor_sid(request: object) -> str | None:
    """P149/Leg B: the caller's sid claim off the verified token (None
    when absent — the fail-closed path). DRF sets ``request.auth`` to
    the SimpleJWT validated token; its payload carries the sid."""
    token = getattr(request, "auth", None)
    if token is None:
        return None
    try:
        sid: object | None = token.payload.get("sid")
    except AttributeError:
        return None
    return sid if isinstance(sid, str) else None


def actor_holds_confirmed_factor(user_id: uuid.UUID) -> bool:
    """P237/M07 (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09): the
    factor census the filing seam's strict flag reads — True when the
    actor holds ANY confirmed second factor (a confirmed TOTP device
    or a live passkey — the same pair ``require_step_up``'s own
    factor detection reads). The strict deployment profile
    (``REQUIRE_FILING_MFA``) refuses a factor-less PRIVILEGED filer
    even inside the 14-day enrolment grace: statutory filing waits
    for the factor, the grace does not carry it."""
    device = TotpDevice.objects.filter(
        user_id=user_id, revoked_at=None, confirmed_at__isnull=False
    ).first()
    if device is not None:
        return True
    from apps.core.models import WebauthnCredential

    return WebauthnCredential.objects.filter(
        user_id=user_id, revoked_at=None
    ).exists()


def filing_actor_is_factorless_privileged(user_id: uuid.UUID) -> bool:
    """P237/M07: the filing seam's strict-flag question, one public
    read — True when the actor holds a PRIVILEGED role AND no
    confirmed second factor (the ``REQUIRE_FILING_MFA`` deployment
    profile refuses exactly this shape at the filing seam, grace
    window notwithstanding). The factor-holding filer and the
    unprivileged tier answer False (their own doctrines govern)."""
    return _holds_privileged_role(user_id) and not actor_holds_confirmed_factor(
        user_id
    )


def _holds_privileged_role(user_id: uuid.UUID) -> bool:
    """P150/H-01: the actor's accepted memberships against the seven
    CONTROL flags (Role.is_privileged's own set — the approvers/
    admins doctrine). Any org: the second factor is per-user, not
    per-org."""
    from django.db.models import Q

    from apps.core.models import Role, UserOrganisation

    privileged_q = (
        Q(can_manage_org=True)
        | Q(can_manage_users=True)
        | Q(can_approve_invoices=True)
        | Q(can_void_invoices=True)
        | Q(can_file_gst=True)
        | Q(can_manage_banking=True)
        | Q(can_export_data=True)
    )
    return UserOrganisation.objects.filter(
        user_id=user_id,
        accepted_at__isnull=False,
        role__in=Role.objects.filter(privileged_q),
    ).exists()


def _gate_privileged_enrolment(user_id: uuid.UUID, scope: str) -> None:
    """The factor-less PRIVILEGED path of the seam gate: within the
    14-day enrolment window the seam passes (the countdown); past it
    — or without one — the typed refusal (the audit's own code name)
    whose details carry the remedy. Returns None on pass."""
    from common.exceptions import MfaEnrolmentRequired

    if not _holds_privileged_role(user_id):
        # the unprivileged creation tier: the opt-in contract
        return
    deadline = (
        AppUser.objects.filter(pk=user_id)
        .values_list("mfa_enrolment_deadline", flat=True)
        .first()
    )
    now = timezone.now()
    if deadline is not None and deadline > now:
        # the grandfather window: the countdown continues
        return
    # P179 (audit report 1's AUD-04): the inline detail points at the
    # LIVE route (POST /api/v1/auth/mfa/ — the org_policy constant's
    # own value; the pre-P179 literal named the 404 /mfa/enroll/ path).
    details: dict[str, object] = {"scope": scope, "enrolment": "/api/v1/auth/mfa/"}
    if deadline is not None:
        details["deadline"] = deadline.isoformat()
    raise MfaEnrolmentRequired(details=details)


# P194 (audit 2's M-08): the ONE central sensitivity policy — every
# gated seam's scope must live HERE; ``require_step_up`` validates
# membership (an unregistered scope is a LOUD fail-closed programming
# error — drift can never silently ungat a seam). The census: the P137
# statutory family (filing / gst_amend / gst_payment / payments) + the
# exports seam + role_grants + the P190 mfa_deactivate disarm + the
# P194 five (passkey_removal — the TOTP disarm's parity; org
# deactivation; the GST registration toggle; the GST-critical settings
# subset; bank-detail changes).
STEP_UP_SCOPES: frozenset[str] = frozenset(
    {
        "filing",
        "gst_amend",
        "gst_payment",
        "payments",
        "exports",
        "role_grants",
        "mfa_deactivate",
        "passkey_removal",
        "org_deactivation",
        "gst_registration",
        "gst_settings",
        "coverage_correction",
        "bank_details",
        # P336/A1+A2 (the 2026-12-31_1 report's MFA-01 / MFA-02): adding a
        # factor and rewriting the org's MFA policy are crown-jewel actions —
        # each demands a window stamped for ITSELF (the P202 rule). A
        # password re-auth alone no longer plants a passkey on a factor-
        # holding account, and a manager session cannot weaken the policy
        # without the fresh window.
        "factor_add",
        "org_policy",
        # P336/C6 (the audit reports' L-02): regenerating the recovery
        # set revokes every standing code and mints a fresh eight — a
        # credential mutation of the disarm's weight, demanding a window
        # stamped for ITSELF (the P202 rule; lineage-bound, the P149 rule).
        "recovery_codes",
    }
)

# P202 (report 7's R5-I2) + P218 (the 2026-12-15 reports' LSG-L01/
# LSG7-L01): the WHOLE registry demands a window stamped for its own
# scope — one fresh code no longer opens any other gated seam. The
# stamped set EQUALS the registry (the p218 gate pins the equality: a
# future scope joins BOTH frozensets or the gate fails — drift can
# never silently ungat a seam). An unstamped window (a NULL scope — a
# pre-change row, a ceremony without the param) covers NOTHING —
# fail-closed, the P202 doctrine extended to the whole registry.
STEP_UP_STAMPED_SCOPES: frozenset[str] = frozenset(
    {
        "filing",
        "gst_amend",
        "gst_payment",
        "payments",
        "exports",
        "role_grants",
        "mfa_deactivate",
        "passkey_removal",
        "org_deactivation",
        "gst_registration",
        "gst_settings",
        "coverage_correction",
        "bank_details",
        "factor_add",
        "org_policy",
        "recovery_codes",
    }
)


def require_step_up(user_id: uuid.UUID, scope: str, sid: str | None = None) -> None:
    """The seam gate: an actor holding ANY confirmed second factor (a
    confirmed TOTP device or a live passkey — the P139 extension) needs
    a fresh window for the sensitive operation at hand. A factor-less
    actor passes ONLY on the unprivileged opt-in tier (P150/P157): a
    PRIVILEGED actor (the seven control flags) or a knob-listed role
    under a per-org MFA policy gets the typed enrolment refusal
    (MfaEnrolmentRequired — the 14-day grandfather window is the
    countdown), never a silent pass.

    The TTL boundary: ``now - stamp <= TTL`` passes; one second past
    refuses (the typed ``MfaStepUpRequired`` 403 whose ``details``
    carry the TTL + the scope + the FACTOR — the refusal IS the
    disclosure: the client renders the totp prompt or the passkey
    ceremony on it).

    P149/Leg B (v1.2.38): the window is SESSION-LINEAGE-BOUND. The
    ONLY freshness source is the user-level pair
    (``app_user.mfa_step_up_at`` + ``app_user.mfa_step_up_sid``) — BOTH
    must match the caller: the stamp fresh AND the sid equal. The P137
    device-row stamp RETIRED from the gate (it cannot be token-bound —
    no sid column on the device row; it stays a diagnostic write). A
    sid-less caller (a pre-change lineage, a foreign mint) always
    refuses — fail-closed: an unbindable window is no window; the
    re-login is the remedy.
    """
    from datetime import timedelta

    from common.exceptions import MfaStepUpRequired

    # P194 (audit 2's M-08): the central registry's own membership
    # check — fail-closed on drift (a seam calling with an
    # unregistered scope is a programming error, surfaced loudly;
    # it may NEVER read as a silent pass).
    if scope not in STEP_UP_SCOPES:
        raise ValueError(f"unregistered step-up scope: {scope!r}")

    # P336/A1: ``factor_add`` is the ENROLMENT REMEDY itself — the P150
    # privileged gate and the P157 knob gate below both answer a
    # factor-less actor with "enable two-factor", so demanding a factor
    # on the route that adds one would deadlock every privileged
    # factor-less actor (past or without the 14-day window) out of the
    # remedy. The scope therefore binds ONLY a factor-HOLDING actor
    # (the second factor must be proven before another is added); the
    # factor-less actor enrols on the password re-auth (the opt-in
    # contract every enrolment route has always had).
    if scope == "factor_add" and not actor_holds_confirmed_factor(user_id):
        return

    device = TotpDevice.objects.filter(
        user_id=user_id, revoked_at=None, confirmed_at__isnull=False
    ).first()
    if device is not None:
        factor = "totp"
    else:
        from apps.core.models import WebauthnCredential

        if WebauthnCredential.objects.filter(
            user_id=user_id, revoked_at=None
        ).exists():
            factor = "webauthn"
        else:
            # P150/H-01 (audit 2's "single largest residual
            # authentication risk"): a factor-less actor holding a
            # PRIVILEGED role (the seven CONTROL flags — the
            # approvers/admins doctrine; the org-creation bootstrap
            # Owner and the pre-P139 memberships) no longer passes
            # silently. The 14-day enrolment window (the grandfather
            # stamp) is the countdown; past it — or never granted —
            # the typed refusal carries the enrolment remedy. The
            # UNPRIVILEGED creation tier keeps the opt-in contract
            # (never forced) — for every actor the privileged gate
            # does NOT own.
            _gate_privileged_enrolment(user_id, scope)
            # P157 (audit 1's M-12): the per-org MFA policy's seam gate
            # — the same enrolment-window doctrine for the knob-listed
            # roles (the org's own policy, the FIRST organisation_setting
            # consumer). The order is the precedence contract: the
            # GLOBAL privileged class refuses with the P150 shape
            # FIRST (its details carry the scope + deadline, never the
            # orgs list); only then does the knob gate consult — a
            # past-window listed actor gets the SAME 403 family with
            # the orgs/roles disclosure. Within-window both pass (the
            # P150 countdown semantics exactly).
            from apps.core.services import org_policy_service

            org_policy_service.gate_seam_enrolment(user_id, scope)
            return

    # the user-level TRIPLE only (the sid-bound window + the P202
    # scope stamp); the P137 device-row stamp retired from the gate
    # at P149/Leg B
    row = (
        AppUser.objects.filter(pk=user_id)
        .values_list("mfa_step_up_at", "mfa_step_up_sid", "mfa_step_up_scope")
        .first()
    )
    stamp, stamp_sid, stamp_scope = row if row else (None, None, None)
    if (
        stamp is not None
        and stamp_sid is not None
        and sid is not None
        and stamp_sid == sid
        # P202 (report 7's R5-I2): the coverage rule — a window
        # covers its OWN scope plus every NON-stamped scope; the two
        # crown jewels demand a window stamped for themselves. An
        # unstamped (NULL-scope) window never covers a stamped seam.
        and (stamp_scope == scope or scope not in STEP_UP_STAMPED_SCOPES)
        and (timezone.now() - stamp) <= timedelta(seconds=MFA_STEP_UP_TTL_SECONDS)
    ):
        return

    raise MfaStepUpRequired(
        details={
            "ttl_seconds": MFA_STEP_UP_TTL_SECONDS,
            "scope": scope,
            "factor": factor,
        }
    )


def require_factor_add_window(user: AppUser, sid: str | None) -> None:
    """P336/A1 (the 2026-12-31_1 report's MFA-01): the ONE gate every
    factor-ADDING seam calls — the passkey registration pair
    (``webauthn_service``) and the TOTP enrolment pair (this module).
    A factor-holding actor needs a ``factor_add`` window stamped for
    the calling lineage; the factor-less actor passes (the exemption
    lives in ``require_step_up``, beside the scope's registry)."""
    require_step_up(user.id, scope="factor_add", sid=sid)
