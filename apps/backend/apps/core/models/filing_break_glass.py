"""FilingBreakGlass model for LedgerSG.

Maps to core.filing_break_glass — the P241/M07-deeper sole-filer
break-glass record (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09, the
four independent audit reports' filing-governance finding: "require an
explicit time-limited sole-filer break-glass record with expiry and
independent review").

The lifecycle contract (docs/REMEDIATION_PLAN_2026-12-17_P241.md,
ADR-P241):

- one row per emergency grant — ACTIVE is the TIME-LIMITED grant
  (``expires_at`` — the settings key's window, default 7 days:
  deliberately shorter than every 14-day grace in the repo; an
  emergency grant, never a standing policy); EXPIRED is the lazy
  org-scoped sweep at the position read and the filing gate; REVOKED
  is the operator's terminal cancellation. The review
  (``reviewed_by`` + ``reviewed_at`` + ``review_note``) is METADATA on
  the record, never a status — the independent review never mutates
  the grant (use-first-review-after; the org has no second reviewer
  BY CONSTRUCTION, the operator shell is the review channel);
- the carve-out is the sole-filer shape ALONE: the P154/P208 gate's
  strict-knob refusal (reviewer == filer) passes ONLY when the org's
  filing-capable census < 2 and an ACTIVE record stands — and the
  filing emits FILING_BREAK_GLASS_USED (critical) naming the record;
  the count gate and every MFA refusal are NEVER break-glass-able;
- the lazy expiry rides the ORG-SCOPED SECURITY DEFINER sweeper
  (``core.expire_stale_filing_break_glass`` — the P144 read-only
  doctrine: the GET position read cannot carry a direct UPDATE, while
  the SELECT-of-function form passes; org-parameterized, narrower
  than the P240 global sweep).

The table carries the §17b THREE-policy RLS set (SELECT/INSERT/
UPDATE — NO DELETE: absence is the immutable-evidence backstop) and
the P133-class audit trigger. The model maps on ``models.Model``
(the P239/P240 evidence-row precedent — managed=False, the SQL-First
schema is the single source of truth).
"""

import uuid

from django.db import models


class FilingBreakGlass(models.Model):
    """One sole-filer break-glass emergency grant's lifecycle row —
    immutable evidence of the explicit act, its window, its use, and
    its independent review."""

    STATUSES = [
        ("ACTIVE", "Active grant"),
        ("EXPIRED", "Expired grant"),
        ("REVOKED", "Revoked grant"),
    ]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        # P325/L-4: the break-glass audit trail is STATUTORY-RETENTION
        # (the DDL rung v1.2.106 moves core.filing_break_glass's org FK
        # to RESTRICT; the ORM mirror keeps the collector honest). PROTECT.
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="filing_break_glass_records",
    )
    reason = models.CharField(
        db_column="reason",
        editable=False,
        max_length=500,
        help_text=(
            "the justification, required — the deliberate act's own "
            "words (the record is never a silent default)"
        ),
    )
    status = models.CharField(
        db_column="status",
        editable=False,
        max_length=12,
        choices=STATUSES,
        default="ACTIVE",
        help_text=(
            "ACTIVE is the time-limited grant (the lazy sweep flips it "
            "to EXPIRED past expires_at); REVOKED is the operator's "
            "terminal cancellation; EXPIRED is terminal evidence"
        ),
    )
    created_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="created_by",
        editable=False,
        related_name="filing_break_glass_created",
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        editable=False,
        help_text="the emergency grant's window end (now + the window key)",
    )
    reviewed_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="reviewed_by",
        editable=False,
        related_name="filing_break_glass_reviewed",
    )
    reviewed_at = models.DateTimeField(
        db_column="reviewed_at", editable=False, null=True, blank=True
    )
    review_note = models.CharField(
        db_column="review_note",
        editable=False,
        max_length=500,
        null=True,
        blank=True,
        help_text=(
            "the independent reviewer's note (the operator review "
            "stamps reviewed_by/reviewed_at beside it — the review "
            "never mutates the grant)"
        ),
    )
    revoked_at = models.DateTimeField(
        db_column="revoked_at", editable=False, null=True, blank=True
    )
    created_at = models.DateTimeField(
        db_column="created_at", editable=False, auto_now_add=True
    )
    updated_at = models.DateTimeField(
        db_column="updated_at", editable=False, auto_now=True
    )

    class Meta:
        managed = False
        db_table = 'core"."filing_break_glass'
        indexes = [
            models.Index(
                fields=["org", "status"],
                name="idx_filing_break_glass_org",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"FilingBreakGlass(org={self.org_id}, "
            f"status={self.status})"
        )
