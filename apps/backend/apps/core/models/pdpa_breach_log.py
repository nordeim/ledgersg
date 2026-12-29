"""P104/B — the PDPA breach-notification log model.

The s26 record surface (database_schema.sql §21 P104a, v1.2.13): a
suspected data breach is logged OPEN at discovery, assessed (the s26B
decision — NOT_NOTIFIABLE / NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS,
with the significant-scale >= 500 test riding ``affected_count``), the
two duty stamps track the PDPC + individuals notifications, and the
record is KEPT either way (the assessment record survives a
not-notifiable conclusion).

The platform records the operator's assessment; it does NOT detect
breaches (the honest scope; the detection class is a tenant-side
process). The log/assess emit the ``PDPA_BREACH_LOGGED`` /
``PDPA_BREACH_UPDATED`` audit rows on this entity (the P96 service-level
emission doctrine).

Maps to core.pdpa_breach_log (managed = False, the SQL-First contract).
"""

from datetime import datetime

from django.db import models
from django.utils import timezone as dj_timezone

from common.models import TenantModel


class PdpaBreachLog(TenantModel):
    """One suspected-breach record in the org's PDPA s26 log."""

    # P325/L-4: the PDPA breach assessment records are STATUTORY-
    # RETENTION — the DDL rung v1.2.106 moves core.pdpa_breach_log's
    # org FK to RESTRICT, and the ORM mirror (the P282/P318/P324
    # Payment convention) keeps the collector from deleting the breach
    # log BEFORE the DB restriction ever fires. PROTECT.
    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="pdpabreachlog_set",
    )

    CLASSES = [
        ("UNAUTHORISED_ACCESS", "Unauthorised access"),
        ("UNAUTHORISED_DISCLOSURE", "Unauthorised disclosure"),
        ("LOSS", "Loss"),
        ("ALTERATION", "Alteration"),
        ("DESTRUCTION", "Destruction"),
    ]
    OUTCOMES = [
        ("NOT_NOTIFIABLE", "Not notifiable"),
        ("NOTIFIABLE_PDPC", "Notifiable — PDPC only"),
        (
            "NOTIFIABLE_PDPC_INDIVIDUALS",
            "Notifiable — PDPC and affected individuals",
        ),
    ]
    STATUSES = [
        ("OPEN", "Open"),
        ("ASSESSED", "Assessed"),
        ("CLOSED", "Closed"),
    ]

    reported_by = models.ForeignKey(
        "AppUser",
        on_delete=models.PROTECT,
        db_column="reported_by_id",
        related_name="reported_breaches",
        help_text="the DPO-operator writing the record",
    )
    discovered_at = models.DateTimeField(
        db_column="discovered_at",
        help_text="s26's clock starts at DISCOVERY (not at the write of this row)",
    )
    breach_class = models.CharField(
        max_length=30,
        choices=CLASSES,
        db_column="breach_class",
        help_text="the s26A classes of what happened",
    )
    affected_count = models.IntegerField(
        db_column="affected_count",
        help_text="the significant-scale test (>= 500 individuals -> PDPC)",
    )
    description = models.TextField(
        db_column="description",
        help_text="what happened, minimised",
    )
    containment_action = models.TextField(
        blank=True,
        db_column="containment_action",
        help_text="what was done about it",
    )
    assessment_outcome = models.CharField(
        max_length=40,
        choices=OUTCOMES,
        null=True,
        blank=True,
        db_column="assessment_outcome",
        help_text="the s26B decision (NULL while the assessment is open)",
    )
    pdpc_notified_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="pdpc_notified_at",
        help_text="the PDPC notification duty stamp",
    )
    individuals_notified_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="individuals_notified_at",
        help_text="the affected-individuals notification duty stamp",
    )
    # P107 (v1.2.15): the s26D notification clock (audit 1's M-07) —
    # the first notifiable assessment stamps the pair; the deadline is
    # the END of the 3rd calendar day after the assessment day (SGT).
    # First-notifiable-wins: a re-assessment cannot extend the window.
    assessed_notifiable_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="assessed_notifiable_at",
        help_text="the first notifiable assessment's stamp (the clock start)",
    )
    pdpc_due_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="pdpc_due_at",
        help_text="the s26D(1) deadline — end of the 3rd calendar day (SGT)",
    )
    status = models.CharField(
        max_length=10,
        choices=STATUSES,
        default="OPEN",
        db_column="status",
        help_text="the record lifecycle (the assessment record is kept either way)",
    )

    class Meta:
        managed = False
        db_table = 'core"."pdpa_breach_log'
        verbose_name = "PDPA breach log"
        verbose_name_plural = "PDPA breach logs"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"PdpaBreachLog(org={self.org_id} {self.breach_class} {self.status})"

    @property
    def is_significant_scale(self) -> bool:
        """The >= 500 individuals test — the PDPC-notification trigger."""
        return self.affected_count >= 500

    # P107: the s26D statutory window (verified against Singapore
    # Statutes Online + the PDPC breach guide this session): notify the
    # PDPC no later than 3 calendar days after the assessment day.
    PDPC_NOTIFICATION_DAYS = 3

    # SGT (UTC+8, no DST — Asia/Singapore): the calendar-day arithmetic
    # rides the statutory timezone, matching _pdpc_deadline's semantics.
    SGT = dj_timezone.get_fixed_timezone(8 * 60)

    def clock_status(self, *, now: datetime | None = None) -> str:
        """The derived read-surface clock (the DPO's warning surface).

        NOT_RUNNING — no notifiable assessment has landed (an OPEN
        record, or a NOT_NOTIFIABLE conclusion — no statutory window).
        NOTIFIED — ``pdpc_notified_at`` is set: the duty is met.
        OVERDUE — past the deadline, unnotified (the s26 breach the
        clock exists to prevent).
        DUE_IN_N_DAYS — the window is running; N is the CALENDAR-day
        distance (the due date minus today, SGT — the statutory
        counting, never the raw remaining hours: an assessment at
        23:00 Monday is due by Thursday 23:59:59 and stays
        DUE_IN_3_DAYS through Monday, matching the deadline's own
        calendar semantics).
        """
        if self.assessed_notifiable_at is None:
            return "NOT_RUNNING"
        if self.pdpc_notified_at is not None:
            return "NOTIFIED"
        if self.pdpc_due_at is None:  # defence-in-depth (stamped pair)
            return "NOT_RUNNING"
        now = now or dj_timezone.now()
        if now > self.pdpc_due_at:
            return "OVERDUE"
        calendar_days = (
            self.pdpc_due_at.astimezone(self.SGT).date() - now.astimezone(self.SGT).date()
        ).days
        return f"DUE_IN_{max(calendar_days, 1)}_DAYS"
