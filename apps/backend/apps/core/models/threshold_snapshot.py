"""
ThresholdSnapshot model for LedgerSG.

Maps to gst.threshold_snapshot — the GST-registration turnover
monitor's monthly evidence row (P155 / audit 2's M-07).

The DDL (database_schema.sql:948) predates the service: the table
landed with the P124-P132 audit-coverage rungs (its own
trg_audit_threshold_snapshot trigger writes audit.event_log — the
snapshot is compliance evidence, its trail is statutory), but no
model/service/view ever existed. P155 wires the model; the census is
UNCHANGED at 39/129/34 (the table pre-exists — NO schema rung).

The table carries ``created_at`` ONLY (the snapshot is an evidence row,
never mutated in place beyond the same-day upsert the UNIQUE admits) —
so the model maps directly on ``models.Model`` (the AuditEventLog
precedent) rather than riding ``BaseModel``'s ``updated_at``.
"""

import uuid

from django.db import models


class ThresholdSnapshot(models.Model):
    """Monthly snapshot of the rolling 12-month taxable turnover
    against the IRAS S$1M compulsory-registration threshold.

    The alert vocabulary is the DDL's own CHECK constraint:
    NONE / WATCH / WARNING / CRITICAL — CRITICAL at retrospective
    >= 100% (the liability crossed on actual evidence — the 30-day
    clock), WARNING at prospective >= 100% (the expected-liability
    rule), WATCH at either >= 80% (the notify band).
    """

    ALERT_LEVELS = [
        ("NONE", "None"),
        ("WATCH", "Watch"),
        ("WARNING", "Warning"),
        ("CRITICAL", "Critical"),
    ]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        on_delete=models.CASCADE,
        db_column="org_id",
        editable=False,
        related_name="threshold_snapshots",
    )
    snapshot_date = models.DateField(db_column="snapshot_date")
    rolling_12m_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        db_column="rolling_12m_revenue",
        help_text="Rolling 12-month taxable turnover (Box 1 + Box 2 basis)",
    )
    threshold_amount = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        db_column="threshold_amount",
        help_text="The IRAS compulsory-registration threshold (S$1M)",
    )
    threshold_pct = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        db_column="threshold_pct",
        help_text="Current % of threshold (the retrospective basis)",
    )
    alert_level = models.CharField(
        max_length=20,
        choices=ALERT_LEVELS,
        db_column="alert_level",
    )
    created_at = models.DateTimeField(
        auto_now_add=True, db_column="created_at"
    )

    class Meta:
        managed = False
        db_table = 'gst"."threshold_snapshot'
        # The DDL's own UNIQUE(org_id, snapshot_date) — mirrored here
        # so the ORM's update_or_create can rely on it (the same-day
        # re-record is an UPDATE, never a duplicate).
        constraints = [
            models.UniqueConstraint(
                fields=["org", "snapshot_date"],
                name="threshold_snapshot_org_date_key",
            ),
        ]
        verbose_name = "GST threshold snapshot"
        verbose_name_plural = "GST threshold snapshots"

    def __str__(self) -> str:
        return (
            f"ThresholdSnapshot(org={self.org_id}, date={self.snapshot_date}, "
            f"level={self.alert_level})"
        )
