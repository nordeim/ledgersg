"""
JournalEntry model for LedgerSG.

Maps to journal.entry table.

NOTE: This table does NOT have updated_at column (immutable table).
"""

from uuid import uuid4

from django.db import models


class JournalEntry(models.Model):
    """Journal entry header model (immutable - no updates allowed)."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False,
        db_column="id",
    )
    # P318/B (the 2026-12-27 audit reports 1/2/4's H-04, report 3's
    # H-05): the DDL carries ON DELETE RESTRICT on journal.entry's org
    # FK; the mirror's CASCADE let Django's collector reach the LINES
    # (the immutable-ledger trigger fired RaiseException mid-delete
    # — the deletion never cleanly refused). The P282 convention
    # (the "ORM RESTRICT mirror") governs: PROTECT.
    org = models.ForeignKey(
        "Organisation", on_delete=models.PROTECT, db_column="org_id"
    )
    entry_number = models.BigIntegerField(db_column="entry_number")
    entry_date = models.DateField(db_column="entry_date")

    source_type = models.CharField(max_length=30, db_column="source_type")
    source_id = models.UUIDField(null=True, blank=True, db_column="source_id")

    reference = models.CharField(max_length=100, blank=True, db_column="reference")
    narration = models.TextField(db_column="narration")

    # P347 (12-31_2 M-05): the DDL declares a bare REFERENCES — NO ACTION
    # (database_schema.sql:1183/:1184 — the fiscal pair). The pre-P347
    # ORM-level CASCADE declared a deletion path the DDL never
    # sanctioned (a Django collector would plan journal-entry deletions
    # the schema's NO ACTION web refuses).
    fiscal_year = models.ForeignKey(
        "FiscalYear", on_delete=models.DO_NOTHING, db_column="fiscal_year_id"
    )
    fiscal_period = models.ForeignKey(
        "FiscalPeriod", on_delete=models.DO_NOTHING, db_column="fiscal_period_id"
    )

    is_reversed = models.BooleanField(default=False, db_column="is_reversed")
    reversed_by = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="reversed_by_id",
        related_name="reversal_of",
    )
    reversal_of_entry = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="reversal_of_id",
        related_name="reversal_entry",
    )

    posted_at = models.DateTimeField(db_column="posted_at")
    # P347 (12-31_2 M-05): the DDL declares a bare REFERENCES — NO ACTION
    # (database_schema.sql:1193) — the poster mirror: the trail survives
    # the user, exactly as the DDL refuses.
    posted_by = models.ForeignKey(
        "AppUser", on_delete=models.DO_NOTHING, db_column="posted_by"
    )

    created_at = models.DateTimeField(auto_now_add=True, db_column="created_at")

    class Meta:
        managed = False
        db_table = 'journal"."entry'
        unique_together = [["org", "entry_number"]]
