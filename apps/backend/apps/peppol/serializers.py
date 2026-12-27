"""Serializers for the Peppol/InvoiceNow module."""

from typing import Any

from rest_framework import serializers


class PeppolSettingsSerializer(serializers.Serializer[dict[str, Any]]):
    """Typed payload for the Peppol settings PATCH (P7/F-10 — the pre-P7
    raw setattr crashed on a non-numeric retry_attempts).

    P263 (the audits' OPS-01/H04/AUDIT-H03 arm): the AP onboarding
    fields. The model has carried the columns since P81 — the
    serializer never exposed them, so a PATCH carrying the AP
    credentials returned ``updated_fields: []`` (plain DRF drops
    undeclared keys) and the tenant-facing onboarding was a silent
    no-op. The api key is WRITE-ONLY (never rendered); the URL is
    HTTPS-only (it is the credential carrier); the legalEntityId is
    numeric (the Storecove DocumentSubmission contract)."""

    enabled = serializers.BooleanField(required=False)
    participant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    auto_transmit = serializers.BooleanField(required=False)
    access_point_provider = serializers.CharField(max_length=50, required=False, allow_blank=True)
    retry_attempts = serializers.IntegerField(min_value=0, max_value=10, required=False)
    access_point_url = serializers.URLField(required=False, allow_blank=True)
    access_point_api_key = serializers.CharField(
        max_length=255, required=False, allow_blank=True, write_only=True
    )
    access_point_client_id = serializers.CharField(
        max_length=100, required=False, allow_blank=True, write_only=True
    )
    access_point_legal_entity_id = serializers.CharField(
        max_length=100, required=False, allow_blank=True
    )

    def validate_access_point_url(self, value: str) -> str:
        """The AP endpoint is HTTPS-only — it carries the credential."""
        if value and not value.startswith("https://"):
            from common.exceptions import ValidationError

            raise ValidationError(
                "The access point URL must be HTTPS (it carries the API "
                "key — a plaintext endpoint is never acceptable).",
                code="ap_url_must_be_https",
            )
        return value

    def validate_access_point_legal_entity_id(self, value: str) -> str:
        """The Storecove legalEntityId is numeric (the real
        DocumentSubmission contract's mandatory field)."""
        if value and not (value.strip().isascii() and value.strip().isdigit()):
            from common.exceptions import ValidationError

            raise ValidationError(
                "The access point legal entity ID must be numeric (the "
                "Storecove legalEntityId contract).",
                code="ap_legal_entity_id_not_numeric",
            )
        return value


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


def _coverage_boundary_guard(
    data: Any, known: frozenset[str]
) -> dict[str, Any]:
    """P286/F1 (reports 4's F-L02 / 6's L01): the coverage POST
    boundary's own honesty. The pre-P286 raw-dict paths let an UNKNOWN
    KEY pass silently (a typo — ``documentdate`` for ``document_date``
    — was dropped on the floor and the DEFAULT applied, creating wrong
    statutory evidence with a 201) and let a non-scalar value reach the
    service's ``str()`` coercion (``counterparty_name`` as a dict was
    STORED as the literal ``"{'nested': 'dict'}"``). The guard refuses
    both, typed; the SERVICE keeps every domain rule (the single
    source of truth — §3 decision 6 of the P286 plan).
    """
    from common.exceptions import ValidationError

    if not isinstance(data, dict):
        raise ValidationError(
            "The coverage payload must be a JSON object.",
            code="coverage_invalid_payload",
        )
    unknown = sorted(set(data) - known)
    if unknown:
        raise ValidationError(
            "Unknown coverage field(s): "
            f"{', '.join(unknown)} — the vocabulary is fixed.",
            code="coverage_unknown_field",
        )
    for key, value in data.items():
        if value is not None and not isinstance(
            value, (str, int, float, bool)
        ):
            raise ValidationError(
                f"The {key} must be a scalar value (a string, number, "
                "or boolean) — objects and arrays are refused.",
                code="coverage_invalid_field_type",
            )
    return dict(data)


class _CoverageBoundarySerializer(serializers.Serializer[dict[str, Any]]):
    """The boundary-guard base: the vocabulary rides the class
    attribute; ``to_internal_value`` is the guard + the pass-through
    (the service's domain validation stays the only domain owner)."""

    VOCABULARY: frozenset[str] = frozenset()

    def to_internal_value(self, data: Any) -> dict[str, Any]:
        return _coverage_boundary_guard(data, self.VOCABULARY)


class CoverageDeclarationBoundarySerializer(_CoverageBoundarySerializer):
    """The manual declaration POST's boundary (the
    ``declare_document`` service vocabulary, verbatim)."""

    VOCABULARY = frozenset(
        {
            "direction",
            "channel",
            "document_type",
            "document_ref",
            "document_date",
            "counterparty_name",
            "counterparty_uen",
            "supply_type",
            "net_amount",
            "gst_amount",
            "evidence_ref",
            "submitted_at",
            "exclusion_reason",
        }
    )


class CoverageEvidenceBoundarySerializer(_CoverageBoundarySerializer):
    """The manual-evidence UPGRADE POST's boundary (the one-shot
    evidence fill's narrower vocabulary)."""

    VOCABULARY = frozenset(
        {
            "direction",
            "document_type",
            "document_ref",
            "evidence_ref",
            "submitted_at",
        }
    )


class CoverageSupersedeBoundarySerializer(_CoverageBoundarySerializer):
    """The controlled-correction POST's boundary (the declaration
    vocabulary + the correction's own reason key)."""

    VOCABULARY = CoverageDeclarationBoundarySerializer.VOCABULARY | {
        "supersession_reason"
    }
