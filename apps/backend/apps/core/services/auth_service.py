"""
Authentication service for LedgerSG.

Handles user registration, login, and token management — plus the P101/A14
account-security batch: the password-reset flow, the email-verification
flow, and the login lockout gate.
"""

import hashlib
import logging
import math
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any, cast
from uuid import UUID, uuid4

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.db.models import F, QuerySet
from django.db.utils import IntegrityError
from django.template.loader import render_to_string
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken, Token

from apps.core.models import (
    AppUser,
    EmailVerificationToken,
    Organisation,
    PasswordResetToken,
    UserOrganisation,
)
from common.exceptions import ResourceNotFound, ValidationError

logger = logging.getLogger(__name__)

# ── P101/A14 constants (the service seam — domain rules, not knobs: the
# P100 numbering doctrine; the rate LIMITS are knobs, the LOCK POLICY is
# the domain) ─────────────────────────────────────────────────────────
#: five consecutive failures lock the account
LOCKOUT_THRESHOLD = 5
#: the lock's duration in minutes
LOCKOUT_MINUTES = 15
#: the reset token's TTL in minutes (the standard short window)
RESET_TOKEN_MINUTES = 30
#: the verification token's TTL in hours (a registration email may sit)
VERIFY_TOKEN_HOURS = 24

#: P141/register-row-1 — the breach-alert forced-reset refusal's calm
#: copy (the mfa_required family's shape: actionable, never a lockout
#: notice, routes the user to the reset flow)
PASSWORD_RESET_REQUIRED_MESSAGE = (
    "Your email address appeared in a known data breach and a password "  # noqa: S105 — the refusal copy, not a secret
    "reset is required before you can sign in. Use the Forgot password "
    "link to receive a reset email, then sign in with your new password."
)

#: P197 — the refresh re-check's typed refusal copy (the M-05 mirror
#: WITHOUT the blacklist: the unverified token is PREMATURE, not
#: compromised — after the verify confirm the same token rotates).
#: The login gate is deliberately NOT this shape — it stays
#: state-blind ``invalid_credentials`` (a typed login refusal would
#: re-open the register→login chain oracle P196 closed).
EMAIL_VERIFICATION_REQUIRED_MESSAGE = (
    "Your email address is not verified yet. Follow the verification "  # noqa: S105 — the refusal copy, not a secret
    "link we emailed you, then try again. POST /auth/verify-email/ "
    "re-sends the link."
)

#: P197 — the login-path re-mint guard: a login flood must not become
#: an email flood. The latest token's mint age bounds the re-send.
REMINT_GUARD_MINUTES = 15


def _pre_cutoff(iat_claim: Any, cutoff: datetime) -> bool:
    """P231/C1 — the pure cutoff predicate (the P229/P230 gate's own
    logic, extracted once for both consult sites): a token whose iat
    names a second STRICTLY BEFORE the cutoff's whole second is
    pre-cutoff (the floored STRICT-< semantics; a same-second mint
    survives — the JWT iat claim carries whole seconds). A missing or
    non-coercible iat is refused outright (fail-closed — SimpleJWT
    always sets it; a garbage claim is never a working session).

    P243 (ADR-1): the same-second residual this predicate documents is
    closed by the EPOCH (``token_version`` — the tv claim's
    exact-match at the resource layer, no second granularity); this
    predicate keeps its role for the cutoff-timestamp consults, with
    the epoch as the absolute backstop beside it.
    """
    if iat_claim is None:
        return True
    try:
        minted_at = datetime.fromtimestamp(int(iat_claim), tz=UTC)
    except (TypeError, ValueError, OverflowError, OSError):
        return True
    return minted_at < cutoff.replace(microsecond=0)


def register_user(email: str, password: str, full_name: str, phone: str = "") -> AppUser | None:
    """
    Register a new user — the calm, enumeration-blind seam (P196,
    audit 1's L-1).

    A FRESH email creates the account (unverified — the P101/A14
    soft-flag contract; the first verification email mints calmly).
    A TAKEN email is the SILENT NO-OP: ``None`` is returned, nothing
    is created, nothing is mutated, nothing is delivered (the P142
    state-blind precedent — the passwordless begin does not notify
    probed owners either) — the VIEW answers the SAME 201 calm body
    for both outcomes, so the register oracle dies at the seam. A true
    concurrent collision (two same-email registers racing past the
    check) lands on the unique constraint and the loser answers the
    SAME no-op — never a 500, never a second account.

    The login ceremony (the password proof) is the only token-minting
    step for a fresh registration — the register response carries no
    tokens by design.

    Args:
        email: User email address
        password: User password (min 12 chars)
        full_name: User full name
        phone: Optional phone number

    Returns:
        Created AppUser instance for a fresh address; ``None`` for a
        taken one (the caller answers the calm body either way)
    """
    # P196: the taken-address branch — the silent no-op (never the
    # pre-P196 ValidationError the view mapped to the field-scoped
    # 400: that error WAS the enumeration oracle the audit flagged)
    if AppUser.objects.filter(email=email.lower()).exists():
        return None

    # Create user
    try:
        with transaction.atomic():
            user = AppUser.objects.create_user(
                email=email.lower(),
                password=password,
                full_name=full_name,
            )
            if phone:
                user.phone = phone
                user.save()
    except IntegrityError:
        # the concurrent same-address race lost on the unique
        # constraint — the calm no-op, exactly like the check above
        return None

    # P101/A14: registration mints the FIRST email-verification token —
    # the soft-flag contract (the register response is unchanged; the
    # flag surfaces on the user object). Delivery failure never blocks
    # registration (the availability doctrine) — and never leaks
    # anything: the register response is identical either way. The
    # /auth/verify-email/ surface re-sends on demand.
    _deliver_verification_email_calmly(user)

    return user


def login_user(
    email: str, password: str, totp_code: str | None = None
) -> tuple[AppUser, dict[str, Any]]:
    """
    Authenticate user and generate JWT tokens.

    P101/A14: the login carries the lockout gate — five consecutive failed
    attempts lock the account for fifteen minutes (the typed
    ``account_locked`` error carrying the remaining minutes); a success or
    a lock expiry resets the window. The gate precedes the password check
    (a locked account refuses even the CORRECT password — and the counter
    does not accumulate while locked: the lock expiry IS the gate).

    Args:
        email: User email address
        password: User password

    Returns:
        Tuple of (user, token_dict)

    Raises:
        ValidationError: If credentials invalid or the account is locked
    """
    now = timezone.now()

    # The lockout state rides on the user row — an unknown email has no
    # row to lock (the standard no-enumeration shape: same error either
    # way).
    user = AppUser.objects.filter(email=email.lower()).first()
    if user is not None and user.locked_until is not None:
        if user.locked_until > now:
            minutes = max(1, math.ceil((user.locked_until - now).total_seconds() / 60))
            raise ValidationError(
                f"Account locked. Try again in {minutes} minutes.",
                code="account_locked",
            )
        # A stale lock expired into a fresh window (the counter resets —
        # a new lockout needs a fresh run of consecutive failures)
        # atomic-commit-intent: the stale-lock reset survives later
        # typed refusals (the L-10 lockout-counter class)
        AppUser.objects.filter(pk=user.pk).update(failed_login_attempts=0, locked_until=None)
        user.refresh_from_db()

    # Authenticate
    auth_user = authenticate(email=email.lower(), password=password)

    if not auth_user:
        if user is not None:
            # The atomic F() increment is race-safe (two concurrent
            # failures may both land — conservative direction only)
            # atomic-commit-intent: the failed-attempt increment must
            # survive the typed 401 (the L-10 lockout-counter class)
            AppUser.objects.filter(pk=user.pk).update(
                failed_login_attempts=F("failed_login_attempts") + 1
            )
            user.refresh_from_db()
            if user.failed_login_attempts >= LOCKOUT_THRESHOLD:
                # atomic-commit-intent: the lock stamp must survive the
                # account_locked 401 (the L-10 lockout-counter class)
                AppUser.objects.filter(pk=user.pk).update(
                    locked_until=now + timedelta(minutes=LOCKOUT_MINUTES)
                )
                _emit_account_audit(user, "ACCOUNT_LOCKED")
                raise ValidationError(
                    f"Account locked. Try again in {LOCKOUT_MINUTES} minutes.",
                    code="account_locked",
                )
        raise ValidationError("Invalid email or password.", code="invalid_credentials")

    user = auth_user
    if not user.is_active:
        raise ValidationError("Account is disabled.")

    # A success resets the failure window (the counter is consecutive,
    # not cumulative)
    # atomic-commit-intent: the reset persists before the later typed
    # gates by design (the L-10 counter class)
    AppUser.objects.filter(pk=user.pk, failed_login_attempts__gt=0).update(
        failed_login_attempts=0, locked_until=None
    )

    # P141/register-row-1: the breach-alert forced-reset gate — AFTER
    # the password verdict (the refusal only ever fires for a CORRECT
    # password — never an oracle; the lockout counter above stays
    # untouched, the password was right) and BEFORE the second-factor
    # gates (the password itself is the suspect credential — the
    # session must never mint; the second factor is moot until the
    # password is retired) and BEFORE the calm breach screen (a
    # fresh-hit user's FIRST login completes — the trio fires
    # mid-login and sets this flag — the NEXT login is refused: the
    # register's own "forced password reset on the next login"
    # semantics).
    if user.password_reset_required_at is not None:
        raise ValidationError(PASSWORD_RESET_REQUIRED_MESSAGE, code="password_reset_required")

    # P136/H-02: the second-factor gate — AFTER the password verdict
    # (P194, report 1's M-2 — the honest posture: ``mfa_required``
    # FOLLOWS a correct password; the challenge-after-password shape is
    # the intended two-request UX and the second factor bounds the
    # attacker) and BEFORE the tokens are minted. A user with a
    # confirmed device: no code → the typed mfa_required (the probe
    # CHARGES the device-scoped counter — the oracle's rate budget); a
    # wrong code → invalid_totp (the device-scoped counter increments);
    # a locked device → mfa_locked; a recovery code → consumed + pass.
    from apps.core.models import TotpDevice
    from apps.core.services import mfa_service

    # P160 (L-03's SELECT residual): the pre-auth second-factor reads run
    # under the user GUC (the v1.2.51 owner-conjunct policies) — the user
    # is identified (the password verdict above), the read's own
    # transaction carries the context.
    mfa_service.set_login_user_context(user)

    device = TotpDevice.objects.filter(user=user, revoked_at=None).first()
    if device is not None and device.confirmed_at is not None:
        if not totp_code:
            # a LOCKED device answers mfa_locked first (the standing UX
            # the with-code path rides — the no-code branch joins it)
            mfa_service._gate_locked(device)
            # P194 (report 1's M-2): the no-code probe joins the
            # device-scoped 5-strike accounting — the audit's own
            # throttle suggestion for the correct-password, no-code
            # oracle. A legitimate two-request login's SUCCESS resets
            # the window (zero UX cost); a prober accumulates to the
            # same P194/M-3 ladder as wrong codes.
            mfa_service._record_wrong_code(device)
            raise ValidationError(
                mfa_service.MFA_REQUIRED_MESSAGE,
                code="mfa_required",
            )
        mfa_service.verify_login_code(user, totp_code)
    else:
        # P139/H-02 (the third leg): the passkey factor — a user with a
        # live WebAuthn credential and NO confirmed TOTP device gets the
        # typed webauthn_required (the mfa_required mirror: AFTER the
        # password verdict, never an oracle; the client runs the browser
        # ceremony — POST /auth/webauthn/login/begin/ then the finish).
        # P179 (audit report 1's AUD-01, the HIGH find): the enforcement
        # must NOT depend on what the client chose to send — the
        # ``not totp_code`` conjunct made a junk ``totp_code`` bypass the
        # passkey requirement entirely (password-only login minted
        # tokens for the passkey-only population). The confirmed-TOTP
        # population never reaches this branch (the precedence row).
        # P198 (the M-2 twin, P194's own forward row): the probe CHARGES
        # — the TOTP arm's no-code probe joined the device-scoped
        # 5-strike accounting in P194/M-2; the passkey arm's twin joins
        # it here. The charge is SET-wide (the whole live credential
        # set — one probe budget regardless of the device count); the
        # all-locked set answers the typed webauthn_locked instead (the
        # throttle differential); a legitimate two-request login pays
        # nothing (the ceremony's success resets the whole set's
        # ladder). The account lockout counter stays untouched — the
        # password was right (the standing doctrine).
        from apps.core.services import webauthn_service

        if webauthn_service.has_live_credential(user.id):
            webauthn_service._charge_required_probe(user)
            raise ValidationError(
                webauthn_service.WEBAUTHN_REQUIRED_MESSAGE,
                code="webauthn_required",
            )

    # P157 (audit 1's M-12): the per-org MFA policy's login gate — a
    # factor-less actor (both second-factor branches above fell
    # through) holding a knob-listed role in ANY knob-on org is
    # refused AFTER the password verdict (the P136 no-oracle doctrine:
    # the typed mfa_enrolment_required, never a password leak) unless
    # the 14-day enrolment window is ACTIVE (the P150 grandfather
    # shape; the policy-save seam stamps it — the re-save rescue).
    from apps.core.services import org_policy_service

    org_policy_service.gate_login_enrolment(user)

    # P137/H-02 (the second leg): the login-path breach screen — the
    # calm rider (a corpus-hit user gets the security-alert email ONCE,
    # the once-stamp dedups; the screen NEVER blocks the login and its
    # own failure never surfaces — the availability doctrine).
    from apps.core.services import breach_screening_service

    breach_screening_service.screen_login(user)

    # P197 — the verified-email login gate: the register→login chain
    # oracle's FULL closure (P196 §3 forward-registered it here). The
    # gate is STATE-BLIND — the same generic invalid_credentials a wrong
    # password answers, byte-identical — because a TYPED unverified
    # refusal would re-open the oracle (the attacker distinguishes a
    # fresh account from a taken one by WHICH refusal they get). The
    # calm re-mint (the helper) is the legitimate user's path: the
    # inbox is the one channel the attacker cannot read without being
    # the verified owner. The placement — AFTER the breach screen (the
    # P141/P143 corpus-hit journey is preserved: the trio fires
    # mid-first-login, the flag sets, the NEXT login answers the P141
    # password_reset_required which PRECEDES this gate) and BEFORE the
    # mint. The lockout counter stays untouched (the password was
    # right — the ladder above never re-enters).
    if user.email_verified_at is None:
        _refuse_unverified_calmly(user)

    # Generate tokens
    tokens = generate_tokens(user)

    return user, tokens


def _refuse_unverified_calmly(user: AppUser) -> None:
    """P197 — the state-blind unverified refusal + the calm re-mint.

    The M-04/P142 doctrine on the unverified state: the gates fire
    AFTER the proof identifies the caller, and the answer carries NO
    state differential. A CORRECT password on an unverified account
    answers the same generic 401 a wrong password answers — the
    register→login chain oracle dies here (P196's documented residual:
    "the register→login chain oracle closes only here").

    The re-mint: the P101 always-calm machinery re-sends the
    verification email (best-effort, never blocking — the helper it
    calls swallows its own delivery failures). The 15-minute
    REMINT_GUARD_MINUTES age check on the latest minted token keeps a
    login flood from becoming an email flood (the single-live-token
    rotation means the flood rotates ONE token anyway — the guard
    saves the mailbox, not the state).

    Raises:
        ValidationError: code ``invalid_credentials`` — byte-identical
            to the wrong-password refusal (never a typed differential).
    """
    from apps.core.models import EmailVerificationToken

    latest = EmailVerificationToken.objects.filter(user=user).order_by("-created_at").first()
    mint_is_fresh = latest is not None and latest.created_at > timezone.now() - timedelta(
        minutes=REMINT_GUARD_MINUTES
    )
    if not mint_is_fresh:
        _deliver_verification_email_calmly(user)
    raise ValidationError("Invalid email or password.", code="invalid_credentials")


def generate_tokens(user: AppUser) -> dict[str, Any]:
    """
    Generate JWT tokens for user.

    Args:
        user: AppUser instance

    Returns:
        Dict with access, refresh tokens and expiry
    """
    from apps.core.models import UserOrganisation

    refresh = RefreshToken.for_user(user)

    # P149/Leg B (v1.2.38): the sid — the session-LINEAGE id, minted once
    # per login and preserved by the refresh rotation. It rides every
    # access token (SimpleJWT copies all claims but no_copy_claims) and
    # binds the step-up window to the stepping session (audit 1's
    # M-06b: another session's step-up must never open the window).
    refresh["sid"] = uuid4().hex

    # P243 (v1.2.82): the tv claim — the user's CURRENT security epoch,
    # re-read FRESH (one indexed PK fetch; the in-memory instance may
    # be stale after screen_login's mid-login bump). The breach-corpus
    # discovery login's mint therefore carries the POST-bump epoch and
    # survives (the P137 availability doctrine), while every
    # pre-event token — same-second or otherwise — dies at the
    # resource layer's exact-match.
    refresh["tv"] = (
        AppUser.objects.filter(pk=user.pk).values_list("token_version", flat=True).first() or 0
    )

    # Add default_org_id claim to token
    # P285/C2 (report 5's M-04): the claim never embeds an INACTIVE
    # org — the default read filters org__is_active (a deactivated
    # default org is skipped: the pre-P285 shape kept embedding the
    # retired org, so every org-scoped call defaulted into it). The
    # newest-default ordering is the P274 determinism arm (one default
    # row exists per the P285/C3 demotion; the order is belt-and-
    # braces for any legacy multi-default rows).
    user_org = (
        UserOrganisation.objects.filter(
            user=user, is_default=True, org__is_active=True
        )
        .order_by("-accepted_at", "-created_at")
        .first()
    )
    if user_org:
        refresh["default_org_id"] = str(user_org.org_id)
        refresh["default_org_name"] = user_org.org.name
    else:
        # Fallback to first accepted org (P285/C2: active orgs only —
        # a user whose every org is retired mints a token with NO
        # default-org claim at all)
        user_org = (
            UserOrganisation.objects.filter(
                user=user, accepted_at__isnull=False, org__is_active=True
            )
            .order_by("-accepted_at", "-created_at")
            .first()
        )
        if user_org:
            refresh["default_org_id"] = str(user_org.org_id)
            refresh["default_org_name"] = user_org.org.name

    # P193 (report 1's L-5 / report 2's M-06): the expiry metadata
    # rides the CONFIGURED lifetime — the pre-fix shape hard-coded
    # `now + 15 min`, so every non-base profile (development's 60-min
    # override, any production tune) reported a lifetime the minted
    # JWT never carried: clients scheduled re-login on the wrong
    # clock while the refresh path (below) already derived from the
    # same setting. One lifetime, one source.
    from django.conf import settings as django_settings

    access_lifetime = django_settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "access_expires": timezone.now() + access_lifetime,
    }


def refresh_access_token(refresh_token: str) -> dict[str, Any]:
    """
    Refresh access token using refresh token — WITH ROTATION (H-05).

    The old implementation echoed the same refresh token back, leaving a
    stolen token replayable for its full 7-day lifetime. Now every refresh
    mints a NEW refresh token and blacklists the predecessor, matching
    ROTATE_REFRESH_TOKENS / BLACKLIST_AFTER_ROTATION semantics.

    Args:
        refresh_token: Refresh token string

    Returns:
        Dict with new access token, new refresh token, aware expiry

    Raises:
        ValidationError: If token invalid or blacklisted
    """
    from django.conf import settings as django_settings

    # P112 (R2-M-01): the token seams are TYPED — SimpleJWT raises
    # TokenError (its own base for malformed / expired / wrong-type
    # tokens) — and the client sees a FIXED message. The pre-P112
    # shape interpolated {str(e)} into the ValidationError: the
    # library's own text (token-structure hints) leaked into the API
    # response body. The `from e` chain keeps the root cause in the
    # server log; the response never carries it.
    from rest_framework_simplejwt.exceptions import TokenError

    try:
        # simplejwt's own annotation gap: the runtime decode() takes the
        # encoded str, but __init__ is annotated Optional[Token] (P165).
        refresh = RefreshToken(cast("Token", refresh_token))
    except TokenError as e:
        # P112: the typed base distinguishes the two platform messages —
        # a BLACKLISTED token (SimpleJWT's check_blacklist fires inside
        # the constructor) keeps the explicit revocation text (the
        # logout / password-change story the user understands); every
        # other token error answers the fixed generic message. The raw
        # library text never reaches the response in either branch.
        if "blacklisted" in str(e).lower():
            # P285/C1: the blacklisted-token presentation is a REPLAY —
            # revoke the whole sid lineage BEFORE the refusal (the
            # pre-P285 shape refused the replayed token but its family
            # survived: the newest rotated successor still authenticated)
            _revoke_replayed_lineage(refresh_token)
            logger.warning("refresh rejected (token blacklisted)")
            raise ValidationError("Refresh token has been revoked.") from e
        logger.warning("refresh rejected (token error): %s", e)
        raise ValidationError("Invalid or expired refresh token.") from e

    # P294/C1 (the P293 audit's F-1): the route's own lawful-claim
    # gate. The P293 gates protect the two WRITERS (the replay sweep
    # and the logout fence); a signature-valid but non-canonical
    # user_id claim ("" / 0 / a foreign-mint shape — the platform
    # mints canonical UUID strings only) still reached the fence
    # read and the user lookup with the RAW claim and answered an
    # unhandled ValidationError/AttributeError 500 — the exact class
    # the P293 title targeted, half-closed. The gate refuses TYPED
    # at the route's own boundary, before any DB read; fail-closed,
    # never a weakening of a lawful rotation (the platform's own
    # mint always passes).
    if _canonical_uuid(refresh.get("user_id")) is None:
        logger.warning(
            "refresh refused (non-canonical user_id claim)"
        )
        raise ValidationError("Invalid or expired refresh token.")

    # P251: the cross-artifact fence — a revoked-LINEAGE refresh token
    # cannot mint a successor. The logout blacklists the presented
    # refresh token AND writes the sid revocation row; a lineage may
    # still hold rotated PREDECESSORS (each rotation blacklists its own
    # predecessor, but an offline/retained successor of a logged-out
    # lineage must not resurrect it). The check rides the token's own
    # sid claim (the P149 lineage id); a MISSING sid keeps the stock
    # semantics (never a regression of the pre-rung shape). It runs
    # BEFORE the blacklist lookup: the logout seam blacklists the
    # presented token itself, so a row-of-the-logged-out-lineage would
    # otherwise answer the generic "has been revoked" text first and
    # the honest lineage-scoped refusal (code refresh_revoked) would
    # never surface.
    sid = refresh.get("sid")
    # P292/D1 (L-B): the read-side parity — a PRESENTED falsy sid
    # (the int-0 / empty-string twins) is a REAL lineage claim
    # whose fence row the P291/C2 logout writes; the pre-P292 falsy
    # gate never read it (the fence row was dead on arrival for the
    # very twins it was written for). A MISSING sid (the key
    # absent) keeps the stock semantics (the pre-rung shape)
    if sid is not None:
        # P256 (the 2026-12-19 audits' H02 family): the SessionRevoke
        # read must run with the RLS user context set — the refresh
        # route is UNAUTHENTICATED (the tenant middleware sets no
        # app.current_user_id for /api/v1/auth/*), and under the
        # serving role ledgersg_app the FORCE RLS policy
        # user_id = core.current_user_id() hides EVERY revocation row
        # (0 visible without the GUC, 1 with it — the live probe), so
        # a logged-out lineage's sibling refresh token resurrected the
        # session (the audits' E02d). The house set_config(..., true)
        # seam (the P160/P179 pattern set_login_user_context uses)
        # sets the GUC transaction-locally from the VERIFIED token's
        # own user_id — the fence's read is admitted before it runs.
        from django.db import connection

        from apps.core.models import SessionRevoke

        def _fence_refused() -> bool:
            """The fence read — MUST run while the GUC is live."""
            return SessionRevoke.objects.filter(
                user_id=refresh["user_id"], sid=str(sid)
            ).exists()

        revoked = False
        if transaction.get_connection().in_atomic_block:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT set_config('app.current_user_id', %s, true)",
                    [str(refresh["user_id"])],
                )
            revoked = _fence_refused()
        else:
            # P263 (the audits' AUDIT-M02 row): the fence read runs
            # INSIDE the atomic block — the GUC is transaction-local
            # and dies at the block's exit. The pre-P263 shape closed
            # the atomic block BEFORE the SessionRevoke lookup, so
            # outside the middleware's outer ATOMIC (a direct service
            # call) FORCE RLS read 0 rows as ledgersg_app — the fence
            # silently opened.
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT set_config('app.current_user_id', %s, true)",
                        [str(refresh["user_id"])],
                    )
                revoked = _fence_refused()

        if revoked:
            logger.warning(
                "refresh refused (revoked lineage sid) user=%s",
                refresh["user_id"],
            )
            raise ValidationError("Refresh token has been revoked.", code="refresh_revoked")

    # Reject already-blacklisted tokens (logout / password change / reuse).
    # P285/C1 (report 5's M-05): a blacklisted token's presentation is a
    # REPLAY — a rotated predecessor came back. The pre-P285 seam refused
    # the replayed token but its FAMILY survived: the newest rotated
    # successor still authenticated. The replay now revokes the WHOLE sid
    # lineage first (every outstanding token of the lineage blacklisted +
    # the SessionRevoke fence row — reason REPLAY), then refuses; a
    # CRITICAL audit row lands with the revocation (a revocation that
    # cannot be audited does not happen).
    try:
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

        if BlacklistedToken.objects.filter(token__jti=refresh["jti"]).exists():
            _revoke_replayed_lineage(refresh_token)
            raise ValidationError("Refresh token has been revoked.")
    except ValidationError:
        raise
    except TokenError as e:
        logger.warning("refresh rejected (blacklist lookup token error): %s", e)
        raise ValidationError("Invalid or expired refresh token.") from e

    # P157 (audit 1's M-12): the per-org MFA policy's refresh gate — the
    # same condition the login gate consults, checked on EVERY rotation:
    # a past-window listed member's session cannot outlive the window
    # through the refresh path (the stale-token seam the audit's
    # "enforced at login/refresh" names). Within the window the rotation
    # proceeds (the countdown); enrolled actors never reach the consult.
    from apps.core.models import AppUser
    from apps.core.services import org_policy_service

    user_row = AppUser.objects.filter(pk=refresh["user_id"]).first()
    if user_row is not None:
        # P349 (the register's MFAA-06): the deactivation re-check — the
        # same "revoke rather than rotate" doctrine as the forced-reset
        # arm below. The password login and the passkey BEGIN refuse a
        # deactivated user, but nothing killed the PRE-deactivation
        # session: the rotation kept minting successors indefinitely
        # (the six epoch-firing events do not include deactivation — the
        # operator's is_active=False is not one of them). The guard
        # blacklists the presented token and answers the typed refusal.
        if not user_row.is_active:
            try:
                refresh.blacklist()
            except AttributeError:
                # the P134 precedent: a structurally missing blacklist
                # app never un-refuses the rotation — fail-closed
                logger.warning(
                    "inactive-user refresh refusal could not blacklist "
                    "(revocation store unavailable) — rotation refused"
                )
            except TokenError:
                logger.warning(
                    "inactive-user refresh refusal: token already "
                    "blacklisted — rotation refused"
                )
            logger.warning(
                "refresh refused (inactive user=%s) — token revoked",
                user_row.pk,
            )
            raise ValidationError(
                "Account is disabled.",
                code="account_inactive",
            )

        org_policy_service.gate_login_enrolment(user_row)

        # P194 (audit 2's M-05): the forced-reset re-check at refresh.
        # Login refuses a flagged user; the pre-flag session used to
        # keep rotating anyway. The audit's remedy is "revoke rather
        # than rotate": the presented token is BLACKLISTED and the typed
        # password_reset_required answers — the session lineage dies at
        # the next refresh (the already-minted short access token lives
        # out its life; the retire-password flow is the only way back).
        if user_row.password_reset_required_at is not None:
            # the revocation is best-effort; the typed refusal is the
            # fail-closed guarantee (the narrow catch mirrors the
            # rotation's own AttributeError guard + the logout seam's
            # TokenError domain — the rotation is refused either way)
            try:
                refresh.blacklist()
            except AttributeError:
                # the P134 precedent (the rotation's own guard below):
                # a structurally missing blacklist app still answers
                # the typed refusal — fail-closed either way
                logger.warning(
                    "forced-reset refresh refusal could not blacklist "
                    "(revocation store unavailable) — rotation refused"
                )
            except TokenError:
                # an already-blacklisted token re-presented — the
                # idempotent refusal shape (the logout seam's own domain)
                logger.warning(
                    "forced-reset refresh refusal: token already blacklisted — rotation refused"
                )
            logger.warning(
                "refresh refused (forced-reset flagged user=%s) — token revoked",
                user_row.pk,
            )
            raise ValidationError(
                PASSWORD_RESET_REQUIRED_MESSAGE, code="password_reset_required"
            ) from None

        # P197 — the verified-email re-check (the M-05 mirror WITHOUT
        # the blacklist): the pre-P196 register minted a full token pair
        # with ``email_verified: false`` — those long-lived refresh
        # lineages die HERE (the 15-minute access half ended with the
        # TTL; the 30-day refresh half ends at this gate). The
        # presented token is NOT blacklisted: the M-05 blacklist is the
        # retire-password doctrine (a COMPROMISED credential's lineage
        # must die); an unverified token is PREMATURE, not compromised
        # — after the verify confirm the SAME token rotates again. The
        # typed shape is safe here (the refresh token identifies the
        # caller — no enumeration surface), unlike the state-blind
        # login gate.
        if user_row.email_verified_at is None:
            logger.warning(
                "refresh refused (unverified user=%s) — token NOT "
                "blacklisted (the verify step restores rotation)",
                user_row.pk,
            )
            raise ValidationError(
                EMAIL_VERIFICATION_REQUIRED_MESSAGE,
                code="email_verification_required",
            ) from None

        # P230 (the P229 follow-on): the cutoff re-check at rotation.
        # The P229 seam refuses pre-cutoff ACCESS tokens at the
        # resource layer, but the rotation itself never consulted the
        # cutoff — a rotation straddling the security event (the
        # presented token passes check_blacklist before the sweep's
        # OutstandingToken SELECT, the successor is outstood after it)
        # escaped blacklisting entirely and resurrected a full lineage
        # (the successor's access tokens carry iat > cutoff). The SAME
        # floored STRICT-< semantics as the access side: a refresh
        # minted strictly before the stamp's whole second is refused
        # with the typed access_revoked (a same-second mint survives —
        # the JWT iat claim carries whole seconds; the straddle race
        # shrinks to the sub-second residual the access side
        # documents). The presented token is blacklisted best-effort
        # first (the P194 shape — the sweep should already hold it;
        # the straggler dies here).
        cutoff = user_row.access_revoked_before
        if cutoff is not None and _pre_cutoff(refresh.get("iat"), cutoff):
            try:
                refresh.blacklist()
            except (AttributeError, TokenError):
                # the revocation store being unavailable (or the
                # token already listed) never un-refuses the
                # rotation — the P134 fail-closed precedent
                logger.warning(
                    "cutoff refresh refusal could not blacklist "
                    "(revocation store state) — rotation refused"
                )
            logger.warning(
                "refresh refused (pre-cutoff lineage user=%s) — "
                "the security event killed this session",
                user_row.pk,
            )
            raise ValidationError(
                "Session revoked by a security event; sign in again.",
                code="access_revoked",
            ) from None

        # P231/C1 (the audit's Z2 — the row-read→mint window): the
        # gate above consulted the row fetched ONCE at the top of the
        # rotation; a six-event stamp committing between that read and
        # this point would pass the gate and mint a successor whose
        # own lineage outlives the stamp. The re-read below consults
        # the CURRENT cutoff with the SAME floored STRICT-< semantics
        # and the SAME typed refusal (the best-effort blacklist
        # first, the P194 shape).
        #
        # P243 (ADR-1b): the re-read is now the LOCKED read — the
        # mint-span race closes entirely. The successor mint runs
        # inside ``transaction.atomic()`` under the AppUser row lock
        # (``select_for_update``): the cutoff AND the security epoch
        # are read under the lock, the checks consult the locked row,
        # and the successor carries the locked row's
        # ``token_version``. The lock order matches the event seam's
        # own (app_user first, OutstandingToken second — the reorder
        # the same rung landed): a security event that waits on the
        # lock bumps the epoch AFTER this commit, and the successor's
        # stale tv dies at its first request — no interleaving can
        # slip an event between the read and the mint.
        with transaction.atomic():
            locked_row = AppUser.objects.select_for_update().filter(pk=refresh["user_id"]).first()
            mint_cutoff = getattr(locked_row, "access_revoked_before", None)
            mint_tv = getattr(locked_row, "token_version", 0) or 0
            if mint_cutoff is not None and _pre_cutoff(refresh.get("iat"), mint_cutoff):
                try:
                    refresh.blacklist()
                except (AttributeError, TokenError):
                    logger.warning(
                        "mint-time cutoff re-read could not blacklist "
                        "(revocation store state) — rotation refused"
                    )
                logger.warning(
                    "refresh refused (mint-time re-read: pre-cutoff "
                    "lineage user=%s) — a security event landed mid-rotation",
                    user_row.pk,
                )
                raise ValidationError(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                ) from None

            try:
                # Preserve the org context claims across rotation
                default_org_id = refresh.get("default_org_id")
                default_org_name = refresh.get("default_org_name")
                # P149/Leg B: the session lineage survives the rotation (the sid
                # is the lineage, not the token — the step-up window must not
                # close on a mid-session refresh)
                sid = refresh.get("sid")

                # Blacklist the predecessor, then mint the successor
                try:
                    refresh.blacklist()
                except AttributeError:
                    # token_blacklist app not available — fail closed rather
                    # than silently skipping revocation
                    raise ValidationError("Token revocation is not available.") from None

                new_refresh = RefreshToken()
                new_refresh["user_id"] = refresh["user_id"]
                if default_org_id:
                    new_refresh["default_org_id"] = default_org_id
                if default_org_name:
                    new_refresh["default_org_name"] = default_org_name
                # P292/D3 (L-B) + P293/B3 (L-F): a presented lineage
                # stays presented — the pre-P292 falsy gate silently
                # dropped the sid claim at the falsy twins, killing
                # the lineage chain for the successor; `is not None`
                # aligns with the fence's own comparison shape (one
                # shape, literally everywhere). The sid propagates
                # RAW — never normalized: the platform mints str sids
                # only (uuid4().hex), so a raw int sid is a foreign
                # mint, and the access layer's isinstance fail-closed
                # refusal is the DECLARED doctrine (an int-sid
                # successor is dead at the resource layer by design —
                # normalizing would silently legitimize foreign mints)
                if sid is not None:
                    new_refresh["sid"] = sid
                # P243: the successor carries the LOCKED epoch (the
                # linearised mint) — the exact-match at the resource
                # layer has no second granularity.
                new_refresh["tv"] = mint_tv

                # P105/C (the sprint's second live find): the successor must land in
                # the outstanding list THE MOMENT it is minted — the simplejwt
                # canonical rotation's own `outstand()` step. The pre-P105 seam
                # minted a BARE token that stayed untracked until the lazy
                # blacklist: the sessions surface could not see the live rotated
                # token (the is_current marker could never match), and
                # revoke_all_sessions (the password-change bulk revoke, H-05)
                # iterates the outstanding list — an active rotated token SURVIVED
                # a credential change.
                new_refresh.outstand()

                access_lifetime = django_settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]
                return {
                    "access": str(new_refresh.access_token),
                    "refresh": str(new_refresh),
                    "access_expires": timezone.now() + access_lifetime,
                }
            except ValidationError:
                raise
            except TokenError as e:
                # P112: the rotation block's token operations (blacklist /
                # outstand / claim copy) raise the typed base — fixed message,
                # the root cause chained for the server log only.
                logger.warning("refresh rejected (rotation token error): %s", e)
                raise ValidationError("Invalid or expired refresh token.") from e
    else:
        # P243: the user_row-None path (a token whose user no longer
        # exists — the pre-fix shape minted a successor for a deleted
        # user's outstanding refresh row) refuses fail-closed: the
        # linearised mint block above runs only for a live user row.
        raise ValidationError("Invalid or expired refresh token.")


# ── P334/D1 (report 4's L-02): the re-auth lockout LANE ────────────────
# The token-bearing password re-auth seams (MFA enrol / confirm /
# deactivate, passkey add ×2 / remove, change-password) count a wrong
# password HERE — in the cache, never on the account row — so a stolen
# session can no longer lock the legitimate user out (five wrong
# re-auth passwords used to land the ACCOUNT_LOCKED row against the
# victim). Same policy as the login lane (5 / 15 min); the atomic
# ``cache.incr`` keeps concurrent failures from under-counting.
_REAUTH_FAILURES = "reauth:failures:{pk}"
_REAUTH_LOCKED = "reauth:locked:{pk}"

# P336/A4 (the 2026-12-30_4 report's M-12 et al.): the LINEAGE-keyed
# lane — a caller that carries a session lineage (``sid``: the P149 id
# every authenticated request carries and the refresh rotation
# preserves) counts its wrong passwords on ITS OWN lane. The pre-P336
# account-keyed lane above stays as the sid-LESS service-level caller's
# fallback (its key format unchanged — the p334/p335/p147/p140 pins).
_REAUTH_FAILURES_SID = "reauth:failures:sid:{sid}"
_REAUTH_LOCKED_SID = "reauth:locked:sid:{sid}"


def _reauth_lane_keys(user: AppUser, sid: str | None) -> tuple[str, str]:
    """The lane's (failures, locked) cache keys for this caller: the
    lineage's own when ``sid`` is a non-empty string, the account's
    otherwise."""
    if isinstance(sid, str) and sid:
        return (
            _REAUTH_FAILURES_SID.format(sid=sid),
            _REAUTH_LOCKED_SID.format(sid=sid),
        )
    return _REAUTH_FAILURES.format(pk=user.pk), _REAUTH_LOCKED.format(pk=user.pk)


def _reauth_lock_minutes(user: AppUser, sid: str | None = None) -> int:
    """Minutes left on a live re-auth lock (0 when none) — the typed
    refusal's copy mirrors the account lock's. The lock's VALUE is its
    own expiry (an ISO timestamp): no cache-backend TTL API is assumed."""
    _failures_key, locked_key = _reauth_lane_keys(user, sid)
    expires_at = cache.get(locked_key)
    if not isinstance(expires_at, str):
        return 0
    try:
        remaining = (
            datetime.fromisoformat(expires_at) - timezone.now()
        ).total_seconds()
    except ValueError:
        return 0
    return max(1, math.ceil(remaining / 60)) if remaining > 0 else 0


def _count_reauth_failure(user: AppUser, sid: str | None = None) -> None:
    """One wrong re-auth password: +1 on the caller's lane (the lineage's
    own when ``sid`` is carried — P336/A4 — the account's otherwise);
    the threshold plants the lane lock for ``LOCKOUT_MINUTES``."""
    failures_key, locked_key = _reauth_lane_keys(user, sid)
    try:
        count = cache.incr(failures_key)
    except ValueError:
        # P335/A4: cache.add answers False when a racer created the key
        # between the failed incr and the add — the tally is then the
        # racer's (+ this failure), never a fresh 1 (the pre-P335 shape
        # under-counted N concurrent cold-lane failures to one)
        if cache.add(failures_key, 1, timeout=LOCKOUT_MINUTES * 60):
            count = 1
        else:
            count = cache.incr(failures_key)
    if count >= LOCKOUT_THRESHOLD:
        expires_at = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
        cache.set(
            locked_key,
            expires_at.isoformat(),
            timeout=LOCKOUT_MINUTES * 60,
        )
        cache.delete(failures_key)


def clear_reauth_failures(user: AppUser, sid: str | None = None) -> None:
    """A correct re-auth proves the password: the CALLER's lane resets its
    consecutive window (the lineage's own when ``sid`` is carried —
    never another session's tally; the account counter is the login
    lane's alone)."""
    failures_key, _locked_key = _reauth_lane_keys(user, sid)
    cache.delete_many([failures_key])


def verify_password_with_lockout(
    user: AppUser,
    password: str,
    message: str | None = None,
    *,
    reauth: bool = False,
    sid: str | None = None,
) -> None:
    """P145 (audit 1's M-03): the shared lockout-aware password
    verifier — the ``login_user`` accounting at every
    password-verified seam (``change_password``, the MFA
    deactivate, the passkey removal, the WebAuthn login begin):

    - a live lock refuses BEFORE the password verdict (the typed
      ``account_locked`` with the minutes copy — the lock expiry
      IS the gate); a stale lock resets the counter;
    - a wrong password atomically increments
      ``failed_login_attempts`` (the F() shape — race-safe) and
      at the threshold locks the account + emits the
      ACCOUNT_LOCKED audit row;
    - a correct password resets the consecutive window (the
      counter is consecutive, not cumulative).

    ``message`` lets a seam keep its own wrong-password copy (the
    re-auth sites' actionable text); the ``account_locked``
    refusal is always the canonical minutes message.

    P334/D1 (report 4's L-02): ``reauth=True`` is the token-bearing
    seam's lane — the ACCOUNT lock is still honoured (fail closed),
    but a wrong password counts in the cache (``_count_reauth_failure``)
    and the threshold answers the typed ``reauth_locked``; the account
    row's counter and lock are never written, so a stolen session can
    no longer lock the user out. The login ceremony (``begin_login``,
    ``login_user``) keeps the default account lane.

    P336/A4: ``sid`` names the caller's LINEAGE — its wrong passwords
    count on its own lane (a stolen session's lock never reaches the
    real user's other sessions; the change-password / factor-removal
    seams that end an intrusion stay reachable for the victim). A
    sid-less caller keeps the account-keyed lane.
    """
    now = timezone.now()

    if user.locked_until is not None:
        if user.locked_until > now:
            minutes = max(1, math.ceil((user.locked_until - now).total_seconds() / 60))
            raise ValidationError(
                f"Account locked. Try again in {minutes} minutes.",
                code="account_locked",
            )
        # a stale lock expired into a fresh window (the counter resets)
        # atomic-commit-intent: the stale-lock reset survives later
        # typed refusals (the L-10 lockout-counter class)
        AppUser.objects.filter(pk=user.pk).update(failed_login_attempts=0, locked_until=None)
        user.refresh_from_db()

    # P335/A5: the lock's VALUE is its own expiry — a key that outlives
    # it (the TTL lands a few ms later; app-host clock skew) is an
    # EXPIRED lock, never "Try again in 0 minutes" for a correct password
    if reauth and _reauth_lock_minutes(user, sid) > 0:
        raise ValidationError(
            f"Too many incorrect password attempts. Try again in "
            f"{_reauth_lock_minutes(user, sid)} minutes.",
            code="reauth_locked",
        )

    if not user.check_password(password):
        if reauth:
            _count_reauth_failure(user, sid)
            if _reauth_lock_minutes(user, sid) > 0:
                raise ValidationError(
                    f"Too many incorrect password attempts. Try again in "
                    f"{LOCKOUT_MINUTES} minutes.",
                    code="reauth_locked",
                )
            raise ValidationError(
                message or "Invalid email or password.", code="invalid_credentials"
            )
        # the atomic F() increment is race-safe (two concurrent
        # failures may both land — conservative direction only)
        # atomic-commit-intent: the failed-attempt increment must
        # survive the typed 401 (the L-10 lockout-counter class)
        AppUser.objects.filter(pk=user.pk).update(
            failed_login_attempts=F("failed_login_attempts") + 1
        )
        user.refresh_from_db()
        if user.failed_login_attempts >= LOCKOUT_THRESHOLD:
            # atomic-commit-intent: the lock stamp must survive the
            # account_locked 401 (the L-10 lockout-counter class)
            AppUser.objects.filter(pk=user.pk).update(
                locked_until=now + timedelta(minutes=LOCKOUT_MINUTES)
            )
            _emit_account_audit(user, "ACCOUNT_LOCKED")
            raise ValidationError(
                f"Account locked. Try again in {LOCKOUT_MINUTES} minutes.",
                code="account_locked",
            )
        raise ValidationError(message or "Invalid email or password.", code="invalid_credentials")

    if reauth:
        # the re-auth lane's consecutive window resets; the account
        # counter is the login lane's alone
        clear_reauth_failures(user, sid)
        return

    # a success resets the failure window
    AppUser.objects.filter(pk=user.pk, failed_login_attempts__gt=0).update(failed_login_attempts=0)


def change_password(
    user: AppUser, old_password: str, new_password: str, *, sid: str | None = None
) -> None:
    """
    Change user password.

    Revokes every outstanding refresh token for the user (H-05): a password
    change after a suspected compromise must not leave the attacker's
    sessions valid for up to 7 days.

    P101: stamps ``password_changed_at`` — the column the reset flow
    introduced, on the change path that predates it (the audit sweep's
    find: the stamp was never written here either).

    Args:
        user: AppUser instance
        old_password: Current password
        new_password: New password

    Raises:
        ValidationError: If old password incorrect or new password invalid
    """
    # P145 (audit 1's M-03): the old-password verdict rides the shared
    # lockout-aware verifier — a wrong password at change-password is
    # the same guessing surface as the login form and now trips the
    # P101 lockout (the audit: "an attacker with only a short-lived
    # access token can guess passwords without ever tripping the
    # P101 lock").
    # P336/A4: the old-password verdict rides the CALLER's lineage lane
    verify_password_with_lockout(
        user,
        old_password,
        message="Current password is incorrect.",
        reauth=True,
        sid=sid,
    )

    # P230: the write+stamp pair lands inside ONE atomic block (the
    # P159 rule's own recipe — the password row and the session
    # revocation commit together or not at all; production HTTP is
    # covered by ATOMIC_REQUESTS, the service seam is now
    # self-sufficient — the other three events' own shape).
    with transaction.atomic():
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.failed_login_attempts = 0
        user.locked_until = None
        # P141/register-row-1: the old-password-proven settings change
        # clears the breach-alert escalation too (a flagged user with a
        # live session self-clears here; the token blacklisting below
        # covers the session hygiene)
        user.password_reset_required_at = None
        user.save(
            update_fields=[
                "password",
                "password_changed_at",
                "failed_login_attempts",
                "locked_until",
                "password_reset_required_at",
                "updated_at",
            ]
        )
        # P330/D3 (the 2026-12-29 audit report 4's M-01): the passkey
        # set's probe ladder clears WITH the account lock — the old
        # password was proven, so the holder is legitimate; a
        # passkey-only account (no recovery codes) otherwise had no
        # exit from a lock an attacker with the password could re-arm.
        from apps.core.services import webauthn_service

        webauthn_service._reset_live_set_ladder(user)

        # Revoke all outstanding refresh tokens for this user
        _blacklist_all_user_tokens(user)


def get_user_organisations(
    user: AppUser,
) -> QuerySet[UserOrganisation]:
    """
    Get organisations the user belongs to.

    Args:
        user: AppUser instance

    Returns:
        QuerySet of UserOrganisation
    """
    from apps.core.models import UserOrganisation

    return (
        UserOrganisation.objects.filter(
            user=user,
            accepted_at__isnull=False,
        )
        .select_related("org", "role")
        .order_by("-is_default", "org__name")
    )


def logout_user(
    refresh_token: str, *, caller_id: object = None
) -> str | None:
    """
    Blacklist refresh token on logout (H-05) + scope the lineage's
    access tokens (P251).

    With the token_blacklist app installed (schema §15b) this now actually
    revokes the token. Failures are logged rather than silently swallowed:
    a logout that does not revoke is a security defect, not a no-op.

    P337 (the P336 review's L4): the seam RETURNS the lineage sid the
    fence row was written for (``None`` when the presented credential
    could not form a lawful row) — the view compares it against the
    CALLER's own access-token lineage and fences that lineage too when
    the two differ (the shared-browser shape: one refresh cookie, two
    logins). The pre-P337 shape returned nothing, so the credential
    branch could never see the mismatch.

    P251 (the register's last design row; the five 2026-12-18 reports'
    "access token survives logout" rows — LSG18-M01 et al): the logout
    ALSO writes the ``core.session_revoke`` row for the session LINEAGE —
    the refresh token's own ``sid`` claim (the P149 lineage id, preserved
    by the rotation; every access token in the lineage carries it). The
    resource layer refuses the lineage's access tokens (the typed 401
    ``access_revoked``, beside the P243 ``tv`` epoch check) and the
    rotation refuses a revoked-lineage refresh token — the cross-artifact
    fence. Exactly the logged-out lineage dies: the other devices'
    sessions (a DIFFERENT sid) keep working (the P105 doctrine; a global
    ``token_version`` bump would be the logout-everywhere posture — the
    change-password/MFA-event semantics, NOT the per-device sign-out).

    P295/E1 (the register's standing row, present since P291,
    fail-loud): the keyword-only ``caller_id`` gate — when the VIEW
    passes the authenticated caller, the refresh payload's ``user_id``
    must canonicalize to the SAME identity (the existing
    ``_canonical_uuid`` seam); a mismatch (a foreign-credential
    presentation) answers the TYPED ``refresh_not_owned`` refusal
    BEFORE the blacklist AND before the fence write — no side effects
    (a possessor must not DoS the victim's lineage: blacklisting a
    foreign token would hand any possessor a session-kill vector; the
    refusal itself is the report). Pre-P295 the fence write took the
    PAYLOAD's user_id while the RLS GUC ``app.current_user_id`` rode
    the ACCESS-TOKEN caller — the cross-user shape hit the
    ``WITH CHECK (user_id = core.current_user_id())`` policy and
    answered an unhandled 500 (fail-loud, but a 500 on a statutory
    auth route is the wrong loud; dev/test run superuser-blind to
    it). ``caller_id=None`` (the default) keeps the
    standalone-service shape for the direct test/admin callers.

    Args:
        refresh_token: Refresh token string
        caller_id: the authenticated caller's id (the logout view
            passes ``request.user.pk``); None disables the identity
            gate (the standalone-service shape)

    Returns:
        The lineage ``sid`` the fence row names — the stringified claim
        the row was keyed on; ``None`` when the credential could not form
        a lawful row (the blacklist above is then the logout's own
        guarantee).
    """
    import logging

    logger = logging.getLogger(__name__)

    from rest_framework_simplejwt.exceptions import TokenError
    from rest_framework_simplejwt.state import token_backend

    # P251: the payload read runs BEFORE/INDEPENDENTLY of the blacklist
    # attempt — decode(verify=False) still verifies the SIGNATURE (a
    # forged token never reaches the write) but skips the blacklist/
    # expiry gates, so an ALREADY-BLACKLISTED predecessor (the rotation
    # blacklists its own predecessor; a logout may present a stale row)
    # still records the lineage kill. A decode failure leaves an empty
    # payload and the write is skipped — the presented artifact itself
    # is already refused at the rotation.
    try:
        payload: dict[str, Any] = token_backend.decode(cast("Token", refresh_token), verify=False)
    except TokenError:
        payload = {}

    # P295/E1: the identity gate — BEFORE the blacklist and the fence
    # write (a foreign-credential presentation takes NO side effects).
    # Both sides canonicalize through the existing seam: a non-
    # canonical payload claim (the "" twin) and a genuine cross-user
    # pair answer the same typed refusal.
    if caller_id is not None:
        token_owner = _canonical_uuid(payload.get("user_id"))
        caller = _canonical_uuid(caller_id)
        if token_owner is None or caller is None or token_owner != caller:
            logger.warning(
                "logout refused (the presented refresh token is not "
                "the caller's own credential)"
            )
            raise ValidationError(
                "The presented refresh token does not belong to the "
                "authenticated caller.",
                code="refresh_not_owned",
            )

    try:
        # same simplejwt annotation gap (P165) — the runtime takes the str.
        token = RefreshToken(cast("Token", refresh_token))
        token.blacklist()
    except TokenError as e:
        # Token may already be blacklisted or invalid — that is acceptable
        # for logout idempotency, but it must be visible, not silent (L-04).
        logger.warning("logout_user: could not blacklist token (typed): %s", e)
    except Exception as e:  # noqa: BLE001 — logout idempotency must never fail the caller (L-04); the typed base covers the known domain, this is the escape that keeps logout 200
        logger.warning("logout_user: could not blacklist token: %s", e, exc_info=True)

    # P251: the sid-scoped revocation row — the cross-artifact fence.
    # The sid/user_id come from the pre-decoded payload (independent of
    # the blacklist attempt above). The write rides the caller's
    # transaction (the logout view's own atomic block); a failure to
    # write MUST fail the logout honestly (a logout that leaves the
    # lineage alive is the security defect the runbook's §3.3 documents
    # — never silently swallowed). get_or_create on (user, sid): a second
    # logout of the same lineage rewrites nothing.
    sid = payload.get("sid")
    user_id = payload.get("user_id")
    # P291/C2 (G-9): the `is not None` alignment — P290/D4's "one
    # comparison shape, literally everywhere" completes at this last
    # falsy seam: an int-0 or empty-string sid twin is a REAL lineage
    # claim (str(0) == "0" — the replay seam's own doctrine) and
    # writes its fence row like every other presented lineage
    # P292/C2 + P293/B4 (L-E): the lawful-claim gate — a PRESENTED
    # claim pair (the int-0/empty-string twins are REAL lineage
    # claims — str(0) == "0", the replay seam's own doctrine) that
    # can FORM a lawful row writes it; a pair that cannot (a
    # non-canonical-UUID user_id; a non-scalar or over-long sid)
    # writes NO fence row (the blacklist above is the logout's own
    # guarantee); a DB failure on a LAWFUL row still fails the
    # logout honestly (the P251 doctrine — the line is drawn at
    # claim lawfulness, never at write convenience; pre-P293 the
    # over-long sid answered an unhandled DataError 500)
    if (
        sid is not None
        and user_id is not None
        and _fence_sid_is_rowable(sid)
        and _canonical_uuid(user_id) is not None
    ):
        from apps.core.models import SessionRevoke

        fenced_sid = str(sid)
        SessionRevoke.objects.get_or_create(
            user_id=user_id,
            sid=fenced_sid,
            defaults={"reason": "LOGOUT", "revoked_at": timezone.now()},
        )
        return fenced_sid
    return None


# P288/C (S-L2, the REGISTERED head row): the post-sweep re-check's
# pass cap — a BOUNDED fixed-point. Each pass is one indexed query on
# a rare path; 3 passes close the practical window (the racing
# rotation commits once) while a mint-on-every-pass flood cannot
# spin the loop. The SessionRevoke fence and the access-token TTL
# remain the guarantees; the residue (a rotation committing after
# the final pass) stays REGISTERED.
_SWEEP_RECHECK_PASSES = 3


def _canonical_uuid(value: object) -> "UUID | None":
    """P293/B4 (L-E): the canonical UUID form or None — the fence
    claim's own lawfulness at the user_id seam. Short/int shapes
    ('' / 0 / '1') parse as padded or nil UUIDs but never
    ROUND-TRIP (str(UUID('1')) == '00000000-0000-0000-0000-000000000001'
    != '1'), so the round-trip check kills every non-canonical
    shape while passing every real PK string the platform mints.
    P294/C4: rides the module-level UUID import (the pre-P294
    function-local import was the file's lone local-import holdout)."""
    try:
        key = str(value)
        parsed = UUID(key)
    except (ValueError, TypeError, AttributeError):
        return None
    return parsed if str(parsed) == key else None


def revoke_lineage(
    user: AppUser, *, sid: object, reason: str = "LOGOUT"
) -> bool:
    """P336/A3 (the 2026-12-30_4 report's M-02 — verified live by that
    auditor): the credential-less logout's own act. The caller presents
    NO refresh token (no body field on the API-client channel, no
    cookie); its access token's ``sid`` still names the lineage to kill,
    and the P251 fence row written here is the SAME write the credential
    path lands — the resource layer refuses the lineage's access tokens
    and the rotation refuses its refresh token. The caller's own row
    only: the ``user`` IS the authenticated caller (the P295 identity
    gate's own law — no possessor can revoke a foreign lineage through
    this seam). A sid that cannot form a lawful fence row
    (``_fence_sid_is_rowable``) writes nothing and answers False — the
    view's branch is total regardless (the authentication class refuses
    a sid-less access token before any view runs)."""
    from apps.core.models import SessionRevoke

    if not _fence_sid_is_rowable(sid):
        return False
    SessionRevoke.objects.get_or_create(
        user=user,
        sid=str(sid),
        defaults={"reason": reason, "revoked_at": timezone.now()},
    )
    return True


def _fence_sid_is_rowable(sid: object) -> bool:
    """P293/B4 (L-E): the sid claim can form a lawful fence row — a
    scalar (str/int; a dict/list claim str()'s to garbage) whose
    fence key fits the column's VARCHAR(64). Never truncated: a
    lineage key is never mangled (an over-long sid writes no row).
    P294/C2: a BOOL claim is not a lineage key — `isinstance(True,
    int)` is True, so the pre-P294 shape recorded fence rows with
    sid='True'/'False' from a foreign mint (benign — no platform
    lineage can ever match such a key, and it errs toward MORE
    revocation — but a bool is not a lineage key and the row is
    garbage on a statutory surface)."""
    return (
        not isinstance(sid, bool)
        and isinstance(sid, (str, int))
        and len(str(sid)) <= 64
    )


def _decode_lineage_sid(raw_token: str) -> str | None:
    """The sid claim of a raw token, decoded WITHOUT verification
    (the sweep's own doctrine: the replay is refused before the
    claims are trusted). A decode failure or a missing sid answers
    None (the caller's lineage match simply misses the row — never
    a sweep crash)."""
    from rest_framework_simplejwt.exceptions import TokenError
    from rest_framework_simplejwt.state import token_backend

    try:
        payload = token_backend.decode(
            cast("Token", raw_token), verify=False
        )
    except TokenError:
        return None
    sid = payload.get("sid")
    # P290/D4 (F-9): the `is not None` filter — the initial sweep
    # guards `is not None` (an int-0 sid is a REAL lineage claim:
    # str(0) == "0"), so the re-check decodes the same shape; the
    # pre-P290 falsy filter made a str-"0" twin of an int-0 lineage
    # swept-but-never-rechecked (one comparison shape, literally
    # everywhere)
    return str(sid) if sid is not None else None


def _revoke_replayed_lineage(refresh_token: str) -> int:
    """P285/C1 (report 5's M-05): the replayed token's WHOLE lineage
    dies with the refusal. The replay of a rotated predecessor proves
    the lineage's secrecy is lost — the newest successor is NOT
    innocent evidence. Every outstanding token of the ``sid`` lineage
    is blacklisted, the ``SessionRevoke`` fence row lands (reason
    ``REPLAY`` — the fence at the top of the rotation seam and the
    sessions console refuse every future presentation of the
    lineage), and a CRITICAL audit row lands with the revocation.

    P286/B1 (the availability arm): the revocation is no longer
    coupled to audit-writer availability — the sweep commits in its
    own atomic, the audit row lands AFTER it in its own (a failure is
    CRITICAL-logged and never rolls back the fence row, the sweep, or
    the typed refusal). The P126 same-transaction doctrine yields at
    THIS seam deliberately: SimpleJWT's own blacklist already
    guarantees the 401 for the presented token; the sweep is the
    ADDED protection, and the fence row it commits is itself durable
    evidence of the revocation.

    The sid/user_id are decoded from the RAW token without
    verification (the logout seam's own approach): the replay is
    refused before the claims are trusted, so the revocation must
    not depend on the verified-token object. A decode failure or a
    missing ``sid`` claim (the stock simplejwt shape) has no lineage
    to revoke: the refusal itself stands, nothing else happens.
    Returns the number of refresh tokens the sweep blacklisted.
    """
    from django.db import connection
    from rest_framework_simplejwt.exceptions import TokenError
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import (
        BlacklistedToken,
        OutstandingToken,
    )

    from apps.core.models import AuditEventLog, SessionRevoke

    try:
        payload: dict[str, Any] = token_backend.decode(
            cast("Token", refresh_token), verify=False
        )
    except TokenError:
        return 0
    sid = payload.get("sid")
    user_id = payload.get("user_id")
    # P292/D2 (L-B): the sweep's fence write aligns with the logout
    # writer — a PRESENTED falsy sid (the int-0/empty-string twins)
    # writes its fence row (the P291/C2 shape); only a MISSING claim
    # (the key absent) abstains
    if sid is None or user_id is None:
        return 0
    # P293/B4 (L-E): the fence claim's own lawfulness — the claim
    # shapes the schema can actually carry. An UNUSABLE user_id
    # (not the canonical UUID form) can neither write the fence row
    # nor scope the outstanding sweep: the honest skip (return 0 —
    # nothing lawful to write; the replay is still refused by the
    # CALLER at both call sites, the sweep is defense-in-depth,
    # never the refusal itself; pre-P293 the shape answered an
    # unhandled ValidationError 500 on the refresh route). An
    # over-long or non-scalar sid skips the fence ROW only — the
    # outstanding sweep still blacklists the matching siblings
    # (more revocation, never less).
    user_key = _canonical_uuid(user_id)
    if user_key is None:
        return 0
    # P289/C2 (I-1): ONE comparison shape everywhere — the sid is
    # stringified once (the fence's own convention: get_or_create
    # sid=str(sid)); the raw claim the token carries may be a
    # non-string (the seam decodes the token RAW — the claim is
    # whatever the token says), and the pre-P289 initial loop
    # compared it RAW while the re-check compared the stringified
    # form — a str-twin lineage of an int-sid replay slipped both
    sid_s = str(sid)
    fence_row_ok = _fence_sid_is_rowable(sid)

    revoked = 0
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                [str(user_key)],
            )
        # (1) the fence row — the cross-artifact kill (get_or_create on
        # (user, sid): a concurrent replay of the same lineage writes
        # nothing twice, the logout seam's own idempotency shape);
        # P293/B4: skipped only when the sid cannot lawfully key a row;
        # P294/C3: the canonical user_key at every sweep site (the
        # pre-P294 shape mixed the raw claim here with the canonical
        # key at the initial loop — value-identical post-gate, but
        # one comparison shape, the P289/C2 doctrine)
        if fence_row_ok:
            SessionRevoke.objects.get_or_create(
                user_id=user_key,
                sid=sid_s,
                defaults={"reason": "REPLAY", "revoked_at": timezone.now()},
            )
        # (2) the outstanding sweep — every not-yet-blacklisted token of
        # THIS lineage gets blacklisted (the newest rotated successor
        # included; a decode failure skips the row — the presented
        # artifact is already refused at the rotation, never a sweep
        # crash)
        for outstanding in (
            OutstandingToken.objects.filter(user_id=user_key).exclude(
                blacklistedtoken__isnull=False
            )
        ):
            try:
                payload = token_backend.decode(
                    cast("Token", outstanding.token), verify=False
                )
            except TokenError:
                continue
            if (
                payload.get("sid") is not None
                and str(payload.get("sid")) == sid_s
            ):
                _, created = BlacklistedToken.objects.get_or_create(
                    token=outstanding
                )
                if created:
                    revoked += 1

        # (2b) P288/C — S-L2's near-closure, the POST-SWEEP RE-CHECK.
        # The loop above iterated a queryset MATERIALISED at its
        # first step: a rotation committing a successor AFTER that
        # SELECT (but before this atomic's write-set reaches the
        # outer commit) minted a token the loop never saw — the
        # registered read-committed window. Re-running the
        # not-blacklisted predicate inside the SAME atomic catches
        # every successor already committed at the re-check's own
        # statement boundary, shrinking the window from [the sweep's
        # SELECT → the outer request commit] to [the final re-check
        # pass → the outer commit]. BOUNDED: the pass cap stops a
        # mint-on-every-pass flood; the SessionRevoke fence (the
        # rotation-top kill) and the 15-minute access-token TTL
        # remain the guarantees — a rotation committing after the
        # final pass stays the REGISTERED residue (the advisory-lock
        # closure is its own registered alternative; serializable
        # isolation stays DECLINED, P287 §3 decision 8).
        for _ in range(_SWEEP_RECHECK_PASSES):
            late_arrivals = [
                outstanding
                for outstanding in (
                    OutstandingToken.objects.filter(
                        user_id=user_key  # P294/C3: one shape
                    ).exclude(blacklistedtoken__isnull=False)
                )
                if _decode_lineage_sid(outstanding.token) == sid_s
            ]
            if not late_arrivals:
                break
            for outstanding in late_arrivals:
                _, created = BlacklistedToken.objects.get_or_create(
                    token=outstanding
                )
                if created:
                    revoked += 1
    # P286/B1 (the P285/C1 self-audit): the emit moves OUT of the
    # sweep's atomic and into its own — an audit-writer outage (disk
    # full, the append trigger refusing, a serialization failure) must
    # roll back the AUDIT ROW only, never the fence row or the sweep.
    # The pre-P286 shape let the emit's exception escape the caller's
    # catch (the view answers 500, not the typed 401) and take the
    # whole revocation with it — the family survived exactly when the
    # operator could not see why. The app_user auth shape carries the
    # auth-shape vocabulary only, so the act is audited as LOGOUT (the
    # replayed lineage is forcibly logged out); the new_data carries
    # the operation's own name. The failure is CRITICAL-logged (the
    # operator's reconciliation signal); the fence row the sweep
    # committed is itself durable evidence of the revocation.
    try:
        with transaction.atomic():
            AuditEventLog.emit(
                user_id=user_id,
                action="LOGOUT",
                entity_schema="core",
                entity_table="app_user",
                entity_id=user_id,
                new_data={
                    "operation": "REFRESH_REPLAY_LINEAGE_REVOKED",
                    "sid": str(sid),
                    "tokens_blacklisted": revoked,
                },
                critical=True,
            )
    except Exception:  # noqa: BLE001 — the outage is LOGGED, never propagated
        logger.critical(
            "P286 replay-revocation audit row FAILED (the sweep + the "
            "post-sweep re-check held at the savepoint — the fence + "
            "blacklists ride the request transaction where one wraps "
            "us, its own commit otherwise) user=%s sid=%s tokens=%d",
            user_id,
            sid,
            revoked,
            exc_info=True,
        )
    logger.warning(
        "P285 replay detected: lineage revoked user=%s sid=%s tokens=%d",
        user_id,
        sid,
        revoked,
    )
    return revoked


def blacklist_all_user_tokens(user: AppUser) -> int:
    """The security-lifecycle session revoke (P146, audit report _3's
    F-03; P230: SIX events — the TOTP arm/disarm, the passkey
    arm/remove, change_password, and the email-token reset): a
    security-sensitive lifecycle event evicts every outstanding
    refresh token — the change_password posture (logout-everywhere).
    P229 (V10): the access tokens die with the refresh rotation —
    the seam also stamps the ``access_revoked_before`` cutoff, and
    the resource layer (CORSJWTAuthentication.get_user) refuses
    every access token minted strictly before the stamp's whole
    second (floored — a same-second mint survives; the P230
    refresh-rotation gate mirrors the same semantics)."""
    return _blacklist_all_user_tokens(user)


def _blacklist_all_user_tokens(user: AppUser) -> int:
    """
    Blacklist every outstanding refresh token for a user + stamp the
    P229 access-revocation cutoff + bump the P243 security epoch.

    Used by the six security-lifecycle events (the TOTP arm/disarm,
    the passkey arm/remove, change_password, the email-token reset)
    to revoke all sessions.
    Returns the number of refresh tokens revoked.

    P229: the cutoff stamp lands even when zero tokens were
    outstanding — the semantics are the EVENT, not the token count.
    The stamp rides the caller's existing transaction (an UPDATE on
    the actor's row, never visible through any endpoint — the
    service layer's stamp seam is the sole writer).

    P243 (v1.2.82): the epoch bump (``token_version = F + 1``) rides
    the SAME UPDATE — the same-second residual of the floored
    strict-``<`` comparison closes by construction (the tv claim
    exact-match at the resource layer has no second granularity).
    The app_user UPDATE moves BEFORE the OutstandingToken sweep: the
    shared lock order with the linearised refresh rotation (app_user
    row first, token rows second) — the reverse order was the classic
    deadlock the unlocked design's own docstring feared.
    """
    from rest_framework_simplejwt.token_blacklist.models import (
        BlacklistedToken,
        OutstandingToken,
    )

    revoked = 0
    AppUser.objects.filter(pk=user.pk).update(
        access_revoked_before=timezone.now(),
        token_version=F("token_version") + 1,
        updated_at=timezone.now(),
    )
    for outstanding in OutstandingToken.objects.filter(user=user):
        _, created = BlacklistedToken.objects.get_or_create(token=outstanding)
        if created:
            revoked += 1
    return revoked


# ═══════════════════════════════════════════════════════════════════════════
# P101/A14 — the account-security flows (the plan's T2 seam)
# ═══════════════════════════════════════════════════════════════════════════


def _hash_token(token: str) -> str:
    """The at-rest form: sha256 hex of the single-use token (the P89 form)."""
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def _emit_account_audit(user: AppUser, action: str, *, critical: bool = False) -> None:
    """Emit the auth-shape audit row for an account-security event.

    The P11 LOGIN/LOGOUT emission contract (schema v1.2.10 extends the
    vocabulary with PASSWORD_RESET / EMAIL_VERIFIED / ACCOUNT_LOCKED on
    the auth shape): the org is derived from the user's default
    membership (NULL pre-org), the row is append-only through the
    SECURITY DEFINER writer, and an emission failure is logged — never
    raised into the caller's flow (the L-04 discipline).
    """
    from apps.core.models import AuditEventLog

    try:
        AuditEventLog.emit(
            user_id=user.id,
            action=action,
            entity_schema="core",
            entity_table="app_user",
            entity_id=user.id,
            new_data={"email": user.email},
            # P256 (the audits' M03 family): the critical flag rides
            # the emit call — the pre-fix shape accepted the parameter
            # and never forwarded it (the inert-parameter finding).
            critical=critical,
        )
    except Exception:  # noqa: BLE001 — the emission's own failure domain is the writer's (any failure is either raised — critical — or logged for forensics; the L-04 availability doctrine for the non-critical family)
        if critical:
            # P256: a CRITICAL account-security audit emission failure
            # re-raises — the unlock must not succeed silently without
            # its ACCOUNT_UNLOCKED audit row (the _emit_mfa_audit
            # precedent; the audits' fail-open finding).
            raise
        logger.warning(
            "account audit emission failed for %s user=%s",
            action,
            user.id,
            exc_info=True,
        )


def _auth_link(path: str, token: str) -> str:
    """The single-use link delivered by email (the web origin is the P89
    INVITATION_WEB_URL knob — the one web-base setting the repo carries;
    auth emails share the origin by design)."""
    from django.conf import settings as django_settings

    return f"{django_settings.INVITATION_WEB_URL}{path}?token={token}"


def _deliver_reset_email(user: AppUser, token: str) -> None:
    """Deliver the raw reset token by email ONLY (the P89 doctrine).

    P197: the send rides the generic outbox — the queue row is the
    durable TRANSPORT evidence (the NULL-namespace shape: the auth
    route, org_id NULL, user-scoped)."""
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

    body = render_to_string(
        "core/email/password_reset_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "reset_link": _auth_link("/reset-password", token),
            "expires_on": (timezone.now() + timedelta(minutes=RESET_TOKEN_MINUTES)).strftime(
                "%d %b %Y %H:%M"
            ),
        },
    )
    email_outbox_service.send_via_outbox(
        EmailOutbox.KIND_PASSWORD_RESET,
        user.email,
        "Reset your LedgerSG password",
        body,
        user=user,
    )


def _deliver_verification_email(user: AppUser, token: str) -> None:
    """Deliver the raw verification token by email ONLY (the P89
    doctrine). P197: the send rides the generic outbox (the
    NULL-namespace transport row)."""
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

    body = render_to_string(
        "core/email/email_verification_email.txt",
        {
            "user_name": user.full_name,
            "email": user.email,
            "verify_link": _auth_link("/verify-email", token),
            "expires_on": (timezone.now() + timedelta(hours=VERIFY_TOKEN_HOURS)).strftime(
                "%d %b %Y %H:%M"
            ),
        },
    )
    email_outbox_service.send_via_outbox(
        EmailOutbox.KIND_VERIFICATION_EMAIL,
        user.email,
        "Confirm your LedgerSG email address",
        body,
        user=user,
    )


def _deliver_verification_email_calmly(user: AppUser) -> None:
    """Registration's delivery: logged, never blocking, never leaking.

    A delivery failure must not fail registration (the availability
    doctrine) — and must not leak anything either: the register response
    is byte-identical whether the email landed or not.
    """
    try:
        _mint_verification_token(user)
    except Exception:  # noqa: BLE001 — registration delivery must never fail registration nor leak (the response stays byte-identical; the doctrine in the docstring)
        logger.warning(
            "verification email delivery failed for user=%s",
            user.id,
            exc_info=True,
        )


def _mint_verification_token(user: AppUser) -> EmailVerificationToken:
    """Mint the live verification token for a user (revoking the
    outstanding predecessor — one live token per user)."""
    EmailVerificationToken.objects.filter(
        user=user, used_at__isnull=True, revoked_at__isnull=True
    ).update(revoked_at=timezone.now())
    token = secrets.token_urlsafe(32)
    row = EmailVerificationToken.objects.create(
        user=user,
        token_hash=_hash_token(token),
        expires_at=timezone.now() + timedelta(hours=VERIFY_TOKEN_HOURS),
    )
    _deliver_verification_email(user, token)
    return row


def request_password_reset(email: str) -> None:
    """The always-calm reset request (no user enumeration).

    Whether or not the email is registered, the caller answers the SAME
    200. A registered, active user gets the single-use 30-minute token
    by email (a fresh request revokes the outstanding predecessor — one
    live token per user). Delivery failure is logged and swallowed: a
    stranger's 200 and a delivery-failed 200 must stay indistinguishable
    (the no-leak doctrine).
    """
    user = AppUser.objects.filter(email=email.lower(), is_active=True).first()
    if user is None:
        return
    try:
        PasswordResetToken.objects.filter(
            user=user, used_at__isnull=True, revoked_at__isnull=True
        ).update(revoked_at=timezone.now())
        token = secrets.token_urlsafe(32)
        PasswordResetToken.objects.create(
            user=user,
            token_hash=_hash_token(token),
            expires_at=timezone.now() + timedelta(minutes=RESET_TOKEN_MINUTES),
        )
        _deliver_reset_email(user, token)
    except Exception:  # noqa: BLE001 — a delivery-failed 200 and a stranger's 200 must stay indistinguishable (the no-enumeration doctrine)
        logger.warning(
            "password reset delivery failed for user=%s",
            user.id,
            exc_info=True,
        )


def confirm_password_reset(token: str, new_password: str) -> AppUser:
    """Confirm a password reset: single-use token, new password, the
    full-session revocation, the lockout cleared, the audit row.

    Raises:
        ValidationError: token_not_found / token_revoked / token_used /
            token_expired / password_policy
    """
    row = (
        PasswordResetToken.objects.select_related("user")
        .filter(token_hash=_hash_token(token))
        .first()
    )
    if row is None:
        raise ValidationError(
            "No password reset matches this link",
            code="token_not_found",
        )
    if row.revoked_at is not None:
        raise ValidationError(
            "This reset link was superseded by a newer request",
            code="token_revoked",
        )
    if row.used_at is not None:
        raise ValidationError(
            "This reset link has already been used",
            code="token_used",
        )
    if row.expires_at <= timezone.now():
        raise ValidationError(
            "This reset link has expired",
            code="token_expired",
        )

    user = row.user

    # The password policy WITH the user instance (the similarity
    # validators compare against the user's own attributes)
    try:
        validate_password(new_password, user=user)
    except DjangoValidationError as e:
        raise ValidationError("; ".join(e.messages), code="password_policy") from e

    with transaction.atomic():
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.failed_login_attempts = 0
        user.locked_until = None
        # P141/register-row-1: the mailbox-proven password retirement
        # clears the breach-alert escalation (the demand's own cure —
        # the reset path is THE way a flagged user comes back)
        user.password_reset_required_at = None
        user.save(
            update_fields=[
                "password",
                "password_changed_at",
                "failed_login_attempts",
                "locked_until",
                "password_reset_required_at",
                "updated_at",
            ]
        )
        # P145 (audit 1's L-09): the CONDITIONAL consume — the
        # check-then-set window (two concurrent submissions with the
        # same token can both pass the plain used_at read) closes:
        # the UPDATE lands only when used_at is still NULL, and the
        # rowcount is the single-use proof.
        consumed = PasswordResetToken.objects.filter(pk=row.pk, used_at__isnull=True).update(
            used_at=timezone.now(), updated_at=timezone.now()
        )
        if consumed != 1:
            raise ValidationError(
                "This reset link has already been used",
                code="token_used",
            )
        # H-05: a reset after suspected compromise leaves no attacker
        # session alive — every outstanding refresh token is revoked
        _blacklist_all_user_tokens(user)
        # P330/D3: the mailbox-proven reset clears the passkey set's
        # probe ladder too (the change_password twin — the legitimate
        # holder's exit from a re-armable lock)
        from apps.core.services import webauthn_service

        webauthn_service._reset_live_set_ladder(user)

    _emit_account_audit(user, "PASSWORD_RESET")
    return user


def request_email_verification(email: str) -> None:
    """The always-calm verification (re)send (no user enumeration).

    A registered, active, UNVERIFIED user gets the single-use 24-hour
    token by email (a fresh request revokes the outstanding
    predecessor). Verified users and strangers get the same calm 200
    with nothing delivered.
    """
    user = AppUser.objects.filter(email=email.lower(), is_active=True).first()
    if user is None or user.email_verified_at is not None:
        return
    try:
        _mint_verification_token(user)
    except Exception:  # noqa: BLE001 — the resend answer must stay uniform whether or not delivery succeeded (the no-leak doctrine)
        logger.warning(
            "verification email delivery failed for user=%s",
            user.id,
            exc_info=True,
        )


def confirm_email_verification(token: str) -> AppUser:
    """Confirm an email verification: single-use token, the verified
    stamp, the audit row.

    Raises:
        ValidationError: token_not_found / token_revoked / token_used /
            token_expired
    """
    row = (
        EmailVerificationToken.objects.select_related("user")
        .filter(token_hash=_hash_token(token))
        .first()
    )
    if row is None:
        raise ValidationError(
            "No verification matches this link",
            code="token_not_found",
        )
    if row.revoked_at is not None:
        raise ValidationError(
            "This verification link was superseded by a newer request",
            code="token_revoked",
        )
    if row.used_at is not None:
        raise ValidationError(
            "This verification link has already been used",
            code="token_used",
        )
    if row.expires_at <= timezone.now():
        raise ValidationError(
            "This verification link has expired",
            code="token_expired",
        )

    user = row.user

    with transaction.atomic():
        user.email_verified_at = timezone.now()
        user.save(update_fields=["email_verified_at", "updated_at"])
        # P243 (ADR-9, reports _18_3#M10 / _18_5#M13): the
        # CONDITIONAL consume — the check-then-set window (two
        # concurrent verification clicks can both pass the plain
        # used_at read) closes: the UPDATE lands only when used_at is
        # still NULL, and the rowcount is the single-use proof (the
        # P145 pattern confirm_password_reset itself carries).
        consumed = EmailVerificationToken.objects.filter(pk=row.pk, used_at__isnull=True).update(
            used_at=timezone.now(), updated_at=timezone.now()
        )
        if consumed != 1:
            raise ValidationError(
                "This verification link has already been used",
                code="token_used",
            )
        _emit_account_audit(user, "EMAIL_VERIFIED")
    return user


def unlock_member_account(
    org_id: UUID | str, membership_id: UUID | str, actor_user: AppUser
) -> dict[str, Any]:
    """P104/A — the admin unlock console's service seam.

    The P101 lockout's operator recourse: clears the target member's
    ``locked_until`` (a LIVE or EXPIRED lock clears either way —
    idempotent-calm) and resets ``failed_login_attempts`` to 0, emitting
    the ``ACCOUNT_UNLOCKED`` audit row on the auth shape (the P101
    emission precedent).

    The actor may NOT unlock THEMSELVES through this surface — the
    lockout is the credential-stuffing defense, and a self-unlock
    through an authenticated session is a lower bar than the login
    gate by design (the typed ``self_unlock_refused``).

    Raises:
        ResourceNotFound: the membership id is not in this org's roster.
        ValidationError: self_unlock_refused.
    """
    from apps.core.services.membership_service import _load_membership

    org = Organisation.objects.get(id=org_id)
    membership = _load_membership(membership_id, org)
    target = membership.user

    if target.id == actor_user.id:
        raise ValidationError(
            "You cannot unlock your own account through the admin console — "
            "wait for the lock to expire or use the password-reset flow.",
            code="self_unlock_refused",
        )

    was_locked = target.locked_until is not None or target.failed_login_attempts > 0
    with transaction.atomic():
        AppUser.objects.filter(pk=target.pk).update(
            failed_login_attempts=0,
            locked_until=None,
        )
        # P330/D3 (the 2026-12-29 audit report 4's M-01): the operator
        # unlock is the passkey arm's recourse too — the live set's
        # probe ladder clears with the account lock (a passkey-only
        # account has no recovery codes; the lock otherwise outlived
        # every admin action).
        from apps.core.services import webauthn_service

        webauthn_service._reset_live_set_ladder(target)
        # P243 (ADR-9): the emission is CRITICAL — an admin unlock
        # that cannot write its security evidence rolls back (the
        # P184 criticality doctrine; the pre-fix best-effort shape
        # left an unlogged unlock).
        _emit_account_audit(target, "ACCOUNT_UNLOCKED", critical=True)

    target.refresh_from_db()
    return {
        "user_email": target.email,
        "was_locked": was_locked,
        "user_locked": False,
        "user_locked_until": None,
    }


# ═══════════════════════════════════════════════════════════════════════════
# P105/C — the user-session read surface (the "where am I signed in" console)
# ═══════════════════════════════════════════════════════════════════════════


def list_sessions(user: AppUser, current_jti: str | None = None) -> list[dict[str, Any]]:
    """The user's OWN active sessions (the outstanding refresh tokens).

    Only the not-yet-blacklisted rows list (an active session is one
    whose refresh token can still rotate); ``is_current`` marks the
    row whose jti equals the caller's live refresh cookie (the marker
    is display-only — the revoke path refuses it separately).

    Args:
        user: the caller — the listing is user-scoped by construction.
        current_jti: the caller's live refresh token's jti (from the
            HttpOnly cookie the browser sends on /api/v1/auth/ paths),
            or None when no cookie rode the request.
    """
    from rest_framework_simplejwt.exceptions import TokenError
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

    from apps.core.models import SessionRevoke

    sessions = []
    outstanding = (
        OutstandingToken.objects.filter(user=user)
        .exclude(blacklistedtoken__isnull=False)
        .order_by("-created_at")
    )
    # P251: the revoked-lineage set — the console's honesty arm. The
    # outstanding rows whose sid names a revoked lineage show the
    # honest state (the logged-out lineage's not-yet-blacklisted
    # predecessors/retained successors are dead at the resource layer
    # and the rotation; the console says so instead of implying a live
    # session).
    revoked_sids = set(SessionRevoke.objects.filter(user=user).values_list("sid", flat=True))
    for row in outstanding:
        try:
            # decode(verify=False): the stored token rows may be expired
            # by the wall clock while still honest lineage evidence —
            # the sid claim is read for the honesty marker, never for
            # an auth decision (an undecodable row cannot name a
            # lineage; the stock shape stands — never a console crash).
            payload = token_backend.decode(cast("Token", row.token), verify=False)
            sid = payload.get("sid")
        except TokenError:
            sid = None
        sessions.append(
            {
                "jti": row.jti,
                "created_at": row.created_at,
                "expires_at": row.expires_at,
                "is_current": current_jti is not None and row.jti == current_jti,
                "sid": sid,
                "lineage_revoked": (
                    # P292/D4 (L-B): the marker reads the fence row
                    # for the falsy twins too — the operator sees the
                    # revoked lineage (one comparison shape)
                    sid is not None and str(sid) in revoked_sids
                ),
            }
        )
    return sessions


def revoke_session(user: AppUser, jti: str, current_jti: str | None = None) -> dict[str, Any]:
    """Blacklist exactly ONE of the user's outstanding refresh tokens.

    The revoke is user-scoped by construction (``filter(user=user,
    jti=...)`` — a forged jti can only name one of the user's own
    sessions, never another user's). The typed guards:

    - ``session_not_found`` (404): the jti is not one of the user's
      own outstanding rows.
    - ``current_session_refused`` (400): the jti IS the caller's live
      refresh cookie — the logout endpoint owns that flow (revoking
      the current session through this surface would leave a dead
      cookie plus a still-valid access token in the caller's
      browser); the honest recourse is Sign out.

    Idempotent-calm: re-revoking an already-blacklisted jti of the
    user's returns the same ack (no error, no second row — the
    blacklist is a get_or_create).
    """
    from rest_framework_simplejwt.token_blacklist.models import (
        BlacklistedToken,
        OutstandingToken,
    )

    if current_jti is not None and jti == current_jti:
        raise ValidationError(
            "This is the session you are signed in with — use Sign out "
            "instead; revoking it here would leave a dead refresh cookie "
            "and a still-valid access token in your browser.",
            code="current_session_refused",
        )

    try:
        outstanding = OutstandingToken.objects.get(user=user, jti=jti)
    except OutstandingToken.DoesNotExist as exc:
        raise ResourceNotFound(
            "No such session for this account.",
            code="session_not_found",
        ) from exc

    BlacklistedToken.objects.get_or_create(token=outstanding)
    return {"jti": jti, "revoked": True}
