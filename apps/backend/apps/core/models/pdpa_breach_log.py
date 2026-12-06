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

from django.db import models

from common.models import TenantModel


class PdpaBreachLog(TenantModel):
    """One suspected-breach record in the org's PDPA s26 log."""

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
