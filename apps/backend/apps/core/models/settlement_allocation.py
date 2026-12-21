"""
GSTSettlementAllocation model for LedgerSG.

Maps to gst.settlement_allocation — the P239/M05-deeper append-only
settlement-allocation ledger (LSG11-M08 / LSG13-M02 / LSG14-M05 /
LSG15-M06, the four independent audit reports' one-shot pay seam:
"Implement append-only settlement allocations with full/partial/
over/refund states, idempotency keys, liability/cash reconciliation,
and controlled corrections … kept separate from the statutory
amounts").

The ledger contract (docs/REMEDIATION_PLAN_2026-12-17_P239.md,
ADR-P239):

- one POSTED row per PAYMENT (money to IRAS) or REFUND (money from
  IRAS) against a return's FILED Box-8 liability — the signed sum
  reconciles to the cent from either side (partial → settled →
  overpaid, or refund-pending → refund-received);
- the idempotency UNIQUE (return_id, idempotency_key) is the
  duplicate-retry contract — a retried record answers the SAME row,
  never a second contribution (the DDL arbitrates; the service's
  idempotency-first read is the seam);
- ``status`` is POSTED or REVERSED: the REVERSED flip is the
  controlled correction's own mutation — a replacement row naming
  its target via ``reverses_allocation`` lands in the same
  transaction, the target's EVIDENCE is retained (immutable —
  DELETE never applies, figures never rewrite; the
  gst.enforce_allocation_append_only trigger is the DB-level
  backstop), its CONTRIBUTION drops to zero;
- SEPARATE from the statutory amounts: a ledger write never mutates
  gst.return's boxes or the P149 one-shot stamps (the /pay/ seam
  appends its own row with the deterministic key
  ``pay-seam:{return_id}`` so the two surfaces never diverge).

The table carries the §17b THREE-policy RLS set (SELECT/INSERT/
UPDATE — NO DELETE: absence is the append-only backstop beside the
trigger) and the P133-class audit trigger. The model maps on
``models.Model`` (the P186 ReminderDelivery / P189 RetainedAsset
precedent: an evidence row, not a tenant CRUD entity).
"""

import uuid

from django.db import models


class GSTSettlementAllocation(models.Model):
    """One append-only settlement allocation against a filed return's
    Box-8 liability — immutable evidence, a signed contribution."""

    TYPES = [("PAYMENT", "Payment to IRAS"), ("REFUND", "Refund from IRAS")]
    STATUSES = [("POSTED", "Posted"), ("REVERSED", "Reversed")]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        # P282 (the ORM RESTRICT mirror)
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="settlement_allocations",
    )
    gst_return = models.ForeignKey(
        "GSTReturn",
        # P282 (the ORM RESTRICT mirror)
        on_delete=models.PROTECT,
        db_column="return_id",
        editable=False,
        related_name="settlement_allocations",
    )
    idempotency_key = models.CharField(
        db_column="idempotency_key",
        editable=False,
        max_length=120,
        help_text=(
            "the caller-supplied retry key — UNIQUE per return; the "
            "pay seam writes its own deterministic pay-seam:{return_id} "
            "key so the one-shot stamps and the ledger never diverge"
        ),
    )
    allocation_type = models.CharField(
        db_column="allocation_type",
        editable=False,
        max_length=12,
        choices=TYPES,
        help_text="the money direction (the amount itself is always positive)",
    )
    amount = models.DecimalField(
        db_column="amount",
        editable=False,
        max_digits=19,
        decimal_places=4,
        help_text=(
            "the allocated figure — STRICTLY positive (the TYPE "
            "carries the direction, never the sign)"
        ),
    )
    payment_date = models.DateField(
        db_column="payment_date",
        editable=False,
        help_text="the declared settlement date — the same evidence clock the pay seam stamps",
    )
    payment_reference = models.CharField(
        db_column="payment_reference",
        editable=False,
        max_length=100,
        help_text="the operator's bank evidence reference",
    )
    status = models.CharField(
        db_column="status",
        editable=False,
        max_length=10,
        choices=STATUSES,
        default="POSTED",
        help_text=(
            "POSTED contributes to the reconciliation; REVERSED (the "
            "controlled-correction flip, the sole legal UPDATE) "
            "contributes zero but retains its evidence — REVERSED is "
            "terminal, DELETE never applies"
        ),
    )
    reverses_allocation = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.DO_NOTHING,
        db_column="reverses_allocation_id",
        editable=False,
        related_name="replacement_rows",
        help_text=(
            "the controlled-correction link — the mistaken POSTED row "
            "on the SAME return this replacement supersedes (it flips "
            "to REVERSED in the same transaction)"
        ),
    )
    # P243 (v1.2.82): the idempotency PAYLOAD FINGERPRINT — sha256 of
    # the canonicalised mutable request fields (allocation_type,
    # amount, payment_date, payment_reference, reverses_allocation_id).
    # An identical replay answers the original row; a CHANGED payload
    # answers the typed 400 idempotency_payload_mismatch (ValidationError →
# HTTP 400, the P252 prose alignment; the five
    # 2026-12-18 audit reports' M04 rows — report _18_3's E31
    # live-verified the stale-row replay). Pre-rung rows carry NULL
    # and answer unchanged (the fingerprint compares only when both
    # sides carry one — the honest back-compat).
    request_hash = models.CharField(
        db_column="request_hash",
        editable=False,
        max_length=64,
        null=True,
        blank=True,
        help_text=(
            "the canonical sha256 of the mutable request fields — the "
            "idempotency payload fingerprint (P243)"
        ),
    )
    # P245 (the audit reports' LSG16-M03/M03/LSG18-M03 cash half):
    # the linked-evidence family — the org-scoped cash object that
    # proves money moved for THIS allocation. The at-most-one CHECK
    # (chk_settlement_cash_one_evidence) + the three partial uniques
    # enforce the single-evidence discipline and the
    # duplicate-cash-reuse refusal. The DECLARED_SETTLED vs
    # CASH_RECONCILED split rides the position read.
    linked_payment = models.ForeignKey(
        "Payment",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        db_column="linked_payment_id",
        related_name="settlement_allocations",
        help_text=(
            "the banking.payment cash evidence (P245) — the DB proof "
            "money moved"
        ),
    )
    linked_bank_transaction = models.ForeignKey(
        "BankTransaction",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        db_column="linked_bank_transaction_id",
        related_name="settlement_allocations",
        help_text="the imported bank_transaction cash evidence (P245)",
    )
    linked_journal_entry = models.ForeignKey(
        "JournalEntry",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        db_column="linked_journal_entry_id",
        related_name="settlement_allocations",
        help_text="the explicit journal.entry GL evidence (P245)",
    )
    linked_at = models.DateTimeField(
        db_column="linked_at",
        null=True,
        blank=True,
        editable=False,
        help_text="when the cash evidence was linked (P245)",
    )
    linked_by = models.CharField(
        db_column="linked_by",
        max_length=100,
        null=True,
        blank=True,
        help_text="the link's provenance label (P245)",
    )
    recorded_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="recorded_by",
        editable=False,
        related_name="recorded_settlement_allocations",
    )
    recorded_at = models.DateTimeField(
        db_column="recorded_at", editable=False, auto_now_add=True
    )
    created_at = models.DateTimeField(
        db_column="created_at", editable=False, auto_now_add=True
    )
    updated_at = models.DateTimeField(
        db_column="updated_at", editable=False, auto_now=True
    )

    class Meta:
        managed = False
        db_table = 'gst"."settlement_allocation'
        # The DDL's own UNIQUE(return_id, idempotency_key) — mirrored
        # here so the ORM's IntegrityError surfaces the same duplicate
        # the DDL arbitrates (the service's idempotent-retry read is
        # the seam; the constraint is the backstop).
        constraints = [
            models.UniqueConstraint(
                fields=["gst_return", "idempotency_key"],
                name="uq_settlement_allocation_idempotency",
            )
        ]

    def __str__(self) -> str:
        return (
            f"GSTSettlementAllocation(return={self.gst_return_id}, "
            f"{self.allocation_type} S${self.amount}, "
            f"status={self.status}, key={self.idempotency_key})"
        )
