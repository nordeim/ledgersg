"""
GST serializers for LedgerSG.

Serializers for TaxCode and GSTReturn models.
"""

from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from typing import Any

from django.utils import timezone
from rest_framework import serializers

from apps.core.models import GSTReturn, TaxCode


def _filed_days_late_p193(obj: "GSTReturn") -> int:
    """P193 (report 1's M-4): the derived filed-lateness magnitude —
    ``filed_at::date - filing_due_date`` for a FILED/AMENDED return
    that actually carries a filing timestamp; 0 in every other shape
    (unfiled, no due date, on-time). Shared by the List and Detail
    serializers so the two surfaces can never disagree."""
    if obj.status not in ("FILED", "AMENDED"):
        return 0
    if not obj.filing_due_date or not obj.filed_at:
        return 0
    filed_day = timezone.localtime(obj.filed_at).date()
    # lateness only: an early filing's negative difference clamps to 0
    # (the magnitude the audit asked for — "days_late derived from
    # filed_at::date > filing_due_date", never a "days early" reading)
    return max(0, (filed_day - obj.filing_due_date).days)


class TaxCodeListSerializer(serializers.ModelSerializer[TaxCode]):
    """Lightweight serializer for tax code list views.

    P196 (audit 1's L-3): ``is_current`` + ``effective_to`` join the
    row ADDITIVELY — the rate-history list's row-level truth a client
    keyed by ``code`` needs to pick today's row (the audit's own
    probe picked a legacy row silently). ``is_current`` is the ROW's
    own truth against TODAY, regardless of any ``effective_on``
    filter (a 2023 row returned by an as-of list honestly reads
    false); the default list stays the B-3/H-04 full-history contract
    and ``?effective_on=`` stays the picker's as-of affordance.
    """

    rate_display = serializers.SerializerMethodField()
    is_system = serializers.SerializerMethodField()
    is_current = serializers.SerializerMethodField()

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
            # P346 (the 2027-01-02_1 report's GSTA-09): the two statutory
            # flags the F5 engine and the InvoiceNow coverage ledger already
            # dispatch on — additive, so a client can identify a reverse-
            # charge / residual-input-tax code from the API itself.
            "is_reverse_charge",
            "is_residual_input_tax",
            "effective_from",
            # P196: the window's other bound + the row's own truth
            "effective_to",
            "is_current",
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

    def get_is_current(self, obj: TaxCode) -> bool:
        """The row's own truth: is this rate row in force TODAY?

        Never the filter's echo — with ``?effective_on=2023-06-01`` the
        returned 8% SR row reads ``is_current=false`` (in force THEN,
        not today): an as-of consumer can never mistake a historical
        row for a current one. Rows with no effective_from read current
        (the unbounded legacy shape).
        """
        from django.utils import timezone

        today = timezone.localdate()
        return not (
            (obj.effective_from is not None and obj.effective_from > today)
            or (obj.effective_to is not None and obj.effective_to < today)
        )


class TaxCodeDetailSerializer(serializers.ModelSerializer[TaxCode]):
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
            # P346 (GSTA-09): mirror the list serializer's additive flags
            "is_reverse_charge",
            "is_residual_input_tax",
            "effective_from",
            "effective_to",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_is_system(self, obj: TaxCode) -> bool:
        """Check if this is a system tax code (org_id is null)."""
        return obj.org_id is None


class TaxCodeCreateSerializer(serializers.Serializer[dict[str, Any]]):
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


class TaxCodeUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for updating a tax code.

    P236/V5 (LSG14-M01/LSG15-M10, verified live + source): the
    statutory family is DECLARED here as pass-through fields so the
    service seam's P226 write-once guard adjudicates each with the
    typed ``statutory_field_immutable`` 400 — pre-P236 the serializer
    modeled ``name/rate/description/is_active`` alone and a PATCH
    carrying any other statutory field answered 200 with the field
    silently dropped (and ``updated_at`` bumped on nothing).
    """

    name = serializers.CharField(max_length=100, required=False)
    rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False, allow_null=True)
    description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    is_active = serializers.BooleanField(required=False)

    # P236/V5: the statutory pass-through family — typed for honest
    # 400s on garbage, forwarded so the P226 service guard adjudicates
    # value-changes vs no-op resubmissions (the identical value passes,
    # the changed value refuses).
    code = serializers.CharField(max_length=10, required=False)
    f5_supply_box = serializers.IntegerField(required=False, allow_null=True)
    f5_purchase_box = serializers.IntegerField(required=False, allow_null=True)
    f5_tax_box = serializers.IntegerField(required=False, allow_null=True)
    is_gst_charged = serializers.BooleanField(required=False)
    is_input = serializers.BooleanField(required=False)
    is_output = serializers.BooleanField(required=False)
    effective_from = serializers.DateField(required=False, allow_null=True)
    effective_to = serializers.DateField(required=False, allow_null=True)

    # P17/BE-M6: mirror the create path's 0..1 gate — the DB's
    # chk_rate_range must never be the first line of defense (a raw
    # CheckViolation surfaces as a 500, the exact class this repo has
    # systematically eliminated).
    def validate_rate(self, value: Decimal) -> Decimal:
        """Validate GST rate."""
        if value is not None and (value < 0 or value > 1):
            raise serializers.ValidationError("Rate must be between 0 and 1 (e.g., 0.09 for 9%).")
        return value


class GSTCalculationRequestSerializer(serializers.Serializer[dict[str, Any]]):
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

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate that either a tax code or an explicit rate is provided.

        P251 (the plan's §2.2; the LSG18-L02 remainder — the strict
        allowlist the reporting seam got at P243): an unknown
        body-field NAME answers the field's own error naming the
        offending key and the accepted set — never a silent drop (a
        mistyped argument would otherwise yield a plausible-but-wrong
        statutory answer, the exact class the audit's is_inclusive
        probe proved live).
        """
        accepted = set(self.fields.keys())
        if hasattr(self, "initial_data"):
            try:
                supplied = set(self.initial_data.keys())
            except (AttributeError, TypeError):
                supplied = set()
        else:  # pragma: no cover — DRF always sets initial_data on data=
            supplied = set()
        unknown = supplied - accepted
        if unknown:
            raise serializers.ValidationError(
                {
                    "_request": (
                        f"Unknown request field(s) {sorted(unknown)} — this "
                        f"endpoint accepts {sorted(accepted)} (a mistyped "
                        "field name would silently compute the default "
                        "answer, a plausible-but-wrong statutory figure)."
                    )
                }
            )
        if not data.get("tax_code") and not data.get("tax_code_id") and data.get("rate") is None:
            raise serializers.ValidationError("Either tax_code or rate must be provided.")
        return data


class LineGSTCalculationSerializer(serializers.Serializer[dict[str, Any]]):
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


class DocumentGSTCalculationSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for document GST calculation."""

    lines = LineGSTCalculationSerializer(many=True)
    # P155/L-06 (audit 1's "remove the silent default"): the DRF
    # ``default=Decimal("0.09")`` dies here — an absent default_rate
    # passes through as None and the service refuses a rate-less line
    # with the typed gst_rate_missing (the opt-in preview contract).
    # allow_null keeps an explicit null the same honest statement.
    default_rate = serializers.DecimalField(
        max_digits=5, decimal_places=4, required=False, allow_null=True
    )
    # P96/A10: the date the document is (or will be) issued — the rate
    # resolution basis. Absent means TODAY (the preview's natural date).
    issue_date = serializers.DateField(required=False)


class GSTReturnListSerializer(serializers.ModelSerializer[GSTReturn]):
    """Lightweight serializer for GST return list views."""

    days_until_due = serializers.SerializerMethodField()
    # P160 (audit 2's I-04): the derived late flag — pure instance
    # arithmetic on the stored due date + status (zero extra queries;
    # IRAS assesses the penalties, the flag only says "past due").
    filing_late = serializers.SerializerMethodField()
    # P193 (report 1's M-4): the FILED-side twin — the durable lateness
    # evidence that no longer vanishes at the penalty moment.
    filed_late = serializers.SerializerMethodField()
    days_late = serializers.SerializerMethodField()
    net_gst = serializers.SerializerMethodField()
    # P275 Wave E (R8 §5.1's named residual): the honest disclosure —
    # a REQUESTED F7 whose five-year correction window closed during
    # the 14-day request lifetime still displays its filing_due_date,
    # but the deadlines read now discloses the closed window (the
    # file seam already refuses it — one policy, every surface).
    f7_window_closed = serializers.SerializerMethodField()

    class Meta:
        model = GSTReturn
        fields = [
            "id",
            "return_type",
            "period_start",
            "period_end",
            "filing_due_date",
            "status",
            "paid_at",
            "days_until_due",
            "filing_late",
            "filed_late",
            "days_late",
            "net_gst",
            "overdue",
            "f7_window_closed",
        ]

    def get_f7_window_closed(self, obj: GSTReturn) -> bool:
        """True only for an F7 row whose correction window has closed
        (the same helper the file/amend/request seams enforce —
        _f7_correction_window_close, never a second basis)."""
        if obj.return_type != "F7" or obj.period_end is None:
            return False
        from django.utils import timezone as dj_tz

        from apps.gst.services.return_service import _f7_correction_window_close

        return _f7_correction_window_close(obj.period_end) < dj_tz.localdate()

    def get_days_until_due(self, obj: GSTReturn) -> int:
        """Get days until due date."""
        if not obj.filing_due_date:
            return 0
        return (obj.filing_due_date - timezone.localdate()).days

    def get_filing_late(self, obj: GSTReturn) -> bool:
        """P160 (audit 2's I-04): the derived late flag — TRUE exactly
        when the return is UNFILED (not FILED/AMENDED) and its due
        date has passed. Pure instance arithmetic: the live clock
        against the stored due date, never a stored stamp (the
        refusal-to-invent doctrine — IRAS assesses penalties; the
        flag only says "past due, unfiled"). Due TODAY is not late;
        no due date is never late.
        """
        if not obj.filing_due_date:
            return False
        if obj.status in ("FILED", "AMENDED"):
            return False
        return obj.filing_due_date < timezone.localdate()

    def get_filed_late(self, obj: GSTReturn) -> bool:
        """P193 (report 1's M-4): the FILED-side twin — a filing made
        AFTER its due date keeps the durable lateness evidence. Derived
        from the stored ``filed_at`` vs ``filing_due_date`` (both are
        the statutory record's own facts; IRAS assesses the penalties,
        the flag only discloses them). The P160 ``filing_late``
        contract above is UNCHANGED."""
        return _filed_days_late_p193(obj) > 0

    def get_days_late(self, obj: GSTReturn) -> int:
        """P193: the lateness magnitude — days between the due date
        and the filing; 0 for an on-time filing, an unfiled return,
        or a return with no due date."""
        return _filed_days_late_p193(obj)

    def get_net_gst(self, obj: GSTReturn) -> str:
        """Get net GST amount (P146/F-14: the 2dp presentation quantize —
        every other money surface quantizes; the raw 4dp storage figure
        never leaks)."""
        return str((obj.box8_net_gst or Decimal("0.00")).quantize(Decimal("0.01"),
            rounding=ROUND_HALF_UP))


    # P243 (ADR-8): the additive overdue flag — the deadline banner
    # renders the state (an unfiled return past its due date).
    overdue = serializers.SerializerMethodField()

    def get_overdue(self, obj: Any) -> bool:
        from django.utils import timezone as _tz

        due = getattr(obj, "filing_due_date", None)
        if due is None:
            return False
        try:
            return bool(due < _tz.localdate())
        except TypeError:
            return False


class GSTReturnDetailSerializer(serializers.ModelSerializer[GSTReturn]):
    """Detailed serializer for GST return views."""

    boxes = serializers.SerializerMethodField()
    filing = serializers.SerializerMethodField()
    filing_amounts = serializers.SerializerMethodField()
    # P206 (R8-L1): the payment evidence's declared carrier — the
    # ``get_payment`` method below finally has its field declaration
    # (the DRF contract: a SerializerMethodField needs BOTH the
    # declaration and the Meta row; the method alone rendered nothing).
    payment = serializers.SerializerMethodField()
    # P160 (audit 2's I-04): the derived late flag (the List
    # serializer's own method — the days_until_due precedent).
    filing_late = serializers.SerializerMethodField()
    # P193 (report 1's M-4): the filed-side twin pair.
    filed_late = serializers.SerializerMethodField()
    days_late = serializers.SerializerMethodField()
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
    # P111/B+C: the F7 error-disclosure + the F8 final-return disclosure
    # blocks — disclosure only, never filing blockers (the reg-28 doctrine).
    error_disclosure = serializers.SerializerMethodField()
    final_return_disclosure = serializers.SerializerMethodField()
    # P189/M-08: the F8's retained-asset schedule + the checklist (the
    # read surface — never a filing blocker) + the declaration echo
    retained_asset_schedule = serializers.SerializerMethodField()
    final_return_checklist = serializers.SerializerMethodField()
    # P319/D (r3's M-03, the UI-flow closure): the F8's RAW declaration
    # echo — the web declare-final surface's own prefill (the three
    # explicit declarations as stored; null for a non-F8 or an
    # unresolved pre-declare F8).
    retained_asset_declaration = serializers.SerializerMethodField()

    class Meta:
        model = GSTReturn
        fields = [
            "id",
            "return_type",
            "period_start",
            "period_end",
            "filing_due_date",
            "status",
            # P231 (LSG9-M03): the F7 supersession lineage — the
            # amendment-request lifecycle's own triple, READ-ONLY (the
            # service seam is the sole writer — the P229 cutoff
            # doctrine's own shape). NULL = a pre-rung row (the honest
            # legacy state).
            "source_return_id",
            "requested_at",
            "revision_no",
            "filing_late",
            "filed_late",
            "days_late",
            "notes",
            "boxes",
            "filing",
            "filing_amounts",
            "net_gst_de_minimis",
            "warnings",
            "apportionment",
            "error_disclosure",
            "final_return_disclosure",
            "retained_asset_schedule",
            "final_return_checklist",
            "retained_asset_declaration",
            # P151/H-02: the structured filing declaration — the API
            # consumer's receipt (the boxes as filed, the snapshot +
            # its SHA-256, the overrides/amendments arrays).
            "filing_declaration",
            "computed_at",
            "reviewed_at",
            "filed_at",
            # P206 (audit 2026-12-13 report 4's R8-L1): the payment
            # evidence joins the DETAIL read — the serializer's own
            # ``get_payment`` (the amount/reference/date triple, the
            # P149 evidence contract) finally rides ``Meta.fields``
            # alongside the settlement stamp. The unpaid row renders
            # ``payment: null`` / ``paid_at: null`` (the honest empty
            # state; the LIST carried the pair since P149).
            "payment",
            "paid_at",
            "created_at",
            "updated_at",

            "uen_claim_status",
        ]
        # P232 (Z8): the lineage triple is READ-ONLY by construction —
        # the ADR-P231 claim ("the service seam is the sole writer"),
        # enforced: a ModelSerializer's plain DateTimeField/IntegerField
        # defaults to WRITABLE, so the triple rides
        # ``read_only_fields`` (source_return_id's ReadOnlyField was
        # the only one of the three actually enforced pre-P232).
        read_only_fields = (
            "source_return_id",
            "requested_at",
            "revision_no",
        )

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
    # P160 (audit 1's L-05): Boxes 9-12 join the set — IRAS's literal
    # text: only Boxes 6 and 7 carry cents; "all other boxes" are whole
    # dollars. The scheme/manual boxes (imports under schemes, tourist
    # refund, bad-debt relief, pre-registration input tax) present
    # whole dollars like every other VALUE box.
    _WHOLE_DOLLAR_BOXES = frozenset(
        {
            "box1_std_rated_supplies",
            "box2_zero_rated_supplies",
            "box3_exempt_supplies",
            "box4_total_supplies",
            "box5_total_taxable_purchases",
            "box9_imports_under_schemes",
            "box10_tourist_refund",
            "box11_bad_debt_relief",
            "box12_pre_reg_input_tax",
            "box13_total_revenue",
            "box14_reverse_charge_supplies",
            "box15_electronic_marketplace",
            "box16_lvg_marketplace",
            "box17_lvg_own_supply",
            # P216 (report 4's L-05): the IGDS presentation tail —
            # Boxes 18/19/20 join the set. IRAS's own "Completing GST
            # returns" text: only Boxes 6 and 7 carry cents; "all
            # other boxes omit cents". The exact 4dp figures stay in
            # `boxes`; the filing presentation is what the filer
            # transcribes onto the myTax form.
            "box18_net_gst_copy",
            "box19_deferred_import_gst",
            "box20_total_tax",
            "box21_imports_under_scheme",
        }
    )

    def get_filing_late(self, obj: GSTReturn) -> bool:
        """P160 (audit 2's I-04): the List serializer's own derived
        flag — the shared contract (past due AND unfiled)."""
        if not obj.filing_due_date:
            return False
        if obj.status in ("FILED", "AMENDED"):
            return False
        return obj.filing_due_date < timezone.localdate()

    def get_filed_late(self, obj: GSTReturn) -> bool:
        """P193 (report 1's M-4): the Detail surface's filed-side twin
        — the shared derivation (the two surfaces never disagree)."""
        return _filed_days_late_p193(obj) > 0

    def get_days_late(self, obj: GSTReturn) -> int:
        """P193: the shared lateness magnitude."""
        return _filed_days_late_p193(obj)

    def get_boxes(self, obj: GSTReturn) -> dict[str, Any]:
        """Get F5 box values (IRAS convention; see return_service).

        P111/D: the boxes block carries the IGDS applicability —
        Boxes 18-21 are the IGDS section of the F5 (the e-Tax Guide's
        Appendix D); a non-IGDS org's form is the fifteen-box general
        shape, and the filer needs to know which form they hold.
        """
        from apps.core.models import Organisation

        igds = Organisation.objects.filter(id=obj.org_id).values_list(
            "igds_approved", flat=True
        ).first()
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
            "igds_section": "applicable" if igds else "not_applicable",
        }

    def get_filing_amounts(self, obj: GSTReturn) -> dict[str, str]:
        """The whole-dollar FILING presentation (P99/A11).

        IRAS filing practice (the F7-concession guidance): the non-tax
        VALUE boxes (1, 2, 3, 4, 5, 9-12, 13, 14, 15, 16, 17, 21 —
        P146/F-05 added Box 4, P160 added 9-12 per audit 1's L-05) are
        filed in whole dollars — cents dropped toward zero, never
        rounded — while the tax boxes keep their exact figures. The
        exact subledger figures stay available in `boxes`; this
        presentation is what the filer transcribes onto the myTax form.

        P160 (L-05): Box 4's filing figure is the SUM of the truncated
        Boxes 1+2+3 — the myTax auto-sum identity (the form derives
        Box 4 from the entered whole-dollar components, so the
        presentation must match what myTax itself will show, never the
        truncated 4dp own-figure).
        """
        amounts: dict[str, str] = {}
        for key in self._BOX_KEYS:
            value = getattr(obj, key) or Decimal("0")
            if key in self._WHOLE_DOLLAR_BOXES:
                # truncate toward zero — cents dropped, not rounded
                whole = value.quantize(Decimal("1"), rounding=ROUND_DOWN)
                amounts[key] = str(int(whole))
            else:
                amounts[key] = str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        # P160 (L-05): Box 4 = the sum of the truncated 1+2+3 (the
        # myTax auto-sum; the own-figure truncation is retired)
        amounts["box4_total_supplies"] = str(
            int(amounts["box1_std_rated_supplies"])
            + int(amounts["box2_zero_rated_supplies"])
            + int(amounts["box3_exempt_supplies"])
        )
        return amounts

    def get_filing(self, obj: GSTReturn) -> dict[str, Any]:
        """Get filing information."""
        return {
            "filed_at": obj.filed_at.isoformat() if obj.filed_at else None,
            "filed_by": str(obj.filed_by_id) if obj.filed_by_id else None,
            "iras_confirmation": obj.iras_confirmation or None,
        }

    def get_payment(self, obj: GSTReturn) -> dict[str, Any]:
        """P149/Leg A: the settlement evidence on the FILED record —
        quiet (None fields) while unpaid; one-shot once recorded.

        P226 (LSG10-L02, the 2026-12-16 report 2): ``paid_at`` renders
        the org-zone DATE the operator declared (the SGT date line the
        ``payment_date`` input carried), never the raw UTC instant of
        the stamp — midnight SGT re-serialised as UTC reads the
        PREVIOUS day (the audit's live off-by-one). The top-level
        ``paid_at`` field keeps the aware-timestamp shape (the DRF
        render, the API contract); this nested surface is the
        declared-date carrier."""
        from django.utils import timezone as dj_timezone

        return {
            "paid_at": (
                dj_timezone.localtime(obj.paid_at).date().isoformat()
                if obj.paid_at
                else None
            ),
            "payment_amount": (
                str(obj.payment_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                if obj.payment_amount is not None
                else None
            ),
            "payment_reference": obj.payment_reference or None,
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
        # P135 (audit 2's H-03, the envelope legs): the FX-fallback hard
        # warning. The count already rides the row + the compute log (P120),
        # the web F5-panel note (P124) and the REVIEWED filing gate (P125);
        # this list is the API half — every consumer of this serializer
        # (detail GET / generate POST — the audit's named "recompute-time
        # hard warning" / file POST / review / pay envelopes) carries the
        # entry, never just the bare int inside the apportionment block.
        # Instance arithmetic on the stored column only — zero extra
        # queries; quiet at 0 (the P124 design pin).
        fallback_rows = int(obj.legacy_fallback_rows or 0)
        if fallback_rows:
            warnings.append(
                f"{fallback_rows} legacy fallback row(s) in this period — "
                "unstamped document lines read via the transaction-currency "
                "fallback; the SGD statutory boxes may be misstated. "
                "Re-stamp the documents and recompute, or pass the REVIEWED "
                "transition before filing (filing with a non-zero count "
                "requires it) — never file the bare figure blind."
            )
        # P319/C (the 2026-12-27 audit report 3's M-02): the ZERO-BASIS
        # apportionment disclosure — a period with residual input tax
        # but NO supplies (compute_apportionment's fail-closed total<=0
        # lane — rate None) silently claimed nothing for the residual
        # (r3's live exhibit: the RC-only period, residual 36.00, Box 7
        # 0, recovery_rate null, warnings empty). The warning says so:
        # nothing was apportioned (no attribution basis this period),
        # and the operator must decide — the longer-period rate via the
        # box override with workings is the named remedy (the same
        # lane the De Minimis/reg-33 warnings already name). Quiet when
        # the residual is zero or a real rate exists.
        residual_input_tax = obj.residual_input_tax or Decimal("0")
        if residual_input_tax > 0 and obj.apportionment_rate is None:
            warnings.append(
                f"Residual input tax S${residual_input_tax} has NO "
                "attribution basis this period (no supplies — nothing was "
                "apportioned into Box 7). The operator must decide: a "
                "tax-approved longer-period rate may be claimable via the "
                "box override with workings (the same evidence-trail lane), "
                "or the residual waits for a period with supplies — never "
                "silently treat 'no basis' as 0% recovery."
            )
        # P183 (ADR-P183): the Box-13 reconciliation warning — the P&L
        # basis diverges from the document-sum basis. The divergence
        # sources are legitimate (journal-only revenue the document-sum
        # can never see; document lines posted to non-REVENUE accounts —
        # the capital-asset class; the tax-point vs entry-date window
        # difference; void reversals landing in a later period) — the
        # warning is the disclosure, the REVIEWED gate is the
        # attestation. Quiet at zero variance (the tie — the P124
        # design pin).
        if (obj.box13_gl_variance or Decimal("0")) != 0:
            warnings.append(
                f"Box 13 ({obj.box13_total_revenue}) is the P&L revenue "
                "basis and diverges from the document-sum basis "
                f"({obj.box13_document_basis}) by "
                f"{obj.box13_gl_variance} — review the reconciliation "
                "(journal-only revenue, non-revenue document lines, or "
                "period-window differences) before filing; pass the "
                "REVIEWED transition to attest the figures."
            )
        # P227 (V8) → P228 (W1): the OOS disclosure line — a QUIET
        # variance explained by out-of-scope revenue still needs its
        # explanation (the filer sees WHY the variance is 0). The
        # figure is the STORED compute truth (v1.2.71): the P227
        # read-time derivation (GL − basis − variance) was FALSE on
        # legacy pre-P183 rows (their DEFAULT-0 basis/variance pair
        # derived the ENTIRE revenue as out-of-scope — and the legacy
        # and computed-pure-OS shapes are stored-identical, so no
        # read-time heuristic can separate them). Legacy rows keep
        # the DEFAULT 0 (silent — the honest never-computed posture);
        # computed rows disclose the true figure. The P208 REVIEWED
        # gate never fires on it (the variance is 0); this line is
        # the consumer-facing half of the P226 LSG10-L03 close.
        # P228 (W4): the figure quantizes HALF_UP (the p187 money
        # doctrine) — the f-string's HALF_EVEN could disagree with
        # the apportionment field on the last cent.
        oos = (obj.box13_out_of_scope or Decimal("0")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        if oos != 0:
            warnings.append(
                f"Box 13 includes {oos} of out-of-scope supplies "
                "(revenue outside the GST system, no F5 supply box) — "
                "a known reconciling item between the P&L basis and the "
                "document-sum basis, disclosed here; no review action "
                "required for this amount."
            )
        # P160 (audit 1's L-05): the cross-box containment checks —
        # additive WARNINGS, never refusals (the IRAS forms permit
        # legitimate edge cases the filer must attest; the warning is
        # the disclosure, the REVIEWED gate is the attestation). Pure
        # instance arithmetic on the stored figures — zero extra
        # queries (the query-budget doctrine); quiet when containment
        # holds (equality included — a component equal to its
        # container is the boundary shape).
        box1 = obj.box1_std_rated_supplies or Decimal("0")
        box5 = obj.box5_total_taxable_purchases or Decimal("0")
        box7 = obj.box7_input_tax_claimable or Decimal("0")
        for label, key in (
            ("Box 15 (electronic marketplace)", "box15_electronic_marketplace"),
            ("Box 16 (LVG marketplace)", "box16_lvg_marketplace"),
            ("Box 17 (LVG own supply)", "box17_lvg_own_supply"),
        ):
            value = getattr(obj, key) or Decimal("0")
            if value > box1:
                warnings.append(
                    f"{label} ({value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}) exceeds "
                    f"Box 1 total supplies ({box1.quantize(Decimal('0.01'),
                        rounding=ROUND_HALF_UP)}) "
                    "— the marketplace/LVG boxes are components of total "
                    "supplies; verify the figures or attest the override "
                    "with workings in the reason."
                )
        box9 = obj.box9_imports_under_schemes or Decimal("0")
        if box9 > box5:
            warnings.append(
                f"Box 9 (imports under schemes) "
                f"({box9.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}) exceeds Box 5 total "
                f"taxable purchases ({box5.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}) — "
                "scheme imports are components of taxable purchases; verify "
                "the figures or attest the override with workings."
            )
        for label, key in (
            ("Box 10 (tourist refund)", "box10_tourist_refund"),
            ("Box 11 (bad-debt relief)", "box11_bad_debt_relief"),
            ("Box 12 (pre-registration input tax)", "box12_pre_reg_input_tax"),
        ):
            value = getattr(obj, key) or Decimal("0")
            if value > box7:
                warnings.append(
                    f"{label} ({value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}) exceeds "
                    f"Box 7 claimable input tax "
                    f"({box7.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}) — these boxes "
                    "recover input tax and are components of the Box 7 "
                    "population; verify the figures or attest the override "
                    "with workings."
                )
        return warnings

    def get_apportionment(self, obj: GSTReturn) -> dict[str, Any]:
        """P109/D + P156/M-09: the stored workings of the COMPLETED
        standard method (IRAS e-Tax Guide "GST: Partial Exemption and
        Input Tax Recovery", 9th ed.) — the residual input-tax pool,
        the HONEST computed basis (``taxable_supplies`` = the N1-
        excluded taxable of the P145 fix; ``total_supplies`` = the
        denominator actually used, the incidental deduction applied
        per the formula's N2/N3; ``numerator_used`` = the Regulation
        35 branch's own numerator, the reg-33 value added when the
        Test passes per para 7.1(d)(i)), the WHOLE-percent recovery
        rate (para 7.2), the apportioned claim feeding Box 7, the
        reg-28 flag, and para 8.2's PROVISIONAL label (every period's
        claim is only provisionally allowed — the longer-period
        adjustment lands on the first F5 after the tax year, para
        8.10). Instance arithmetic on the stored columns only — zero
        extra queries for the money block. The P157 org-classification
        consult reads the policy row (the ONE extra query — the
        fail-safe reader: a missing or corrupt row reads "standard").
        Money values quantize to the 2-dp quantum (the boxes dict's
        own convention).
        """
        from apps.core.services import org_policy_service

        org_classification = org_policy_service.get_classification(obj.org)
        zero = Decimal("0")
        box1 = obj.box1_std_rated_supplies or zero
        box2 = obj.box2_zero_rated_supplies or zero
        box3 = obj.box3_exempt_supplies or zero
        rc_value = obj.box14_reverse_charge_supplies or zero
        marketplace_value = (obj.box15_electronic_marketplace or zero) + (
            obj.box16_lvg_marketplace or zero
        )
        taxable_n1 = box1 - rc_value - marketplace_value + box2
        reg33 = obj.exempt_reg33_supplies or zero
        incidental = obj.exempt_incidental_supplies or zero
        if obj.reg35_test_satisfied:
            numerator_used = taxable_n1 + reg33
            exempt_basis = box3 - incidental - reg33
        else:
            numerator_used = taxable_n1
            exempt_basis = box3 - incidental
        denominator_used = numerator_used + exempt_basis
        return {
            "residual_input_tax": str(
                (obj.residual_input_tax or zero).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            ),
            "taxable_supplies": str(taxable_n1.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "total_supplies": str(denominator_used.quantize(Decimal("0.01"),
                rounding=ROUND_HALF_UP)),
            # P156 (audit 1's M-09): the branch's own basis — the honest
            # disclosure the pre-P156 block never carried
            "numerator_used": str(numerator_used.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "denominator_used": str(denominator_used.quantize(Decimal("0.01"),
                rounding=ROUND_HALF_UP)),
            "exempt_reg33_supplies": str(reg33.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "exempt_non_reg33_supplies": str(
                (box3 - reg33).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            ),
            "exempt_incidental_supplies": str(incidental.quantize(Decimal("0.01"),
                rounding=ROUND_HALF_UP)),
            "reg35_test_satisfied": obj.reg35_test_satisfied,
            # para 8.2: the quarterly claim is provisional until the
            # longer-period adjustment (para 8.10 — the first F5 after
            # the tax year)
            "provisional": True,
            # P157 (the P156 forward register's #2): the org's OWN
            # classification (the gst_org_classification policy key —
            # "standard" when unset) — the additive field; the caveat
            # below becomes the LIVE notice for the classified org.
            # DISCLOSURE-ONLY: the classification is an org-managed
            # fact, never a compute input (the REVIEWED box-override
            # path stays the reg-34 remedy — the P156 decision holds).
            "org_classification": org_classification,
            "reg34_caveat": (
                "This organisation is classified as a regulation 34 "
                "business (the org's gst_org_classification setting) — "
                "the regulation-33 numerator treatment does not apply "
                "(IRAS guide para 5.1). Override Box 7 through the "
                "REVIEWED box-override path instead."
                if org_classification == "regulation_34_business"
                else "The regulation-33 numerator applies only to "
                "non-regulation 34 businesses (IRAS guide para 5.1 — "
                "banks, insurers, pawnbrokers, debt factors and the "
                "like). A regulation 34 business overrides Box 7 "
                "through the REVIEWED box-override path instead."
            ),
            "recovery_rate": obj.apportionment_rate,
            "apportioned_input_tax": str(
                (obj.apportioned_input_tax or zero).quantize(Decimal("0.01"),
                    rounding=ROUND_HALF_UP)
            ),
            "de_minimis_satisfied": obj.de_minimis_satisfied,
            # P120 (audit 2 H-02): the FX-fallback disclosure — the
            # filer sees when a period's figures ride legacy
            # transaction-currency fallback rows
            "legacy_fallback_rows": obj.legacy_fallback_rows,
            # P183 (ADR-P183): the Box-13 reconciliation disclosure —
            # the P&L basis carries the statutory figure (the GL read);
            # the document-sum basis + the variance are the honest
            # reconciliation (the P120 legacy_fallback_rows shape).
            "box13_document_basis": str(
                (obj.box13_document_basis or Decimal("0")).quantize(
                    Decimal("0.01")
                , rounding=ROUND_HALF_UP)
            ),
            # P227 (V8) → P228 (W1): the OOS figure reaches the API
            # consumer as the STORED compute truth (v1.2.71) — the
            # P227 read-time derivation (GL − basis − variance) was
            # FALSE on legacy pre-P183 rows (the DEFAULT-0 pair
            # derived the ENTIRE revenue as out-of-scope; the legacy
            # and computed-pure-OS shapes are stored-identical). A
            # filer seeing variance 0.00 still sees WHY: the stored
            # out-of-scope revenue that explained it.
            "box13_out_of_scope": str(
                (obj.box13_out_of_scope or Decimal("0")).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            ),
            "box13_gl_variance": str(
                (obj.box13_gl_variance or Decimal("0")).quantize(
                    Decimal("0.01")
                , rounding=ROUND_HALF_UP)
            ),
        }

    def get_error_disclosure(self, obj: GSTReturn) -> dict[str, Any] | None:
        """P111/B: the F7 error-disclosure block (IRAS "Correcting Errors
        Made in GST Return (Filing GST F7)", fetched live) — the
        administrative-concession thresholds the operator tests their
        errors against, the 5-year correction window, and the verdict
        string. DISCLOSURE ONLY: the computed verdict never blocks
        filing (the reg-28 doctrine — the operator's figures are the
        authority; the REVIEWED-gated box override is the remedy).
        """
        if obj.return_type != "F7":
            return None
        window_ends = obj.period_end
        try:
            from datetime import date as _date

            window_ends = _date(obj.period_end.year + 5, obj.period_end.month, obj.period_end.day)
        except ValueError:  # Feb 29 — the non-leap fifth year
            window_ends = _date(obj.period_end.year + 5, 2, 28)
        return {
            "net_gst_error_threshold": "3000.00",
            "other_box_error_threshold": "5% of Box 4",
            "box12_note": "pre-registration input-tax errors NEVER qualify "
            "for the concession — an F7 is always required",
            "correction_window_ends": str(window_ends),
            "verdict": (
                "Test each error against the concession: if the net GST "
                "amount in error is not more than $3,000 for all affected "
                "periods AND the total error for all boxes except 6, 7 and "
                "12 is not more than 5% of Box 4, you may correct it in "
                "your NEXT F5; otherwise file this F7 with the revised "
                "figures for every box."
            ),
            "never_blocks_filing": True,
        }

    def get_final_return_disclosure(self, obj: GSTReturn) -> dict[str, Any] | None:
        """P111/C: the F8 final-return disclosure block (IRAS
        "Cancelling GST Registration", fetched live) — the assets-on-hand
        rule and the 30-day application window. DISCLOSURE ONLY: the
        asset supply is a document the operator issues (Box 1 + Box 6);
        the platform never invents the figure.
        """
        if obj.return_type != "F8":
            return None
        return {
            "assets_rule": (
                "Output tax is due on business assets held on the last day "
                "of registration where input tax was claimed (or deemed "
                "claimed), and on any assets obtained as part of the "
                "business assets transferred to you as a going concern "
                "from a GST-registered person, when their total open "
                "market value exceeds $10,000 — the supply goes in Box 1 "
                "with the GST in Box 6 (IRAS worked example: 9% of "
                "$1,120,000 = S$100,800). No output tax where the whole "
                "business transferred as a going concern to a "
                "GST-registered person."
            ),
            "application_window": (
                "Apply to cancel the GST registration within 30 days of "
                "cessation; the F8 is due 1 month after the period stated "
                "on the return."
            ),
            # P189/M-08: the declaration echo — the operator's own
            # declarations rendered beside the rule they answer
            "declared_total_omv": (
                (obj.retained_asset_declaration or {}).get(
                    "retained_assets_total_omv"
                )
            ),
            "none_declared": bool(
                (obj.retained_asset_declaration or {}).get(
                    "retained_assets_none", False
                )
            ),
            "going_concern_exception_declared": bool(
                (obj.retained_asset_declaration or {}).get(
                    "going_concern_exception", False
                )
            ),
            "never_blocks_filing": True,
        }

    def get_retained_asset_schedule(self, obj: GSTReturn) -> list[dict[str, Any]] | None:
        """P189/M-08: the F8's retained-asset schedule rows (the
        operator's own inventory — description, open market value,
        the input-tax-claimed class, the going-concern flag, the
        source reference). None for every non-F8 return."""
        if obj.return_type != "F8":
            return None
        from apps.core.models import RetainedAsset

        return [
            {
                "id": str(asset.id),
                "description": asset.description,
                "open_market_value": str(asset.open_market_value),
                "input_tax_claimed": asset.input_tax_claimed,
                "going_concern_transfer": asset.going_concern_transfer,
                "acquired_as_going_concern": asset.acquired_as_going_concern,
                "source_document_ref": asset.source_document_ref,
            }
            for asset in RetainedAsset.objects.filter(return_obj_id=obj.id)
        ]

    def get_retained_asset_declaration(self, obj: GSTReturn) -> dict[str, Any] | None:
        """P319/D (the UI-flow closure): the F8's raw declaration echo —
        the web declare-final surface's own prefill (the three explicit
        declarations exactly as stored; null for a non-F8 return or an
        unresolved pre-declare F8 — the honest NULL state the P232
        staleness closure writes back on schedule changes)."""
        if obj.return_type != "F8":
            return None
        declaration = obj.retained_asset_declaration
        if not declaration:
            return None
        return {
            "retained_assets_total_omv": str(
                declaration.get("retained_assets_total_omv", "0.00")
            ),
            "retained_assets_none": bool(
                declaration.get("retained_assets_none", False)
            ),
            "going_concern_exception": bool(
                declaration.get("going_concern_exception", False)
            ),
        }

    def get_final_return_checklist(self, obj: GSTReturn) -> dict[str, Any] | None:
        """P189/M-08: the five-row final-return checklist (the READ
        surface — never_blocks_filing: True, the reg-28/P111
        disclosure doctrine). None for every non-F8 return."""
        if obj.return_type != "F8":
            return None
        from apps.gst.services.return_service import build_final_return_checklist

        return build_final_return_checklist(obj)


    # P243 (ADR-4): the statutory artifact discloses the UEN claim
    # state (the "disclose state on each filing receipt" ask —
    # knob-independent).
    uen_claim_status = serializers.SerializerMethodField()

    def get_uen_claim_status(self, obj: Any) -> str:
        from apps.core.services import uen_claim_service

        org = getattr(obj, "org", None)
        if org is None:
            return "NONE"
        try:
            return str(
                uen_claim_service.get_uen_claim_position(org).get(
                    "claim_status", "NONE"
                )
            )
        except Exception:  # noqa: BLE001 — the disclosure never breaks the read
            return "NONE"


class GSTRetainedAssetSerializer(serializers.Serializer[dict[str, Any]]):
    """P189/M-08, re-aimed P195/H-06: one retained-asset row on the
    F8's schedule — the open market value, the historical input-tax
    fact, the OUTGOING going-concern exception flag, the INCOMING
    acquired-as-going-concern class (the $10,000 test's conjunct),
    the operator's own source reference."""

    description = serializers.CharField(max_length=200)
    open_market_value = serializers.DecimalField(
        max_digits=19, decimal_places=4, min_value=0
    )
    input_tax_claimed = serializers.BooleanField()
    going_concern_transfer = serializers.BooleanField(required=False, default=False)
    acquired_as_going_concern = serializers.BooleanField(required=False, default=False)
    source_document_ref = serializers.CharField(
        max_length=120, required=False, allow_blank=True, default=""
    )


class GSTFinalReturnDeclarationSerializer(serializers.Serializer[dict[str, Any]]):
    """P189/M-08: the F8's three explicit declarations — the stated
    input-tax-claimed total, the explicit ZERO, the going-concern
    EXCEPTION (the service cross-checks each against the schedule)."""

    retained_assets_total_omv = serializers.DecimalField(
        max_digits=19, decimal_places=4, min_value=0
    )
    retained_assets_none = serializers.BooleanField()
    going_concern_exception = serializers.BooleanField()


class GSTReturnCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating GST return periods."""

    filing_frequency = serializers.ChoiceField(choices=["MONTHLY", "QUARTERLY"])
    start_date = serializers.DateField()
    periods = serializers.IntegerField(min_value=1, max_value=24, default=12)


class GSTReturnFileSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for filing a GST return.

    P176 (audit 1's H-03 residual): ``filing_reference`` is REQUIRED at
    the API boundary — IRAS e-filing always yields an acknowledgement
    reference, and recording it is the statutory evidence the P151
    declaration promised (the receipt card's own copy tells the filer
    to copy it). The SERVICE signature keeps ``str | None`` (internal
    and programmatic callers construct filings directly; this boundary
    is the operator-facing contract).
    """

    filing_reference = serializers.CharField(max_length=50, required=True, allow_blank=False)
    boxes = serializers.DictField(required=False)
    # P14/H-05b: REQUIRED (>= 10 chars at the service layer) whenever box
    # overrides are present — the evidence trail for filed figures that
    # diverge from the computed subledger.
    override_reason = serializers.CharField(max_length=500, required=False, allow_blank=True)
    # P325/L-3 (r5's register row): the filer's attestation for the
    # zero-basis residual state — a return with residual input tax and
    # NO attribution basis refuses without it (the typed
    # residual_input_tax_unacknowledged gate at the service); with it
    # the filing proceeds and the declaration carries the attestation.
    residual_acknowledged = serializers.BooleanField(required=False)


class GSTReturnAmendSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for amending a GST return."""

    reason = serializers.CharField(max_length=500)


class GSTIncidentalExemptDeclarationSerializer(
    serializers.Serializer[dict[str, Any]]
):
    """P156/Leg A (audit 1's M-09 (c)) — the reg 29(3) incidental-exempt
    declaration payload.

    The value is the operator's SELF-ASSESSED exempt portion (IRAS
    guide para 9: predominantly-taxable, not a separate business, ≤ 4
    occurrences, minimal resources — the reason carries the facts);
    0 clears the declaration. The service refuses a value above the
    period's NON-reg-33 exempt pool (the formula's N2 note) and the
    FILED/AMENDED statutory record.
    """

    value = serializers.DecimalField(
        max_digits=19, decimal_places=4, min_value=Decimal("0")
    )
    reason = serializers.CharField(min_length=10, max_length=500)


class GSTReturnPaymentSerializer(serializers.Serializer[dict[str, Any]]):
    """P149/Leg A: the payment-evidence payload — restored at the P148
    shape with REAL semantics behind it (the columns ship in v1.2.38).

    The gates: a positive amount (the operator determination against
    Box 18), a payment date (never in the future — the P216 bound,
    report 6's R10-M3 date half: the settlement evidence records what
    already happened), and a reference <= 100 chars.
    """

    payment_date = serializers.DateField()
    payment_amount = serializers.DecimalField(
        max_digits=15, decimal_places=2, min_value=Decimal("0.01")
    )
    payment_reference = serializers.CharField(max_length=100)

    def validate_payment_date(self, value: Any) -> Any:
        """P216: the settlement date is EVIDENCE against the filed
        statutory record — a future date records something that has
        not happened. The upper bound is today (the org-timezone
        convention rides the service seam, where
        ``timezone.localdate()`` governs; the serializer's bound is
        the runner-local today, the same comparison the service
        makes). Past dates stay legal (the operator records what the
        bank statement says)."""
        from django.utils import timezone as _tz

        if value > _tz.localdate():
            raise serializers.ValidationError(
                "The payment date cannot be in the future — the "
                "settlement evidence records what already happened."
            )
        return value


class GSTSettlementAllocationSerializer(serializers.Serializer[dict[str, Any]]):
    """P239/M05-deeper (ADR-P239): the settlement-allocation payload —
    one append-only ledger row against the FILED Box-8 liability.

    A PAYMENT records money paid TO IRAS (partial, full or over — the
    position reconciles to the cent); a REFUND records money received
    FROM IRAS (against an overpaid credit or the refund position
    itself — never beyond it, the service's typed
    ``refund_exceeds_credit``); ``reverses_allocation_id`` dispatches
    the controlled CORRECTION (the replacement names its mistaken
    target — same return, same money direction — which flips to
    REVERSED in the same transaction, its evidence retained). The
    ``idempotency_key`` is the duplicate-retry contract: a retried
    POST with the same key answers the SAME row, never a second
    contribution.
    """

    allocation_type = serializers.ChoiceField(choices=["PAYMENT", "REFUND"])
    amount = serializers.DecimalField(
        max_digits=15, decimal_places=2, min_value=Decimal("0.01")
    )
    payment_date = serializers.DateField()
    payment_reference = serializers.CharField(max_length=100)
    idempotency_key = serializers.CharField(min_length=1, max_length=120)
    reverses_allocation_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_payment_date(self, value: Any) -> Any:
        """The P216 bound carried onto the ledger (the pay seam's own
        copy — never trust the view alone; the service re-checks
        under the org-timezone clock)."""
        from django.utils import timezone as _tz

        if value > _tz.localdate():
            raise serializers.ValidationError(
                "The payment date cannot be in the future — the "
                "settlement evidence records what already happened."
            )
        return value



class GSTReturnRequestF7Serializer(serializers.Serializer[dict[str, Any]]):
    """P153: the F7 request's payload — the amendment reason (the
    evidence trail, >= 1 char per the service's validation)."""

    reason = serializers.CharField(max_length=500)


class GSTReturnReviewSerializer(serializers.Serializer[dict[str, Any]]):
    """P319/A (r3's M-01, the full segregation shape): the review
    transition's optional figures payload — the REVIEWER supplies the
    FINAL box figures under the review transaction (the
    store-overrides-pre-review leg; the file-time divergence refusal is
    the matching gate). A plain review (no boxes) stays a plain review —
    both fields are optional."""

    boxes = serializers.DictField(required=False)
    override_reason = serializers.CharField(
        max_length=500, required=False, allow_blank=True
    )


class GSTReturnExtendF7DeadlineSerializer(serializers.Serializer[dict[str, Any]]):
    """P231 (LSG9-M03): the IRAS officer's deadline extension — the
    payload is the new deadline + the correspondence evidence (the
    service's own validation carries the >= 10-char trail rule)."""

    new_deadline = serializers.DateField()
    reason = serializers.CharField(max_length=500)
