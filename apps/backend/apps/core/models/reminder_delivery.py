"""
ReminderDelivery model for LedgerSG.

Maps to gst.reminder_delivery — the filing-reminder delivery outbox
(P186 / audit 2's M-05: "Reminder retries are not idempotent … there
is no durable delivery record. A later-org failure and retry repeats
earlier successful sends.")

The outbox contract (docs/REMEDIATION_PLAN_2026-12-11_P186.md §1):

- the row IS the delivery evidence: claim-first (the INSERT …
  ON CONFLICT DO NOTHING the service rides), send, then stamp
  ``sent_at``; the DDL's UNIQUE(return_id, milestone_day,
  recipient_email) is the audit's own dedup triple — the
  concurrent-worker arbiter and the retry idempotence in ONE
  constraint;
- ``claim_expires_at`` is the 15-minute crashed-worker lease: an
  expired UNSTAMPED claim is re-claimable (the half-sent ceremony
  is retried); a stamped row is NEVER re-claimable (the evidence
  is final);
- the milestone key is the SET MEMBER (14 / 3 / -1 — the
  ``REMINDER_MILESTONE_DAYS`` frozenset), never the calendar date:
  a re-run on ANY day dedupes the same milestone.

The table carries the §17b four-policy RLS set, the P133-class audit
trigger (the delivery rows land the immutable trail) and the
REMINDER_SENT vocabulary word (the P152 DNC precedent). The model
maps directly on ``models.Model`` (the snapshot's own precedent: an
evidence row, not a tenant CRUD entity — no soft-delete, no
``org``-anchored manager beyond the RLS the DLS GUC already holds).
"""

import uuid

from django.db import models


class ReminderDelivery(models.Model):
    """One durable delivery record for one (return, milestone,
    recipient) triple — the outbox row the daily filing-due sweep
    claims before sending and stamps after."""

    MILESTONE_DAYS = [
        (14, "D-14 (the fortnight warning)"),
        (3, "D-3 (the final warning)"),
        (-1, "D-1-overdue (the first overdue day)"),
    ]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    return_obj = models.ForeignKey(
        "GSTReturn",
        on_delete=models.CASCADE,
        db_column="return_id",
        editable=False,
        related_name="reminder_deliveries",
    )
    org = models.ForeignKey(
        "Organisation",
        # P325/L-4: the statutory reminder delivery log is STATUTORY-
        # RETENTION (the DDL rung v1.2.106 moves gst.reminder_delivery's
        # org FK to RESTRICT; the ORM mirror keeps the collector from
        # deleting the notification evidence). PROTECT.
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="reminder_deliveries",
    )
    milestone_day = models.SmallIntegerField(
        db_column="milestone_day",
        choices=MILESTONE_DAYS,
        editable=False,
        help_text=(
            "the SET MEMBER (14 / 3 / -1 — the REMINDER_MILESTONE_DAYS "
            "frozenset), never the calendar date: the dedup key is the "
            "milestone itself"
        ),
    )
    recipient_email = models.EmailField(
        db_column="recipient_email",
        editable=False,
        max_length=254,
        help_text="the filing-capable member's work address (the audit's own dedup triple member)",
    )
    claimed_at = models.DateTimeField(
        db_column="claimed_at",
        editable=False,
        help_text="the claim's own stamp (the INSERT's committed clock)",
    )
    claim_expires_at = models.DateTimeField(
        db_column="claim_expires_at",
        editable=False,
        help_text=(
            "the 15-minute crashed-worker lease: an expired UNSTAMPED "
            "claim is re-claimable; a stamped row is NEVER re-claimable"
        ),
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
        db_table = 'gst"."reminder_delivery'
        # The DDL's own UNIQUE(return_id, milestone_day,
        # recipient_email) — mirrored here so the ORM's IntegrityError
        # surfaces the same race the DDL arbitrates (the P186 test's
        # own live-refusal row).
        constraints = [
            models.UniqueConstraint(
                fields=["return_obj", "milestone_day", "recipient_email"],
                name="uq_reminder_delivery_triple",
            )
        ]

    def __str__(self) -> str:
        stamp = self.sent_at.isoformat() if self.sent_at else "unclaimed"
        return (
            f"ReminderDelivery(return={self.return_obj_id}, "
            f"milestone={self.milestone_day}, "
            f"recipient={self.recipient_email}, {stamp})"
        )
