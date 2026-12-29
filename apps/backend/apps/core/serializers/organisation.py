"""
Organisation serializers for LedgerSG.

Serializers for Organisation, FiscalYear, FiscalPeriod, Role, and UserOrganisation.
"""

from datetime import date, timedelta
from typing import Any

from django.utils import timezone
from rest_framework import serializers

from apps.core.models import (
    EmailInvitation,
    FiscalPeriod,
    FiscalYear,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.core.validators import validate_gst_reg_number, validate_uen
from common.currency import normalize_currency_code


def ensure_uen_available(uen: str | None, exclude_org: Organisation | None = None) -> None:
    """P10 (found during the live e2e gate): core.organisation.uen is
    UNIQUE at the DB level, but nothing validated it — a taken UEN surfaced
    as an unhandled IntegrityError (500) on create and both PATCH paths.
    Guard at the validation layer so it is a 400 field error instead.

    Blank UENs skip the check: the DB collides on '' too (VARCHAR UNIQUE,
    and the ORM writes '' for blank), which is a schema-modeling gap
    (multiple NULLs are allowed, multiple '' are not) — deferred to the
    debt register rather than changing the wire contract here.

    P237/M06 (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08 — the
    neutral duplicate copy): the pre-P237 message ("An organisation
    with this UEN already exists.") answered any caller's
    is-this-UEN-registered probe — the existence oracle the reports
    condemned. The copy is now NEUTRAL: the refusal states the UEN
    cannot be registered here and that verified entity ownership is
    required; it never confirms whether the UEN is taken. The
    duplicate PROTECTION (the check + the DB UNIQUE constraint) is
    unchanged; the claim-then-verify lifecycle stays REGISTERED.

    P240/M06-deeper (ADR-P240): the lifecycle landed — the gate now
    consults the lazy sweeper FIRST: a PENDING (unverified) claim
    past its window has EXPIRED and its reservation RELEASED (the
    org row's uen returned to the pool) — the freed UEN passes the
    gate, the legitimate entity re-claiming WITHOUT database edits
    (the audit's own acceptance line). A live PENDING/VERIFIED claim
    and a LEGACY (pre-rung, no claim row) holding still refuse with
    the SAME neutral copy — the oracle stays shut.
    """
    if not uen:
        return
    # P240: the lazy expiry materialises BEFORE the availability read
    # — an expired unverified reservation is no reservation at all.
    from apps.core.services.uen_claim_service import release_expired_claims

    release_expired_claims()
    qs = Organisation.objects.filter(uen=uen)
    if exclude_org is not None:
        qs = qs.exclude(pk=exclude_org.pk)
    if qs.exists():
        raise serializers.ValidationError(
            {
                "uen": (
                    "This UEN cannot be registered here — verified entity "
                    "ownership is required. If this is your entity's UEN, "
                    "complete ownership verification with the operator."
                )
            }
        )


class OrganisationSerializer(serializers.ModelSerializer[Organisation]):
    # P221 (A3-M05 / LSG-04): the honest label — the IGDS declaration is
    # the operator own claim ("declared", not IRAS-verified); the
    # IRAS-verified state is a future vocabulary slot no channel yet
    # carries (never invented).
    igds_verification = serializers.SerializerMethodField()
    igds_approval_reference = serializers.CharField(read_only=True)
    igds_approval_date = serializers.DateField(read_only=True)
    igds_attestation_text = serializers.CharField(read_only=True)

    def get_igds_verification(self, obj: Organisation) -> str:
        return "declared" if obj.igds_approved else "none"

    """Serializer for Organisation model."""

    fy_start_month = serializers.IntegerField(min_value=1, max_value=12)

    class Meta:
        model = Organisation
        fields = [
            "id",
            "name",
            "legal_name",
            "uen",
            "entity_type",
            "gst_registered",
            "gst_registration_regime",
            "gst_reg_number",
            "gst_reg_date",
            # P207 (F-02 + F-07): the IGDS approval + the filing
            # frequency finally surface in the org payload — the
            # onboarding seam's own visibility rows.
            "igds_approved",
            # P221 (A3-M05): the honest label + the evidence triple in
            # the org payload (the declaration labelled as declared,
            # not IRAS-verified).
            "igds_verification",
            "igds_approval_reference",
            "igds_approval_date",
            "igds_attestation_text",
            "gst_filing_frequency",
            "peppol_participant_id",
            "invoicenow_enabled",
            "fy_start_month",
            "base_currency",
            "is_active",
            "address_line_1",
            "address_line_2",
            "city",
            "postal_code",
            "country",
            "contact_email",
            "contact_phone",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class OrganisationCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating a new organisation."""

    name = serializers.CharField(max_length=255)
    legal_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    uen = serializers.CharField(max_length=20, required=False, allow_blank=True)
    entity_type = serializers.CharField(max_length=50, required=False, allow_blank=True)
    gst_registered = serializers.BooleanField(default=False)
    gst_reg_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    gst_reg_date = serializers.DateField(required=False, allow_null=True)
    fy_start_month = serializers.IntegerField(min_value=1, max_value=12, default=1)
    # P34/BE-P34-M1: the ISO-4217 vocabulary — the pre-P34 field checked
    # only max_length, so a 2-char "US" or a typo like "XYZ" reached the
    # database and propagated into the P33 currency-truth surfaces.
    base_currency = serializers.CharField(min_length=3, max_length=3, default="SGD")
    # P7/F-3: no `address` here — the Organisation model has address_line_1/2,
    # city, postal_code, country (declaring a phantom field crashed
    # Organisation.objects.create(**kwargs) with a TypeError -> 500; the
    # PATCH path fixed the same lie in P6/F-10).
    contact_email = serializers.EmailField(required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=50, required=False, allow_blank=True)

    def validate_base_currency(self, value: str) -> str:
        """P34/BE-P34-M1: an active ISO-4217 code, case-normalised."""
        normalized = normalize_currency_code(value)
        if normalized is None:
            raise serializers.ValidationError(
                "base_currency must be an active ISO-4217 currency code (e.g. SGD, USD, EUR)."
            )
        return normalized

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate GST registration fields + identity-number formats.

        P226 (LSG10-L04, the 2026-12-16 report 2): unknown payload keys
        refuse with a typed 400 — the pre-P226 shape accepted-then-
        dropped them (``gst_filing_frequency: MONTHLY`` returned 201
        while the org silently defaulted QUARTERLY, and a later monthly
        F5 create was refused — the exact class P223 closed for the
        settings PATCH, left open on the create path).
        """
        # P226/LSG10-L04: the unknown-key gate (a plain DRF Serializer
        # ignores undeclared keys by design — the create must refuse
        # them instead of silently dropping)
        known_fields = set(self.fields)
        unknown = set(self.initial_data) - known_fields if isinstance(
            self.initial_data, dict
        ) else set()
        if unknown:
            raise serializers.ValidationError(
                {
                    key: (
                        f"'{key}' is not a create field — it is not "
                        "declared on OrganisationCreateSerializer and "
                        "was previously accepted-then-dropped (a silent "
                        "no-op)."
                        + (
                            " The organisation's filing frequency is set "
                            "via the org-settings PATCH surface "
                            "(PATCH /api/v1/{org_id}/settings/ with "
                            "gst_filing_frequency)."
                            if key == "gst_filing_frequency"
                            else ""
                        )
                    )
                    for key in sorted(unknown)
                }
            )
        if data.get("gst_registered"):
            if not data.get("gst_reg_number"):
                raise serializers.ValidationError(
                    {
                        "gst_reg_number": (
                            "GST registration number is required when GST is registered."
                        )
                    }
                )
            if not data.get("gst_reg_date"):
                raise serializers.ValidationError(
                    {"gst_reg_date": "GST registration date is required when GST is registered."}
                )


        # P207 (F-07, audit 1's Low — the date half): the GST
        # registration-date bound — a date more than 30 days in the
        # future refuses (the audit's own "2099-01-01" repro; a
        # near-future effective-date registration within the tolerance
        # passes; past dates unchanged). The registration date is a
        # past-or-recently-effective statutory fact, never an open
        # horizon.
        _reg_date = data.get("gst_reg_date")
        if isinstance(_reg_date, date) and _reg_date > (
            timezone.localdate() + timedelta(days=30)
        ):
            raise serializers.ValidationError(
                {
                    "gst_reg_date": (
                        "GST registration date cannot be more than 30 days "
                        "in the future — IRAS registration takes effect on a "
                        "known or recently-announced date, never an open "
                        "horizon (the 2026-12-13 audit's F-07)."
                    )
                }
            )

        # P14/M-1: format-validate the identity numbers (three ACRA UEN
        # formats; the IRAS M-form in both documented lengths, or the
        # UEN form — the pre-P14 create path accepted "garbage!!" and
        # the register path's startswith("M") rejected valid UEN-form
        # GST numbers).
        uen = (data.get("uen") or "").strip().upper()
        if uen and not validate_uen(uen):
            raise serializers.ValidationError(
                {
                    "uen": (
                        "UEN must match an ACRA format: 8 digits + letter "
                        "(business), 9 digits + letter (local company), or "
                        "T/S + YY + 2 letters + 4 digits + letter (other "
                        "entities). Format validation only — the check "
                        "letter is not verified against official records "
                        "(P196: ACRA publishes no checksum algorithm)."
                    )
                }
            )
        gst_number = (data.get("gst_reg_number") or "").strip().upper()
        if gst_number and not validate_gst_reg_number(gst_number):
            raise serializers.ValidationError(
                {
                    "gst_reg_number": (
                        "GST registration number must be the IRAS M-form "
                        "(M + 7 or 8 digits + check letter) or a valid "
                        "UEN. Format validation only — the check letter "
                        "is not verified against official records."
                    )
                }
            )

        # P10: DB-level uen UNIQUE must surface as a 400 field error, not
        # an IntegrityError 500.
        # P16/BE-L7: store the NORMALIZED form — validation ran on
        # uen.strip().upper() but the raw value kept a lowercase tail,
        # dodging the case-sensitive UNIQUE pre-check on storage.
        if data.get("uen"):
            data["uen"] = data["uen"].strip().upper()
        if data.get("gst_reg_number"):
            data["gst_reg_number"] = data["gst_reg_number"].strip().upper()
        ensure_uen_available(data.get("uen"))
        return data


def _normalize_uen_fields(data: dict[str, Any]) -> dict[str, Any]:
    """P17/BE-M3: normalize + format-validate UEN/GST identity fields on
    EVERY write path (create already does this — the two PATCH paths stored
    raw, unvalidated values and dodged the case-sensitive duplicate
    pre-check). Mirrors the create-path block: strip/upper, ACRA forms,
    both M-form GST lengths.
    """
    uen = (data.get("uen") or "").strip().upper()
    if uen:
        if not validate_uen(uen):
            raise serializers.ValidationError(
                {
                    "uen": (
                        "UEN must match an ACRA format: 8 digits + letter "
                        "(business), 9 digits + letter (local company), or "
                        "T/S + YY + 2 letters + 4 digits + letter (other "
                        "entities). Format validation only — the check "
                        "letter is not verified against official records "
                        "(P196: ACRA publishes no checksum algorithm)."
                    )
                }
            )
        data["uen"] = uen
    elif "uen" in data and data["uen"] is not None:
        data["uen"] = ""
    gst = (data.get("gst_reg_number") or "").strip().upper()
    if gst:
        if not validate_gst_reg_number(gst):
            raise serializers.ValidationError(
                {
                    "gst_reg_number": (
                        "GST registration number must be the IRAS M-form "
                        "(M + 7 or 8 digits + check letter) or a valid UEN."
                    )
                }
            )
        data["gst_reg_number"] = gst
    return data


class GSTRegistrationSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for GST registration."""

    gst_reg_number = serializers.CharField(max_length=20)
    gst_reg_date = serializers.DateField()

    def validate_gst_reg_number(self, value: str) -> str:
        """Validate GST registration number format.

        P14/M-1: the honest format check — the IRAS M-form (M + 7 or 8
        digits + check letter) OR the UEN form (IRAS "Invoicing customers"
        shows the UEN-form example 123456789A). The pre-P14
        startswith("M") accepted garbage like "M123" and rejected every
        valid UEN-form GST number.
        """
        cleaned = value.strip().upper()
        if not validate_gst_reg_number(cleaned):
            raise serializers.ValidationError(
                "GST registration number must be the IRAS M-form "
                "(M + 7 or 8 digits + check letter) or a valid UEN."
            )
        return cleaned


class FiscalYearSerializer(serializers.ModelSerializer[FiscalYear]):
    """Serializer for FiscalYear model."""

    class Meta:
        model = FiscalYear
        fields = ["id", "label", "start_date", "end_date", "is_closed", "closed_at", "created_at"]
        read_only_fields = ["id", "created_at", "closed_at"]


class FiscalPeriodSerializer(serializers.ModelSerializer[FiscalPeriod]):
    """Serializer for FiscalPeriod model."""

    fiscal_year = FiscalYearSerializer(read_only=True)

    class Meta:
        model = FiscalPeriod
        fields = [
            "id",
            "fiscal_year",
            "label",
            "period_number",
            "start_date",
            "end_date",
            "is_open",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class RoleSerializer(serializers.ModelSerializer[Role]):
    """Serializer for Role model."""

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "description",
            "can_manage_org",
            "can_manage_users",
            "can_manage_coa",
            "can_create_invoices",
            "can_approve_invoices",
            "can_void_invoices",
            "can_create_journals",
            "can_manage_banking",
            "can_file_gst",
            "can_view_reports",
            "can_export_data",
            "can_view_contact_pii",
            "is_system",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_system", "created_at", "updated_at"]


class UserOrganisationSerializer(serializers.ModelSerializer[UserOrganisation]):
    """Serializer for UserOrganisation model."""

    user_email = serializers.CharField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = UserOrganisation
        fields = [
            "id",
            "user_email",
            "user_full_name",
            "role",
            "role_name",
            "is_default",
            "accepted_at",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class OrganisationMemberSerializer(serializers.ModelSerializer[UserOrganisation]):
    """Serializer for organisation members."""

    user_email = serializers.CharField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)
    role = RoleSerializer(read_only=True)

    class Meta:
        model = UserOrganisation
        fields = [
            "id",
            "user_email",
            "user_full_name",
            "role",
            "is_default",
            "accepted_at",
            "created_at",
        ]


class OrganisationSettingsSerializer(serializers.Serializer[Organisation]):
    """Typed, allowlisted payload for the organisation settings PATCH
    (P7/F-10 — the pre-P7 raw setattr crashed on invalid values and let
    any member change core configuration)."""

    name = serializers.CharField(max_length=255, required=False)
    legal_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    uen = serializers.CharField(max_length=20, required=False, allow_blank=True)
    entity_type = serializers.ChoiceField(choices=Organisation.ENTITY_TYPES, required=False)
    base_currency = serializers.CharField(min_length=3, max_length=3, required=False)
    fy_start_month = serializers.IntegerField(min_value=1, max_value=12, required=False)
    gst_registered = serializers.BooleanField(required=False)
    # P203 (the ADR-P202 execution contract): the registration-regime
    # class — a ChoiceField over the model's own vocabulary (the
    # P11/M-5 doctrine: a vocabulary field is a ChoiceField, never
    # free text that violates the DB CHECK with an IntegrityError
    # 500). The P194/M-08 rider: the regime is the tax-registration
    # shape, so the settings PATCH demands the fresh step-up window
    # (the GST-critical subset — the vocabulary module's own row).
    gst_registration_regime = serializers.ChoiceField(
        choices=Organisation.REGIME_CLASSES, required=False
    )
    gst_reg_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    peppol_participant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    invoicenow_enabled = serializers.BooleanField(required=False)

    # P11/M-5: vocabulary fields become ChoiceFields (free text violated
    # the DB CHECKs with IntegrityError 500s), timezone matches the DB's
    # VARCHAR(50) (the old 63 produced DataError 500s), and GST
    # registration is consistency-checked against the instance-merged
    # effective values (chk_gst_consistency 500s otherwise).
    GST_SCHEME_CHOICES = (
        "standard",
        "cash",
        "margin",
        "STANDARD",
        "CASH",
        "MARGIN",
    )
    # P227 (V7): semi_annual drops from the WRITABLE vocabulary —
    # create_return_periods refuses it with the typed
    # filing_frequency_conflict (the P201 legacy doctrine) and
    # current_prescribed_period silently degrades it to calendar
    # quarters; an org POSTed into that state is unservable. The DB
    # CHECK stays permissive for PRE-EXISTING legacy rows (the P201
    # doctrine — its own gate writes one directly to prove the typed
    # conflict), and the model's legacy label entries stay for reads.
    GST_FILING_FREQUENCY_CHOICES = (
        "monthly",
        "quarterly",
        "MONTHLY",
        "QUARTERLY",
    )

    gst_scheme = serializers.ChoiceField(choices=GST_SCHEME_CHOICES, required=False)
    gst_filing_frequency = serializers.ChoiceField(
        choices=GST_FILING_FREQUENCY_CHOICES, required=False
    )
    # P207 (F-02, audit 1's Medium): the IGDS approval write surface —
    # the Import GST Deferment Scheme approval finally reaches the API
    # (pre-P207 it was read-only at the model/DB: no serializer, service,
    # view or UI wrote it — an IGDS-approved customer could not be
    # onboarded). Under the gst_settings step-up scope (the tax-
    # registration shape); the IRAS monthly obligation is enforced at
    # validate() (the force + the hard-monthly refusal).
    igds_approved = serializers.BooleanField(required=False)
    # P221 (A3-M05 / LSG-04): the IGDS approval evidence triple — the
    # reference + date are REQUIRED inputs when the flag flips ON (the
    # Comptroller approval is a statutory fact, never a bare boolean);
    # the attestation text is the operator own optional note.
    igds_approval_reference = serializers.CharField(
        max_length=100, required=False, allow_null=True, allow_blank=True
    )
    igds_approval_date = serializers.DateField(
        required=False, allow_null=True
    )
    igds_attestation_text = serializers.CharField(
        max_length=500, required=False, allow_null=True, allow_blank=True
    )
    # P217 (LSG-M02 — the live no-op PATCH): the deregistration date
    # joins the SETTINGS write surface — the F8 final-return creation's
    # own dependency (its error text points here).
    gst_dereg_date = serializers.DateField(required=False, allow_null=True)
    # Was max_length=63 — the schema column is VARCHAR(50).
    timezone = serializers.CharField(max_length=50, required=False, allow_blank=True)
    gst_reg_date = serializers.DateField(required=False, allow_null=True)

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Re-run the GST-consistency pair on instance-merged values.

        chk_gst_consistency: gst_registered requires gst_reg_number AND
        gst_reg_date. A PATCH flipping gst_registered on must carry (or
        the instance must already hold) both.
        """
        # P17/BE-M3: identity fields normalize + validate on PATCH too.
        data = _normalize_uen_fields(data)
        instance = self.instance
        # P223 (report 5's LSG8-M03 — the false-success class): an
        # UNKNOWN key in the payload is the typed 400
        # ``unknown_settings_key`` — DRF's default silently drops
        # undeclared keys, so the PATCH answered 200 "Settings updated
        # successfully" with ``updated_fields: []`` for a typo'd or
        # client-drifted key (the audit's live-proven E20: the caller
        # believes a write happened that never did). The declared-field
        # set below IS the allowlist; additive fields extend it here.
        if self.context.get("settings_patch") and self.initial_data is not None:
            _known = set(self.fields.keys())
            _unknown = set(self.initial_data.keys()) - _known
            if _unknown:
                raise serializers.ValidationError(
                    {
                        "non_field_errors": (
                            f"Unknown settings key(s) {sorted(_unknown)} — "
                            "the settings PATCH accepts only its declared "
                            "fields; nothing was written."
                        )
                    }
                )
        # P164 (the typing slice): the instance-merged read shape — a
        # typed dict, then the explicit .get reads (mypy cannot infer
        # attribute access on a plain dict literal's keys).
        if instance is not None:
            effective: dict[str, Any] = {
                "gst_registered": instance.gst_registered,
                "gst_reg_number": instance.gst_reg_number,
                "gst_reg_date": instance.gst_reg_date,
                "gst_scheme": instance.gst_scheme,
                "gst_filing_frequency": instance.gst_filing_frequency,
                # P207 (F-02): the IGDS seam joins the instance-merged
                # effective set (the approval's own consistency pair).
                "igds_approved": instance.igds_approved,
                # P221: the honest label + the evidence read-back;
                # P223 (LSG8-L01): the label rides the truthful rule
                # — "declared" only on an approved org, else "none"
                "igds_verification": (
                    "declared" if instance.igds_approved else "none"
                ),
                "igds_approval_reference": instance.igds_approval_reference,
                "igds_approval_date": instance.igds_approval_date,
                "igds_attestation_text": instance.igds_attestation_text,
                # P217: the deregistration date joins the effective
                # set (set-requires-gst_registered reads the merged
                # truth, the IGDS seam's own convention).
                "gst_dereg_date": instance.gst_dereg_date,
            }
            effective.update({k: v for k, v in data.items() if k in effective})
        # P217: the deregistration consistency — setting a
        # gst_dereg_date presupposes a GST registration (the IGDS
        # seam's own family; the F8 creation's own dependency).
        _dereg = effective.get("gst_dereg_date")
        if _dereg is not None and not effective.get("gst_registered"):
            raise serializers.ValidationError(
                {
                    "gst_dereg_date": (
                        "A GST deregistration date requires a GST-registered "
                        "organisation — register for GST first (the F8 final "
                        "return's own dependency)."
                    )
                }
            )
        # P223 (report 5's LSG8-M03 — the impossible chronology): a
        # deregistration date EARLIER than the registration date is a
        # record that cannot be true — the typed 400 (the audit's
        # live-proven E19: a 2025-01-01 dereg against a 2026-01-01
        # registration landed 200). The instance-merged effective pair
        # (a PATCH carrying only the dereg date reads the instance's
        # own registration date).
        if _dereg is not None:
            _regd = effective.get("gst_reg_date")
            if _regd is not None and _dereg < _regd:
                raise serializers.ValidationError(
                    {
                        "gst_dereg_date": (
                            "The GST deregistration date cannot precede the "
                            f"registration date {_regd.isoformat()} — the "
                            "statutory chronology is registration then "
                            "cancellation (IRAS: file the F8 within 30 days "
                            "of ceasing to be registered, never before "
                            "registration itself)."
                        )
                    }
                )
        # P208 (R8-L2, audit 4's Low): the frequency-transition
        # control — the settings PATCH can no longer change
        # MONTHLY <-> QUARTERLY while live (DRAFT/COMPUTED/
        # REVIEWED) returns exist: the period boundaries were laid
        # under the old calendar and a mid-flight change creates
        # the mixed-calendar the audit traced. The census rides the
        # repo's own live-status triple (the _live_outstanding_f5s
        # vocabulary). The caller's OWN frequency word alone fires
        if (
            "gst_filing_frequency" in data
            and instance is not None
            and data["gst_filing_frequency"] != instance.gst_filing_frequency
        ):
            from apps.core.models import GSTReturn

            live = GSTReturn.objects.filter(
                org_id=instance.id,
                status__in=("DRAFT", "COMPUTED", "REVIEWED"),
            ).count()
            if live:
                raise serializers.ValidationError(
                    {
                        "gst_filing_frequency": (
                            f"Cannot change the filing frequency while "
                            f"{live} live return(s) (DRAFT/COMPUTED/"
                            "REVIEWED) exist — their period boundaries "
                            "were laid under the current calendar (the "
                            "R8-L2 mixed-calendar control). Close or "
                            "file the live returns first (the "
                            "amendment flow is the correction path), "
                            "then change the frequency — the calendar "
                            "regenerates cleanly."
                        )
                    }
                )
        if effective.get("gst_registered"):
            if not effective.get("gst_reg_number"):
                raise serializers.ValidationError(
                    {
                        "gst_reg_number": (
                            "GST registration number is required when GST is registered."
                        )
                    }
                )
            if not effective.get("gst_reg_date"):
                raise serializers.ValidationError(
                    {"gst_reg_date": "GST registration date is required when GST is registered."}
                )

        # P207 (F-07, the settings-PATCH half): the same 30-day future
        # bound, instance-merged — a PATCH with a far-future date
        # refuses identically (the audit's own repro path).
        _reg_date = effective.get("gst_reg_date")
        if isinstance(_reg_date, date) and _reg_date > (
            timezone.localdate() + timedelta(days=30)
        ):
            raise serializers.ValidationError(
                {
                    "gst_reg_date": (
                        "GST registration date cannot be more than 30 days "
                        "in the future — IRAS registration takes effect on a "
                        "known or recently-announced date, never an open "
                        "horizon (the 2026-12-13 audit's F-07)."
                    )
                }
            )

        # P221 (A3-M05 / LSG-04) + P223 (report 6's LSG8-M05 — the
        # evidence-only bypass): the IGDS evidence requirement — the
        # approval flip ON demands its evidence: the Comptroller
        # approval reference (IRAS requires Comptroller approval; a
        # bare boolean is the evidence-free self-declaration the
        # finding names) + the effective date (not in the future —
        # the P206 org-today convention). The un-approval clears the
        # triple (the row's own coherence; the DB CHECK's own truth).
        # P223: the rules run whenever ANY IGDS key rides the payload
        # AND the instance-merged state is approved — an evidence-only
        # write (a future date, a NULL date) on an approved org is the
        # same statutory incoherence the flip-on gate refuses (the
        # audit's live-proven bypass: a 2027 date then a NULL date
        # both landed 200 with the approval still active).
        _igds_keys_in_payload = (
            "igds_approved",
            "igds_approval_reference",
            "igds_approval_date",
            "igds_attestation_text",
        )
        _any_igds_key = any(k in data for k in _igds_keys_in_payload)
        _merged_approved = bool(effective.get("igds_approved"))
        if _any_igds_key and _merged_approved:
            # the effective evidence triple the write must leave
            # behind — the payload's own value where present, the
            # instance's where not
            _ref = (
                data["igds_approval_reference"]
                if "igds_approval_reference" in data
                else effective.get("igds_approval_reference")
            )
            if _ref is None or not str(_ref).strip():
                raise serializers.ValidationError(
                    {
                        "igds_approval_reference": (
                            "The IGDS approval requires its evidence: the "
                            "Comptroller approval reference (IRAS requires "
                            "Comptroller approval for IGDS — a bare "
                            "self-declaration is not the approval)."
                        )
                    }
                )
            _apprd = (
                data["igds_approval_date"]
                if "igds_approval_date" in data
                else effective.get("igds_approval_date")
            )
            if _apprd is None:
                raise serializers.ValidationError(
                    {
                        "igds_approval_date": (
                            "The IGDS approval requires its effective "
                            "date (the Comptroller approval date)."
                        )
                    }
                )
            from django.utils import timezone as _dj_tz

            if _apprd > _dj_tz.localdate():
                raise serializers.ValidationError(
                    {
                        "igds_approval_date": (
                            "The approval date cannot be in the future "
                            "— the Comptroller approval is a past fact."
                        )
                    }
                )
            if "igds_approval_reference" in data:
                data["igds_approval_reference"] = str(_ref).strip()
        if "igds_approved" in data:
            _turning_on = data["igds_approved"] and (
                instance is None or not instance.igds_approved
            )
            if _turning_on:
                _ref = data.get("igds_approval_reference")
                if not _ref:
                    raise serializers.ValidationError(
                        {
                            "igds_approval_reference": (
                                "The IGDS approval requires its evidence: the "
                                "Comptroller approval reference (IRAS requires "
                                "Comptroller approval for IGDS — a bare "
                                "self-declaration is not the approval)."
                            )
                        }
                    )
                _ref = str(_ref).strip()
                if not _ref:
                    raise serializers.ValidationError(
                        {
                            "igds_approval_reference": (
                                "The approval reference cannot be blank."
                            )
                        }
                    )
                data["igds_approval_reference"] = _ref
                _apprd = data.get("igds_approval_date")
                if _apprd is None:
                    raise serializers.ValidationError(
                        {
                            "igds_approval_date": (
                                "The IGDS approval requires its effective "
                                "date (the Comptroller approval date)."
                            )
                        }
                    )
                from django.utils import timezone as _dj_tz

                if _apprd > _dj_tz.localdate():
                    raise serializers.ValidationError(
                        {
                            "igds_approval_date": (
                                "The approval date cannot be in the future "
                                "— the Comptroller approval is a past fact."
                            )
                        }
                    )
            elif not data["igds_approved"]:
                # the un-approval clears the evidence triple (the
                # withdrawn approval carries no live evidence)
                data["igds_approval_reference"] = None
                data["igds_approval_date"] = None
                data["igds_attestation_text"] = None
        # P207 (F-02): the IGDS pair — the approval requires GST
        # registration (the chk_igds_requires_gst DB CHECK surfaces as
        # the typed 400 here, never the IntegrityError 500 — the P11/M-5
        # doctrine).
        if effective.get("igds_approved") and not effective.get("gst_registered"):
            raise serializers.ValidationError(
                {
                    "igds_approved": (
                        "IGDS approval requires GST registration — register "
                        "the organisation for GST first (chk_igds_requires_gst)."
                    )
                }
            )

        # P207 (F-02): the IRAS monthly obligation — IGDS-approved
        # businesses file MONTHLY (the audit's own fix text: "force
        # filing_frequency=MONTHLY when set"). Three shapes:
        # (a) the payload itself carries a non-monthly frequency while
        #     IGDS stands (instance or payload) — the contradiction is
        #     REFUSED loudly, never silently overridden;
        # (b) the approval PATCH without a frequency word on a
        #     non-monthly org — the statutory FORCE (updated_fields
        #     names both);
        # (c) a MONTHLY org — nothing to do.
        _monthly = ("monthly", "MONTHLY")
        if effective.get("igds_approved"):
            if "gst_filing_frequency" in data and data[
                "gst_filing_frequency"
            ] not in _monthly:
                raise serializers.ValidationError(
                    {
                        "gst_filing_frequency": (
                            "IGDS-approved organisations file monthly "
                            "(IRAS); the frequency cannot move off MONTHLY "
                            "while the IGDS approval stands."
                        )
                    }
                )
            if (
                "igds_approved" in data
                and effective.get("gst_filing_frequency") not in _monthly
            ):
                # the silent force: the approval PATCH without a
                # frequency word moves the org to MONTHLY (the statutory
                # obligation rides the approval)
                data["gst_filing_frequency"] = "MONTHLY"
        return data


class OrganisationUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Typed allowlist for the organisation DETAIL PATCH (P11/M-5).

    The raw allowlist let entity_type='PTE_LTD' (DB CHECK),
    base_currency='SGDD' (CHAR(3)) and country='SGP' (CHAR(2)) reach the
    database as IntegrityError/DataError 500s.
    """

    name = serializers.CharField(max_length=255, required=False)
    legal_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    uen = serializers.CharField(max_length=20, required=False, allow_blank=True)
    entity_type = serializers.ChoiceField(choices=Organisation.ENTITY_TYPES, required=False)
    address_line_1 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=10, required=False, allow_blank=True)
    country = serializers.CharField(min_length=2, max_length=2, required=False)
    contact_email = serializers.EmailField(required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=50, required=False, allow_blank=True)
    base_currency = serializers.CharField(min_length=3, max_length=3, required=False)
    peppol_participant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    invoicenow_enabled = serializers.BooleanField(required=False)

    def validate_base_currency(self, value: str) -> str:
        """P34/BE-P34-M1: an active ISO-4217 code, case-normalised."""
        normalized = normalize_currency_code(value)
        if normalized is None:
            raise serializers.ValidationError(
                "base_currency must be an active ISO-4217 currency code (e.g. SGD, USD, EUR)."
            )
        return normalized

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """P17/BE-M3: the detail PATCH normalizes + format-validates the
        UEN/GST identity fields exactly like create — the raw path stored
        unnormalized values and dodged the case-sensitive duplicate
        pre-check in the view.

        P324/M-3 (r5's live exhibit, the P223 settings twin): an
        UNKNOWN key in the payload is the typed 400 — DRF's default
        silently drops undeclared keys, so the PATCH answered 200 with
        the field never written (r5's exhibit: gst_filing_frequency
        and gst_dereg_date both dropped, both PATCHes 200 — the user
        believed the monthly filing / the deregistration was
        recorded). The declared-field set below IS the allowlist; the
        refusal is whole-payload (never a partial apply)."""
        if self.initial_data is not None and isinstance(self.initial_data, dict):
            _known = set(self.fields.keys())
            _unknown = set(self.initial_data.keys()) - _known
            if _unknown:
                raise serializers.ValidationError(
                    dict.fromkeys(
                        sorted(_unknown),
                        "Unsupported field on the organisation detail "
                        "PATCH — this endpoint does not write it (the "
                        "settings/registration surfaces own their own "
                        "fields); nothing in this payload was written.",
                    )
                )
        return _normalize_uen_fields(data)


# ─────────────────────────────────────────────────────────────────────────────
# P87/CORE — the membership-management surface (invite/accept/revoke/role)
# ─────────────────────────────────────────────────────────────────────────────


class MembershipSerializer(serializers.ModelSerializer[UserOrganisation]):
    """The org roster row (P87): a membership with its member, role, and
    invitation state — ``is_active`` reads the model's property (the
    P87/F-14 fix: the doubled @property made any read a TypeError).
    P104/A: the roster carries the account-security state — the lock
    pair derived from the member user row (the unlock affordance is
    state-derived, never decorative)."""

    user_email = serializers.CharField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)
    user_locked = serializers.SerializerMethodField()
    user_locked_until = serializers.DateTimeField(
        source="user.locked_until", read_only=True, default=None
    )
    role = RoleSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    def get_user_locked(self, obj: UserOrganisation) -> bool:
        """The lock state as the login gate sees it: a live lock is a
        future ``locked_until`` (the expiry-or-cleared pair the gate
        consults) — an EXPIRED lock reads False (the gate's own
        semantics; the unlock view still clears it idempotently)."""
        locked_until = obj.user.locked_until
        if locked_until is None:
            return False
        return locked_until > timezone.now()

    class Meta:
        model = UserOrganisation
        fields = [
            "id",
            "user_email",
            "user_full_name",
            "user_locked",
            "user_locked_until",
            "role",
            "is_default",
            "invited_at",
            "invited_by",
            "accepted_at",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InviteMemberSerializer(serializers.Serializer[dict[str, Any]]):
    """The invite payload: an EXISTING user's email + a role id (the P87
    invite model — email-token invites for unregistered users are the
    registered future feature, documented in the plan + the API guide)."""

    email = serializers.EmailField(required=True)
    role_id = serializers.UUIDField(required=True)


class ChangeMemberRoleSerializer(serializers.Serializer[dict[str, Any]]):
    """The role-change payload (P87)."""

    role_id = serializers.UUIDField(required=True)


class EmailInvitationSerializer(serializers.ModelSerializer[EmailInvitation]):
    """The outstanding email-token invitation row (P89 — the roster
    envelope's ``pending_invitations`` array). The raw token is NEVER
    here — it is delivered by email only."""

    role = RoleSerializer(read_only=True)

    class Meta:
        model = EmailInvitation
        fields = [
            "id",
            "email",
            "role",
            "invited_at",
            "invited_by",
            "expires_at",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ClaimEmailInvitationSerializer(serializers.Serializer[dict[str, Any]]):
    """The claim payload (P89): the single-use token from the email."""

    token = serializers.CharField(required=True, min_length=16)
