"""
Authentication serializers for LedgerSG.
"""

from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from apps.core.models import AppUser


class RegisterSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for user registration.

    P196 (audit 1's L-1): the taken-email check is GONE — the register
    seam is enumeration-blind (the always-calm doctrine the
    password-reset and verify-email requests already carry; the
    passwordless begin since P142). ``validate_email`` validates the
    SHAPE only; the service decides silently whether the address is
    new (the account is created) or taken (the no-op that answers the
    SAME 201 calm body — the disclosure dies with the field error).
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=12)
    full_name = serializers.CharField(max_length=255)

    def validate_email(self, value: str) -> str:
        return value.lower()

    def validate_password(self, value: str) -> str:
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages) from e
        return value


class LoginSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for user login.

    P136/H-02: the optional ``totp_code`` — the second factor. A user
    with a confirmed TOTP device MUST carry it (the typed
    ``mfa_required`` refusal); every other user ignores it entirely
    (the opt-in zero-regression contract).
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    # P145 (audit 1's L-01): the bounded second-factor field — the
    # 6-digit TOTP or the recovery-code fallback (the 128-bit hex
    # shape plus its grouped/case-folded entries); never an open
    # string. The charset is deliberately loose (both shapes ride
    # this field); the pure-TOTP fields below carry the strict
    # 6-digit regex.
    totp_code = serializers.CharField(
        required=False,
        allow_null=True,
        write_only=True,
        trim_whitespace=True,
        max_length=64,
    )


class MFAEnrollSerializer(serializers.Serializer[dict[str, Any]]):
    """P147/F-02 — the enroll re-auth (the raw secret rides the enroll
    response; the password field mirrors the deactivate's own)."""

    password = serializers.CharField(write_only=True)


class MFAConfirmSerializer(serializers.Serializer[dict[str, Any]]):
    """P136/H-02 — the enrollment-activation code (P145: the strict
    6-digit shape); P147/F-02: + the confirm re-auth."""

    code = serializers.RegexField(
        regex=r"^\d{6}$", max_length=6, write_only=True, trim_whitespace=True
    )
    password = serializers.CharField(write_only=True)


class MFAStepUpSerializer(serializers.Serializer[dict[str, Any]]):
    """P137/H-02 — the per-operation re-verification code (the write-only
    6-digit shape of the login serializer's ``totp_code``; P145: the
    strict 6-digit regex).

    P202 (report 7's R5-I2): the optional ``scope`` — the seam the
    ceremony is being opened FOR (the 403's own disclosure). Validated
    against the gate's registry; a bogus scope answers the typed
    ``invalid_step_up_scope`` (fail-closed on drift, never a silent
    ungat). The two crown jewels (``filing``/``role_grants``) demand a
    window stamped for themselves — the client threads the scope it
    received; an omitted scope keeps the shared window for the
    ordinary seams."""

    totp_code = serializers.RegexField(
        regex=r"^\d{6}$", max_length=6, write_only=True, trim_whitespace=True
    )
    scope = serializers.CharField(
        required=False,
        allow_null=True,
        write_only=True,
        max_length=32,
        trim_whitespace=True,
    )

    def validate_scope(self, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        from apps.core.services.mfa_service import STEP_UP_SCOPES
        from common.exceptions import ValidationError

        if value not in STEP_UP_SCOPES:
            raise ValidationError(
                "Unknown step-up scope — the ceremony can only be opened "
                "for a scope the gate itself registered.",
                code="invalid_step_up_scope",
            )
        return value


class MFADeactivateSerializer(serializers.Serializer[dict[str, Any]]):
    """P136/H-02 — the password re-auth for the deactivation (a stolen
    access token alone cannot strip the factor)."""

    password = serializers.CharField(write_only=True)


# ── P139/H-02: the WebAuthn/passkey surfaces ────────────────────────────────


class WebauthnLoginBeginSerializer(serializers.Serializer[dict[str, Any]]):
    """P139/H-02 — the login-path challenge mint's own pair (the
    password verdict FIRST — the P136 login-gate placement: never an
    oracle; the challenge follows the verdict)."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class WebauthnPasswordlessBeginSerializer(serializers.Serializer[dict[str, Any]]):
    """P142 (the register's head) — the passkey passwordless begin: the
    email identifies the user, the passkey's possession proof
    authenticates, the password is NEVER involved (a stray password
    field is ignored — never a required input)."""

    email = serializers.EmailField()


class WebauthnBrowserPayloadSerializer(serializers.Serializer[dict[str, Any]]):
    """P139/H-02 — the browser ceremony's own payload shape (the
    ``navigator.credentials.create/get`` resolution: id/rawId/type/
    response{clientDataJSON, attestationObject | authenticatorData,
    signature, userHandle}) — validated structurally, verified by the
    library (no hand-rolled parsing)."""

    id = serializers.CharField()
    type = serializers.CharField(default="public-key")
    response = serializers.DictField(child=serializers.JSONField())

    def to_internal_value(self, data: Any) -> dict[str, Any]:
        # the browser payload passes through verbatim (the rawId key
        # rides alongside; the library reads the dict itself)
        return dict(data)


class WebauthnRemoveSerializer(serializers.Serializer[dict[str, Any]]):
    """P139/H-02 — the password re-auth for the passkey removal (the
    deactivate mirror)."""

    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer[AppUser]):
    """Serializer for user (read-only)."""

    class Meta:
        model = AppUser
        fields = ["id", "email", "full_name", "phone", "is_active", "created_at"]
        read_only_fields = ["id", "email", "created_at"]


class UserProfileSerializer(serializers.ModelSerializer[AppUser]):
    """Serializer for user profile.

    P101/A14: ``email_verified`` derives from ``email_verified_at`` (the
    soft-flag contract — ADDITIVE value only; every consumer that ignores
    it is unaffected).
    """

    email_verified = serializers.SerializerMethodField()

    class Meta:
        model = AppUser
        fields = ["id", "email", "full_name", "phone", "created_at", "email_verified"]
        read_only_fields = ["id", "email", "created_at"]

    def get_email_verified(self, obj: AppUser) -> bool:
        return obj.email_verified_at is not None


class ChangePasswordSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for password change."""

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=12)

    def validate_new_password(self, value: str) -> str:
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages) from e
        return value


# ── P101/A14: the account-security surfaces ─────────────────────────────────


class PasswordResetRequestSerializer(serializers.Serializer[dict[str, Any]]):
    """The always-calm reset request (the response carries nothing about
    whether the email is registered — no user enumeration)."""

    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer[dict[str, Any]]):
    """The single-use reset confirmation."""

    token = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=12)

    def validate_new_password(self, value: str) -> str:
        # the user-level policy (similarity validators) re-runs in the
        # service WITH the user instance; this is the shape-level gate
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages) from e
        return value


class VerifyEmailRequestSerializer(serializers.Serializer[dict[str, Any]]):
    """The always-calm verification (re)send."""

    email = serializers.EmailField()


class VerifyEmailConfirmSerializer(serializers.Serializer[dict[str, Any]]):
    """The single-use verification confirmation."""

    token = serializers.CharField(write_only=True)
