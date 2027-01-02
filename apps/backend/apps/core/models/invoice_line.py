"""
InvoiceLine model for LedgerSG.

Maps to invoicing.document_line table.
"""

from decimal import ROUND_HALF_UP

from django.db import models

from common.models import BaseModel


class InvoiceLine(BaseModel):
    """Individual line items on an invoice."""

    document = models.ForeignKey(
        "InvoiceDocument", on_delete=models.CASCADE, db_column="document_id", related_name="lines"
    )
    # P330/E2 (the 2026-12-29 audit reports' L-02): the ORM RESTRICT
    # mirror — invoicing.document_line's DDL org-FK refuses the delete
    # (NO ACTION) while this FK kept CASCADE (the collector's
    # pre-restriction delete). The P282/P318/P324 convention: PROTECT.
    org = models.ForeignKey("Organisation", on_delete=models.PROTECT, db_column="org_id")
    line_number = models.SmallIntegerField(db_column="line_number")
    description = models.CharField(max_length=500, db_column="description")
    # P347 (12-31_2 M-05): the DDL declares a bare REFERENCES — NO ACTION
    # (database_schema.sql:1527); the pre-P347 ORM-level CASCADE declared
    # a deletion path the DDL never sanctioned — a Django collector
    # would plan document-line deletions the schema refuses.
    account = models.ForeignKey(
        "Account", on_delete=models.DO_NOTHING, db_column="account_id"
    )

    quantity = models.DecimalField(max_digits=19, decimal_places=4, default=1, db_column="quantity")
    unit_price = models.DecimalField(max_digits=19, decimal_places=4, db_column="unit_price")
    discount_pct = models.DecimalField(
        max_digits=5, decimal_places=2, default=0, db_column="discount_pct"
    )
    discount_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="discount_amount"
    )

    # P347 (12-31_2 M-05): the DDL declares a bare REFERENCES — NO ACTION
    # (database_schema.sql:1540) — the tax-code mirror of the account
    # comment above.
    tax_code = models.ForeignKey(
        "TaxCode", on_delete=models.DO_NOTHING, db_column="tax_code_id"
    )
    tax_rate = models.DecimalField(max_digits=5, decimal_places=4, db_column="tax_rate")
    is_tax_inclusive = models.BooleanField(default=False, db_column="is_tax_inclusive")

    line_amount = models.DecimalField(max_digits=19, decimal_places=4, db_column="line_amount")
    gst_amount = models.DecimalField(max_digits=19, decimal_places=4, db_column="gst_amount")
    total_amount = models.DecimalField(max_digits=19, decimal_places=4, db_column="total_amount")

    base_line_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="base_line_amount"
    )
    base_gst_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="base_gst_amount"
    )
    base_total_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="base_total_amount"
    )

    is_bcrs_deposit = models.BooleanField(default=False, db_column="is_bcrs_deposit")

    @property
    def tax_rate_pct(self) -> str:
        """P96/A16 — the per-line rate as a display percentage for the
        tax-invoice PDF (GST (General) Regulations Reg 11: a mixed-rate
        invoice must show WHICH supplies carry WHICH treatment).
        ``0.09`` renders ``9``; a zero-rated line renders ``0``."""
        from decimal import Decimal

        rate = self.tax_rate or Decimal("0")
        return str((rate * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    class Meta:
        managed = False
        db_table = 'invoicing"."document_line'
        unique_together = [["document", "line_number"]]
