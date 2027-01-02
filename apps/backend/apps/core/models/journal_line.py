"""
JournalLine model for LedgerSG.

Maps to journal.line table.

NOTE: This table does NOT have updated_at column (immutable table).
"""

from uuid import uuid4

from django.db import models


class JournalLine(models.Model):
    """Individual debit/credit line within a journal entry."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False,
        db_column="id",
    )
    entry = models.ForeignKey(
        "JournalEntry", on_delete=models.CASCADE, db_column="entry_id", related_name="lines"
    )
    # P330/E2 (the 2026-12-29 audit reports' L-02): the ORM RESTRICT
    # mirror — journal.line's DDL org-FK refuses the delete (NO ACTION)
    # while this FK kept CASCADE, so the collector would have deleted
    # the statutory lines before the DB restriction fired. The P282/
    # P318/P324 convention governs: PROTECT.
    org = models.ForeignKey("Organisation", on_delete=models.PROTECT, db_column="org_id")
    line_number = models.SmallIntegerField(db_column="line_number")
    # P347 (12-31_2 M-05): the DDL declares a bare REFERENCES — NO ACTION
    # (database_schema.sql:1223); the pre-P347 ORM-level CASCADE declared
    # a deletion path the DDL never sanctioned (a Django collector
    # would plan journal-line deletions the schema refuses).
    account = models.ForeignKey(
        "Account", on_delete=models.DO_NOTHING, db_column="account_id"
    )
    description = models.CharField(max_length=500, blank=True, db_column="description")

    debit = models.DecimalField(max_digits=19, decimal_places=4, default=0, db_column="debit")
    credit = models.DecimalField(max_digits=19, decimal_places=4, default=0, db_column="credit")

    tax_code = models.ForeignKey(
        "TaxCode", null=True, blank=True, on_delete=models.SET_NULL, db_column="tax_code_id"
    )
    tax_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="tax_amount"
    )

    currency = models.CharField(max_length=3, default="SGD", db_column="currency")
    exchange_rate = models.DecimalField(
        max_digits=12, decimal_places=6, default=1, db_column="exchange_rate"
    )

    base_debit = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="base_debit"
    )
    base_credit = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="base_credit"
    )

    created_at = models.DateTimeField(auto_now_add=True, db_column="created_at")

    class Meta:
        managed = False
        db_table = 'journal"."line'
        unique_together = [["entry", "line_number"]]
