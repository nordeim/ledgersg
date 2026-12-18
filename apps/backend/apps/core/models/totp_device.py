"""P136 (audit 2's H-02) — the MFA/TOTP capability models.

The TOTP device (the one-live-row-per-user capability — the P101
token-artifact shape adapted): the Fernet-sealed RFC-6238 secret
(``enc:<token>`` under ``MFA_ENCRYPTION_KEY`` — never plaintext), the
pending/confirmed lifecycle (``confirmed_at`` NULL = a pending
enrollment), the deactivation residue (``revoked_at``), the
anti-replay timestep pin (``last_used_counter`` — a code from a ≤
counter is spent), and the device-scoped 5×/15-min lockout
(``failed_attempts`` / ``locked_until`` — the P101 account-lockout
mirror; the account itself stays login-able with the correct code
after the device lock expires).

The recovery-code set (8 single-use rows minted at activation): the
sha256 hex only (the raw codes are shown ONCE in the confirm response
— the P101 hash-only doctrine), the single-use ``used_at`` stamp, the
``revoked_at`` that dies with the device.

Maps to core.totp_device / core.totp_recovery_code (database_schema.sql
§P136, v1.2.31 — the SQL-First contract; ``managed = False`` mirrors
the schema).
"""

from django.db import models

from common.models import BaseModel


class TotpDevice(BaseModel):
    """A user's TOTP authenticator device (one live row per user)."""

    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="totp_devices",
    )
    secret = models.TextField(
        db_column="secret",
        help_text="the Fernet envelope (enc:<token>) — never plaintext at rest",
    )
    confirmed_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="confirmed_at",
        help_text="the activation stamp (NULL = a pending enrollment)",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
        help_text="the deactivation stamp (the residue doctrine — no DELETE)",
    )
    last_used_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="last_used_at",
        help_text="the last successful verify",
    )
    last_used_counter = models.BigIntegerField(
        null=True,
        blank=True,
        db_column="last_used_counter",
        help_text="the anti-replay timestep pin (the RFC-6238 counter)",
    )
    skipped_window_start = models.DateTimeField(
        null=True,
        blank=True,
        db_column="skipped_window_start",
        help_text=(
            "P253 (v1.2.87): the ONE-SHOT availability exception's state — "
            "the start of the timestep window a +1 (future-skew) acceptance "
            "jumped over (NULL = no pending exception); set at the "
            "future-jump acceptance, cleared the moment the skipped "
            "window's code verifies, self-expiring across the window roll"
        ),
    )
    failed_attempts = models.IntegerField(
        default=0,
        db_column="failed_attempts",
        help_text="consecutive wrong codes (the device-scoped lockout counter)",
    )
    locked_until = models.DateTimeField(
        null=True,
        blank=True,
        db_column="locked_until",
        help_text="the device lockout (5 wrong codes / the escalating ladder)",
    )
    # P194 (report 1's M-3, schema rung v1.2.54): the cumulative lock
    # count — the escalating ladder's key (lock #1 15 min, #2 60 min,
    # #3+ 24 h; the successful-code/recovery reset clears it).
    lock_count = models.IntegerField(
        default=0,
        db_column="lock_count",
        help_text=(
            "the cumulative lock count (the ladder's key — "
            "15 min → 1 h → 24 h; the recovery reset clears it)"
        ),
    )
    # P137/H-02 (v1.2.32): the per-operation step-up window's stamp —
    # set by the step-up verify, read by every seam gate (NULL or
    # older than MFA_STEP_UP_TTL_SECONDS means the gate refuses).
    last_step_up_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="last_step_up_at",
        help_text="the step-up window stamp (5 minutes; NULL = no window open)",
    )

    class Meta:
        managed = False
        db_table = 'core"."totp_device'
        verbose_name = "totp device"
        verbose_name_plural = "totp devices"

    def __str__(self) -> str:
        return f"TotpDevice(user={self.user_id}, confirmed={self.confirmed_at is not None})"


class TotpRecoveryCode(BaseModel):
    """A single-use recovery code for a user's TOTP device."""

    device = models.ForeignKey(
        "TotpDevice",
        on_delete=models.CASCADE,
        db_column="device_id",
        related_name="recovery_codes",
    )
    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="totp_recovery_codes",
    )
    code_hash = models.CharField(
        max_length=64,
        unique=True,
        db_column="code_hash",
        help_text="sha256 hex of the single-use code (never the raw code)",
    )
    used_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="used_at",
        help_text="the single-use stamp (a consumed code never replays)",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
        help_text="died with the device (the deactivation kills the set)",
    )

    class Meta:
        managed = False
        db_table = 'core"."totp_recovery_code'
        verbose_name = "totp recovery code"
        verbose_name_plural = "totp recovery codes"

    def __str__(self) -> str:
        return f"TotpRecoveryCode(user={self.user_id}, used={self.used_at is not None})"
