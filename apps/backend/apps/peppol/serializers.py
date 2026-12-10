"""Serializers for the Peppol/InvoiceNow module."""

from typing import Any

from rest_framework import serializers


class PeppolSettingsSerializer(serializers.Serializer[dict[str, Any]]):
    """Typed payload for the Peppol settings PATCH (P7/F-10 — the pre-P7
    raw setattr crashed on a non-numeric retry_attempts)."""

    enabled = serializers.BooleanField(required=False)
    participant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    auto_transmit = serializers.BooleanField(required=False)
    access_point_provider = serializers.CharField(max_length=50, required=False, allow_blank=True)
    retry_attempts = serializers.IntegerField(min_value=0, max_value=10, required=False)


class PeppolAckSerializer(serializers.Serializer[dict[str, Any]]):
    """P103/M-08 — the typed ack-ingest payload.

    The reference is EXACTLY ONE of ``peppol_message_id`` /
    ``iras_submission_id`` (the exactly-one validator; the service's
    own conflict guard backstops it), the ``decision`` is the
    ACCEPTED/REJECTED pair, and the optional ``mlr_status`` overrides
    the decision-derived stamp (the AP relay may carry the MLR's own
    status vocabulary — it lands verbatim as evidence).
    """

    peppol_message_id = serializers.UUIDField(required=False, allow_null=True)
    iras_submission_id = serializers.CharField(
        max_length=100, required=False, allow_blank=True, allow_null=True
    )
    decision = serializers.ChoiceField(choices=["ACCEPTED", "REJECTED"])
    mlr_status = serializers.CharField(max_length=50, required=False, allow_blank=True)
    reason = serializers.CharField(max_length=500, required=False, allow_blank=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        message_id = attrs.get("peppol_message_id")
        iras_id = attrs.get("iras_submission_id")
        if not message_id and not iras_id:
            from common.exceptions import ValidationError

            raise ValidationError(
                "exactly one of peppol_message_id or iras_submission_id is required",
                code="ack_reference_conflict",
            )
        return attrs
