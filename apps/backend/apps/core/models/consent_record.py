"""P102/M-03 — the PDPA consent-record model.

The M-03 remediation's data layer (database_schema.sql §21, v1.2.11):
one live MARKETING consent per (contact, purpose, channel) — a fresh
grant supersedes the predecessor (the service stamps ``superseded_at``;
the partial unique index ``uq_consent_record_live`` backstops the race),
a withdrawal stamps ``withdrawn_at`` + the reason (records, not rows,
are the lifecycle — consent history is itself compliance evidence).

The grant/withdraw emit the ``CONSENT_GRANT`` / ``CONSENT_WITHDRAW``
audit rows on this entity (the P96 service-level emission doctrine).

Maps to core.consent_record (managed = False, the SQL-First contract).
"""

from django.db import models

from common.models import TenantModel


class ConsentRecord(TenantModel):
    """One consent event in a contact's marketing-consent history."""

    # P325/L-4 (r5's register row, validated live: 18 org FKs still
    # CASCADE): the PDPA consent evidence is STATUTORY-RETENTION — the
    # DDL rung v1.2.106 moves core.consent_record's org FK to RESTRICT,
    # and the ORM mirror (the P282/P318/P324 Payment convention) keeps
    # the collector from deleting the consent history BEFORE the DB
    # restriction ever fires. PROTECT.
    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="consentrecord_set",
    )

    PURPOSES = [("MARKETING", "Marketing")]
    CHANNELS = [
        ("EMAIL", "Email"),
        ("SMS", "SMS"),
        ("PHONE", "Phone"),
    ]

    contact = models.ForeignKey(
        "Contact",
        on_delete=models.CASCADE,
        db_column="contact_id",
        related_name="consent_records",
    )
    purpose = models.CharField(
        max_length=20,
        choices=PURPOSES,
        db_column="purpose",
        help_text="the consented purpose (transactional purpose is statutory/by-contract)",
    )
    channel = models.CharField(max_length=10, choices=CHANNELS, db_column="channel")
    granted_at = models.DateTimeField(db_column="granted_at", help_text="the capture moment")
    source = models.CharField(
        max_length=50,
        blank=True,
        db_column="source",
        help_text="the capture channel ('web-form', 'import', …)",
    )
    withdrawn_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="withdrawn_at",
        help_text="the withdrawal stamp (a withdrawal is a record, never a delete)",
    )
    withdrawn_reason = models.CharField(max_length=255, blank=True, db_column="withdrawn_reason")
    superseded_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="superseded_at",
        help_text="replaced by a fresher grant (the one-live-consent doctrine)",
    )

    class Meta:
        managed = False
        db_table = 'core"."consent_record'
        verbose_name = "consent record"
        verbose_name_plural = "consent records"

    def __str__(self) -> str:
        return f"ConsentRecord(contact={self.contact_id} {self.purpose}/{self.channel})"

    @property
    def is_live(self) -> bool:
        """Neither withdrawn nor superseded — the live consent."""
        return self.withdrawn_at is None and self.superseded_at is None
