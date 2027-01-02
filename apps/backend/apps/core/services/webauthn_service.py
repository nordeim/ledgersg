"""P139 (audit 2's H-02, the third leg) — the WebAuthn/passkey service.

The passkey lifecycle, riding the P136/P137 machinery verbatim where
the doctrine is shared:

- **The envelope**: the server challenge is a SECRET — it ships in
  the same ``mfa_crypto`` Fernet envelope as the TOTP secret (the
  sealed value never rides the audit trail; the shared writer's
  redaction). The COSE public key is public by design and rides
  unsealed.
- **The challenge lifecycle**: single-use, the 120s TTL; a fresh
  begin of ANY kind supersedes the user's live challenge rows (the
  ceremonies are sequential per user — one outstanding challenge
  is the doctrine, which also makes the finish's kind unambiguous).
- **The registration** (authenticated begin/finish): the options JSON
  for ``navigator.credentials.create``, the ``none``-format
  attestation verified by the maintained library against the row's
  unsealed challenge, the credential row landed with the monotonic
  ``sign_count`` (the clone-detection doctrine — a non-increasing
  counter is the typed clone refusal), the ``MFA_PASSKEY_ADDED``
  audit row (auth-shape on core.app_user — the P101 precedent).
- **The login factor** (``begin_login`` — email+password, the
  password verdict first: never an oracle): mints the assertion
  challenge; ``finish_assertion`` verifies the signature and mints
  the JWT pair (the login_view's own response shape).
- **The step-up factor** (authenticated ``begin_step_up`` +
  finish): opens the P137 per-operation window by stamping the
  USER-level ``mfa_step_up_at`` (the same 300s TTL — every seam
  gate reads it).
- **The removal**: the password re-auth (the deactivate mirror — a
  stolen access token alone cannot strip the factor) + the
  ``MFA_PASSKEY_REMOVED`` audit row + the revoke residue.

The verification rides ``webauthn`` (the maintained duvet-webauthn
library — no hand-rolled CBOR/attestation parsing). The RP id + the
origin come from the settings knobs (the dev/testing defaults are
localhost; production sets its own — the DEPLOYMENT runbook).
"""

from __future__ import annotations

import json
import secrets
from datetime import timedelta
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    import uuid

    from webauthn.helpers.structs import (
        PublicKeyCredentialCreationOptions,
        PublicKeyCredentialRequestOptions,
    )

from django.db import IntegrityError, transaction
from django.db.models import DateTimeField, ExpressionWrapper, F, Q
from django.db.models.functions import Now
from django.utils import timezone

from apps.core.models import (
    AppUser,
    AuditEventLog,
    WebauthnChallenge,
    WebauthnCredential,
)

# P198 (the M-2 twin, schema rung v1.2.57): the passkey arm's probe
# ladder — the P194/M-2 answer mirrored. The ladder's own budget keys
# come from the mfa_service module-level constants (the SHARED ladder:
# a future window change moves both factor arms together — the honest
# single source; the P194 DEVICE_LOCKOUT_THRESHOLD / LADDER / CAP).
# mfa_service imports nothing from here at module level — the seam
# is circular-import-free.
from apps.core.services.mfa_service import DEVICE_LOCK_CAP as _PROBE_LOCK_CAP
from apps.core.services.mfa_service import (
    DEVICE_LOCK_LADDER_MINUTES as _PROBE_LADDER_MINUTES,
)
from apps.core.services.mfa_service import (
    DEVICE_LOCKOUT_THRESHOLD as _PROBE_LOCKOUT_THRESHOLD,
)
from apps.core.services.mfa_service import STEP_UP_SCOPES as _STEP_UP_SCOPES
from common.exceptions import ValidationError
from common.mfa_crypto import seal, unseal

# the domain-rule constants (the P100 numbering doctrine: neither the
# TTL nor the RP name is a knob — the posture knobs are in settings).
# P173: the TTL's citable record is docs/ADR-P172-TTL-doctrine.md —
# audit 2's L-01 ask, delivered: a comment pointing at the ADR if the
# value is ever challenged (any change writes a NEW ADR first).
WEBAUTHN_CHALLENGE_TTL_SECONDS = 120
RP_NAME = "LedgerSG"

WEBAUTHN_REQUIRED_MESSAGE = (
    "This account signs in with a passkey — the browser-credential "
    "ceremony is required to complete the sign-in."
)


def _posture() -> tuple[str, str]:
    """The (rp_id, origin) pair off the settings (the knobs)."""
    from django.conf import settings as dj_settings

    return dj_settings.WEBAUTHN_RP_ID, dj_settings.WEBAUTHN_ORIGIN


def _b64url(raw: bytes) -> str:
    import base64

    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64url_decode(value: str) -> bytes:
    import base64

    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def _emit_audit(
    user: AppUser,
    action: str,
    *,
    critical: bool = False,
    context: dict[str, str | None] | None = None,
) -> None:
    """The auth-shape row on core.app_user (the P101 precedent — the
    service-level emission without request context).

    P184 (audit 2's M-01): the ``critical`` leg — the passkey
    lifecycle words (MFA_PASSKEY_ADDED / MFA_PASSKEY_REMOVED) emit
    fail-closed. The emit's own critical re-raise (the P126
    mechanism) propagates to the caller's atomic block: the
    planting/strip and its audit row commit together or not at all
    (the membership model). The DEFAULT leg keeps the loud-swallow
    contract — the residual-availability minute: a MFA_STEP_UP
    observability row must never break the step-up it observes."""
    if critical:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data={"email": user.email},
            critical=True,
            ip_address=(context or {}).get("ip_address"),
            user_agent=(context or {}).get("user_agent"),
            request_path=(context or {}).get("request_path"),
        )
        return
    try:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data={"email": user.email},
            ip_address=(context or {}).get("ip_address"),
            user_agent=(context or {}).get("user_agent"),
            request_path=(context or {}).get("request_path"),
        )
    except Exception:  # noqa: BLE001 — audit emission must not break the MFA flow
        import logging

        logging.getLogger(__name__).warning(
            "audit emission failed for %s user=%s",
            action,
            user.id,
            exc_info=True,
        )


def has_live_credential(user_id: uuid.UUID) -> bool:
    """Whether the user holds ANY live passkey (the login-gate
    precedence check + the privileged-role enforcement read)."""
    return WebauthnCredential.objects.filter(user_id=user_id, revoked_at=None).exists()


def _locked_copy(minutes: int, *, cap: bool = False) -> str:
    """The typed ``webauthn_locked`` message — the minutes-carrying
    mirror of ``mfa_service._gate_locked``'s copy, with the PASSKEY
    arm's own honest difference: NO recovery-code hatch (the recovery
    codes are the TOTP enrolment's own rows — a passkey-only user has
    none), so the copy names the WAIT remedy alone at every rung. The
    cap decision keys on the CUMULATIVE lock_count (the mfa mirror —
    never the floor-divided minutes, which read 1439 inside a 24-hour
    window)."""
    if cap or minutes >= _PROBE_LADDER_MINUTES[-1]:
        # the cap rung's wait copy (the honest difference — never the
        # mfa_locked recovery-code escape the TOTP arm carries)
        return (
            f"Passkey sign-in is locked after repeated probes — try "
            f"again in ≈ {minutes} minutes (the wait is the remedy on "
            "this factor; a passkey-only account carries no recovery codes)."
        )
    return f"Passkey sign-in is locked. Try again in {minutes} minutes."


def _gate_locked_set(user: AppUser) -> None:
    """P198 — the all-locked gate: refuse when the user's WHOLE live
    credential set is inside the lock window (the mfa_locked mirror;
    an unlocked sibling keeps the honest ceremony available — the
    finish gates the PRESENTED credential, this gate the SET)."""
    now = timezone.now()
    unlocked = WebauthnCredential.objects.filter(
        user=user, revoked_at=None
    ).filter(Q(locked_until=None) | Q(locked_until__lte=now))
    if not unlocked.exists():
        any_locked = (
            WebauthnCredential.objects.filter(user=user, revoked_at=None)
            .filter(locked_until__gt=now)
            .order_by("-locked_until")
            .first()
        )
        if any_locked is not None and any_locked.locked_until is not None:
            minutes = int(
                max(1, (any_locked.locked_until - now).total_seconds() // 60)
            )
            raise ValidationError(
                _locked_copy(minutes, cap=any_locked.lock_count >= _PROBE_LOCK_CAP),
                code="webauthn_locked",
            )


def _charge_required_probe(user: AppUser) -> None:
    """P198 — the no-ceremony probe charge: the M-2 twin of the TOTP
    arm's ``_record_wrong_code`` no-code accounting.

    The set-wide doctrine: the SET is the account's passkey factor —
    one probe budget regardless of the device count (the single-budget
    mirror of the one-TOTP-device arm). The F() expression + the
    conditional-UPDATE lock (the P146/F-01a concurrency doctrine,
    verbatim mirror): the increment is atomic, the lock is the
    conditional UPDATE's own rowcount keyed on the pre-update
    ``lock_count`` (the M-3 ladder 15 min → 1 h → 24 h), and the
    counter CONSUMES on lock (the P101 reset-on-lock shape).

    A legitimate two-request login pays nothing: the client's own
    ceremony (the webauthn_required response drives begin → finish)
    resets the whole live set's ladder on the successful assertion —
    the "zero UX cost" doctrine (P194's own minute)."""
    from apps.core.services import mfa_service

    _gate_locked_set(user)
    live = WebauthnCredential.objects.filter(user=user, revoked_at=None)
    if not live.exists():
        # the precedence caller (login_user) already checked
        # has_live_credential — the honest no-op for the direct caller
        return
    WebauthnCredential.objects.filter(user=user, revoked_at=None).update(
        failed_attempts=F("failed_attempts") + 1
    )
    # the lock is the conditional UPDATE's OWN rowcount — the emission
    # fires on the lock TRANSITION (the P194 mirror). P202 (report 7's
    # race residue, the twin's mirror): the rung pick moves INTO the
    # per-row UPDATE — ``mfa_service._ladder_window_case`` derives the
    # window from the row's OWN pre-update ``lock_count`` (one
    # statement per row, atomic — the separate `pre` read is gone; two
    # concurrent probes can never again pick the same rung). The cap
    # parametre is the rung-3 WAIT, NOT the TOTP arm's
    # never-clearing window: a passkey-only account carries no
    # recovery codes — hard-locking it would brick the account (the
    # asymmetry IS the design).
    locked = 0
    for row in live:
        locked += WebauthnCredential.objects.filter(
            Q(pk=row.pk),
            Q(failed_attempts__gte=_PROBE_LOCKOUT_THRESHOLD),
            # the stale-lock guard: an expired lock is a fresh window
            Q(locked_until=None) | Q(locked_until__lte=timezone.now()),
        ).update(
            lock_count=F("lock_count") + 1,
            locked_until=ExpressionWrapper(
                Now()
                + mfa_service._ladder_window_case(
                    timedelta(minutes=_PROBE_LADDER_MINUTES[-1])
                ),
                output_field=DateTimeField(),
            ),
            failed_attempts=0,
        )
    if locked:
        _emit_audit(user, "MFA_DEVICE_LOCKED", critical=False)
        # P211/F-09: the passkey twin's out-of-band lock notice — the
        # same kind, the arm word carries the differentiator (the calm
        # doctrine: the lock stands whatever the send does; the window
        # figure is the live set's EARLIEST lock — the honest "any of
        # your passkeys unlocks again in about N minutes")
        earliest = (
            WebauthnCredential.objects.filter(
                user=user, revoked_at=None, locked_until__gt=timezone.now()
            )
            .order_by("locked_until")
            .first()
        )
        if earliest is not None and earliest.locked_until is not None:
            from apps.core.services import security_notification_service

            security_notification_service.notify_passkey_locked(
                user, earliest.locked_until
            )


def _reset_live_set_ladder(user: AppUser) -> None:
    """P198 — the successful assertion's reset: the possession proof
    is the legitimate holder's, and the WHOLE live set's ladder clears
    (``lock_count`` included — the ``_consume_recovery_code``
    precedent: a success ends the run; the NIST cumulative cap counts
    consecutive failures)."""
    WebauthnCredential.objects.filter(user=user, revoked_at=None).update(
        failed_attempts=0, locked_until=None, lock_count=0
    )


def _mint_challenge(user: AppUser, kind: str) -> bytes:
    """Supersede the user's live challenge rows OF THE SAME KIND, mint
    a fresh sealed row, return the RAW challenge for the options
    builder.

    P146 (audit report _3's F-08): the supersede is kind-scoped — the
    pre-P146 any-kind supersede let an unrelated ceremony's begin kill
    an in-flight login/step_up challenge (the cross-kind DoS).

    P185 (audit 2's M-03): the mint is serialised per user — the
    AppUser row is taken FOR UPDATE inside ONE atomic block FIRST
    (the P146 per-device doctrine lifted to the user row), then the
    supersede/mint sequence runs inside the SAME block; the supersede
    consumes ALL unconsumed same-kind rows (an expired-but-unconsumed
    row is already dead — the TTL is its own lifecycle; consuming it
    changes no ceremony outcome and keeps the v1.2.51 partial-unique
    index's predicate IMMUTABLE). Two parallel begins can no longer
    interleave supersede/mint sequences around each other; a raced
    residue answers the typed ``webauthn_challenge_conflict`` when the
    ``uq_webauthn_challenge_live_kind`` index catches it (the DDL
    backstop), never an uncontrolled IntegrityError 500."""
    now = timezone.now()

    try:
        with transaction.atomic():
            # P185 (M-03): the user-row lock — the account is the
            # ceremony's serialization point; every begin caller
            # (registration / login / passwordless / step_up) is
            # covered by construction through this single seam.
            AppUser.objects.select_for_update().get(pk=user.pk)
            WebauthnChallenge.objects.filter(
                user=user, kind=kind, consumed_at=None
            ).update(consumed_at=now, updated_at=now)
            raw = secrets.token_bytes(32)
            WebauthnChallenge.objects.create(
                user=user,
                challenge=seal(_b64url(raw)),
                kind=kind,
                expires_at=now + timedelta(seconds=WEBAUTHN_CHALLENGE_TTL_SECONDS),
            )
    except IntegrityError as exc:
        raise ValidationError(
            "A passkey ceremony is already running for this purpose on "
            "this account — finish it or start it again.",
            code="webauthn_challenge_conflict",
        ) from exc
    return raw


def _live_challenge(
    user: AppUser, kind: str | tuple[str, ...]
) -> WebauthnChallenge:
    """The user's single live (unconsumed, unexpired) challenge row OF
    THE EXPECTED CEREMONY KIND — or the typed refusal when there is
    none / it is stale / the only live row belongs to a different
    ceremony.

    P146 (audit report _3's F-08): the kind predicate — a challenge
    minted under one ceremony's gates is never consumed by another
    ceremony's finish (the typed ``webauthn_challenge_mismatch``)."""
    now = timezone.now()
    kinds = (kind,) if isinstance(kind, str) else tuple(kind)
    rows = list(
        WebauthnChallenge.objects.filter(
            user=user, kind__in=kinds, consumed_at=None
        ).order_by("created_at")
    )
    fresh = [row for row in rows if row.expires_at > now]
    if not fresh:
        if rows:
            raise ValidationError(
                "The sign-in challenge has expired — start the ceremony again.",
                code="webauthn_challenge_expired",
            )
        # a live row of a DIFFERENT ceremony: the typed mismatch (the
        # user is mid-flight on another purpose — never consumable here)
        wrong_kind = WebauthnChallenge.objects.filter(
            user=user, consumed_at=None, expires_at__gt=now
        ).exclude(kind__in=kinds)
        if wrong_kind.exists():
            raise ValidationError(
                "A passkey ceremony is already running for a different "
                "purpose — finish it or start this one again.",
                code="webauthn_challenge_mismatch",
            )
        raise ValidationError(
            "No live challenge — begin the passkey ceremony first.",
            code="webauthn_challenge_required",
        )
    return fresh[-1]


def _options_json(
    options: PublicKeyCredentialCreationOptions | PublicKeyCredentialRequestOptions,
) -> dict[str, object]:
    """The options as the JSON-shaped dict the frontend feeds to
    ``navigator.credentials.create/get`` (options_to_json + parse)."""
    from typing import cast

    from webauthn import options_to_json

    return cast("dict[str, object]", json.loads(options_to_json(options)))


# ---------------------------------------------------------------------------
# the registration lifecycle
# ---------------------------------------------------------------------------


def _refuse_totp_precedence(user: AppUser) -> None:
    """P336/A1 (the 2026-12-31_1 report's MFA-01): a CONFIRMED TOTP device
    routes every sign-in through the password+TOTP lane — the passkey
    login paths refuse with the typed ``mfa_required`` instead of minting
    a session that skipped the enrolled factor. Mirrors ``login_user``'s
    own precedence rule (``auth_service.login_user``)."""
    from apps.core.services.mfa_service import MFA_REQUIRED_MESSAGE, _confirmed_device

    if _confirmed_device(user) is not None:
        raise ValidationError(MFA_REQUIRED_MESSAGE, code="mfa_required")


def _require_factor_add_step_up(user: AppUser, sid: str | None) -> None:
    """P336/A1: the ``factor_add`` window — a factor-holding actor adds a
    passkey only inside a fresh step-up stamped for this scope (the
    ``passkey_removal`` doctrine carried to the ADD side). The ONE gate
    is ``mfa_service.require_factor_add_window``: the factor-less actor
    passes there (the enrolment is the P150/P157 remedy itself — the
    first GREEN run's deadlock, pinned by the p336 suite)."""
    from apps.core.services.mfa_service import require_factor_add_window

    require_factor_add_window(user, sid)


def begin_registration(
    user: AppUser, password: str, *, sid: str | None = None
) -> dict[str, object]:
    """The authenticated enrollment front door: the options JSON for
    ``navigator.credentials.create`` — the RP id, the user's handle,
    the fresh sealed challenge, the excluded live credentials.

    P147 (audit report _3's F-02): the password re-auth — a stolen
    access token can no longer plant a passkey (the permanent
    passwordless-access escalation that survived a password rotation).
    The verifier's typed refusal covers the blank and the wrong
    password alike."""
    from apps.core.services.auth_service import verify_password_with_lockout

    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the re-auth is required to add a "
        "passkey.",
        reauth=True,
        sid=sid,
    )
    _require_factor_add_step_up(user, sid)
    from webauthn import generate_registration_options
    from webauthn.helpers.structs import PublicKeyCredentialDescriptor

    challenge = _mint_challenge(user, kind="registration")
    # exclude the live credentials (the browser will not offer an
    # already-registered passkey — the duplicate refusal's UX half)
    exclude = [
        PublicKeyCredentialDescriptor(id=_b64url_decode(row.credential_id))
        for row in WebauthnCredential.objects.filter(user=user, revoked_at=None)
    ]
    options = generate_registration_options(
        rp_id=_posture()[0],
        rp_name=RP_NAME,
        user_name=user.email,
        user_id=user.id.bytes,
        challenge=challenge,
        exclude_credentials=exclude,
    )
    return {"public_key": _options_json(options)}


def _string_transports(raw: object) -> list[str]:
    """The advisory transports list, normalised to its string members
    (P331): a bare string is one member; anything else is dropped."""
    if isinstance(raw, str):
        return [raw]
    if not isinstance(raw, (list, tuple)):
        return []
    return [member for member in raw if isinstance(member, str)]


def finish_registration(
    user: AppUser, payload: dict[str, object], password: str, *, sid: str | None = None
) -> dict[str, object]:
    """Verify the attestation against the row's unsealed challenge and
    land the credential row + the MFA_PASSKEY_ADDED audit row.

    P147 (audit report _3's F-02): the finish re-verifies — a ceremony
    begun under one re-auth cannot be completed by a later bare-token
    request (the view passes the password alongside the credential
    payload; the attestation shape itself is unchanged)."""
    from apps.core.services.auth_service import verify_password_with_lockout

    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the re-auth is required to add a "
        "passkey.",
        reauth=True,
        sid=sid,
    )
    _require_factor_add_step_up(user, sid)
    from webauthn import verify_registration_response

    # P146 (F-08): the registration finish only ever consumes a
    # registration-kind challenge
    row = _live_challenge(user, "registration")
    raw_challenge = _b64url_decode(unseal(row.challenge))
    try:
        verified = verify_registration_response(
            credential=payload,
            expected_challenge=raw_challenge,
            expected_rp_id=_posture()[0],
            expected_origin=_posture()[1],
        )
    except Exception as exc:  # noqa: BLE001 — the library's own typed family
        # P172 (audit 1's L-02 residual): the library's exception text
        # stays server-side (logged) — the client sees the generic
        # refusal, never the internal verifier detail.
        import logging

        logging.getLogger(__name__).warning(
            "webauthn registration verification failed (user=%s)",
            user.id,
            exc_info=True,
        )
        raise ValidationError(
            "The passkey registration could not be verified.",
            code="webauthn_verification_failed",
        ) from exc

    credential_id = _b64url(verified.credential_id)
    if WebauthnCredential.objects.filter(credential_id=credential_id, revoked_at=None).exists():
        raise ValidationError(
            "This passkey is already registered on the account.",
            code="webauthn_credential_exists",
        )

    response = cast("dict[str, object]", payload.get("response") or {})
    # P331 (r4's I-01): the transports are ADVISORY metadata — the string
    # members only. py_webauthn 3.0.1's parser passes a malformed list
    # through (a number, a null — proven in-step), and the pre-P331
    # join raised TypeError AFTER a successful attestation verification
    # (a 500 on a ceremony that had already succeeded). A bare string is
    # ONE transport (never the per-character split a naive list() gives).
    transports = _string_transports(response.get("transports"))
    now = timezone.now()
    # P172 (audit 1's L-02 + the P159 atomic rule): the write and the
    # conditional consume share ONE atomic block — a lost consumption
    # race rolls the credential write back with it (no partial state
    # commits behind the typed refusal; the lint gate's own recipe).
    # P184 (audit 2's M-01): the MFA_PASSKEY_ADDED emission rides the
    # SAME block — the planting and its audit row commit together or
    # not at all (the critical re-raise rolls the credential write
    # back with it; the pre-P184 shape had the emission OUTSIDE the
    # block, where a failed emission left the passkey planted
    # unaudited).
    with transaction.atomic():
        # P336/A5 (the 2026-12-31_1 report's MFA-04): a REMOVED credential
        # re-registered by the same user REVIVES its row (the fresh
        # attestation replaces the stale one, the revoke clears) instead
        # of planting a second row with the same credential_id — the
        # pre-P336 shape left the assertion lookup reading two rows
        # (MultipleObjectsReturned, an unhandled 500 at the next
        # sign-in). One row per credential per user, ever.
        revived = (
            WebauthnCredential.objects.filter(
                user=user, credential_id=credential_id, revoked_at__isnull=False
            )
            .order_by("-revoked_at")
            .first()
        )
        if revived is not None:
            revived.public_key = _b64url(verified.credential_public_key)
            revived.sign_count = verified.sign_count or 0
            revived.transports = ",".join(transports) or None
            revived.revoked_at = None
            # P337 (the P336 review's L1): the probe ladder and the
            # last-use stamp die with the OLD enrolment — the removal
            # left them on the row (remove_credential stamps revoked_at
            # only), so a passkey that was probe-locked when it was
            # removed came back STILL LOCKED and answered webauthn_locked
            # until the inherited window lapsed. The revival is a FRESH
            # enrolment: the ``_reset_live_set_ladder`` triple + the
            # stale last-use stamp reset here (the write stays one
            # statement with the key/counter replacement).
            revived.failed_attempts = 0
            revived.locked_until = None
            revived.lock_count = 0
            revived.last_used_at = None
            revived.save(
                update_fields=[
                    "public_key",
                    "sign_count",
                    "transports",
                    "revoked_at",
                    "failed_attempts",
                    "locked_until",
                    "lock_count",
                    "last_used_at",
                    "updated_at",
                ]
            )
        else:
            WebauthnCredential.objects.create(
                user=user,
                credential_id=credential_id,
                public_key=_b64url(verified.credential_public_key),
                sign_count=verified.sign_count or 0,
                transports=",".join(transports) or None,
            )
        # P172 (audit 1's L-02 residual): the consumption is CONDITIONAL —
        # the rowcount is the race's honest witness (the assertion
        # finish's own shape).
        consumed = WebauthnChallenge.objects.filter(
            pk=row.pk, consumed_at__isnull=True
        ).update(consumed_at=now, updated_at=now)
        if consumed == 0:
            raise ValidationError(
                "This challenge has already been used — restart the registration.",
                code="webauthn_challenge_consumed",
            )
        _emit_audit(user, "MFA_PASSKEY_ADDED", critical=True)
        # P146 (audit report _3's F-03): planting a credential is an
        # arming — the outstanding refresh tokens die with it (the
        # stolen session cannot outlive the passkey it never had).
        # P230: the call rides the SAME atomic block (the TOTP arm's
        # own shape — the credential write, the audit row, and the
        # session revocation commit together or not at all; the
        # pre-P230 shape had the revoke outside, where a crash
        # between them left the factor armed with every session
        # alive and no cutoff stamp).
        from apps.core.services.auth_service import blacklist_all_user_tokens

        blacklist_all_user_tokens(user)
    # P336/A6 (the 2026-12-31_1 report's MFA-05): the out-of-band
    # passkey-added notice — AFTER the atomic block (the notify_mfa_
    # disabled placement: the MFA_PASSKEY_ADDED row is the fail-closed
    # evidence inside the transaction; the e-mail is the courtesy that
    # never rolls a completed planting back and never rides the critical
    # re-raise path — the calm doctrine).
    from apps.core.services import security_notification_service

    security_notification_service.notify_passkey_added(user)
    return {"credential": {"id": credential_id}}


# ---------------------------------------------------------------------------
# the assertion lifecycle (login + passwordless + step-up)
# ---------------------------------------------------------------------------


def _locked_gate(email: str) -> AppUser | None:
    """P142 (the live find): the ``login_user`` LOCKOUT gate lifted to
    the passkey paths — the lockout gate FIRST (account state, never a
    password verdict): a live lock refuses with the typed
    ``account_locked`` (the minutes copy); a stale lock resets the
    counter (the ``login_user`` shape verbatim). Returns the user row
    (or None for an unknown email — the caller's verdict handles it)."""
    import math

    now = timezone.now()
    user = AppUser.objects.filter(email=email.lower()).first()
    if user is not None and user.locked_until is not None:
        if user.locked_until > now:
            minutes = max(1, math.ceil((user.locked_until - now).total_seconds() / 60))
            raise ValidationError(
                f"Account locked. Try again in {minutes} minutes.",
                code="account_locked",
            )
        # a stale lock expired into a fresh window (the counter resets)
        AppUser.objects.filter(pk=user.pk).update(failed_login_attempts=0, locked_until=None)
    return user


def _reset_gate(user: AppUser) -> None:
    """P142 (the live find): the P141 forced-reset gate lifted to the
    passkey paths — a flagged account mints no session on ANY factor
    path (the conservative doctrine: the suspect password must not
    buy a passkey ceremony on the two-factor path either)."""
    from apps.core.services.auth_service import PASSWORD_RESET_REQUIRED_MESSAGE

    if user.password_reset_required_at is not None:
        raise ValidationError(
            PASSWORD_RESET_REQUIRED_MESSAGE, code="password_reset_required"
        )


def begin_login(email: str, password: str) -> dict[str, object]:
    """The login-path challenge mint — the password verdict FIRST (the
    P136 login-gate placement: never an oracle), then the assertion
    options carrying the user's live credentials as the allow-list.

    P142 (the live find): the ``login_user`` gate family now rides
    this path too — the LOCKOUT gate before the password verdict and
    the P141 forced-reset gate after it. ``begin_login`` previously
    re-verified the password through ``authenticate()`` DIRECTLY —
    Django's ModelBackend never checks ``locked_until`` — so a LOCKED
    or breach-flagged passkey holder minted a full session through
    the direct passkey two-factor path, bypassing the P101 lockout
    and the P141 escalation (proven live on the dev stack)."""
    from webauthn import generate_authentication_options
    from webauthn.helpers.structs import PublicKeyCredentialDescriptor

    from apps.core.services.auth_service import verify_password_with_lockout
    from apps.core.services.mfa_service import set_login_user_context

    user = _locked_gate(email)

    # P145 (audit 1's M-03): the password verdict rides the shared
    # lockout-aware verifier — a wrong password at the begin (the
    # authenticated-token-free oracle) trips the P101 counter and the
    # lock, exactly like the login form. An unknown email keeps the
    # no-enumeration shape (the same verdict, no row to lock).
    if user is None:
        raise ValidationError("Invalid email or password.", code="invalid_credentials")
    verify_password_with_lockout(user, password)
    if not user.is_active:
        raise ValidationError("Invalid email or password.", code="invalid_credentials")
    # the P141 forced-reset gate — AFTER the password verdict (never an
    # oracle) and BEFORE the challenge mint
    _reset_gate(user)
    # P160 (L-03's SELECT residual): the begin's reads (has_live_credential,
    # the allow-list, the challenge mint) run under the user GUC — the
    # v1.2.51 owner-conjunct policies.
    set_login_user_context(user)
    # P336/A1: the password is proven here — the TOTP-precedence refusal
    # is no oracle on this path (the passwordless BEGIN stays state-blind;
    # its refusal fires at the finish).
    _refuse_totp_precedence(user)
    if not has_live_credential(user.id):
        raise ValidationError(
            "This account has no registered passkey — register one in the security settings first.",
            code="webauthn_no_credential",
        )
    challenge = _mint_challenge(user, kind="login")
    allow = [
        PublicKeyCredentialDescriptor(id=_b64url_decode(row.credential_id))
        for row in WebauthnCredential.objects.filter(user=user, revoked_at=None)
    ]
    options = generate_authentication_options(
        rp_id=_posture()[0], challenge=challenge, allow_credentials=allow
    )
    return {"public_key": _options_json(options)}


def _synthesized_options() -> dict[str, object]:
    """P142: the no-enumeration decoy — the SAME 200 options shape a
    real single-passkey user would get (a fresh random challenge, ONE
    dummy allow-credential descriptor), with NO challenge row minted:
    the browser fails to find the passkey and the ceremony dies
    client-side. The ``request_password_reset`` always-calm precedent
    applied at the ceremony boundary."""
    from webauthn import generate_authentication_options
    from webauthn.helpers.structs import PublicKeyCredentialDescriptor

    options = generate_authentication_options(
        rp_id=_posture()[0],
        challenge=secrets.token_bytes(32),
        allow_credentials=[
            # ONE dummy descriptor — the single-passkey user's shape
            PublicKeyCredentialDescriptor(id=secrets.token_bytes(16))
        ],
    )
    return {"public_key": _options_json(options)}


def begin_passwordless(email: str) -> dict[str, object]:
    """P142 (the register's head) — the passkey PASSWORDLESS login's
    begin: the email identifies the user, the passkey's possession
    proof authenticates, the password is NEVER involved.

    P194 (audit 2's M-04): the begin is STATE-BLIND. The lockout and
    forced-reset gates moved to the ASSERTION FINISH (the P146/F-09
    pair, re-placed AFTER ``verify_authentication_response``) — the
    pre-P194 begin answered a typed 401 ``account_locked``/
    ``password_reset_required`` for locked/flagged accounts while an
    unknown email answered the synthesized 200, disclosing account
    existence AND security state to an unauthenticated email prober.
    Now EVERY email answers by the same rule:

    1. the STATE-BLIND tier — an unknown email, an inactive account,
       a known email with no live passkey, a LOCKED account and a
       FLAGGED account ALL answer by the same rule: a live passkey →
       the REAL challenge + allow-list (identical to the valid user's
       answer); otherwise the synthesized 200 options payload (no
       challenge row minted; indistinguishable — the
       ``request_password_reset`` always-calm precedent);
    2. the account-state gates enforce at the FINISH, after the valid
       passkey proof identifies the caller (the lockout gate's
       stale-lock counter reset rides the finish's own gate).
    """
    from webauthn import generate_authentication_options
    from webauthn.helpers.structs import PublicKeyCredentialDescriptor

    user = AppUser.objects.filter(email=email.lower(), is_active=True).first()
    if user is not None:
        # P160 (L-03's SELECT residual): the passwordless begin's reads
        # run under the user GUC (the email-identified ceremony) — the
        # v1.2.51 owner-conjunct policies.
        from apps.core.services.mfa_service import set_login_user_context

        set_login_user_context(user)
        if not has_live_credential(user.id):
            # the no-credential tier answers the synthesized decoy —
            # indistinguishable from the unknown-email answer
            return _synthesized_options()
    else:
        return _synthesized_options()

    challenge = _mint_challenge(user, kind="passwordless")
    allow = [
        PublicKeyCredentialDescriptor(id=_b64url_decode(row.credential_id))
        for row in WebauthnCredential.objects.filter(user=user, revoked_at=None)
    ]
    # P172 (audit 1's M-01): the passwordless kind demands user
    # verification — possession alone must never mint a session. The
    # login kind keeps its password factor and the step-up kind its
    # authenticated session, so only this begin sets the flag (the
    # browser then prompts PIN/biometric at the ceremony).
    from webauthn.helpers.structs import UserVerificationRequirement

    options = generate_authentication_options(
        rp_id=_posture()[0],
        challenge=challenge,
        allow_credentials=allow,
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    return {"public_key": _options_json(options)}


def begin_step_up(user: AppUser) -> dict[str, object]:
    """The authenticated step-up challenge mint (the passkey's own
    window opener — the P137 window via the second factor)."""
    from webauthn import generate_authentication_options
    from webauthn.helpers.structs import PublicKeyCredentialDescriptor

    if not has_live_credential(user.id):
        raise ValidationError(
            "This account has no registered passkey — register one in the security settings first.",
            code="webauthn_no_credential",
        )
    challenge = _mint_challenge(user, kind="step_up")
    allow = [
        PublicKeyCredentialDescriptor(id=_b64url_decode(row.credential_id))
        for row in WebauthnCredential.objects.filter(user=user, revoked_at=None)
    ]
    options = generate_authentication_options(
        rp_id=_posture()[0], challenge=challenge, allow_credentials=allow
    )
    return {"public_key": _options_json(options)}


def finish_assertion(
    payload: dict[str, object],
    sid: str | None = None,
    scope: str | None = None,
    *,
    request_context: dict[str, str | None] | None = None,
) -> dict[str, object]:
    """Verify the assertion against the row's challenge + the stored
    public key, then branch on the challenge's kind:

    - ``login`` → mint the JWT pair (the login_view's own response
      shape — the password verdict already happened at the begin).
    - ``step_up`` → open the per-operation window (the user-level
      stamp — the same 300s TTL as the totp path; P202: the scope
      the ceremony was opened FOR rides the stamp beside the
      lineage pair, the TOTP arm's own triple).
    """
    from webauthn import verify_authentication_response

    # P202: the scope validates against the gate's registry — the
    # service-seam loud ValueError (the view pre-validates for the
    # typed 400; this is the drift backstop, the step_up precedent).
    if scope is not None and scope not in _STEP_UP_SCOPES:
        raise ValueError(f"unregistered step-up scope: {scope!r}")

    credential_id = str(payload.get("id") or "")
    if not credential_id:
        raise ValidationError(
            "The passkey assertion payload is malformed.",
            code="webauthn_verification_failed",
        )
    # P160 (L-03's SELECT residual): the credential-id lookup is the ONE
    # pre-identification read (the credential id IS the identity claim) —
    # it rides the core.claim_webauthn_credential SECURITY DEFINER
    # function (the audit's own registered alternative), which resolves
    # the row's user AND sets the transaction-local user GUC so every
    # subsequent read in this finish runs under the owner-conjunct
    # policies (revoked rows resolve too — the typed refusal below is
    # the caller's own contract, and the claim never lets them pass
    # silently onward).
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.claim_webauthn_credential(%s)", [credential_id]
        )
        row = cursor.fetchone()
        claimed: str | None = row[0] if row else None
    if claimed is None:
        # the claim refuses unknown ids (the same typed refusal the ORM
        # lookup raised — no enumeration either way)
        raise ValidationError(
            "The passkey is not registered on this server.",
            code="webauthn_credential_unknown",
        )
    # P336/A5: the LIVE row wins when a credential id ever names more
    # than one row (the pre-P336 re-registration shape, or a credential
    # moved between accounts after removal) — the removed rows answer
    # the typed refusal below, never an unhandled MultipleObjectsReturned
    rows = list(WebauthnCredential.objects.filter(credential_id=credential_id))
    if not rows:
        raise ValidationError(
            "The passkey is not registered on this server.",
            code="webauthn_credential_unknown",
        )
    row = next((r for r in rows if r.revoked_at is None), rows[0])
    if row.revoked_at is not None:
        raise ValidationError(
            "This passkey has been removed from the account.",
            code="webauthn_credential_revoked",
        )
    # P198 (the M-2 twin): the PRESENTED-credential lock gate — the
    # verify_login_code mirror (a locked TOTP device refuses the code
    # path; a locked passkey refuses the assertion). The gate burns NO
    # state: the challenge row survives (the refusal is the honest
    # typed answer, never a silent consumption); an unlocked SIBLING
    # credential still finishes — the multi-device recovery path the
    # single-device TOTP arm never had.
    now_gate = timezone.now()
    if row.locked_until is not None and row.locked_until > now_gate:
        minutes = int(
            max(1, (row.locked_until - now_gate).total_seconds() // 60)
        )
        raise ValidationError(
            _locked_copy(minutes, cap=row.lock_count >= _PROBE_LOCK_CAP),
            code="webauthn_locked",
        )

    user = row.user
    # P146 (F-08): the assertion finish consumes only the assertion
    # ceremonies' kinds (login / passwordless / step_up)
    challenge_row = _live_challenge(
        user, ("login", "passwordless", "step_up")
    )
    # P178 (F-7, the registered P175 polish row — the TOTP arm's own
    # contract): the step_up arm refuses a sid-less caller BEFORE the
    # challenge consumption. The TOTP finish (mfa_service.step_up)
    # refuses a factor-holding sid-less caller with the typed
    # step_up_sid_missing (the P149/Leg B fail-closed shape, no state
    # burned); the pre-P178 passkey arm let the finish COMPLETE — it
    # consumed the challenge, wrote mfa_step_up_sid=None (the P175
    # clearing semantics, strictly safer than the old TTL-extension),
    # and returned 200 with step_up_expires_at: a window the gate can
    # never honor (require_step_up demands sid equality; a NULL
    # stamp_sid always refuses) — the operator saw success, retried,
    # and hit the SAME 403 with no exit but guessing. The refusal
    # carries the re-login remedy (the TOTP arm's own copy — the
    # surface the web prompt renders via refusalMessage). The
    # login/passwordless arms are unaffected: they mint their own
    # session and never read the sid.
    if challenge_row.kind == "step_up" and not sid:
        raise ValidationError(
            "This session's token carries no sid claim — re-login to "
            "mint the session lineage, then step up (the step-up window "
            "is bound to the session, never the user).",
            code="step_up_sid_missing",
        )
    raw_challenge = _b64url_decode(unseal(challenge_row.challenge))

    # the clone-detection pre-check (the library refuses it too — the
    # pre-read maps it to the crisp typed code): the counter is bytes
    # 33..37 of the authenticatorData
    response = cast("dict[str, object]", payload.get("response") or {})
    adata_b64 = cast("str", response.get("authenticatorData") or "")
    if adata_b64:
        # P194 (audit 2's M-09): ALL parsing joins the guarded path —
        # the pre-P194 block decoded user-controlled bytes and indexed
        # byte 32 BEFORE any guard, so invalid base64 answered the raw
        # binascii.Error and short decoded data the raw IndexError (a
        # 500 for a caller holding a valid challenge context). The
        # structural minimum is 37 bytes (32-byte rpIdHash + 1 flags +
        # 4-byte counter); anything below, anything undecodable, and
        # anything oversized (> 64 KB decoded — the cheap cap before
        # the library's parser runs) answers the SAME typed
        # webauthn_verification_failed the verifier's own failure path
        # answers — one code for the whole malformed-input family.
        try:
            adata = _b64url_decode(adata_b64)
        except (ValueError, TypeError):
            raise ValidationError(
                "The passkey assertion could not be verified.",
                code="webauthn_verification_failed",
            ) from None
        if len(adata) < 37 or len(adata) > 64 * 1024:
            raise ValidationError(
                "The passkey assertion could not be verified.",
                code="webauthn_verification_failed",
            )
        counter = int.from_bytes(adata[33:37], "big")
        # P145 (audit 1's H-04): the spec rule — a non-increasing
        # counter is clone evidence ONLY when either counter is
        # non-zero. Synced platform passkeys (iCloud Keychain, Google
        # Password Manager) always report 0; the bare `<=` refused
        # every counter-0 assertion BEFORE the library's own
        # spec-correct rule was reached — combined with the
        # webauthn_required login gate, a self-inflicted lock-out.
        if (
            counter > 0 or row.sign_count > 0
        ) and counter <= row.sign_count:
            raise ValidationError(
                "The passkey's signature counter did not increase — the "
                "credential may have been cloned.",
                code="webauthn_sign_count_stale",
            )
        # P172 (audit 1's M-01): the passwordless kind demands the UV
        # flag — the pre-read maps the library's own refusal to the
        # crisp typed code (the counter pre-check's precedent). The
        # login kind keeps the password's knowledge factor and the
        # step-up kind the authenticated session, so ONLY the
        # passwordless arm refuses a UV-less assertion.
        if challenge_row.kind == "passwordless" and not adata[32] & 0x04:
            raise ValidationError(
                "This passwordless login requires user verification (PIN "
                "or biometric) — the device did not verify you.",
                code="webauthn_user_verification_missing",
            )

    try:
        verified = verify_authentication_response(
            credential=payload,
            expected_challenge=raw_challenge,
            expected_rp_id=_posture()[0],
            expected_origin=_posture()[1],
            credential_public_key=_b64url_decode(row.public_key),
            credential_current_sign_count=row.sign_count,
            # P172 (audit 1's M-01): the library re-enforces the UV bit
            # for the passwordless kind (the pre-check above is the
            # typed-code front; this is the verifier's own backstop).
            require_user_verification=challenge_row.kind == "passwordless",
        )
    except Exception as exc:  # noqa: BLE001 — the library's own typed family
        # P172 (audit 1's L-02 residual): the library's exception text
        # stays server-side (logged) — the client sees the generic
        # refusal, never the internal verifier detail (the echo was an
        # information-leak surface the audit named).
        import logging

        logging.getLogger(__name__).warning(
            "webauthn assertion verification failed (user=%s, kind=%s)",
            user.id,
            challenge_row.kind,
            exc_info=True,
        )
        raise ValidationError(
            "The passkey assertion could not be verified.",
            code="webauthn_verification_failed",
        ) from exc

    # P194 (audit 2's M-04): the account-state gates re-run at the
    # FINISH — AFTER the valid proof identifies the caller (the
    # P146/F-09 pair, re-placed here): a garbage signature answers the
    # uniform webauthn_verification_failed for EVERY account state
    # (no differential for the proof-less prober), while a VALID proof
    # on a locked or breach-flagged account answers the typed
    # account_locked / password_reset_required before the session mint
    # (a challenge minted inside its TTL before the lock never
    # completes into a session mint afterwards).
    _locked_gate(user.email)
    _reset_gate(user)

    now = timezone.now()
    # P172 (audit 1's L-02 + the P159 atomic rule): the sign-count write
    # and the conditional consume share ONE atomic block — a lost
    # consumption race rolls the counter update back with it (no
    # partial state commits behind the typed refusal).
    with transaction.atomic():
        WebauthnCredential.objects.filter(pk=row.pk).update(
            sign_count=verified.new_sign_count,
            last_used_at=now,
            updated_at=now,
        )
        # P172 (audit 1's L-02 residual): the consumption is CONDITIONAL —
        # a concurrent winner between the _live_challenge read and this
        # UPDATE cannot be silently double-consumed (the rowcount is the
        # race's honest witness; zero rows = the replay arm).
        consumed = WebauthnChallenge.objects.filter(
            pk=challenge_row.pk, consumed_at__isnull=True
        ).update(consumed_at=now, updated_at=now)
        if consumed == 0:
            raise ValidationError(
                "This challenge has already been used — restart the login.",
                code="webauthn_challenge_consumed",
            )

    if challenge_row.kind in ("login", "passwordless"):
        # P349 (the register's MFAA-06): the deactivation re-check — the
        # BEGIN refused it (:739) but the 120s challenge window is the
        # finish's own span; an operator deactivating the account between
        # the two requests must not see a mint. The assertion proof
        # identified the caller, so the plain refusal copy is no oracle
        # (the login seam's own text). The step-up arm stays ungated —
        # the P197 doctrine: its callers hold an authenticated session
        # bounded by the <=15-min access TTL, and the rotation's own new
        # guard kills the lineage at its next refresh.
        if not user.is_active:
            raise ValidationError("Account is disabled.", code="account_inactive")
        # P336/A1: the assertion proved the passkey — the caller is
        # identified, so the TOTP-precedence refusal is no enumeration
        # oracle here; it fires BEFORE the breach rider and the mint.
        _refuse_totp_precedence(user)
        # P198 (the M-2 twin): the session-mint success resets the
        # user's WHOLE live set's ladder (the possession proof is the
        # legitimate holder's; lock_count included — a success ends
        # the run, the _consume_recovery_code precedent). The zero-UX
        # doctrine: the legitimate two-request login never feels the
        # probe charge it paid at the login form.
        _reset_live_set_ladder(user)
        # P142 (the live find): the breach-screen rider now fires at
        # EVERY login-path session mint (the login_user placement
        # verbatim — the calm rider: a corpus-hit user's trio fires
        # mid-login, never blocks the mint, its own failure never
        # surfaces). Previously screen_login's ONLY caller was
        # login_user — the passkey two-factor path's session mint
        # skipped the calm screen entirely.
        # P197: the verified-email gate — the SAME state-blind refusal
        # + calm re-mint the password login answers (the assertion
        # proof identified the caller; the M-04 begin's state-blind
        # set already covered the challenge mint). The session mints
        # NEVER for an unverified account on ANY factor path — the
        # register→login chain oracle stays closed on the passkey arm
        # too. (The step-up arm is NOT gated: its callers hold an
        # authenticated session whose refresh the P197 re-check
        # already refuses for unverified users — the pre-wave residual
        # is bounded by the 15-minute access TTL.)
        from apps.core.services import breach_screening_service
        from apps.core.services.auth_service import (
            _refuse_unverified_calmly,
            generate_tokens,
        )

        if user.email_verified_at is None:
            _refuse_unverified_calmly(user)
        breach_screening_service.screen_login(user)
        # P336/A9 (the 2026-12-31_1 report's AUD-01): the passkey LOGIN
        # row carries the request context the password lane's row
        # always carried (ip / user-agent / path) — the view supplies it.
        _emit_audit(user, "LOGIN", context=request_context)
        return {"user": user, "tokens": generate_tokens(user)}

    # the step-up window (the P137 TTL + the audit word)
    from apps.core.services import mfa_service

    # P149/Leg B: the passkey step-up writes the sid beside the stamp
    # (the totp path's own shape). P175 (the cycle's N-4): the sid is
    # ALWAYS written — a sid-less finish writes None, CLEARING any
    # previous lineage instead of refreshing its TTL (the old shape
    # retained the old sid with a fresh stamp, extending a lineage the
    # sid-less finish never proved ownership of; the login arm returns
    # above, before this write — no login semantics are affected).
    # P202: the scope rides beside them — the lineage pair becomes a
    # triple (a NULL scope keeps the shared window for the ordinary
    # seams, exactly the TOTP arm's semantics).
    update_kwargs: dict[str, object] = {
        "mfa_step_up_at": now,
        "mfa_step_up_sid": sid,
        "mfa_step_up_scope": scope,
        "updated_at": now,
    }
    AppUser.objects.filter(pk=user.pk).update(**update_kwargs)
    _emit_audit(user, "MFA_STEP_UP")
    return {
        "step_up_expires_at": (
            now + timedelta(seconds=mfa_service.MFA_STEP_UP_TTL_SECONDS)
        ).isoformat()
    }


# ---------------------------------------------------------------------------
# the management surface (the list + the removal)
# ---------------------------------------------------------------------------


def list_credentials(user: AppUser) -> list[dict[str, object]]:
    """The caller's live passkeys (the settings card's list)."""
    rows = WebauthnCredential.objects.filter(user=user, revoked_at=None).order_by("created_at")
    return [
        {
            "id": row.credential_id,
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "last_used_at": (row.last_used_at.isoformat() if row.last_used_at else None),
            "transports": (row.transports or "").split(",") if row.transports else [],
        }
        for row in rows
    ]


def remove_credential(
    user: AppUser, credential_id: str, password: str, sid: str | None = None
) -> None:
    """The password re-auth'd removal (a stolen access token alone
    cannot strip the factor) — the revoke residue + the audit row.

    P194 (audit 2's M-08): the removal joins the step-up-gated family —
    the TOTP disarm's own parity (password + the fresh
    session-lineage-bound window; a passkey-holding caller re-proves
    the factor at ``begin_step_up`` first — the same ceremony class the
    disarm rides). The gate sits AFTER the password verdict (the
    lockout counter moves whatever the window state) and BEFORE the
    revoke: a stale window strips nothing.

    P145 (audit 1's M-03): the re-auth rides the shared
    lockout-aware verifier; P334/D1 moved its accounting onto the
    re-auth lane (a wrong password counts there — five answer the typed
    ``reauth_locked``; the account's login counter is never touched)."""
    from apps.core.services import mfa_service
    from apps.core.services.auth_service import verify_password_with_lockout

    verify_password_with_lockout(
        user,
        password,
        message="Invalid password — the password re-auth is required to remove a passkey.",
        reauth=True,
        sid=sid,
    )
    # P194/M-08: the step-up gate — the disarm's own parity (the
    # passkey ceremony or a fresh TOTP window; the typed
    # MfaStepUpRequired 403 carries the scope + TTL + the factor)
    mfa_service.require_step_up(user.id, scope="passkey_removal", sid=sid)
    try:
        row = WebauthnCredential.objects.get(
            user=user, credential_id=credential_id, revoked_at=None
        )
    except WebauthnCredential.DoesNotExist:
        raise ValidationError(
            "That passkey is not registered on this account.",
            code="webauthn_credential_unknown",
        ) from None
    now = timezone.now()
    # P184 (audit 2's M-01): the strip's mutation tail — the revoke and
    # the MFA_PASSKEY_REMOVED audit row — lands inside ONE atomic block
    # (the arming's mirror: a factor change that cannot be audited does
    # not happen — the critical re-raise rolls the revoke back with it).
    with transaction.atomic():
        row.revoked_at = now
        row.save(update_fields=["revoked_at", "updated_at"])
        _emit_audit(user, "MFA_PASSKEY_REMOVED", critical=True)
        # P146 (F-03): the disarm symmetry for the passkey path — riding
        # the SAME atomic block (the P230 arming parity: the revoke, the
        # audit row, and the session revocation commit together or not
        # at all).
        from apps.core.services.auth_service import blacklist_all_user_tokens

        blacklist_all_user_tokens(user)
