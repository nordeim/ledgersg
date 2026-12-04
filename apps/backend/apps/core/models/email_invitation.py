"""P89/CORE — the EmailInvitation model.

Email-token invitations for unregistered users (the P87 invite model's
registered boundary, closed by the P89 sprint): an unregistered email
invited to an organisation gets this capability row instead of the typed
``user_not_found`` rejection. The single-use token is stored as its
sha256 hex (the raw token is delivered by email ONLY — never returned
to the inviter); the claim requires the token AND the authenticated
user's email matching the invitation's email (registration carries no
email verification, so email-match alone would be claimable by a
squatter — the token proves the email was received).

Maps to core.email_invitation (database_schema.sql §20, v1.2.5 — the
SQL-First contract; ``managed = False`` mirrors the schema).
"""

from django.db import models

from common.models import TenantModel


class EmailInvitation(TenantModel):
    """A pending email-token invitation for an unregistered email."""

    email = models.EmailField(
        db_column="email",
        help_text="The invited (unregistered) address, stored lowercased",
    )
    role = models.ForeignKey(
        "Role",
        on_delete=models.PROTECT,
        db_column="role_id",
        related_name="email_invitations",
    )
    token_hash = models.CharField(
        max_length=64,
        unique=True,
        db_column="token_hash",
        help_text="sha256 hex of the single-use claim token",
    )
    invited_by = models.UUIDField(
        null=True,
        blank=True,
        db_column="invited_by",
    )
    invited_at = models.DateTimeField(
        auto_now_add=True,
        db_column="invited_at",
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        help_text="invite time + 7 days (the service constant)",
    )
    accepted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="accepted_at",
    )
    accepted_by = models.UUIDField(
        null=True,
        blank=True,
        db_column="accepted_by",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
    )

    class Meta:
        managed = False
        db_table = 'core"."email_invitation'
        verbose_name = "email invitation"
        verbose_name_plural = "email invitations"

    def __str__(self) -> str:
        state = "claimed" if self.accepted_at else (
            "revoked" if self.revoked_at else "outstanding"
        )
        return f"{self.email} -> {self.org_id} ({state})"

    @property
    def is_outstanding(self) -> bool:
        """Unclaimed, unrevoked (the partial unique index's own scope)."""
        return self.accepted_at is None and self.revoked_at is None
