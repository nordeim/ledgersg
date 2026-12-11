"""
ThresholdSnapshot model for LedgerSG.

Maps to gst.threshold_snapshot — the GST-registration turnover
monitor's monthly evidence row (P155 / audit 2's M-07; the P182
statutory basis — ADR-P182, audit 2's H-02).

The P182 statutory basis (v1.2.49 rung, ADDITIVE-ONLY): the row now
records the STATUTORY evidence alongside the informational run-rate —

- ``statutory_cy_revenue`` — the completed CALENDAR YEAR's taxable
  turnover (the Box 1 + Box 2 basis, capital-asset sales excluded,
  the strict ``>`` S$1m IRAS retrospective test) — the CRITICAL driver;
  ``threshold_pct`` carries THIS basis's pct (its own "the retrospective
  basis" comment stays true — the calendar year IS the retrospective
  basis now).
- ``forecast_amount`` — the operator-declared evidenced 12-month
  forecast that drove the WARNING level (NULL when none — the
  refusal-to-invent doctrine; the declaration lives in
  core.organisation_setting under ``gst_registration_forecast``, its
  trail is the §11a DB audit trigger).
- ``rolling_12m_revenue`` — the informational run-rate (the WATCH
  notify band's driver, never a statutory basis).

The table carries ``created_at`` ONLY (the snapshot is an evidence row,
never mutated in place beyond the same-day upsert the UNIQUE admits) —
so the model maps directly on ``models.Model`` (the AuditEventLog
precedent) rather than riding ``BaseModel``'s ``updated_at``.
"""

import uuid

from django.db import models


class ThresholdSnapshot(models.Model):
    """Monthly turnover snapshot for a non-GST-registered business
    against the IRAS S$1M compulsory-registration threshold — the
    P182 statutory basis (the completed calendar year, capital-asset
    excluded, strict ``>``; the operator-declared evidenced forecast;
    the informational rolling run-rate).

    The alert vocabulary is the DDL's own CHECK constraint:
    NONE / WATCH / WARNING / CRITICAL — CRITICAL at the statutory
    calendar-year turnover strictly ``>`` 100% (the application window
closing 30 January), WARNING at the declared forecast strictly ``>``
    100% (the expected-liability rule, evidenced), WATCH at the
    run-rate/forecast ``>=`` 80% (the notify band), NONE otherwise.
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
        help_text=(
            "The informational rolling 12-month run-rate (Box 1 + Box 2 "
            "basis, capital-asset sales excluded — the WATCH notify "
            "band's driver, never a statutory basis)"
        ),
    )
    statutory_cy_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        db_column="statutory_cy_revenue",
        help_text=(
            "The completed calendar year's taxable turnover (capital-asset "
            "sales excluded — the strict > S$1M IRAS retrospective test, "
            "the CRITICAL driver)"
        ),
    )
    forecast_amount = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        db_column="forecast_amount",
        help_text=(
            "The operator-declared evidenced 12-month forecast that drove "
            "the WARNING level (NULL when none — the refusal-to-invent "
            "doctrine)"
        ),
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
        help_text=(
            "Current % of threshold (the retrospective basis — the "
            "completed calendar year's statutory pct)"
        ),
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
