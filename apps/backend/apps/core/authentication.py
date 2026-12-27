"""
Custom authentication classes for LedgerSG API.
"""

from datetime import UTC, datetime
from typing import Any

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed


class CORSJWTAuthentication(JWTAuthentication):
    """
    JWT Authentication that skips authentication for OPTIONS requests.

    This allows CORS preflight requests to pass through without auth tokens,
    while maintaining authentication for actual data requests.

    CORS preflight requests (OPTIONS method) are sent by browsers before
    the actual requests to check if CORS is allowed. These requests never
    include authentication tokens by design, so we need to skip JWT
    authentication for OPTIONS requests.

    Usage:
            REST_FRAMEWORK = {
                    'DEFAULT_AUTHENTICATION_CLASSES': [
                            'apps.core.authentication.CORSJWTAuthentication',
                    ],
            }
    """

    def authenticate(self, request: Any) -> Any:
        """
        Authenticate the request, but skip OPTIONS (CORS preflight).

        For OPTIONS requests, return None to indicate "no authentication required".
        For all other requests, use standard JWT authentication.

        Returns:
                None for OPTIONS requests
                Tuple (user, token) for authenticated requests
                Raises AuthenticationFailed for unauthenticated non-OPTIONS requests
        """
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == "OPTIONS":
            # Return None to indicate "no authentication provided"
            # This allows the request to proceed to permission checks
            return None

        # Apply normal JWT authentication for all other methods
        return super().authenticate(request)

    def get_user(self, validated_token: Any) -> Any:
        """The P229 resource-layer revocation check (V10 / R3
        LSG9-L01, the standing register's "smallest next candidate").

        The stock fetch already loads the user row — ZERO extra
        queries. On top of the stock signature+expiry validation, an
        access token whose ``iat`` (int epoch seconds) names a SECOND
        strictly before the stamp's whole second is refused with the
        typed 401 ``access_revoked`` (the remedy is the re-login): the
        six security-lifecycle events (the TOTP arm/disarm, the
        passkey arm/remove, the password change, the email-token
        reset) stamp the cutoff through the ONE seam
        ``auth_service._blacklist_all_user_tokens`` — the pre-fix
        posture left the acting sessions' access tokens riding their
        TTL (60 min dev / 15 min prod). P230: the check now guards
        EVERY authenticated endpoint (the 12 business view modules
        repointed to this class — the per-view stock-SimpleJWT import
        was the drift), and the refresh rotation mirrors the same
        cutoff semantics at its own gate.

        The second-boundary semantics (the deliberate trade): the
        cutoff floors to its whole second and the comparison is
        STRICT ``<`` — a token minted within the SAME wall-clock
        second as the stamp survives (the JWT ``iat`` claim carries
        whole seconds; sub-second ordering is beyond the spec — the
        harnesses mint post-arm tokens in the same second, and so
        does any fast re-login). The residual window shrinks from the
        TTL to under one second; a missing ``iat`` claim is still
        refused outright (SimpleJWT always sets it — no live caller
        regresses; a foreign mint cannot dodge the check by omitting
        the claim). A non-numeric ``iat`` claim (a malformed or
        foreign-coined payload — SimpleJWT's ``verify()`` checks only
        exp/jti/type, the coercion is ours) answers the SAME typed
        refusal, never an unhandled 500 (the P230 guard).
        """
        user = super().get_user(validated_token)
        cutoff = getattr(user, "access_revoked_before", None)
        if cutoff is not None:
            iat = validated_token.payload.get("iat") if hasattr(
                validated_token, "payload"
            ) else None
            if iat is None:
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                )
            try:
                minted_at = datetime.fromtimestamp(int(iat), tz=UTC)
            except (TypeError, ValueError, OverflowError, OSError):
                # P230: a garbage iat claim is never a working session
                # — fail closed with the typed refusal, never a 500
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                ) from None
            cutoff_second = cutoff.replace(microsecond=0)
            if minted_at < cutoff_second:
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                )
        # P243 (v1.2.82): the EPOCH exact-match — the same-second
        # residual of the cutoff's floored strict-< comparison closes
        # by construction (the five 2026-12-18 audit reports' M01
        # rows). The check applies to ``tv``-CARRYING tokens — the
        # platform's own mints (``generate_tokens`` and the rotation
        # both stamp the claim; the claim cannot be forged without the
        # signing key). A MISSING ``tv`` (a pre-rung mint, a raw
        # SimpleJWT helper mint) KEEPS the P229 timestamp-cutoff
        # semantics above — the epoch never widens the pre-rung
        # shape's behaviour; a non-numeric ``tv`` (a malformed or
        # foreign-coined payload) answers the SAME typed refusal,
        # never a 500.
        # P310 (the 2026-12-26 audit reports 4/5's H-01, verified at
        # source + on a local stack by report 4): ``tv``/``sid`` become
        # REQUIRED claims. The platform's every mint stamps both
        # (``generate_tokens`` and the refresh rotation preserve them),
        # so a claimless access token is either a pre-rung mint long
        # past its hour TTL or a foreign coin — neither is a working
        # session (the audits' own counter to the old "legacy
        # compatibility" doctrine: the compatibility is not needed).
        # The refusal reuses the family's typed 401 ``access_revoked``
        # — one 401 shape the frontend already handles; the message
        # names the missing claim. Fail-closed on every lane: a MISSING
        # claim, a non-numeric ``tv`` (malformed or foreign-coined
        # payload), a non-string ``sid`` — never a 500.
        tv = validated_token.payload.get("tv") if hasattr(
            validated_token, "payload"
        ) else None
        sid = validated_token.payload.get("sid") if hasattr(
            validated_token, "payload"
        ) else None
        if tv is None or sid is None:
            missing = "tv" if tv is None else "sid"
            raise AuthenticationFailed(
                f"Session token missing the required '{missing}' claim; "
                "sign in again.",
                code="access_revoked",
            )
        current_version = getattr(user, "token_version", 0) or 0
        # P319/E1 (r4's L-03, the bool-tv type confusion): Python's
        # bool is an int subclass — ``int(True)`` reads 1 and a signed
        # token carrying a JSON boolean ``tv`` would pass as the
        # current epoch. The bool class is refused typed before the
        # int() coercion (an epoch is an integer, never a boolean).
        if isinstance(tv, bool):
            raise AuthenticationFailed(
                "Session revoked by a security event; sign in again.",
                code="access_revoked",
            )
        try:
            token_version = int(tv)
        except (TypeError, ValueError):
            raise AuthenticationFailed(
                "Session revoked by a security event; sign in again.",
                code="access_revoked",
            ) from None
        if token_version != current_version:
            raise AuthenticationFailed(
                "Session revoked by a security event; sign in again.",
                code="access_revoked",
            )
        # P251 (v1.2.86): the LOGOUT scoping — the sid-keyed revocation
        # check, the last unscoped surface. The logout writes ONE
        # core.session_revoke row for the session lineage (the P149 sid
        # claim, preserved by the refresh rotation); this check refuses
        # every tv-carrying access token whose sid names a revoked
        # lineage with the SAME typed 401 access_revoked. The scoping is
        # per-lineage, never global: the other devices' sessions (a
        # DIFFERENT sid) keep working (the P105 doctrine — logout is a
        # per-session act; the logout-everywhere posture belongs to the
        # change-password/MFA-event family via token_version). A MISSING
        # sid (a pre-P149 mint, a raw SimpleJWT helper mint) KEEPS the
        # stock semantics — the check never widens the pre-rung shape;
        # a non-string sid (a malformed or foreign-coined payload)
        # fails CLOSED, never a 500.
        sid = validated_token.payload.get("sid") if hasattr(
            validated_token, "payload"
        ) else None
        if sid is not None:
            if not isinstance(sid, str):
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                )
            from apps.core.models import SessionRevoke

            if SessionRevoke.objects.filter(
                user_id=user.pk, sid=sid
            ).exists():
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                )
        return user
