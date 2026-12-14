"""
Invoicing serializers for LedgerSG.

Serializers for Contact and InvoiceDocument models.

P102/M-03 (the role-based PII masking): the read serializers mask
contact email/phone/fax when the REQUESTING member's role lacks
can_view_contact_pii (the Viewer system seed) — the masking decision is
passed explicitly by the view through the serializer context
(pii_visible), never guessed. The write serializers REJECT values
containing '*' (the masked-echo guard — the H-04b doctrine, now
enforced for contacts too).
"""

from datetime import date
from decimal import Decimal
from typing import Any, ClassVar

from rest_framework import serializers

from apps.core.models import Contact, InvoiceDocument, InvoiceLine
from common.masking import contains_mask_characters, mask_email, mask_phone


def _masked_or_true(value: str | None, context: dict[str, Any]) -> str | None:
    """The P102/M-03 read rule, typed (P164): the Contact PII fields are
    blank=True CharFields (str on the model, never None from the DB),
    but a hand-built serializer context can pass None — the Optional
    seam is the honest shape both ways."""

    """The P102/M-03 read rule: masked unless the requesting member's
    role carries can_view_contact_pii (the view passes pii_visible)."""
    if not context.get("pii_visible", True):
        return mask_email(value) if "@" in str(value or "") else mask_phone(value)
    return value


class ContactListSerializer(serializers.ModelSerializer[Contact]):
    """Lightweight serializer for contact list views.

    P102/M-03: email/phone are method fields — masked when the
    requesting member's role lacks can_view_contact_pii (the pii
    context flag the view passes).
    """

    # P102/M-03: the masked reads (the pii_visible context flag)
    email = serializers.SerializerMethodField()
    phone = serializers.SerializerMethodField()

    def get_email(self, obj: Contact) -> str | None:
        return _masked_or_true(obj.email, self.context)

    def get_phone(self, obj: Contact) -> str | None:
        return _masked_or_true(obj.phone, self.context)

    class Meta:
        model = Contact
        fields = [
            "id",
            "name",
            "contact_type",
            "is_customer",
            "is_supplier",
            "email",
            "phone",
            "is_active",
            "city",
            "country",
            # P11/H-1: the edit dialog prefills from the list row — without
            # uen/peppol_id here those fields always prefilled blank and an
            # unconditional save erased the stored values. The row badges
            # also claim them.
            "uen",
            "peppol_id",
            # P205: the classification badge's carrier — the row renders
            # the GST-registered state the P203 monitors read (the detail
            # read already carried it).
            "is_gst_registered",
        ]
        read_only_fields = ["id"]


class ContactDetailSerializer(serializers.ModelSerializer[Contact]):
    """Detailed serializer for contact views.

    P102/M-03: email/phone/fax are method fields — masked when the
    requesting member's role lacks can_view_contact_pii.
    """

    # P102/M-03: the masked reads (the pii_visible context flag)
    email = serializers.SerializerMethodField()
    phone = serializers.SerializerMethodField()
    fax = serializers.SerializerMethodField()

    def get_email(self, obj: Contact) -> str | None:
        return _masked_or_true(obj.email, self.context)

    def get_phone(self, obj: Contact) -> str | None:
        return _masked_or_true(obj.phone, self.context)

    def get_fax(self, obj: Contact) -> str | None:
        return _masked_or_true(obj.fax, self.context)

    class Meta:
        model = Contact
        fields = [
            "id",
            "name",
            "contact_type",
            "company_name",
            "legal_name",
            "uen",
            "gst_reg_number",
            "is_gst_registered",
            "tax_code_default",
            "is_customer",
            "is_supplier",
            "is_active",
            "email",
            "phone",
            "fax",
            "website",
            "address_line_1",
            "address_line_2",
            "city",
            "state_province",
            "postal_code",
            "country",
            "default_currency",
            "payment_terms_days",
            "credit_limit",
            "receivable_account_id",
            "payable_account_id",
            "peppol_id",
            "peppol_scheme_id",
            "notes",
            # P102/M-03: the org-side DNC suppression flag (the edit
            # dialog's do-not-contact switch).
            "do_not_contact",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ContactCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating a new contact."""

    name = serializers.CharField(max_length=255)
    company_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=50, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=2, default="SG")
    uen = serializers.CharField(max_length=20, required=False, allow_blank=True)
    peppol_id = serializers.CharField(max_length=50, required=False, allow_blank=True)
    is_customer = serializers.BooleanField(default=True)
    is_supplier = serializers.BooleanField(default=False)
    payment_terms_days = serializers.IntegerField(default=30)
    # P201 (audit _7 R5-M2): the model's own classification column,
    # finally EXPOSED — the pre-fix serializer never declared it, so a
    # client POSTing ``{"contact_type": "SUPPLIER"}`` (the web app's
    # own vocabulary — use-contacts.ts sends CUSTOMER/SUPPLIER/BOTH)
    # got the CUSTOMER default silently (DRF dropped the unknown key;
    # use-contacts.ts line 67's own comment: "The old contact_type key
    # was silently ignored"). The word derives the flags honestly;
    # absent keeps the documented default. Case-insensitive on entry
    # (the DB CHECK pins the UPPERCASE values; the entry normalizes).
    contact_type = serializers.CharField(max_length=10, required=False)
    # P205 (the counterparty-classification seam): the model's own GST
    # columns finally EXPOSED on the create surface — the pre-fix
    # serializer declared neither, so a client POSTing a number-on-file
    # customer got the blank default silently (DRF dropped the unknown
    # keys; the update surface has accepted the number since P11/M-4 —
    # the create/PATCH asymmetry closed). Absent keys keep the
    # documented defaults; the derivation runs in validate() below.
    gst_reg_number = serializers.CharField(
        max_length=20, required=False, allow_blank=True
    )
    is_gst_registered = serializers.BooleanField(required=False)

    _CONTACT_TYPE_FLAGS: ClassVar[dict[str, tuple[bool, bool]]] = {
        "CUSTOMER": (True, False),
        "SUPPLIER": (False, True),
        "BOTH": (True, True),
    }

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """P102/M-03 (the H-04b doctrine): a masked read echoed back
        through the write path must never persist the mask characters
        into the stored identifier.

        P201 (R5-M2): the ``contact_type`` word maps to the flags —
        never passes through (the service takes the flags, not the
        vocabulary)."""
        for field in ("email", "phone"):
            if contains_mask_characters(attrs.get(field)):
                raise serializers.ValidationError(
                    {
                        field: (
                            "a masked display value cannot be saved — "
                            "re-enter the full value, not the masked read."
                        )
                    }
                )
        # P201 (R5-M2): the classification word maps to the flags and
        # NORMALIZES to the DB CHECK's UPPERCASE vocabulary — an
        # explicit contact_type OVERRIDES the flag defaults (the
        # caller's word is the intent); absent keeps them (the
        # documented default stands, and an explicit is_customer/
        # is_supplier pair rides through untouched). The word NEVER
        # passes through: the service derives the model column from
        # the flags (the single-writer doctrine — passing both would
        # double-specify the column).
        contact_type = attrs.pop("contact_type", None)
        if contact_type is not None:
            normalized = str(contact_type).strip().upper()
            flags = self._CONTACT_TYPE_FLAGS.get(normalized)
            if flags is None:
                raise serializers.ValidationError(
                    {
                        "contact_type": (
                            f"'{contact_type}' is not a valid contact type — "
                            "choose CUSTOMER, SUPPLIER, or BOTH."
                        )
                    }
                )
            attrs["is_customer"], attrs["is_supplier"] = flags
        # P205: the number IS the registration evidence — a non-empty
        # gst_reg_number derives is_gst_registered=True when the flag is
        # ABSENT from the payload (the P201 mapping's own shape: the
        # caller's explicit word always wins, the absent key derives;
        # the cancelled-registration edge — a number on file with the
        # counterparty deregistered — stays operator-owned).
        if "is_gst_registered" not in attrs and attrs.get("gst_reg_number"):
            attrs["is_gst_registered"] = True
        return attrs


class ContactUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for updating a contact."""

    name = serializers.CharField(max_length=255, required=False)
    company_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=50, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=2, required=False)
    uen = serializers.CharField(max_length=20, required=False, allow_blank=True)
    peppol_id = serializers.CharField(max_length=50, required=False, allow_blank=True)
    is_customer = serializers.BooleanField(required=False)
    is_supplier = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)
    payment_terms_days = serializers.IntegerField(required=False)
    # P11/M-4: the edit dialog renders an editable "GST Registration No"
    # field — without this declaration DRF silently dropped it and the
    # save reported success while nothing persisted.
    gst_reg_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    # P102/M-03: the org-side DNC suppression flag (the edit dialog's
    # do-not-contact switch).
    do_not_contact = serializers.BooleanField(required=False)
    # P205 (the counterparty-classification seam): the monitors' own
    # read column finally EXPOSED on the PATCH surface — the pre-fix
    # serializer accepted the NUMBER (P11/M-4) but never the FLAG, so
    # the operator's classification PATCH was silently dropped and
    # an OVR/RC org could never correct its counterparty tests
    # through the API (the P201/R5-M2 silent-drop class).
    is_gst_registered = serializers.BooleanField(required=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """P102/M-03 (the H-04b doctrine): a masked read echoed back
        through the write path must never persist the mask characters
        into the stored identifier."""
        for field in ("email", "phone"):
            if contains_mask_characters(attrs.get(field)):
                raise serializers.ValidationError(
                    {
                        field: (
                            "a masked display value cannot be saved — "
                            "re-enter the full value, not the masked read."
                        )
                    }
                )
        # P205: the number IS the registration evidence — a non-empty
        # gst_reg_number derives is_gst_registered=True when the flag is
        # ABSENT from the payload (the create surface's own derivation,
        # mirrored here; an EXPLICIT flag always wins — the
        # cancelled-registration edge stays operator-owned). A cleared
        # number derives nothing (a cleared number does not deregister
        # the counterparty).
        if "is_gst_registered" not in attrs and attrs.get("gst_reg_number"):
            attrs["is_gst_registered"] = True
        return attrs


class InvoiceLineSerializer(serializers.ModelSerializer[InvoiceLine]):
    """Serializer for invoice line items."""

    account_code = serializers.CharField(source="account.code", read_only=True)
    account_name = serializers.CharField(source="account.name", read_only=True)
    tax_code_code = serializers.CharField(source="tax_code.code", read_only=True)

    class Meta:
        model = InvoiceLine
        fields = [
            "id",
            "line_number",
            "description",
            "account_id",
            "account_code",
            "account_name",
            "quantity",
            "unit_price",
            "discount_pct",
            "discount_amount",
            "line_amount",
            "tax_code_id",
            "tax_code_code",
            "tax_rate",
            "gst_amount",
            "total_amount",
            "is_bcrs_deposit",
        ]
        read_only_fields = ["id", "line_amount", "gst_amount", "total_amount"]


class InvoiceLineCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating a new invoice line.

    P14/M-4: bounded quantities/prices (the pre-P14 schema accepted
    negative unit_prices and 10^15 magnitudes that crashed deeper in the
    stack); discount_pct is bounded to [0, 100]. Shared by the line-add
    endpoint AND the document-create `lines` schema."""

    account_id = serializers.UUIDField()
    description = serializers.CharField(max_length=500)
    quantity = serializers.DecimalField(
        max_digits=19,
        decimal_places=4,
        default=Decimal("1.0000"),
        min_value=Decimal("0.0001"),
        max_value=Decimal("1000000"),
    )
    unit_price = serializers.DecimalField(
        max_digits=19,
        decimal_places=4,
        min_value=Decimal("0"),
        max_value=Decimal("9999999999999"),
    )
    tax_code_id = serializers.UUIDField()
    is_bcrs_deposit = serializers.BooleanField(default=False)
    discount_pct = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        required=False,
        default=Decimal("0"),
    )

    # P16/BE-M3: NUMERIC(19,4) holds at most 15 integer digits — the
    # individual bounds above permit a 19-integer-digit PRODUCT that
    # overflows the column at INSERT (unhandled DataError 500).
    _MAX_LINE_TOTAL = Decimal("99999999999999.9999")

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        quantity = data.get("quantity", Decimal("1"))
        unit_price = data.get("unit_price", Decimal("0"))
        if quantity * unit_price > self._MAX_LINE_TOTAL:
            raise serializers.ValidationError(
                {
                    "quantity": (
                        f"Line total (quantity x unit_price = {quantity * unit_price}) "
                        "exceeds the maximum representable amount "
                        f"({self._MAX_LINE_TOTAL})."
                    )
                }
            )
        # P208 (audit report 1's F-06): the BCRS deposit guard — a
        # deposit line flagged ``is_bcrs_deposit`` is a LIABILITY
        # movement, never revenue: posting it to a REVENUE/OTHER_INCOME
        # account overstates Box 13 (the P&L revenue basis) by the
        # pass-through deposit — the audit's own live repro (a S$200
        # deposit line on 4000 Sales Revenue filed straight from
        # COMPUTED with the overstatement). The account-type pair is
        # the repo's own Box-13 GL basis (REVENUE + OTHER_INCOME —
        # the ``calculation_service`` COALESCE(at.code, a.account_type)
        # resolution: the FK code first, the char fallback).
        if data.get("is_bcrs_deposit"):
            from apps.core.models import Account

            _account_id = data.get("account_id")
            try:
                account = (
                    Account.objects.get(id=_account_id)
                    if _account_id is not None
                    else None
                )
            except Account.DoesNotExist:
                account = None
            if account is not None:
                _type_ref = account.account_type_ref
                type_code = (
                    _type_ref.code
                    if _type_ref is not None
                    else account.account_type
                )
                if type_code in ("REVENUE", "OTHER_INCOME"):
                    raise serializers.ValidationError(
                        {
                            "account_id": (
                                "A BCRS deposit line cannot post to a "
                                "revenue account (the account's type is "
                                f"{type_code}) — a deposit is a liability "
                                "movement, never revenue: posting it here "
                                "overstates Box 13 (the P&L revenue basis) "
                                "by the pass-through deposit. Post the "
                                "deposit to the deposits liability family "
                                "(e.g. 2510 Deposits Received) instead."
                            )
                        }
                    )
        return data


class InvoiceDocumentListSerializer(serializers.ModelSerializer[InvoiceDocument]):
    """Lightweight serializer for document list views."""

    contact_name = serializers.CharField(source="contact.name", read_only=True)
    status_display = serializers.SerializerMethodField()
    # P9/B-3b: the outstanding balance — the payment forms' allocation
    # section (and any list UI) needs what is left to settle per row.
    amount_due = serializers.SerializerMethodField()

    class Meta:
        model = InvoiceDocument
        fields = [
            "id",
            "document_type",
            "document_number",
            "contact_id",
            "contact_name",
            "issue_date",
            "due_date",
            "status",
            "status_display",
            "total_incl",
            "currency",
            "amount_paid",
            "amount_due",
            # P9/C-6: the quotes list's CONVERTED badge gates on the link
            # (an approved-but-unconverted quote is APPROVED, not CONVERTED).
            "related_document_id",
            # P203 (the ADR-P202 execution contract): the supply class
            # rides the read surface (the assessable flag's own word).
            "supply_class",
        ]

    def get_amount_due(self, obj: InvoiceDocument) -> str:
        """Outstanding balance — mirrors the detail serializer and the
        DB generated column invoicing.document.amount_due."""
        return str(obj.total_incl - obj.amount_paid)

    def get_status_display(self, obj: InvoiceDocument) -> str:
        return obj.get_status_display()


class RelatedDocumentSerializer(serializers.ModelSerializer[InvoiceDocument]):
    """The original-document reference a document carries (P40/BE-P40-H2).

    The lightweight nested shape mirrors the PDF's own context contract
    (P37: "a credit note must show the number and date of the original
    tax invoice") — the id for the web detail page's link, the number +
    the issue date the IRAS wording names. A quote's reference is the
    CONVERTED invoice (the P9/C-6 link); a plain invoice's is null.
    """

    class Meta:
        model = InvoiceDocument
        fields = ["id", "document_number", "issue_date"]
        read_only_fields = fields


class InvoiceDocumentDetailSerializer(serializers.ModelSerializer[InvoiceDocument]):
    """Detailed serializer for document views."""

    contact = ContactListSerializer(read_only=True)
    lines = InvoiceLineSerializer(many=True, read_only=True)
    status_history = serializers.SerializerMethodField()
    peppol_status = serializers.CharField(source="invoicenow_status", read_only=True)
    # P6/F-11: the payment state — the model persists amount_paid (P5/H-1)
    # and the DB exposes amount_due as a generated column
    # (total_amount - amount_paid) that the model does not declare.
    amount_due = serializers.SerializerMethodField()
    # P108 (v1.2.16): the statutory tax point, read-only with the
    # document_date fallback (NULL = pre-P108 row / unapproved draft).
    tax_point_date = serializers.SerializerMethodField()
    # P40/BE-P40-H2: the original-invoice reference — the detail surface
    # the operator's web page consumes must carry what the customer-facing
    # PDF has carried since P37 (the list serializer already carries the
    # bare id; the detail page needs the number + the date to render the
    # reference without a second fetch). get_document select_relateds the
    # FK so the reference rides the detail SELECT (no extra round trip).
    related_document = RelatedDocumentSerializer(read_only=True)
    # P135 (audit 1's I-03): the statutory warnings list (the GST
    # serializer's P108/E shape — an always-present list of plain
    # strings, empty in the normal case). Today's one entry: the
    # tax-invoice issuance-duty disclosure — IRAS GST requires a tax
    # invoice to be ISSUED within 30 days of the time of supply; the
    # approval IS the issuing act (P100/A18), so a >30-day lag between
    # approved_at and the tax point (the P108 fallback
    # tax_point_date or issue_date) is disclosed. DISCLOSURE ONLY —
    # the duty is already breached at issuance; blocking approval
    # would not cure it (the P130/P124 doctrine). Pure instance
    # arithmetic — zero extra queries.
    warnings = serializers.SerializerMethodField()

    class Meta:
        model = InvoiceDocument
        fields = [
            "id",
            "document_type",
            "document_number",
            "contact",
            "issue_date",
            "tax_point_date",
            "due_date",
            "reference",
            "notes",
            "status",
            "lines",
            "total_excl",
            "gst_total",
            "total_incl",
            "currency",
            "amount_paid",
            "amount_due",
            "journal_entry_id",
            "peppol_status",
            "approved_at",
            "voided_at",
            "status_history",
            "related_document",
            "warnings",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "document_number",
            "total_excl",
            "gst_total",
            "total_incl",
            "created_at",
            "updated_at",
        ]

    def get_status_history(self, obj: InvoiceDocument) -> list[dict[str, Any]]:
        """Synthesize the status history from the model's timestamps
        (P9/C-5 — the field previously returned [] behind a TODO).

        created_at -> DRAFT, approved_at -> APPROVED, voided_at -> VOID.
        SENT and PAID have no dedicated timestamps (the model stores no
        sent_at/paid_at) — they are absent rather than invented; a full
        event log needs the audit module's coverage decision.
        """
        history = [{"status": "DRAFT", "at": obj.created_at.isoformat()}]
        if obj.approved_at:
            history.append({"status": "APPROVED", "at": obj.approved_at.isoformat()})
        if obj.voided_at:
            history.append({"status": "VOID", "at": obj.voided_at.isoformat()})
        return history

    def get_amount_due(self, obj: InvoiceDocument) -> str:
        """Outstanding balance — mirrors the DB generated column
        invoicing.document.amount_due (total_amount - amount_paid)."""
        return str(obj.total_incl - obj.amount_paid)

    def get_tax_point_date(self, obj: InvoiceDocument) -> date | None:
        """P108: the statutory tax point (IRAS earlier-of rule), with the
        issue_date fallback — NULL tax points (pre-P108 rows, drafts)
        read the document basis."""
        return obj.tax_point_date or obj.issue_date

    def get_warnings(self, obj: InvoiceDocument) -> list[str]:
        """P135 (audit 1's I-03): the statutory warnings, pure instance
        arithmetic (zero extra queries — the query-budget doctrine).
        The issuance-duty disclosure: IRAS GST (e-Tax Guide: Tax
        Invoice) requires issuance within 30 days of the time of
        supply; the approval is the issuing act (P100/A18), so the
        lag measures approved_at against the tax point (the same
        P108 fallback the read surface carries). Quiet in the normal
        case (issued within 30 days, or not yet issued).
        """
        warnings: list[str] = []
        if obj.approved_at:
            tax_point = obj.tax_point_date or obj.issue_date
            days_late = (obj.approved_at.date() - tax_point).days
            if days_late > 30:
                warnings.append(
                    f"This tax invoice was issued {days_late} days after "
                    "its time of supply — IRAS GST requires a tax invoice "
                    "to be issued within 30 days of the time of supply. "
                    "The duty is already breached at issuance; this "
                    "disclosure stands for the audit trail (the timestamps "
                    "ride the approved_at/tax_point_date fields)."
                )
        return warnings


class InvoiceDocumentCreateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for creating a new document."""

    document_type = serializers.ChoiceField(choices=InvoiceDocument.DOCUMENT_TYPES)
    # P203 (the ADR-P202 execution contract): the supply class — a
    # ChoiceField over the model's own vocabulary (the P11/M-5
    # doctrine; STANDARD = the ordinary supply, the default posture
    # every pre-rung document re-reads as).
    supply_class = serializers.ChoiceField(
        choices=InvoiceDocument.SUPPLY_CLASSES,
        required=False,
        default="STANDARD",
    )
    contact_id = serializers.UUIDField()
    issue_date = serializers.DateField()
    due_date = serializers.DateField(required=False, allow_null=True)
    reference = serializers.CharField(max_length=100, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    # P14/M-4: REQUIRED with min_length=1 — a document without lines is a
    # data error, not a valid state (the view's data["lines"] KeyError'd
    # to a 500 when the field was optional).
    lines = serializers.ListField(
        child=InvoiceLineCreateSerializer(),
        required=True,
        min_length=1,
    )
    # P14/H-4: the original invoice a credit note corrects — REQUIRED at
    # the service layer for *_CREDIT_NOTE (validated there, where the
    # same-contact + cap rules live; here it is just the typed pass-through).
    related_document_id = serializers.UUIDField(required=False, allow_null=True)


class InvoiceDocumentUpdateSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for updating a document draft."""

    due_date = serializers.DateField(required=False)
    reference = serializers.CharField(max_length=100, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)


class StatusTransitionSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for status transition request.

    P7/F-2: `status` is a ChoiceField over the real doc_status vocabulary —
    the pre-P7 bare CharField accepted arbitrary strings (and the view's
    permission check compared against the non-existent "VOIDED" literal).
    """

    status = serializers.ChoiceField(choices=InvoiceDocument.STATUS_CHOICES)
    reason = serializers.CharField(required=False, allow_blank=True)


class QuoteConversionSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for quote to invoice conversion."""

    quote_id = serializers.UUIDField()


class RecipientListField(serializers.ListField):
    """Email list that also accepts a single bare string (normalized to a
    one-element list — P7/F-6: the email task requires a list; a string
    crashed it silently)."""

    def to_internal_value(self, data: Any) -> Any:
        if isinstance(data, str):
            data = [data]
        return super().to_internal_value(data)


class InvoiceSendSerializer(serializers.Serializer[dict[str, Any]]):
    """Serializer for the send-invoice-email payload (P7/F-6).

    Recipients are email-validated and NORMALIZED: a single string is
    accepted and becomes a one-element list (the email task requires a
    list — a bare string crashed it silently while the API had already
    returned success).
    """

    to = RecipientListField(child=serializers.EmailField(), required=False, allow_empty=True)
    cc = RecipientListField(child=serializers.EmailField(), required=False, allow_empty=True)
    bcc = RecipientListField(child=serializers.EmailField(), required=False, allow_empty=True)
    # P8/G-6: the `message` field is gone — it was validated but never
    # delivered (the task has no body-message parameter; the document
    # notes already travel in the attached PDF). A field that promises
    # behavior must deliver it or disappear.

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        # `to` may be omitted entirely — the service falls back to the
        # contact's email — but an explicitly EMPTY list must not silently
        # drop every recipient.
        if "to" in data and not data["to"]:
            raise serializers.ValidationError(
                {"to": "Provide at least one recipient, or omit 'to' to use the contact's email."}
            )
        return data
