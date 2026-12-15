"""
Organisation model for LedgerSG.

Represents a tenant (company/business entity).
Maps to core.organisation table.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .fiscal_year import FiscalYear

from django.db import models

from common.models import BaseModel


class Organisation(BaseModel):
    """
    Organisation (tenant) model.

    Maps to core.organisation table.
    Each organisation has its own Chart of Accounts, invoices, etc.
    """

    # Basic info
    name = models.CharField(
        max_length=255,
        db_column="name",
    )
    legal_name = models.CharField(
        max_length=255,
        blank=True,
        db_column="legal_name",
    )

    # Singapore-specific identifiers
    # P206 (F-03): null=True — the schema's ``uen VARCHAR(20) UNIQUE``
    # column is nullable, and the blank-as-NULL normalisation (the
    # distinct-NULL UNIQUE semantics that let a second UEN-less org
    # register) needs the model mirror to carry NULL. The SQL-First
    # contract: the model mirrors the DDL; the DDL column has no NOT
    # NULL — this is the alignment, not a schema change.
    uen = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        db_column="uen",
        verbose_name="UEN (Unique Entity Number)",
    )
    # SQL CHECK constraint values
    ENTITY_TYPES = [
        ("SOLE_PROPRIETORSHIP", "Sole Proprietorship"),
        ("PARTNERSHIP", "Partnership"),
        ("PRIVATE_LIMITED", "Private Limited Company"),
        ("LIMITED_LIABILITY_PARTNERSHIP", "Limited Liability Partnership"),
        ("PUBLIC_LIMITED", "Public Limited Company"),
        ("NON_PROFIT", "Non-Profit Organisation"),
        ("OTHER", "Other"),
    ]
    entity_type = models.CharField(
        max_length=50,
        default="PRIVATE_LIMITED",
        db_column="entity_type",
        choices=ENTITY_TYPES,
    )

    # GST registration
    gst_registered = models.BooleanField(
        default=False,
        db_column="gst_registered",
    )
    # P203 (v1.2.60, the ADR-P202 execution contract): the org's
    # registration-regime class — the four-word vocabulary the ADR §2
    # names. NONE (the default) = today's posture (the domestic
    # S$1M question the P182 monitor answers); DOMESTIC = the explicit
    # domestic class; RC = the imported-services reverse-charge regime
    # (IRAS e-Tax Guide *GST: Reverse Charge* 10th ed. §10.1.1 — the
    # imported services + LVG strictly > S$1M in a 12-month period);
    # OVR = the overseas vendor B2C regime (the remote-services guide
    # §2.1 — global turnover > S$1M AND the SG B2C slice > S$100K).
    # ONE class per organisation in this first cut (the ADR's own
    # YAGNI rider — the multi-regime tail is registered forward).
    REGIME_CLASSES = [
        ("NONE", "None (the domestic question)"),
        ("DOMESTIC", "Domestic registration"),
        ("RC", "Reverse Charge"),
        ("OVR", "Overseas Vendor Registration"),
    ]
    gst_registration_regime = models.CharField(
        max_length=16,
        default="NONE",
        db_column="gst_registration_regime",
        choices=REGIME_CLASSES,
    )
    gst_reg_number = models.CharField(
        max_length=50,
        blank=True,
        db_column="gst_reg_number",
    )
    gst_reg_date = models.DateField(
        null=True,
        blank=True,
        db_column="gst_reg_date",
    )
    # P95/A12: the GST deregistration date (schema v1.2.6) — the
    # document service's post-deregistration guard reads this column;
    # before P95 the guard getattr'd a field that never existed and
    # silently no-oped.
    gst_dereg_date = models.DateField(
        null=True,
        blank=True,
        db_column="gst_dereg_date",
    )
    # P111 (v1.2.19): the IRAS-assigned prescribed accounting period
    # offset (R1-M-08) — NULL = calendar-aligned periods (the default
    # behaviour, unchanged); 0-11 = the registrant's quarter anchor
    # month-1 (IRAS "Changing GST Accounting Periods": the assignment
    # is IRAS's, never the operator's whim). The DB CHECK
    # chk_gst_prescribed_offset bounds 0-11.
    gst_prescribed_offset_months = models.SmallIntegerField(
        null=True,
        blank=True,
        db_column="gst_prescribed_offset_months",
    )
    # P111 (v1.2.19): the Import GST Deferment Scheme approval
    # (R1-M-08) — an IGDS business declares the deferred import GST +
    # the import value in the F5's IGDS section (Boxes 18-21); a
    # NON-IGDS filer leaves those boxes blank (the fifteen-box
    # general-filer shape). The DB CHECK chk_igds_requires_gst keeps
    # an IGDS business GST-registered by construction.
    igds_approved = models.BooleanField(
        default=False,
        db_column="igds_approved",
    )
    # P221 (v1.2.67): the IGDS approval evidence triple (A3-M05 /
    # LSG-04) — the Comptroller approval reference + its effective
    # date + the operator attestation note. The columns are additive
    # (ADD COLUMN ONLY — the census HOLDS at 42/141); the settings
    # PATCH requires the reference + a not-future date when the flag
    # flips ON, and the un-approval clears the triple (the
    # chk_igds_evidence DB CHECK keeps the row coherent).
    igds_approval_reference = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        db_column="igds_approval_reference",
    )
    igds_approval_date = models.DateField(
        null=True,
        blank=True,
        db_column="igds_approval_date",
    )
    igds_attestation_text = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        db_column="igds_attestation_text",
    )
    # CRITICAL FIX: Match SQL CHECK constraint values (both cases accepted)
    GST_SCHEMES = [
        ("STANDARD", "Standard GST"),
        ("standard", "Standard GST (legacy)"),
        ("CASH", "Cash Accounting"),
        ("cash", "Cash Accounting (legacy)"),
        ("MARGIN", "Margin Scheme"),
        ("margin", "Margin Scheme (legacy)"),
    ]
    gst_scheme = models.CharField(
        max_length=30,
        default="STANDARD",
        db_column="gst_scheme",
        choices=GST_SCHEMES,
    )
    # CRITICAL FIX: Match SQL CHECK constraint values (both cases accepted)
    GST_FILING_FREQUENCIES = [
        ("MONTHLY", "Monthly"),
        ("monthly", "Monthly (legacy)"),
        ("QUARTERLY", "Quarterly"),
        ("quarterly", "Quarterly (legacy)"),
        ("SEMI_ANNUAL", "Semi-Annual"),
        ("semi_annual", "Semi-Annual (legacy)"),
    ]
    gst_filing_frequency = models.CharField(
        max_length=15,
        default="QUARTERLY",
        db_column="gst_filing_frequency",
        choices=GST_FILING_FREQUENCIES,
    )

    # InvoiceNow / Peppol
    peppol_participant_id = models.CharField(
        max_length=64,
        blank=True,
        db_column="peppol_participant_id",
    )
    peppol_scheme_id = models.CharField(
        max_length=10,
        default="0195",
        blank=True,
        db_column="peppol_scheme_id",
    )
    invoicenow_enabled = models.BooleanField(
        default=False,
        db_column="invoicenow_enabled",
    )
    invoicenow_ap_id = models.CharField(
        max_length=100,
        blank=True,
        db_column="invoicenow_ap_id",
    )

    # Additional Peppol configuration fields
    access_point_provider = models.CharField(
        max_length=100,
        blank=True,
        db_column="access_point_provider",
        help_text="IMDA-accredited Access Point provider",
    )
    access_point_api_url = models.URLField(
        blank=True,
        null=True,
        db_column="access_point_api_url",
        help_text="AP provider API endpoint URL",
    )
    access_point_api_key = models.CharField(
        max_length=255,
        blank=True,
        db_column="access_point_api_key",
        help_text="AP provider API key (should be encrypted at application level)",
    )
    access_point_client_id = models.CharField(
        max_length=100,
        blank=True,
        db_column="access_point_client_id",
        help_text="AP provider client ID",
    )
    auto_transmit = models.BooleanField(
        default=False,
        db_column="auto_transmit",
        help_text="Auto-transmit invoices on approval",
    )
    transmission_retry_attempts = models.IntegerField(
        default=3,
        db_column="transmission_retry_attempts",
        help_text="Number of retry attempts on transmission failure",
    )

    # Fiscal settings
    fy_start_month = models.SmallIntegerField(
        default=1,
        db_column="fy_start_month",
        help_text="Month when fiscal year starts (1-12)",
    )
    base_currency = models.CharField(
        max_length=3,
        default="SGD",
        db_column="base_currency",
    )
    timezone = models.CharField(
        max_length=50,
        default="Asia/Singapore",
        db_column="timezone",
    )
    date_format = models.CharField(
        max_length=20,
        default="DD/MM/YYYY",
        db_column="date_format",
    )

    # Address
    address_line_1 = models.CharField(
        max_length=255,
        blank=True,
        db_column="address_line_1",
    )
    address_line_2 = models.CharField(
        max_length=255,
        blank=True,
        db_column="address_line_2",
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        db_column="city",
    )
    state = models.CharField(
        max_length=100,
        blank=True,
        db_column="state",
    )
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        db_column="postal_code",
    )
    country = models.CharField(
        max_length=2,
        default="SG",
        db_column="country",
    )

    # Contact
    phone = models.CharField(
        max_length=30,
        blank=True,
        db_column="phone",
    )
    email = models.EmailField(
        blank=True,
        db_column="email",
    )
    contact_email = models.EmailField(
        blank=True,
        db_column="contact_email",
    )
    contact_phone = models.CharField(
        max_length=50,
        blank=True,
        db_column="contact_phone",
    )
    website = models.CharField(
        max_length=255,
        blank=True,
        db_column="website",
    )
    logo_url = models.CharField(
        max_length=500,
        blank=True,
        db_column="logo_url",
    )

    # Status
    is_active = models.BooleanField(
        default=True,
        db_column="is_active",
    )

    # Soft delete
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="deleted_at",
    )
    # CRITICAL FIX: Changed from UUIDField to ForeignKey
    deleted_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="deleted_by",
        related_name="deleted_organisations",
    )

    class Meta:
        managed = False
        db_table = 'core"."organisation'
        verbose_name = "organisation"
        verbose_name_plural = "organisations"

    def __str__(self) -> str:
        return self.name

    def is_gst_registered(self) -> bool:
        """Check if org is GST registered with valid registration."""
        return self.gst_registered and bool(self.gst_reg_number)

    def current_fiscal_year(self) -> FiscalYear | None:
        """Get the current open fiscal year."""
        from .fiscal_year import FiscalYear

        return (
            FiscalYear.objects.filter(
                org=self,
                is_closed=False,
            )
            .order_by("start_date")
            .first()
        )
