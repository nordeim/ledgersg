"""
GST serializers for LedgerSG.

Serializers for TaxCode and GSTReturn models.
"""

from decimal import ROUND_DOWN, Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.core.models import GSTReturn, TaxCode


class TaxCodeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for tax code list views."""

    rate_display = serializers.SerializerMethodField()
    is_system = serializers.SerializerMethodField()

    class Meta:
        model = TaxCode
        fields = [
            "id",
            "code",
            "name",
            "rate",
            "rate_display",
            "is_gst_charged",
            "is_active",
            "is_system",
            "f5_supply_box",
            "f5_purchase_box",
            "f5_tax_box",
            "effective_from",
        ]
        read_only_fields = ["id"]

    def get_rate_display(self, obj: TaxCode) -> str:
        """Get formatted rate display."""
        if obj.rate is None:
            return "N/A"
        return f"{obj.rate * 100:.0f}%"

    def get_is_system(self, obj: TaxCode) -> bool:
        """Check if this is a system tax code (org_id is null)."""
        return obj.org_id is None


class TaxCodeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for tax code views."""

    is_system = serializers.SerializerMethodField()

    class Meta:
        model = TaxCode
        fields = [
            "id",
            "code",
            "name",
            "rate",
            "is_gst_charged",
            "description",
            "is_active",
            "is_system",
            "f5_supply_box",
            "f5_purchase_box",
            "f5_tax_box",
            "effective_from",
            "effective_to",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_is_system(self, obj: TaxCode) -> bool:
        """Check if this is a system tax code (org_id is null)."""
        return obj.org_id is None


class TaxCodeCreateSerializer(serializers.Serializer):
    """Serializer for creating a tax code."""

    code = serializers.CharField(max_length=10)
    name = serializers.CharField(max_length=100)
    rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False, allow_null=True)
    is_gst_charged = serializers.BooleanField()
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    f5_supply_box = serializers.IntegerField(required=False, allow_null=True)
    f5_purchase_box = serializers.IntegerField(required=False, allow_null=True)
    f5_tax_box = serializers.IntegerField(required=False, allow_null=True)

    def validate_code(self, value: str) -> str:
        """Validate tax code format."""
        value = value.upper().strip()
        if not value:
            raise serializers.ValidationError("Tax code is required.")
        if len(value) < 2:
            raise serializers.ValidationError("Tax code must be at least 2 characters.")
        return value

    def validate_rate(self, value: Decimal) -> Decimal:
        """Validate GST rate."""
        if value is not None and (value < 0 or value > 1):
            raise serializers.ValidationError("Rate must be between 0 and 1 (e.g., 0.09 for 9%).")
        return value


class TaxCodeUpdateSerializer(serializers.Serializer):
    """Serializer for updating a tax code."""

    name = serializers.CharField(max_length=100, required=False)
    rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False, allow_null=True)
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    is_active = serializers.BooleanField(required=False)

    # P17/BE-M6: mirror the create path's 0..1 gate — the DB's
    # chk_rate_range must never be the first line of defense (a raw
    # CheckViolation surfaces as a 500, the exact class this repo has
    # systematically eliminated).
    def validate_rate(self, value: Decimal) -> Decimal:
        """Validate GST rate."""
        if value is not None and (value < 0 or value > 1):
            raise serializers.ValidationError("Rate must be between 0 and 1 (e.g., 0.09 for 9%).")
        return value


class GSTCalculationRequestSerializer(serializers.Serializer):
    """Serializer for GST calculation request."""

    amount = serializers.DecimalField(max_digits=15, decimal_places=4)
    tax_code = serializers.CharField(
        required=False,
        max_length=10,
        help_text="IRAS tax code (e.g. 'SR') — resolved to the rate in force.",
    )
    # Legacy alias: the field always held a tax CODE (never a UUID) — kept as
    # a string so existing callers are not broken by the canonical rename.
    tax_code_id = serializers.CharField(
        required=False,
        max_length=10,
        help_text="Deprecated alias of tax_code; holds the code (e.g. 'SR').",
    )
    document_date = serializers.DateField(
        required=False,
        allow_null=True,
        help_text="Resolve the rate in force on this date (default: today).",
    )
    rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False, allow_null=True)
    is_bcrs_deposit = serializers.BooleanField(default=False)

    def validate(self, data):
        """Validate that either a tax code or an explicit rate is provided."""
        if not data.get("tax_code") and not data.get("tax_code_id") and data.get("rate") is None:
            raise serializers.ValidationError("Either tax_code or rate must be provided.")
        return data


class LineGSTCalculationSerializer(serializers.Serializer):
    """Serializer for line item GST calculation."""

    id = serializers.CharField(required=False)
    amount = serializers.DecimalField(max_digits=15, decimal_places=4)
    rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False)
    is_bcrs_deposit = serializers.BooleanField(default=False)
    # P96/A10: the server-side resolution path — a line that names its
    # tax code resolves the rate from the DATED row (the document's
    # issue_date); a client-sent rate that disagrees with the resolved
    # rate is rejected (never a silent stale snapshot).
    tax_code_id = serializers.UUIDField(required=False)


class DocumentGSTCalculationSerializer(serializers.Serializer):
    """Serializer for document GST calculation."""

    lines = LineGSTCalculationSerializer(many=True)
    default_rate = serializers.DecimalField(
        max_digits=5, decimal_places=4, required=False, default=Decimal("0.09")
    )
    # P96/A10: the date the document is (or will be) issued — the rate
    # resolution basis. Absent means TODAY (the preview's natural date).
    issue_date = serializers.DateField(required=False)


class GSTReturnListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for GST return list views."""

    days_until_due = serializers.SerializerMethodField()
    net_gst = serializers.SerializerMethodField()

    class Meta:
        model = GSTReturn
        fields = [
            "id",
            "return_type",
            "period_start",
            "period_end",
            "filing_due_date",
            "status",
            "days_until_due",
            "net_gst",
        ]

    def get_days_until_due(self, obj: GSTReturn) -> int:
        """Get days until due date."""
        if not obj.filing_due_date:
            return 0
        return (obj.filing_due_date - timezone.localdate()).days

    def get_net_gst(self, obj: GSTReturn) -> str:
        """Get net GST amount."""
        return str(obj.box8_net_gst or Decimal("0.00"))


class GSTReturnDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for GST return views."""

    boxes = serializers.SerializerMethodField()
    filing = serializers.SerializerMethodField()
    filing_amounts = serializers.SerializerMethodField()
    # P108/D: the de-minimis flag (IRAS: net GST payable/refundable
    # under S$5 is not collected or refunded — and not carried forward).
    # P108/E: the statutory warnings list (pure instance arithmetic,
    # zero extra queries).
    # P109/D: the partial-exemption apportionment block — the stored
    # workings (the residual pool, the basis values, the whole-percent
    # recovery rate, the apportioned claim, the reg-28 flag).
    net_gst_de_minimis = serializers.SerializerMethodField()
    warnings = serializers.SerializerMethodField()
    apportionment = serializers.SerializerMethodField()

    class Meta:
        model = GSTReturn
        fields = [
            "id",
            "return_type",
            "period_start",
            "period_end",
            "filing_due_date",
            "status",
            "notes",
            "boxes",
            "filing",
            "filing_amounts",
            "net_gst_de_minimis",
            "warnings",
            "apportionment",
            "computed_at",
            "reviewed_at",
            "filed_at",
            "created_at",
            "updated_at",
        ]

    # P99/A11: the box keys of the current IRAS F5 form — all 21, in form
    # order. The exact subledger figures stay in `boxes`; the whole-dollar
    # filing presentation (IRAS filing practice — see get_filing_amounts)
    # rides alongside in `filing_amounts`.
    _BOX_KEYS = (
        "box1_std_rated_supplies",
        "box2_zero_rated_supplies",
        "box3_exempt_supplies",
        "box4_total_supplies",
        "box5_total_taxable_purchases",
        "box6_output_tax",
        "box7_input_tax_claimable",
        "box8_net_gst",
        "box9_imports_under_schemes",
        "box10_tourist_refund",
        "box11_bad_debt_relief",
        "box12_pre_reg_input_tax",
        "box13_total_revenue",
        "box14_reverse_charge_supplies",
        "box15_electronic_marketplace",
        "box16_lvg_marketplace",
        "box17_lvg_own_supply",
        "box18_net_gst_copy",
        "box19_deferred_import_gst",
        "box20_total_tax",
        "box21_imports_under_scheme",
    )

    # The non-tax VALUE boxes the IRAS F5/F7 filing practice reports in
    # whole dollars (cents dropped toward zero, never rounded up); the tax
    # boxes keep their exact figures.
    _WHOLE_DOLLAR_BOXES = frozenset(
        {
            "box1_std_rated_supplies",
            "box2_zero_rated_supplies",
            "box3_exempt_supplies",
            "box5_total_taxable_purchases",
            "box13_total_revenue",
            "box14_reverse_charge_supplies",
            "box15_electronic_marketplace",
            "box16_lvg_marketplace",
            "box17_lvg_own_supply",
            "box21_imports_under_scheme",
        }
    )

    def get_boxes(self, obj: GSTReturn) -> dict:
        """Get F5 box values (IRAS convention; see return_service)."""
        return {
            "box1_std_rated_supplies": str(obj.box1_std_rated_supplies or 0),
            "box2_zero_rated_supplies": str(obj.box2_zero_rated_supplies or 0),
            "box3_exempt_supplies": str(obj.box3_exempt_supplies or 0),
            "box4_total_supplies": str(obj.box4_total_supplies or 0),
            "box5_total_taxable_purchases": str(obj.box5_total_taxable_purchases or 0),
            "box6_output_tax": str(obj.box6_output_tax or 0),
            "box7_input_tax_claimable": str(obj.box7_input_tax_claimable or 0),
            "box8_net_gst": str(obj.box8_net_gst or 0),
            "box9_imports_under_schemes": str(obj.box9_imports_under_schemes or 0),
            "box10_tourist_refund": str(obj.box10_tourist_refund or 0),
            "box11_bad_debt_relief": str(obj.box11_bad_debt_relief or 0),
            "box12_pre_reg_input_tax": str(obj.box12_pre_reg_input_tax or 0),
            "box13_total_revenue": str(obj.box13_total_revenue or 0),
            "box14_reverse_charge_supplies": str(obj.box14_reverse_charge_supplies or 0),
            "box15_electronic_marketplace": str(obj.box15_electronic_marketplace or 0),
            "box16_lvg_marketplace": str(obj.box16_lvg_marketplace or 0),
            "box17_lvg_own_supply": str(obj.box17_lvg_own_supply or 0),
            "box18_net_gst_copy": str(obj.box18_net_gst_copy or 0),
            "box19_deferred_import_gst": str(obj.box19_deferred_import_gst or 0),
            "box20_total_tax": str(obj.box20_total_tax or 0),
            "box21_imports_under_scheme": str(obj.box21_imports_under_scheme or 0),
        }

    def get_filing_amounts(self, obj: GSTReturn) -> dict[str, str]:
        """The whole-dollar FILING presentation (P99/A11).

        IRAS filing practice (the F7-concession guidance): the non-tax
        VALUE boxes (1, 2, 3, 5, 13, 14, 15, 16, 17, 21) are filed in
        whole dollars — cents dropped toward zero, never rounded — while
        the tax boxes keep their exact figures. The exact subledger
        figures stay available in `boxes`; this presentation is what the
        filer transcribes onto the myTax form.
        """
        amounts: dict[str, str] = {}
        for key in self._BOX_KEYS:
            value = getattr(obj, key) or Decimal("0")
            if key in self._WHOLE_DOLLAR_BOXES:
                # truncate toward zero — cents dropped, not rounded
                whole = value.quantize(Decimal("1"), rounding=ROUND_DOWN)
                amounts[key] = str(int(whole))
            else:
                amounts[key] = str(value.quantize(Decimal("0.01")))
        return amounts

    def get_filing(self, obj: GSTReturn) -> dict:
        """Get filing information."""
        return {
            "filed_at": obj.filed_at.isoformat() if obj.filed_at else None,
            "filed_by": str(obj.filed_by_id) if obj.filed_by_id else None,
            "iras_confirmation": obj.iras_confirmation or None,
        }

    def get_net_gst_de_minimis(self, obj: GSTReturn) -> bool:
        """P108/D (R1-I-02): IRAS — net GST payable/refundable under S$5
        is not collected or refunded, and is not carried forward. The
        read surface flags it so the filer knows why nothing is due.
        The $5 boundary itself is collected ("less than $5").
        """
        net = obj.box8_net_gst or Decimal("0")
        return abs(net) < Decimal("5.00")

    def get_warnings(self, obj: GSTReturn) -> list[str]:
        """P108/E + P109/D: the statutory warnings, pure instance
        arithmetic (zero extra queries — the query-budget doctrine).
        The apportionment note: exempt supplies (box3) and reverse
        charge (box14) in the SAME period mark the partially-exempt
        population. P109 rewrites the P108 blanket clause for the new
        reality: the RESIDUAL input-tax leg IS modelled now (the
        standard method — see the apportionment block); the
        directly-exempt attribution leg stays unmodelled.
        """
        warnings: list[str] = []
        exempt = obj.box3_exempt_supplies or Decimal("0")
        reverse_charge = obj.box14_reverse_charge_supplies or Decimal("0")
        if exempt > 0 and reverse_charge > 0:
            warnings.append(
                "Exempt supplies and reverse charge are both present this "
                "period — the partially-exempt population. Residual input "
                "tax is apportioned by the standard method (see the "
                "apportionment block); input tax directly attributable to "
                "exempt supplies is not modelled — compute it externally "
                "and file the difference via the box override (with "
                "workings in the override reason)."
            )
        # P109/D: the reg-28 note — the De Minimis rule DISCLOSES (all
        # input tax MAY be claimable) but never auto-claims; the
        # longer-period test and the reg 26/27 exclusions are operator
        # determinations (the box-override path with the REVIEWED gate
        # is the filing remedy).
        if obj.de_minimis_satisfied:
            warnings.append(
                "De Minimis rule (IRAS reg 28) satisfied — all input tax "
                "may be claimable this period (verify the reg 26/27 "
                "exclusions and the longer-period test). The computed Box 7 "
                "keeps the apportioned figure; claim the full amount via "
                "the box override with workings."
            )
        return warnings

    def get_apportionment(self, obj: GSTReturn) -> dict:
        """P109/D: the stored workings of the standard-method
        apportionment (IRAS e-Tax Guide "GST: Partial Exemption and
        Input Tax Recovery") — the residual input-tax pool, the basis
        values (taxable = box1 + box2, total = box4), the WHOLE-percent
        recovery rate (para 7.2), the apportioned claim feeding Box 7,
        and the reg-28 flag. Instance arithmetic on the stored columns
        only — zero extra queries. Money values quantize to the 2-dp
        quantum (the boxes dict's own convention).
        """
        taxable = (obj.box1_std_rated_supplies or Decimal("0")) + (
            obj.box2_zero_rated_supplies or Decimal("0")
        )
        return {
            "residual_input_tax": str(
                (obj.residual_input_tax or Decimal("0")).quantize(Decimal("0.01"))
            ),
            "taxable_supplies": str(taxable.quantize(Decimal("0.01"))),
            "total_supplies": str(
                (obj.box4_total_supplies or Decimal("0")).quantize(Decimal("0.01"))
            ),
            "recovery_rate": obj.apportionment_rate,
            "apportioned_input_tax": str(
                (obj.apportioned_input_tax or Decimal("0")).quantize(Decimal("0.01"))
            ),
            "de_minimis_satisfied": obj.de_minimis_satisfied,
        }


class GSTReturnCreateSerializer(serializers.Serializer):
    """Serializer for creating GST return periods."""

    filing_frequency = serializers.ChoiceField(choices=["MONTHLY", "QUARTERLY"])
    start_date = serializers.DateField()
    periods = serializers.IntegerField(min_value=1, max_value=24, default=12)


class GSTReturnFileSerializer(serializers.Serializer):
    """Serializer for filing a GST return."""

    filing_reference = serializers.CharField(max_length=50, required=False, allow_blank=True)
    boxes = serializers.DictField(required=False)
    # P14/H-05b: REQUIRED (>= 10 chars at the service layer) whenever box
    # overrides are present — the evidence trail for filed figures that
    # diverge from the computed subledger.
    override_reason = serializers.CharField(max_length=500, required=False, allow_blank=True)


class GSTReturnAmendSerializer(serializers.Serializer):
    """Serializer for amending a GST return."""

    reason = serializers.CharField(max_length=500)


class GSTReturnPaymentSerializer(serializers.Serializer):
    """Serializer for recording GST payment."""

    payment_date = serializers.DateField()
    payment_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    payment_reference = serializers.CharField(max_length=100)
