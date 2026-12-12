"""P139 (audit 2's H-02, the third leg) — the WebAuthn/passkey models.

The credential row (the P133 token-artifact class): the COSE public
key (``base64url`` — PUBLIC by design, never sealed; the envelope
doctrine protects SECRETS, and a public key is not one), the
``sign_count`` monotonic counter (the clone-detection doctrine — a
non-increasing counter at the verifier is the typed clone refusal),
the ``transports`` advisory list, and the revoke residue (no DELETE —
the removal stamps ``revoked_at``).

The challenge row: the Fernet-SEALED server challenge (the same
``mfa_crypto`` envelope as the TOTP secret — the challenge IS a
secret until its ceremony consumes it), the ``kind`` gate
(``registration`` / ``login`` / ``step_up``), the single-use
``consumed_at`` stamp, and the 120s TTL (the domain-rule constant in
the service — a fresh begin supersedes the predecessor of its kind).

Maps to core.webauthn_credential / core.webauthn_challenge
(database_schema.sql §P139, v1.2.33 — the SQL-First contract;
``managed = False`` mirrors the schema).
"""

from django.db import models

from common.models import BaseModel


class WebauthnCredential(BaseModel):
    """A user's WebAuthn credential (one row per browser credential;
    many per user — the multi-device doctrine)."""

    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="webauthn_credentials",
    )
    credential_id = models.TextField(
        db_column="credential_id",
        help_text="the base64url credential id (the browser's handle)",
    )
    public_key = models.TextField(
        db_column="public_key",
        help_text="the COSE key, base64url — public by design, never sealed",
    )
    sign_count = models.BigIntegerField(
        default=0,
        db_column="sign_count",
        help_text="the monotonic counter (a non-increasing value is the clone refusal)",
    )
    transports = models.TextField(
        null=True,
        blank=True,
        db_column="transports",
        help_text="the comma list of the credential's transports (advisory)",
    )
    last_used_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="last_used_at",
        help_text="the last successful assertion",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="revoked_at",
        help_text="the removal stamp (the residue doctrine — no DELETE)",
    )
    # P198 (the M-2 twin, schema rung v1.2.57 ADD COLUMN ONLY): the
    # passkey arm's probe ladder — the three v1.2.54 totp_device
    # columns mirrored verbatim. The no-ceremony webauthn_required
    # probe charges the user's WHOLE live credential set; the
    # escalating window keys on the cumulative lock_count; a
    # successful assertion resets the whole live set's ladder.
    failed_attempts = models.IntegerField(
        default=0,
        db_column="failed_attempts",
        help_text="the no-ceremony probe counter (the F() set-wide charge)",
    )
    locked_until = models.DateTimeField(
        null=True,
        blank=True,
        db_column="locked_until",
        help_text="the ladder window boundary (the finish refuses a locked credential)",
    )
    lock_count = models.IntegerField(
        default=0,
        db_column="lock_count",
        help_text="the cumulative lock count — the escalating ladder's key",
    )

    class Meta:
        managed = False
        db_table = 'core"."webauthn_credential'
        verbose_name = "webauthn credential"
        verbose_name_plural = "webauthn credentials"

    def __str__(self) -> str:
        return f"WebauthnCredential(user={self.user_id}, revoked={self.revoked_at is not None})"


class WebauthnChallenge(BaseModel):
    """A single-use WebAuthn ceremony challenge (the sealed server
    secret; one live row per user per kind — a fresh begin supersedes
    the predecessor)."""

    user = models.ForeignKey(
        "AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="webauthn_challenges",
    )
    challenge = models.TextField(
        db_column="challenge",
        help_text="the Fernet envelope (enc:<token>) — the server challenge is a secret",
    )
    kind = models.TextField(
        db_column="kind",
        help_text="registration / login / step_up — the finishing ceremony's branch",
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        help_text="the TTL boundary (120s — the domain-rule constant)",
    )
    consumed_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="consumed_at",
        help_text="the single-use stamp (a finished ceremony consumes its row)",
    )

    class Meta:
        managed = False
        db_table = 'core"."webauthn_challenge'
        verbose_name = "webauthn challenge"
        verbose_name_plural = "webauthn challenges"

    def __str__(self) -> str:
        return f"WebauthnChallenge(user={self.user_id}, kind={self.kind})"
