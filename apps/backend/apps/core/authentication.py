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
        four security-lifecycle events (the MFA arm/disarm, the
        password change, the email-token reset) stamp the cutoff
        through the ONE seam ``auth_service._blacklist_all_user_tokens``
        — the pre-fix posture left the acting sessions' access tokens
        riding their TTL (60 min dev / 15 min prod).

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
        the claim).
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
            minted_at = datetime.fromtimestamp(int(iat), tz=UTC)
            cutoff_second = cutoff.replace(microsecond=0)
            if minted_at < cutoff_second:
                raise AuthenticationFailed(
                    "Session revoked by a security event; sign in again.",
                    code="access_revoked",
                )
        return user
