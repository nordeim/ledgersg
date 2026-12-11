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
  "historical input tax"), and the ``going_concern_transfer`` flag;
- the $10,000 test scopes to the CLAIMED class only (IRAS
  "Cancelling GST Registration": output tax is due on retained
  assets "where input tax was claimed") — the service sums
  ``open_market_value`` WHERE ``input_tax_claimed`` and
  cross-checks the operator's declared total against it;
- the DDL's UNIQUE(return_id, description) is the typed-duplicate
  backstop — the service surfaces it as the ValidationError with
  both descriptions in the message;
- the platform never computes the output tax on the schedule (the
  P111 disclosure doctrine): the supply is a document the operator
  issues via the existing Box 1/6 override surface with the
  existing evidence trail.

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
        on_delete=models.CASCADE,
        db_column="org_id",
        editable=False,
        related_name="retained_assets",
    )
    return_obj = models.ForeignKey(
        "GSTReturn",
        on_delete=models.CASCADE,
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
            "claimed) — only this class counts toward the $10,000 "
            "open-market-value test"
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
            f"input_tax_claimed={self.input_tax_claimed})"
        )
