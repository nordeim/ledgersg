"""
EmailOutbox model for LedgerSG.

Maps to core.email_outbox — the generic TRANSPORT outbox (P197, the
standing register's own "generic-email-outbox dispatcher" row,
executed with the verified-email gates wave).

The outbox contract (docs/REMEDIATION_PLAN_2026-12-12_P197.md §1):

- one durable row per outbound email — the kind vocabulary the six
  send sites speak (the P101 verification email, the password reset,
  the P89 invitation, the breach alert, the P186 filing reminder,
  the invoice PDF email). Before this rung those sites called
  ``EmailMessage(...).send()`` with NO delivery record: a failed
  send was lost silently. gst.reminder_delivery (P186) stays the
  filing-reminder BUSINESS evidence (the dedup triple); this row is
  the SEND lifecycle itself;
- the claim/lease doctrine generalized from P186: claim-first (the
  dispatcher's ``FOR UPDATE SKIP LOCKED`` arbiter), the 15-minute
  crashed-worker lease (``claim_expires_at``), a stamped row is
  NEVER re-claimed (the evidence is final), the bounded retry
  (``attempts`` + ``last_error``) with the terminal FAILED;
- org_id NULL is the HONEST pre-org shape (a verification email to a
  user with no organisation yet — the P132/M-01 name-guarded NULL,
  never a wrong UUID); the org-scoped kinds (INVITATION, FILING_
  REMINDER, INVOICE) carry their org. The RLS policies carry the
  §17b org window with the P101b auth-namespace OR-arm;
- the P133-class audit trigger lands the queue/claim/stamp lifecycle
  on the immutable trail. NO new vocabulary word — the trigger's own
  CREATE/UPDATE/DELETE rows are the delivery evidence.

The model maps directly on ``models.Model`` (the ReminderDelivery
precedent: an evidence row, not a tenant CRUD entity — ``managed
=False``, the schema's §13 rung ladder owns the DDL).
"""

import uuid

from django.db import models


class EmailOutbox(models.Model):
    """One durable transport row for one outbound email — the PENDING →
    claim/lease → SENT lifecycle the dispatcher drives."""

    KIND_VERIFICATION_EMAIL = "VERIFICATION_EMAIL"
    KIND_PASSWORD_RESET = "PASSWORD_RESET"  # noqa: S105 — the kind vocabulary, not a secret
    KIND_INVITATION = "INVITATION"
    KIND_BREACH_ALERT = "BREACH_ALERT"
    KIND_FILING_REMINDER = "FILING_REMINDER"
    KIND_INVOICE = "INVOICE"
    # P211 (F-09, the out-of-band security notifications): the three
    # kinds the security-notification seam speaks — the TOTP/passkey
    # device lock, the disarm, the single-use recovery-code consume.
    KIND_MFA_DEVICE_LOCKED = "MFA_DEVICE_LOCKED"
    KIND_MFA_DISABLED = "MFA_DISABLED"
    KIND_RECOVERY_CODE_USED = "RECOVERY_CODE_USED"
    # P336/A6 (the 2026-12-31_1 report's MFA-05): the factor-ADDED notices
    # — a confirmed authenticator and a planted passkey. The v1.2.109
    # rung widened the kind CHECK with both words; this wave lands the
    # Python half (the registry rows + the seam + the call sites).
    KIND_MFA_ENABLED = "MFA_ENABLED"
    KIND_MFA_PASSKEY_ADDED = "MFA_PASSKEY_ADDED"

    KINDS = [
        (KIND_VERIFICATION_EMAIL, "The email-verification link (P101)"),
        (KIND_PASSWORD_RESET, "The password-reset link (P101)"),
        (KIND_INVITATION, "The membership invitation (P89)"),
        (KIND_BREACH_ALERT, "The breach-alert warning (P137)"),
        (KIND_FILING_REMINDER, "The filing-due reminder (P186)"),
        (KIND_INVOICE, "The invoice/credit-note PDF email"),
        (KIND_MFA_DEVICE_LOCKED, "The device-lock notice (P211/F-09)"),
        (KIND_MFA_DISABLED, "The MFA-disable notice (P211/F-09)"),
        (KIND_RECOVERY_CODE_USED, "The recovery-code-use notice (P211/F-09)"),
        (KIND_MFA_ENABLED, "The MFA-enable notice (P336/MFA-05)"),
        (KIND_MFA_PASSKEY_ADDED, "The passkey-added notice (P336/MFA-05)"),
    ]

    STATUS_PENDING = "PENDING"
    STATUS_SENT = "SENT"
    STATUS_FAILED = "FAILED"

    STATUSES = [
        (STATUS_PENDING, "Queued — awaiting claim + send"),
        (STATUS_SENT, "Delivered — the sent_at stamp is final"),
        (STATUS_FAILED, "Terminal — the bounded retry is exhausted"),
    ]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="org_id",
        editable=False,
        related_name="email_outbox_rows",
        help_text=(
            "the org-scoped kinds carry their org (invitation, filing "
            "reminder, invoice); NULL is the honest pre-org shape for the "
            "auth kinds (verification, reset, breach alert)"
        ),
    )
    user = models.ForeignKey(
        "AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="user_id",
        editable=False,
        related_name="email_outbox_rows",
        help_text="the recipient's user row when the address maps to one",
    )
    kind = models.CharField(
        db_column="kind",
        max_length=30,
        choices=KINDS,
        editable=False,
        help_text="the sending site's own vocabulary (six kinds today)",
    )
    recipient_email = models.EmailField(
        db_column="recipient_email",
        editable=False,
        max_length=254,
        help_text="the delivery address (the audit lookups key on it)",
    )
    subject = models.CharField(
        db_column="subject", editable=False, max_length=255
    )
    body = models.TextField(
        db_column="body",
        editable=False,
        help_text="the rendered body as delivered (the transport record)",
    )
    status = models.CharField(
        db_column="status",
        max_length=10,
        choices=STATUSES,
        default=STATUS_PENDING,
        editable=False,
        help_text="PENDING → SENT (the stamp) or FAILED (the bounded retry exhausted)",
    )
    claimed_at = models.DateTimeField(
        db_column="claimed_at",
        null=True,
        blank=True,
        editable=False,
        help_text="the dispatcher's claim stamp",
    )
    claim_expires_at = models.DateTimeField(
        db_column="claim_expires_at",
        null=True,
        blank=True,
        editable=False,
        help_text=(
            "the 15-minute crashed-worker lease: an expired unstamped "
            "claim is re-claimable; a stamped row is NEVER re-claimable"
        ),
    )
    attempts = models.SmallIntegerField(
        db_column="attempts",
        default=0,
        editable=False,
        help_text="the bounded retry counter (the cap is the dispatcher's constant)",
    )
    last_error = models.TextField(
        db_column="last_error",
        null=True,
        blank=True,
        editable=False,
        help_text="the most recent send failure's message (the retry diagnostics)",
    )
    sent_at = models.DateTimeField(
        db_column="sent_at",
        null=True,
        blank=True,
        editable=False,
        help_text="the delivery evidence stamp (NULL until the send succeeds)",
    )
    created_at = models.DateTimeField(
        db_column="created_at", editable=False, auto_now_add=True
    )
    updated_at = models.DateTimeField(
        db_column="updated_at", editable=False, auto_now=True
    )

    class Meta:
        managed = False
        db_table = 'core"."email_outbox'
        indexes = [
            models.Index(
                fields=["status", "claim_expires_at"],
                name="ix_email_outbox_dispatch",
                condition=models.Q(sent_at__isnull=True),
            ),
            models.Index(
                fields=["recipient_email", "created_at"],
                name="ix_email_outbox_recipient",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"EmailOutbox(kind={self.kind}, "
            f"recipient={self.recipient_email}, {self.status})"
        )
