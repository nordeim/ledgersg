"""P102/M-03 — the PDPA surface's serializers.

ADDITIVE-only shapes: the consent record envelope (the lifecycle
fields), the grant/withdraw inputs, the clearance probe, and the
subject-access request (POST never GET — the identifier never lands in
a URL or the audit request_path).
"""

from __future__ import annotations

from rest_framework import serializers

from apps.core.models import ConsentRecord


class ConsentRecordSerializer(serializers.ModelSerializer):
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


class ConsentGrantSerializer(serializers.Serializer):
    """The grant input: the purpose defaults MARKETING (the only
    consentable purpose today — transactional purpose is statutory /
    by-contract)."""

    purpose = serializers.ChoiceField(choices=["MARKETING"], default="MARKETING")
    channel = serializers.ChoiceField(choices=["EMAIL", "SMS", "PHONE"])
    source = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")


class ConsentWithdrawSerializer(serializers.Serializer):
    """The withdrawal input: a reason is good practice, never required."""

    reason = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class MarketingClearanceSerializer(serializers.Serializer):
    """The DNC clearance probe's report (the typed reasons name the
    blocking gates)."""

    contact_id = serializers.CharField()
    channel = serializers.CharField()
    cleared = serializers.BooleanField()
    reasons = serializers.ListField(child=serializers.CharField())
    consent_granted = serializers.BooleanField()
    do_not_contact = serializers.BooleanField()


class SubjectAccessSerializer(serializers.Serializer):
    """The subject-access request: an email (the individual's
    identifier) — POST never GET."""

    email = serializers.EmailField()
