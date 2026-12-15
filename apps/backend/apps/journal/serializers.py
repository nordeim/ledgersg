"""
Journal serializers for LedgerSG.

Serializers for JournalEntry and JournalLine models.
"""

from decimal import Decimal
from typing import Any

from rest_framework import serializers

from apps.core.models import JournalEntry, JournalLine


class JournalLineSerializer(serializers.ModelSerializer[JournalLine]):
    """Serializer for journal lines."""

    account_code = serializers.CharField(source="account.code", read_only=True)
    account_name = serializers.CharField(source="account.name", read_only=True)

    class Meta:
        model = JournalLine
        fields = [
            "id",
            "account_id",
            "account_code",
            "account_name",
            "description",
            "debit",
            "credit",
        ]


class JournalLineCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating journal lines."""

    account_id = serializers.UUIDField()
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    # P223 (report 5's LSG8-M02): the min_value pair — the DB's
    # chk_debit_xor_credit CHECK already refuses negatives; the bound
    # here surfaces it as the typed 400, never the 500 IntegrityError
    # (the audit's live-proven failure: a balanced -5/-5 pair died
    # the 500 on the DB CHECK).
    debit = serializers.DecimalField(
        max_digits=15, decimal_places=4, default=Decimal("0"),
        min_value=Decimal("0"),
    )
    credit = serializers.DecimalField(
        max_digits=15, decimal_places=4, default=Decimal("0"),
        min_value=Decimal("0"),
    )

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate that line has either debit or credit."""
        debit = Decimal(str(data.get("debit", 0)))
        credit = Decimal(str(data.get("credit", 0)))

        if debit == 0 and credit == 0:
            raise serializers.ValidationError("Line must have either debit or credit amount.")

        if debit != 0 and credit != 0:
            raise serializers.ValidationError("Line cannot have both debit and credit.")

        return data


class JournalEntryListSerializer(serializers.ModelSerializer[JournalEntry]):
    """Lightweight serializer for journal entry list views."""

    total_debits = serializers.SerializerMethodField()
    total_credits = serializers.SerializerMethodField()
    line_count = serializers.SerializerMethodField()

    class Meta:
        model = JournalEntry
        fields = [
            "id",
            "entry_number",
            "entry_date",
            "source_type",
            "narration",
            "posted_at",
            "total_debits",
            "total_credits",
            "line_count",
        ]

    def get_total_debits(self, obj: JournalEntry) -> str:
        """Get total debits."""
        total = sum(line.debit for line in obj.lines.all())
        return str(total)

    def get_total_credits(self, obj: JournalEntry) -> str:
        """Get total credits."""
        total = sum(line.credit for line in obj.lines.all())
        return str(total)

    def get_line_count(self, obj: JournalEntry) -> int:
        """Get number of lines."""
        return obj.lines.count()


class JournalEntryDetailSerializer(serializers.ModelSerializer[JournalEntry]):
    """Detailed serializer for journal entry views."""

    lines = JournalLineSerializer(many=True, read_only=True)
    totals = serializers.SerializerMethodField()
    source_document = serializers.SerializerMethodField()

    class Meta:
        model = JournalEntry
        fields = [
            "id",
            "entry_number",
            "fiscal_period_id",
            "entry_date",
            "source_type",
            "narration",
            "lines",
            "totals",
            "source_id",
            "source_document",
            "posted_at",
            "posted_by_id",
            "reversed_by_id",
        ]
        read_only_fields = [
            "id",
            "entry_number",
            "posted_at",
        ]

    def get_totals(self, obj: JournalEntry) -> dict[str, Any]:
        """Get entry totals."""
        lines = obj.lines.all()
        total_debits = sum(line.debit for line in lines)
        total_credits = sum(line.credit for line in lines)

        return {
            "total_debits": str(total_debits),
            "total_credits": str(total_credits),
            # P106 (audit 2's H-04): EXACT — the DB contract since
            # v1.2.7/P96-A17 (journal.validate_balance: v_diff <> 0
            # raises). The pre-P106 0.0001 tolerance advertised
            # balanced:true for entries the DB rejects at COMMIT.
            "balanced": total_debits == total_credits,
        }

    def get_source_document(self, obj: JournalEntry) -> dict[str, Any] | None:
        """Get source document info if exists."""
        if obj.source_id:
            from apps.core.models import InvoiceDocument

            try:
                invoice = InvoiceDocument.objects.get(id=obj.source_id)
                return {
                    "id": str(invoice.id),
                    "document_number": invoice.document_number,
                    "document_type": invoice.document_type,
                }
            except InvoiceDocument.DoesNotExist:
                pass
        return None


class JournalEntryCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating journal entries.

    P206 (audit 2026-12-13 report 2's R9-M1): the API create surface's
    ``source_type`` is MANUAL ALONE — the pre-P206 shape accepted the
    model's full twelve-word vocabulary, so a client could POST an
    entry typed ``SALES_INVOICE`` (or any system word) with no source
    document: the stored row carried a system-looking provenance, and
    the GL's GST control accounts could move without a Box 6 movement
    (the silent GL-to-F5 reconciliation break). The system vocabulary
    stays the SERVICES' own — the invoice/posting services write their
    ``source_type`` internally, never through this serializer.
    """

    entry_date = serializers.DateField()
    source_type = serializers.ChoiceField(
        choices=[
            ("MANUAL", "Manual Entry"),
        ],
        error_messages={
            "invalid_choice": (
                "The API's journal-create surface accepts MANUAL entries "
                "only — system source types (invoices, payments, "
                "reversals, year-end) are posted by their own services "
                "with their own provenance, never by a client payload."
            )
        },
    )
    narration = serializers.CharField(max_length=500)
    lines = JournalLineCreateSerializer(many=True)
    fiscal_period_id = serializers.UUIDField(required=False, allow_null=True)
    source_id = serializers.UUIDField(required=False, allow_null=True)

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate that debits equal credits."""
        lines = data.get("lines", [])

        total_debits = sum(Decimal(str(line.get("debit", 0))) for line in lines)
        total_credits = sum(Decimal(str(line.get("credit", 0))) for line in lines)

        # P106 (audit 2's H-04): EXACT equality — the DB contract since
        # v1.2.7/P96-A17 (trg defers to journal.validate_balance, which
        # raises on v_diff <> 0; the service layer posts FX residue as an
        # explicit 6990 rounding line so entries balance to the cent).
        # The pre-P106 0.0001 tolerance (P19/BE-D1's shape) predates that
        # contract: it waved a subquantum imbalance through validation
        # and surfaced it as a 500-class COMMIT failure.
        if total_debits != total_credits:
            raise serializers.ValidationError(
                f"Debits ({total_debits}) must equal credits ({total_credits})."
            )

        if len(lines) < 2:
            raise serializers.ValidationError("Journal entry must have at least 2 lines.")

        return data


class ReversalCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating reversal entries."""

    reversal_date = serializers.DateField()
    reason = serializers.CharField(max_length=500)
