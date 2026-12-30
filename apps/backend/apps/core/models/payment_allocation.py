"""
PaymentAllocation model for LedgerSG.

Maps to banking.payment_allocation table.
"""

from django.db import models

from common.models import TenantModel


class PaymentAllocation(TenantModel):
    """Maps payments to invoices (supports partial payments)."""

    # P330/E2 (the 2026-12-29 audit reports' L-02): the ORM RESTRICT

    # mirror — banking.payment_allocation's DDL org-FK refuses the

    # delete (NO ACTION) while the inherited TenantModel FK kept

    # CASCADE. The P324 Payment convention governs: PROTECT.

    org = models.ForeignKey(

        "Organisation",

        on_delete=models.PROTECT,

        db_column="org_id",

        editable=False,

        # P331/C1: the INHERITED TenantModel name (%(class)s_set →
        # paymentallocation_set) — the P330 explicit snake_case name was
        # a silent reverse-relation rename (the journal_line/invoice_line
        # siblings kept the inherited name).
        related_name="paymentallocation_set",

    )

    payment = models.ForeignKey("Payment", on_delete=models.CASCADE, db_column="payment_id")
    document = models.ForeignKey(
        "InvoiceDocument", on_delete=models.RESTRICT, db_column="document_id"
    )
    allocated_amount = models.DecimalField(
        max_digits=19, decimal_places=4, db_column="allocated_amount"
    )
    base_allocated_amount = models.DecimalField(
        max_digits=19, decimal_places=4, db_column="base_allocated_amount"
    )

    class Meta:
        managed = False
        db_table = 'banking"."payment_allocation'
        unique_together = [["payment", "document"]]
