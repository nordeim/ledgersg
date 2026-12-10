"""P102/M-03 — the PDPA surface's serializers.

ADDITIVE-only shapes: the consent record envelope (the lifecycle
fields), the grant/withdraw inputs, the clearance probe, and the
subject-access request (POST never GET — the identifier never lands in
a URL or the audit request_path).
"""

from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.core.models import ConsentRecord, PdpaBreachLog


class ConsentRecordSerializer(serializers.ModelSerializer[ConsentRecord]):
    """The consent-history row (the live + the closed records)."""

    is_live = serializers.SerializerMethodField()

    class Meta:
        model = ConsentRecord
        fields = [
            "id",
            "purpose",
            "channel",
            "granted_at",
            "source",
            "withdrawn_at",
            "withdrawn_reason",
            "superseded_at",
            "is_live",
        ]
        read_only_fields = fields

    def get_is_live(self, obj: ConsentRecord) -> bool:
        return obj.is_live


class ConsentGrantSerializer(serializers.Serializer[dict[str, Any]]):
    """The grant input: the purpose defaults MARKETING (the only
    consentable purpose today — transactional purpose is statutory /
    by-contract)."""

    purpose = serializers.ChoiceField(choices=["MARKETING"], default="MARKETING")
    channel = serializers.ChoiceField(choices=["EMAIL", "SMS", "PHONE"])
    source = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")


class ConsentWithdrawSerializer(serializers.Serializer[dict[str, Any]]):
    """The withdrawal input: a reason is good practice, never required."""

    reason = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class MarketingClearanceSerializer(serializers.Serializer[dict[str, Any]]):
    """The DNC clearance probe's report (the typed reasons name the
    blocking gates)."""

    contact_id = serializers.CharField()
    channel = serializers.CharField()
    cleared = serializers.BooleanField()
    reasons = serializers.ListField(child=serializers.CharField())
    consent_granted = serializers.BooleanField()
    do_not_contact = serializers.BooleanField()
    # P152/H-03: the registry channels require the DNC-check evidence
    # (the attestation block carries the receipt when it exists).
    attestation_required = serializers.BooleanField()
    dnc_attestation = serializers.DictField(required=False, allow_null=True)


class DNCCheckSerializer(serializers.Serializer[dict[str, Any]]):
    """P152/H-03: record the statutory DNC-registry check — the
    evidence (source + ticket) the registry channels' clearance
    requires."""

    source = serializers.CharField(max_length=100)
    ticket = serializers.CharField(max_length=100)


class SubjectAccessSerializer(serializers.Serializer[dict[str, Any]]):
    """The subject-access request: an email (the individual's
    identifier) — POST never GET."""

    email = serializers.EmailField()


class BreachLogSerializer(serializers.ModelSerializer[PdpaBreachLog]):
    """P104/B — the s26 record row (the log + assessment envelope).

    P107 — the clock pair + the derived ``clock_status`` (the DPO's
    warning surface: NOT_RUNNING / NOTIFIED / OVERDUE / DUE_IN_N_DAYS).
    """

    is_significant_scale = serializers.SerializerMethodField()
    reported_by_email = serializers.CharField(source="reported_by.email", read_only=True)
    clock_status = serializers.SerializerMethodField()

    class Meta:
        model = PdpaBreachLog
        fields = [
            "id",
            "reported_by_email",
            "discovered_at",
            "breach_class",
            "affected_count",
            "is_significant_scale",
            "description",
            "containment_action",
            "assessment_outcome",
            "pdpc_notified_at",
            "individuals_notified_at",
            "assessed_notifiable_at",
            "pdpc_due_at",
            "clock_status",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_is_significant_scale(self, obj: PdpaBreachLog) -> bool:
        return obj.is_significant_scale

    def get_clock_status(self, obj: PdpaBreachLog) -> str:
        return obj.clock_status()


class BreachLogCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """The log input: the discovery clock, the s26A class, the scale
    count, the minimised description (+ the containment action)."""

    discovered_at = serializers.DateTimeField()
    breach_class = serializers.ChoiceField(
        choices=[
            "UNAUTHORISED_ACCESS",
            "UNAUTHORISED_DISCLOSURE",
            "LOSS",
            "ALTERATION",
            "DESTRUCTION",
        ]
    )
    affected_count = serializers.IntegerField(min_value=0)
    description = serializers.CharField()
    containment_action = serializers.CharField(required=False, allow_blank=True, default="")


class BreachLogAssessSerializer(serializers.Serializer[dict[str, Any]]):
    """The assessment input: the s26B outcome + the two optional duty
    stamps (NOT_NOTIFIABLE carries neither; NOTIFIABLE_PDPC may carry
    the PDPC stamp; the individuals-included outcome may carry both)."""

    assessment_outcome = serializers.ChoiceField(
        choices=[
            "NOT_NOTIFIABLE",
            "NOTIFIABLE_PDPC",
            "NOTIFIABLE_PDPC_INDIVIDUALS",
        ]
    )
    pdpc_notified_at = serializers.DateTimeField(required=False, allow_null=True, default=None)
    individuals_notified_at = serializers.DateTimeField(
        required=False, allow_null=True, default=None
    )
