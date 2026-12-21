"""
RetainedAsset model for LedgerSG.

Maps to gst.retained_asset — the F8's retained-asset schedule
(P189 / audit 2's M-08: "F8 retained-asset GST is a disclosure, not
a complete filing workflow … No reviewed model captures
retained-asset open market value, historical input tax or
going-concern exceptions. IRAS requires applicable retained assets
and certain pre-cancellation supplies in Box 1/6.")

The schedule contract (docs/REMEDIATION_PLAN_2026-12-11_P189.md §1):

- one row per retained business asset on the final return: the open
  market value, the ``input_tax_claimed`` boolean (the audit's
  "historical input tax"), the ``going_concern_transfer`` flag, and
  the P195 ``acquired_as_going_concern`` fact (the incoming class);
- the $10,000 test scopes to the CLAIMED-OR-ACQUIRED class (IRAS
  "Cancelling GST Registration", re-fetched P195: "assets on which
  input tax has been claimed; and any assets which were obtained by
  you as part of the business assets transferred to you as a going
  concern") — the service sums ``open_market_value`` WHERE
  ``input_tax_claimed OR acquired_as_going_concern`` and
  cross-checks the operator's declared total against that conjunct
  sum;
- the DDL's UNIQUE(return_id, description) is the typed-duplicate
  backstop — the service surfaces it as the ValidationError with
  both descriptions in the message;
- P238 / ADR-P238 retires the P111 disclosure freeze ("the platform
  never computes the output tax on the schedule") for the QUALIFYING
  class alone: at the ``generate_f5`` compute seam, an F8 whose
  claimed-or-acquired conjunct sum EXCEEDS S$10,000 (neither the
  going-concern exception nor the explicit-none declaration standing)
  derives the deemed supply into the statutory boxes itself — Box 1
  += the qualifying OMV, Box 6 += the cents-quantized 9% output tax
  (the plan: docs/REMEDIATION_PLAN_2026-12-17_P238.md). The
  non-qualifying rows (never claimed, never acquired) and the
  operator's own figures never compute; the operator's Box 1/6
  override surface with its evidence trail stays (over-statement
  files — the P237 file-time gate is the override path's backstop).

The table carries the §17b four-policy RLS set and the P133-class
audit trigger (the statutory-declaration artifact class: the
schedule's lifecycle lands the immutable trail). The model maps on
``models.Model`` (the P186 ReminderDelivery precedent: an evidence
row, not a tenant CRUD entity).
"""

import uuid

from django.db import models


class RetainedAsset(models.Model):
    """One retained business asset on an F8 final return — the
    operator's own inventory row, never a computed figure."""

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        # P282 (the ORM RESTRICT mirror)
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="retained_assets",
    )
    return_obj = models.ForeignKey(
        "GSTReturn",
        # P282 (the ORM RESTRICT mirror)
        on_delete=models.PROTECT,
        db_column="return_id",
        editable=False,
        related_name="retained_assets",
    )
    description = models.CharField(
        db_column="description",
        editable=False,
        max_length=200,
        help_text="the asset's own name on the schedule (the typed-duplicate key member)",
    )
    open_market_value = models.DecimalField(
        db_column="open_market_value",
        editable=False,
        max_digits=19,
        decimal_places=4,
        help_text=(
            "the asset's open market value on the last day of "
            "registration (the operator's own figure — the platform "
            "never invents it)"
        ),
    )
    input_tax_claimed = models.BooleanField(
        db_column="input_tax_claimed",
        editable=False,
        help_text=(
            "TRUE when input tax on the asset was claimed (or deemed "
            "claimed — the MES/A3PL representation rides this flag). "
            "P195/H-06: this class JOINS acquired_as_going_concern in "
            "the $10,000 open-market-value test (the conjunct class)"
        ),
    )
    going_concern_transfer = models.BooleanField(
        db_column="going_concern_transfer",
        editable=False,
        default=False,
        help_text=(
            "TRUE when the asset left with the whole-business "
            "going-concern transfer to a GST-registered person — the "
            "exception class; the exception declaration requires "
            "every schedule row flagged"
        ),
    )
    acquired_as_going_concern = models.BooleanField(
        db_column="acquired_as_going_concern",
        editable=False,
        default=False,
        help_text=(
            "P195 (report 2's H-06): TRUE when the asset was obtained "
            "as part of the business assets transferred to the "
            "registrant as a going concern from a GST-registered "
            "person — the INCOMING class that JOINS input_tax_claimed "
            "in the $10,000 open-market-value test (distinct from the "
            "outgoing going_concern_transfer exception flag)"
        ),
    )
    source_document_ref = models.CharField(
        db_column="source_document_ref",
        editable=False,
        max_length=120,
        default="",
        blank=True,
        help_text="the operator's own source reference (a purchase invoice or asset-register line)",
    )
    created_at = models.DateTimeField(
        db_column="created_at", editable=False, auto_now_add=True
    )
    updated_at = models.DateTimeField(
        db_column="updated_at", editable=False, auto_now=True
    )

    class Meta:
        managed = False
        db_table = 'gst"."retained_asset'
        # The DDL's own UNIQUE(return_id, description) — mirrored
        # here so the ORM's IntegrityError surfaces the same
        # duplicate the DDL arbitrates (the service's typed refusal
        # is the seam; the constraint is the backstop).
        constraints = [
            models.UniqueConstraint(
                fields=["return_obj", "description"],
                name="uq_retained_asset_description",
            )
        ]

    def __str__(self) -> str:
        return (
            f"RetainedAsset(return={self.return_obj_id}, "
            f"{self.description}, OMV={self.open_market_value}, "
            f"input_tax_claimed={self.input_tax_claimed}, "
            f"acquired_as_going_concern={self.acquired_as_going_concern})"
        )
