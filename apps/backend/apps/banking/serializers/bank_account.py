"""
Bank Account Serializers for LedgerSG Banking Module.

Validates all bank account data before persistence.
SEC-001 Remediation: Replaces unvalidated request.data.get() stubs.

P14/H-04b (PDPA): NRIC-type PayNow identifiers are protected identifiers
under Singapore's PDPA — masked by default on READ (first char + last 3,
e.g. S*****67A); the write path rejects values containing '*' (a masked
echo must never corrupt the stored identifier). MOBILE/UEN proxies are not
PDPA protected identifiers and round-trip unchanged.
"""

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.core.models import Account, BankAccount
from common.currency import normalize_currency_code
from common.masking import mask_nric  # P102/M-03: the ONE masking module (the H-04b shape, moved)


class BankAccountSerializer(serializers.ModelSerializer[BankAccount]):
    """Read serializer for BankAccount."""

    # P14/H-04b: NRIC PayNow identifiers are masked on read (PDPA).
    paynow_id = serializers.SerializerMethodField()

    # P310 (Wave D1, the 2026-12-26 audit reports 4/5's H-03/H-07 row,
    # r4 verified live: the Banking card showed the OPENING balance as
    # the account's balance — after a S$327 receipt the card read 0.00
    # while the ledger and dashboard carried 327.00): the
    # ledger-derived CURRENT balance — the GL account's live balance
    # (the same source the ledger page reads), the honest figure the
    # card's headline shows; the opening_balance stays labeled as the
    # opening figure on the web surface.
    current_balance = serializers.SerializerMethodField()

    class Meta:
        model = BankAccount
        fields = [
            "id",
            "org",
            "account_name",
            "bank_name",
            "account_number",
            "bank_code",
            "branch_code",
            "currency",
            "gl_account",
            "paynow_type",
            "paynow_id",
            "is_default",
            "is_active",
            "opening_balance",
            "opening_balance_date",
            "current_balance",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "org", "created_at", "updated_at", "current_balance"]

    def get_paynow_id(self, obj: BankAccount) -> str | None:
        # P102/M-03: the H-04b shape now lives in common.masking — only
        # NRIC-type identifiers mask; MOBILE/UEN round-trip unchanged.
        if obj.paynow_type == "NRIC":
            return mask_nric(obj.paynow_id)
        # P168: the CharField descriptor surfaces as Any to mypy; the
        # model's contract is str (blank=True, never None) — the honest
        # explicit str() narrows the declared return.
        return str(obj.paynow_id) if obj.paynow_id else None

    def get_current_balance(self, obj: BankAccount) -> str:
        """The ledger-derived live balance (the GL account's
        base-currency ΣDr−ΣCr — the opening balance rides the same GL
        as an OPENING_BALANCE entry, so the figure includes it).

        P310/D1 (the N+1 closure, budget-neutral): the list page rides
        the ONE-query annotate (BankAccountService.list's _gl_balance);
        the per-account AccountService.get_account_balance stays the
        detail/create-path fallback.
        """
        from apps.coa.services import AccountService

        annotated = getattr(obj, "_gl_balance", None)
        if annotated is not None:
            balance = annotated
        else:
            balance = AccountService.get_account_balance(
                obj.org_id, obj.gl_account_id
            )
        return str(balance.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class BankAccountCreateSerializer(serializers.ModelSerializer[BankAccount]):
    """
    Write serializer for creating BankAccount.

    Validates:
    - GL account belongs to org and is bank account type
    - PayNow validation: if paynow_type set, paynow_id required
    - No duplicate account_number per org
    """

    # P9/B-4: "no PayNow" is null on the wire — the DB columns are
    # nullable (the CHECK allows NULL or UEN/MOBILE/NRIC; "" violates it).
    # The ModelSerializer default rejected null, so the UI dialog (which
    # sends null when nothing is selected) could never create an account.
    paynow_type = serializers.ChoiceField(
        choices=["UEN", "MOBILE", "NRIC"],
        required=False,
        allow_null=True,
        allow_blank=True,
    )
    paynow_id = serializers.CharField(
        max_length=20, required=False, allow_blank=True, allow_null=True
    )

    class Meta:
        model = BankAccount
        fields = [
            "account_name",
            "bank_name",
            "account_number",
            "bank_code",
            "branch_code",
            "currency",
            "gl_account",
            "paynow_type",
            "paynow_id",
            "is_default",
            "opening_balance",
            "opening_balance_date",
        ]

    def validate_account_name(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError(_("Account name cannot be blank."))
        return value.strip()

    def validate_bank_name(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError(_("Bank name cannot be blank."))
        return value.strip()

    def validate_account_number(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError(_("Account number cannot be blank."))
        return value.strip()

    def validate_currency(self, value: str) -> str:
        # P34/BE-P34-M1: the shared ISO-4217 vocabulary — the pre-P34
        # check (len == 3) accepted any 3-char typo.
        normalized = normalize_currency_code(value)
        if normalized is None:
            raise serializers.ValidationError(
                _("Currency must be an active ISO-4217 code (e.g. SGD, USD, EUR).")
            )
        return normalized

    def validate_opening_balance(self, value: Decimal) -> Decimal:
        if value is None:
            return Decimal("0")
        if value < Decimal("0"):
            raise serializers.ValidationError(_("Opening balance cannot be negative."))
        return value

    def validate_gl_account(self, value: Account) -> Account:
        org_id = self.context.get("org_id")
        if not org_id:
            raise serializers.ValidationError(_("Organisation context required."))

        try:
            account = Account.objects.get(id=value.id, org_id=org_id)
        except Account.DoesNotExist as exc:
            raise serializers.ValidationError(
                _("GL account not found in this organisation.")
            ) from exc

        account_type_name = account.account_type.upper() if account.account_type else ""
        if not account_type_name and account.account_type_ref:
            account_type_name = account.account_type_ref.code.upper()

        if account_type_name != "ASSET":
            raise serializers.ValidationError(
                _("GL account must be an Asset account for bank accounts.")
            )

        sub_type_name = ""
        if account.account_sub_type:
            sub_type_name = account.account_sub_type.name.upper()

        valid_sub_types = ["BANK", "CASH AND BANK", "CASH & BANK", "CASH"]
        if sub_type_name and sub_type_name not in valid_sub_types:
            raise serializers.ValidationError(
                _("GL account must be a Bank or Cash type asset account.")
            )

        return value

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        paynow_type = data.get("paynow_type")
        paynow_id = data.get("paynow_id")

        # "" and null both mean "unset"; the DB stores NULL (P9/B-4)
        if paynow_id == "":
            data["paynow_id"] = None

        # P14/H-04b: a masked read echoed back through the write path must
        # never persist the mask characters into the stored identifier.
        if paynow_id and "*" in str(paynow_id):
            raise serializers.ValidationError(
                {
                    "paynow_id": _(
                        "PayNow ID contains '*' — send the real identifier, "
                        "not the masked display value."
                    )
                }
            )

        if paynow_type and not paynow_id:
            raise serializers.ValidationError(
                {"paynow_id": _("PayNow ID is required when PayNow type is specified.")}
            )

        if paynow_id and not paynow_type:
            raise serializers.ValidationError(
                {"paynow_type": _("PayNow type is required when PayNow ID is provided.")}
            )

        if paynow_id:
            # P168: attrs surfaces mixed field types — the honest narrow
            # (a ChoiceField surfaces str; the multi-select form, a list)
            assert paynow_type is not None
            pt = paynow_type if isinstance(paynow_type, str) else paynow_type[0]
            if pt == "UEN" and len(paynow_id) > 10:
                raise serializers.ValidationError(
                    {"paynow_id": _("UEN PayNow ID must be 10 characters or less.")}
                )
            elif pt == "MOBILE" and not paynow_id.startswith("+"):
                raise serializers.ValidationError(
                    {"paynow_id": _("Mobile PayNow ID must start with '+' (e.g., +65XXXXXXXX).")}
                )
            elif pt == "NRIC" and len(paynow_id) != 9:
                raise serializers.ValidationError(
                    {"paynow_id": _("NRIC PayNow ID must be exactly 9 characters.")}
                )

        return data


class BankAccountUpdateSerializer(serializers.ModelSerializer[BankAccount]):
    """Write serializer for updating BankAccount."""

    # P10/M-1: the P9/B-4 null-PayNow fix, mirrored onto the update path —
    # the model-derived field rejected null (400) and passed "" through to
    # the DB CHECK (paynow_type IS NULL OR paynow_type IN (...)) →
    # IntegrityError 500. Both "unset" wire values normalise to NULL.
    paynow_type = serializers.ChoiceField(
        choices=["UEN", "MOBILE", "NRIC"],
        required=False,
        allow_null=True,
        allow_blank=True,
    )
    paynow_id = serializers.CharField(
        max_length=20, required=False, allow_blank=True, allow_null=True
    )

    class Meta:
        model = BankAccount
        fields = [
            "account_name",
            "bank_name",
            "bank_code",
            "branch_code",
            "paynow_type",
            "paynow_id",
            "is_default",
            "is_active",
            "opening_balance",
            "opening_balance_date",
        ]

    def validate_account_name(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError(_("Account name cannot be blank."))
        return value.strip()

    def validate_bank_name(self, value: str) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError(_("Bank name cannot be blank."))
        return value.strip()

    def validate_opening_balance(self, value: Decimal | None) -> Decimal | None:
        if value is not None and value < Decimal("0"):
            raise serializers.ValidationError(_("Opening balance cannot be negative."))
        return value

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        # Partial PATCH: the effective pair combines the request with the
        # persisted instance values (a field the request omitted keeps its
        # stored value — DRF partial semantics).
        instance_type = getattr(self.instance, "paynow_type", None)
        instance_id = getattr(self.instance, "paynow_id", None)
        eff_type = data.get("paynow_type", instance_type)
        eff_id = data.get("paynow_id", instance_id)

        # P14/H-04b: a masked read echoed back through PATCH must never
        # persist the mask characters into the stored identifier.
        if "paynow_id" in data and data["paynow_id"] and "*" in str(data["paynow_id"]):
            raise serializers.ValidationError(
                {
                    "paynow_id": _(
                        "PayNow ID contains '*' — send the real identifier, "
                        "not the masked display value."
                    )
                }
            )

        # "" and null both mean "unset"; the DB stores NULL (P9/B-4, P10/M-1)
        if eff_type in ("", None):
            eff_type = None
        if eff_id in ("", None):
            eff_id = None

        # Normalise the explicitly-sent fields for storage.
        if "paynow_type" in data:
            data["paynow_type"] = eff_type
        if "paynow_id" in data:
            data["paynow_id"] = eff_id

        # P10/M-1 (the I-5 rider): clearing paynow_id alone leaves the old
        # paynow_type dangling — refuse the broken pair with a clean 400.
        if eff_type is not None and eff_id is None:
            raise serializers.ValidationError(
                {"paynow_id": _("PayNow ID is required when PayNow type is specified.")}
            )
        if eff_id is not None and eff_type is None:
            raise serializers.ValidationError(
                {"paynow_type": _("PayNow type is required when PayNow ID is provided.")}
            )

        return data
