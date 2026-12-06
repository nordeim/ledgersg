"""P101/CORE — the account-security capability models.

The two token rows the A14 remediation ships (the P89 email_invitation
shape, adapted to the user-scoped auth namespace): the password-reset
capability (a 30-minute single-use token whose confirm revokes every
outstanding refresh token — the H-05 doctrine) and the email-verification
capability (a 24-hour single-use token whose confirm stamps
``core.app_user.email_verified_at``).

Both store the sha256 hex of the single-use token; the raw token is
delivered by email ONLY — never in any API payload. A fresh request
revokes the outstanding predecessor (one live token per user; the
partial unique index ``uq_*_live`` backstops the race).

Maps to core.password_reset_token / core.email_verification_token
(database_schema.sql P101a/P101b, v1.2.10 — the SQL-First contract;
``managed = False`` mirrors the schema).
"""

from django.db import models

from common.models import BaseModel


class PasswordResetToken(BaseModel):
    """A single-use password-reset capability for a user."""

    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="password_reset_tokens",
    )
    token_hash = models.CharField(
        max_length=64,
        unique=True,
        db_column="token_hash",
        help_text="sha256 hex of the single-use token (never the raw token)",
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        help_text="request time + 30 minutes (the service constant)",
    )
    used_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="used_at",
        help_text="the single-use stamp (a confirmed token never replays)",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
        help_text="superseded by a fresher request (one live token per user)",
    )

    class Meta:
        managed = False
        db_table = 'core"."password_reset_token'
        verbose_name = "password reset token"
        verbose_name_plural = "password reset tokens"

    def __str__(self) -> str:
        return f"PasswordResetToken(user={self.user_id})"


class EmailVerificationToken(BaseModel):
    """A single-use email-verification capability for a user."""

    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="email_verification_tokens",
    )
    token_hash = models.CharField(
        max_length=64,
        unique=True,
        db_column="token_hash",
        help_text="sha256 hex of the single-use token (never the raw token)",
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        help_text="request time + 24 hours (the service constant)",
    )
    used_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="used_at",
        help_text="the single-use stamp (a confirmed token never replays)",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
        help_text="superseded by a fresher request (one live token per user)",
    )

    class Meta:
        managed = False
        db_table = 'core"."email_verification_token'
        verbose_name = "email verification token"
        verbose_name_plural = "email verification tokens"

    def __str__(self) -> str:
        return f"EmailVerificationToken(user={self.user_id})"
