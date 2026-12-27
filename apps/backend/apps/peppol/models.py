"""
Peppol models for InvoiceNow integration.

Maps to gst schema tables for Peppol transmission tracking.
SQL-First Architecture: managed = False
"""

import uuid
from typing import Any

from django.db import models


class PeppolTransmissionLog(models.Model):
    """
    Peppol transmission log entry.

    Immutable log of InvoiceNow/Peppol transmission attempts.
    Each row = one attempt. Enables retry tracking and audit trail.

    Maps to: gst.peppol_transmission_log
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="id")
    # P282 (the ORM RESTRICT mirror): the P278 DB rung's own FK —
    # the ORM declaration now mirrors it (the cascade bypass closed)
    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.PROTECT,
        db_column="org_id",
    )

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("TRANSMITTING", "Transmitting"),
        ("DELIVERED", "Delivered"),
        ("FAILED", "Failed"),
        ("REJECTED", "Rejected"),
    ]

    # Document reference (foreign key to invoicing.document)
    document_id = models.UUIDField(
        db_column="document_id",
        help_text="Reference to InvoiceDocument",
    )

    # Transmission status
    attempt_number = models.SmallIntegerField(
        db_column="attempt_number",
        default=1,
        help_text="Attempt number for retry tracking",
    )
    status = models.CharField(
        db_column="status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
        help_text="Current transmission status",
    )

    # Peppol identifiers
    peppol_message_id = models.UUIDField(
        db_column="peppol_message_id",
        null=True,
        blank=True,
        help_text="Peppol message ID from AP",
    )
    access_point_id = models.CharField(
        db_column="access_point_id",
        max_length=100,
        blank=True,
        help_text="Access Point identifier",
    )

    # XML payload tracking
    request_hash = models.CharField(
        db_column="request_hash",
        max_length=64,
        blank=True,
        help_text="SHA-256 hash of XML request",
    )
    xml_payload_hash = models.CharField(
        db_column="xml_payload_hash",
        max_length=64,
        blank=True,
        help_text="SHA-256 hash of complete XML payload",
    )

    # Response tracking
    response_code = models.CharField(
        db_column="response_code",
        max_length=20,
        blank=True,
        help_text="HTTP response code from AP",
    )
    error_code = models.CharField(
        db_column="error_code",
        max_length=50,
        blank=True,
        help_text="Error code from AP or validation",
    )
    error_message = models.TextField(
        db_column="error_message",
        blank=True,
        help_text="Detailed error message",
    )

    # Timestamps
    transmitted_at = models.DateTimeField(
        db_column="transmitted_at",
        auto_now_add=True,
        help_text="When transmission was initiated",
    )
    response_at = models.DateTimeField(
        db_column="response_at",
        null=True,
        blank=True,
        help_text="When response received from AP",
    )

    # Access Point
    access_point_provider = models.CharField(
        db_column="access_point_provider",
        max_length=100,
        blank=True,
        help_text="IMDA-accredited AP provider name",
    )

    # Message Level Response (MLR) Tracking
    mlr_status = models.CharField(
        db_column="mlr_status",
        max_length=50,
        blank=True,
        help_text="MLR status from recipient AP",
    )
    mlr_received_at = models.DateTimeField(
        db_column="mlr_received_at",
        null=True,
        blank=True,
        help_text="When MLR received",
    )

    # IRAS 5th Corner Tracking
    iras_submission_id = models.CharField(
        db_column="iras_submission_id",
        max_length=100,
        blank=True,
        help_text="IRAS submission reference ID",
    )

    class Meta:
        managed = False
        db_table = 'gst"."peppol_transmission_log'
        verbose_name = "Peppol Transmission Log"
        verbose_name_plural = "Peppol Transmission Logs"

    def __str__(self) -> str:
        return f"Transmission {self.id} - {self.status}"


class OrganisationPeppolSettings(models.Model):
    """
    Peppol/InvoiceNow configuration per organisation.

    One-to-one relationship with Organisation.
    Extends Organisation with Peppol-specific configuration.

    Maps to: gst.organisation_peppol_settings
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="id")
    # P282 note: the settings' own org FK stays CASCADE — the exact
    # P278 mirror (the rung flipped the ten STATUTORY FKs only; the
    # org's own Peppol configuration follows the org's lifecycle)
    org = models.ForeignKey("core.Organisation", on_delete=models.CASCADE, db_column="org_id")

    # Access Point Configuration
    access_point_provider = models.CharField(
        db_column="access_point_provider",
        max_length=100,
        default="",
        help_text="IMDA-accredited AP provider (e.g., Storecove)",
    )
    access_point_api_url = models.URLField(
        db_column="access_point_api_url",
        blank=True,
        null=True,
        help_text="AP provider API endpoint",
    )
    access_point_api_key = models.CharField(
        db_column="access_point_api_key",
        max_length=255,
        blank=True,
        help_text="AP provider API key (encrypted at app level)",
    )
    access_point_client_id = models.CharField(
        db_column="access_point_client_id",
        max_length=100,
        blank=True,
        help_text="AP provider client ID",
    )
    access_point_legal_entity_id = models.CharField(
        db_column="access_point_legal_entity_id",
        max_length=100,
        blank=True,
        # P243: null=True mirrors the DDL's nullable column (the
        # conformance gap the e1/e2 rows surfaced — a partial
        # Storecove configuration stores NULL; blank-only would have
        # required the empty-string sentinel)
        null=True,
        help_text=(
            "AP provider legal entity ID (the Storecove legalEntityId — "
            "P81: the real DocumentSubmission contract's mandatory field)"
        ),
    )

    # Transmission Settings
    auto_transmit = models.BooleanField(
        db_column="auto_transmit",
        default=False,
        help_text="Auto-transmit invoices on approval",
    )
    transmission_retry_attempts = models.SmallIntegerField(
        db_column="transmission_retry_attempts",
        default=3,
        help_text="Number of retry attempts on failure",
    )

    # Status
    is_active = models.BooleanField(
        db_column="is_active",
        default=True,
        help_text="Whether Peppol integration is active",
    )
    configured_at = models.DateTimeField(
        db_column="configured_at",
        auto_now_add=True,
        help_text="When settings were configured",
    )
    last_transmission_at = models.DateTimeField(
        db_column="last_transmission_at",
        null=True,
        blank=True,
        help_text="Last successful transmission timestamp",
    )

    class Meta:
        managed = False
        db_table = 'gst"."organisation_peppol_settings'
        verbose_name = "Organisation Peppol Settings"
        verbose_name_plural = "Organisation Peppol Settings"

    def __str__(self) -> str:
        return f"Peppol Settings for Org {self.org_id}"

    @property
    def is_configured(self) -> bool:
        """Check if Peppol is fully configured.

        P243 (ADR-6, the 2026-12-18 audits' M07/M09/M11 rows): the
        completeness is PROVIDER-AWARE — a Storecove org also needs
        its mandatory ``access_point_legal_entity_id`` (the
        DocumentSubmission contract P81 itself landed: a missing
        legalEntityId fails only at the AP boundary, after the full
        XML work, with an operator message that never named the
        field). A partial Storecove configuration reads
        ``is_configured = False`` — the pre-dispatch seam refuses
        BEFORE any XML generation or AP call.
        """
        base = bool(
            self.is_active
            and self.access_point_provider
            and self.access_point_api_url
            and self.access_point_api_key
        )
        if not base:
            return False
        if (self.access_point_provider or "").lower() == "storecove":
            legal_entity = (self.access_point_legal_entity_id or "").strip()
            return bool(legal_entity and legal_entity.isascii() and legal_entity.isdigit())
        return True

    def save(self, *args: Any, **kwargs: Any) -> None:
        """P97/A15 (audit report 2's H-02): the AP key is SEALED at
        every write — a plaintext credential never lands in the row (an
        already-sealed value passes through idempotently; the envelope
        refuses to run without AP_ENCRYPTION_KEY — fail closed)."""
        from common.ap_crypto import is_sealed, seal

        if self.access_point_api_key and not is_sealed(self.access_point_api_key):
            self.access_point_api_key = seal(self.access_point_api_key)
        super().save(*args, **kwargs)


class InvoiceNowCoverageDocument(models.Model):
    """P249/LSG16-H03 (audit 1's High): the GST InvoiceNow coverage
    ledger — one row per covered document, BOTH directions (the
    supplies AND the purchases), Peppol and non-Peppol, with the
    earlier-of deadline (the relevant GST filing date vs the
    document's own due date), the submission evidence, the honest
    exclusions, and the never-submitted coverage the transmission
    log cannot see (the audit: "the exception queue covers
    overdue/stuck/rejected transmissions, not required documents
    never attempted").

    The status is COMPUTED at the read (coverage_position) — a
    row without evidence past its deadline is
    OVERDUE_NEVER_SUBMITTED, never silently green.
    """

    DIRECTIONS = [
        ("OUTWARD", "Outward supply (issued by the organisation)"),
        ("INWARD", "Inward supply (received by the organisation)"),
    ]
    CHANNELS = [
        ("PEPPOL", "Transmitted through Peppol"),
        ("NON_PEPPOL", "Not issued/received through Peppol"),
    ]
    DOCUMENT_TYPES = [
        ("INVOICE", "Invoice"),
        ("CREDIT_NOTE", "Credit note"),
        ("DEBIT_NOTE", "Debit note"),
    ]
    SUPPLY_TYPES = [
        ("STANDARD_RATED", "Standard-rated"),
        ("ZERO_RATED", "Zero-rated"),
        ("EXEMPT", "Exempt"),
        ("OUT_OF_SCOPE", "Out of scope (excluded)"),
        # P280: the review markers — the BUILD's honest verdict (never
        # declarable through the manual path; the DB's six-value CHECK
        # admits them, the position reads them as REVIEW_REQUIRED)
        ("MIXED_REVIEW_REQUIRED", "Mixed — review required"),
        ("UNKNOWN_REVIEW_REQUIRED", "Unknown — review required"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="id")
    # P282 (the ORM RESTRICT mirror): the P278 DB rung's own FK —
    # the ORM declaration now mirrors it (the cascade bypass closed)
    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.PROTECT,
        db_column="org_id",
    )
    gst_return = models.ForeignKey(
        # P282 (the ORM RESTRICT mirror): mirrors the DB RESTRICT
        "core.GSTReturn", on_delete=models.PROTECT, db_column="gst_return_id"
    )
    direction = models.CharField(max_length=8, choices=DIRECTIONS, db_column="direction")
    channel = models.CharField(max_length=12, choices=CHANNELS, db_column="channel")
    document_type = models.CharField(
        max_length=16, choices=DOCUMENT_TYPES, db_column="document_type"
    )
    document_ref = models.CharField(max_length=50, db_column="document_ref")
    document_date = models.DateField(db_column="document_date")
    counterparty_name = models.CharField(max_length=200, db_column="counterparty_name")
    counterparty_uen = models.CharField(
        max_length=20, null=True, blank=True, db_column="counterparty_uen"
    )
    # P281 (report 2's LSG26-M03 first fix shape): the component
    # composition — the per-family (net, gst) sums, NULL = the family
    # absent from the document's evidence. A MIXED_REVIEW_REQUIRED
    # row carries its full composition for the operator's
    # resolution; the build's own desired/diff machinery writes them.
    component_sr_net = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_sr_gst = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_zr_net = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_zr_gst = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_es_net = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_es_gst = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_os_net = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    component_os_gst = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, blank=True
    )
    supply_type = models.CharField(
        max_length=24, choices=SUPPLY_TYPES, db_column="supply_type"
    )
    net_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="net_amount"
    )
    gst_amount = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="gst_amount"
    )
    deadline = models.DateField(db_column="deadline")
    submitted_at = models.DateTimeField(null=True, blank=True, db_column="submitted_at")
    evidence_ref = models.CharField(
        max_length=100, null=True, blank=True, db_column="evidence_ref"
    )
    exclusion_reason = models.TextField(
        null=True, blank=True, db_column="exclusion_reason"
    )
    source_document = models.ForeignKey(
        "core.InvoiceDocument",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="source_document_id",
    )
    # P264 (the PR-2 RUNG-2, N-10): the EXPLICIT provenance
    # discriminator — TRUE only for manual declarations. Never infer
    # from source_document_id (that FK is ON DELETE SET NULL, so a
    # deleted source document would silently reclassify a derived row
    # as manual and freeze it forever). A manual row OWNS its
    # identity: the build skips it entirely, and the
    # coverage_guard_manual_evidence trigger makes its UPDATE/DELETE
    # refuse (append-only evidence).
    is_manual = models.BooleanField(default=False, db_column="is_manual")
    # P279 (report 2's LSG26-H06, the v1.2.93 rung): the controlled
    # supersession. The manual declaration's correction is NEVER an
    # UPDATE of content and NEVER a DELETE — a NEW sibling row
    # carries the corrected values and points back at the immutable
    # original (supersedes_declaration_id); the original only moves
    # its terminal state (declaration_status ACTIVE → SUPERSEDED,
    # once) with the reason/actor/timestamp. The position reads use
    # only the effective successor; the entire chain survives (the
    # five-year evidence retention the P278 rung enforces).
    DECLARATION_STATUSES = [("ACTIVE", "Active"), ("SUPERSEDED", "Superseded")]
    declaration_status = models.CharField(
        max_length=12,
        choices=DECLARATION_STATUSES,
        default="ACTIVE",
        db_column="declaration_status",
    )
    supersedes_declaration = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="supersedes_declaration_id",
    )
    supersession_reason = models.TextField(
        null=True, blank=True, db_column="supersession_reason"
    )
    superseded_at = models.DateTimeField(
        null=True, blank=True, db_column="superseded_at"
    )
    superseded_by = models.ForeignKey(
        "core.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="superseded_by_id",
        related_name="superseded_coverage_declarations",
    )
    # P275 Wave A (the two-way model's BUILD side, schema rung v1.2.91):
    # the persisted content identity. content_checksum — a stable
    # 16-hex truncated SHA-256 over the row's materialised content
    # fields (the P270 comparison basis); build_version — the schema
    # version at materialisation (both writers stamp them). Nullable:
    # the pre-rung population stays NULL until its next write.
    content_checksum = models.CharField(
        max_length=16, null=True, blank=True, db_column="content_checksum"
    )
    build_version = models.CharField(
        max_length=12, null=True, blank=True, db_column="build_version"
    )
    created_by = models.ForeignKey(
        "core.AppUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="created_by_id",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_column="created_at")
    updated_at = models.DateTimeField(auto_now=True, db_column="updated_at")

    class Meta:
        managed = False
        db_table = 'gst"."invoicenow_coverage_document'
        verbose_name = "InvoiceNow Coverage Document"
        verbose_name_plural = "InvoiceNow Coverage Documents"
        constraints = [
            models.UniqueConstraint(
                fields=["org", "gst_return", "direction", "document_type", "document_ref"],
                name="uq_invoicenow_coverage_document",
                # P279: the partial key — one EFFECTIVE declaration per
                # key; the superseded chain never blocks the successor
                condition=models.Q(declaration_status="ACTIVE"),
            )
        ]

    def __str__(self) -> str:
        return f"{self.direction} {self.document_type} {self.document_ref}"
