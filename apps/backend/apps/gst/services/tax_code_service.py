"""
Tax Code service for LedgerSG GST module.

Manages GST tax codes including:
- Listing tax codes (seeded + custom)
- Creating custom tax codes
- Validating tax codes for invoices
- Getting current GST rate
"""

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

from django.utils import timezone

from apps.core.models import TaxCode
from common.exceptions import DuplicateResource, ResourceNotFound, ValidationError

# IRAS-defined tax codes (seeded)
IRAS_TAX_CODES = {
    "SR": {
        "name": "Standard-Rated Supply",
        "rate": Decimal("0.0900"),
        "is_gst_charged": True,
        "is_input": False,
        "is_output": True,
        "description": "Standard-rated supplies (9% GST)",
        "f5_supply_box": 1,
        "f5_tax_box": 6,
    },
    "ZR": {
        "name": "Zero-Rated Supply",
        "rate": Decimal("0.0000"),
        "is_gst_charged": True,
        "is_input": False,
        "is_output": True,
        "description": "Zero-rated supplies (exports, international services)",
        "f5_supply_box": 2,
    },
    "ES": {
        "name": "Exempt Supply",
        "rate": Decimal("0.0000"),
        "is_gst_charged": False,
        "is_input": False,
        "is_output": True,
        "description": "Exempt supplies (financial services, residential rent)",
        "f5_supply_box": 3,
    },
    "OS": {
        "name": "Out-of-Scope Supply",
        "rate": Decimal("0.0000"),
        "is_gst_charged": False,
        "is_input": False,
        "is_output": True,
        "description": "Out-of-scope supplies (asset sales, private transactions)",
    },
    "TX": {
        "name": "Taxable Purchase",
        "rate": Decimal("0.0900"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "description": "Taxable purchases with GST incurred",
        "f5_purchase_box": 5,
        "f5_tax_box": 7,
    },
    "IM": {
        "name": "Import Supply",
        "rate": Decimal("0.0900"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "description": "Imported goods (GST paid at customs)",
        "f5_purchase_box": 5,
        "f5_tax_box": 7,
    },
    "BL": {
        "name": "Blocked Input Tax",
        "rate": Decimal("0.0900"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "is_claimable": False,
        "description": "GST incurred but blocked from claiming (e.g. motor vehicles)",
        "f5_purchase_box": 5,
    },
    "NA": {
        "name": "Not Applicable",
        "rate": Decimal("0.0000"),
        "is_gst_charged": False,
        "is_input": True,
        "is_output": True,
        "description": "Transactions where GST is not applicable",
    },
}


class TaxCodeService:
    """Service class for tax code operations."""

    @staticmethod
    def list_tax_codes(
        org_id: UUID,
        is_active: bool | None = None,
        is_gst_charged: bool | None = None,
        include_system: bool = True,
        code: str | None = None,
        effective_on: date | None = None,
    ) -> list[TaxCode]:
        """
        List tax codes for an organisation.

        ``effective_on`` filters to the rows in force on that date (one row
        per code for a typical history) — without it, every history row is
        returned, newest rate first within each code (B-3/H-04).
        """
        from django.db.models import F, Q
        queryset = TaxCode.objects.filter(Q(org_id=org_id) | Q(org_id__isnull=True))

        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        if is_gst_charged is not None:
            queryset = queryset.filter(is_gst_charged=is_gst_charged)

        if code:
            queryset = queryset.filter(code=code.upper())

        if not include_system:
            queryset = queryset.filter(org_id__isnull=False)

        if effective_on is not None:
            queryset = queryset.filter(
                Q(effective_from__isnull=True) | Q(effective_from__lte=effective_on)
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=effective_on))

        rows = queryset.order_by(
            "code",
            F("org_id").asc(nulls_last=True),
            F("effective_from").desc(nulls_last=True),
        )

        if effective_on is not None:
            # Resolve to the single row a document dated effective_on would
            # use per code: org-scoped row beats the system row, newest
            # effective_from wins within each scope.
            seen_codes = set()
            resolved = []
            for row in rows:
                if row.code in seen_codes:
                    continue
                seen_codes.add(row.code)
                resolved.append(row)
            return resolved

        # P14/M-10: without effective_on, dedupe per (code, effective_from,
        # effective_to) — a seeded org's copy shadows the identical SYSTEM
        # band (the pre-P14 list returned both, so UI dropdowns showed every
        # code twice). Distinct bands are legitimate rate history and stay.
        # Row order (org first within a code, newest effective_from first)
        # makes the FIRST row of each band the org row when both exist.
        seen_bands = set()
        resolved = []
        for row in rows:
            band = (
                row.code,
                row.effective_from,
                row.effective_to,
            )
            if band in seen_bands:
                continue
            seen_bands.add(band)
            resolved.append(row)
        return resolved

    @staticmethod
    def get_tax_code(org_id: UUID, tax_code_id: UUID) -> TaxCode:
        """
        Get tax code by ID.
        """
        from django.db.models import Q
        try:
            return TaxCode.objects.get(
                Q(id=tax_code_id) & (Q(org_id=org_id) | Q(org_id__isnull=True))
            )
        except TaxCode.DoesNotExist as exc:
            raise ResourceNotFound(f"Tax code {tax_code_id} not found") from exc

    @staticmethod
    def is_effective(tax_code: TaxCode, on_date: date) -> bool:
        """
        Whether a tax code row is in force on the given date.

        A NULL effective_from means effective from the beginning; a NULL
        effective_to means open-ended.
        """
        from_start = tax_code.effective_from is None or tax_code.effective_from <= on_date
        to_end = tax_code.effective_to is None or tax_code.effective_to >= on_date
        return from_start and to_end

    @staticmethod
    def get_tax_code_by_code(
        org_id: UUID, code: str, as_of: date | None = None
    ) -> TaxCode | None:
        """
        Get the tax code row in force for ``code`` on ``as_of`` (default today).

        Rate history lives as sibling rows keyed by effective_from/effective_to
        (e.g. SR: 0.07 -> 2022-12-31, 0.08 -> 2023-12-31, 0.09 -> 2024-01-01).
        Resolution rule (B-3/H-04): effective rows only; org-scoped rows win
        over system rows (org_id IS NULL); within the winners, the latest
        effective_from wins. Returns None when nothing is in force — callers
        decide how to fail.
        """
        from django.db.models import F, Q

        as_of = as_of or timezone.localdate()
        try:
            return (
                TaxCode.objects.filter(
                    Q(code=code.upper())
                    & (Q(org_id=org_id) | Q(org_id__isnull=True)),
                    is_active=True,
                    deleted_at__isnull=True,
                )
                .filter(
                    Q(effective_from__isnull=True) | Q(effective_from__lte=as_of)
                )
                .filter(
                    Q(effective_to__isnull=True) | Q(effective_to__gte=as_of)
                )
                .order_by(F("org_id").asc(nulls_last=True), "-effective_from")
                .first()
            )
        except TaxCode.DoesNotExist:
            return None

    @staticmethod
    def create_tax_code(
        org_id: UUID,
        code: str,
        name: str,
        rate: Decimal | None,
        is_gst_charged: bool,
        description: str = "",
        f5_supply_box: int | None = None,
        f5_purchase_box: int | None = None,
        f5_tax_box: int | None = None,
        is_input: bool = False,
        is_output: bool = True,
        **kwargs
    ) -> TaxCode:
        """
        Create a custom tax code.

        Custom codes default to the output (supply) side — the gst.tax_code
        CHECK constraint chk_io_flag requires is_input or is_output (except
        the literal 'NA' code), so callers creating purchase-side codes pass
        is_input=True, is_output=False.
        """
        code = code.upper().strip()

        if not code:
            raise ValidationError("Tax code is required.")

        if code in IRAS_TAX_CODES:
            raise ValidationError(f"Tax code '{code}' is reserved.")

        if not (is_input or is_output or code == "NA"):
            raise ValidationError(
                "Tax code must be an input code, an output code, or 'NA'."
            )

        if TaxCode.objects.filter(org_id=org_id, code=code).exists():
            raise DuplicateResource(f"Tax code '{code}' already exists.")

        tax_code = TaxCode.objects.create(
            org_id=org_id,
            code=code,
            name=name.strip(),
            rate=rate or Decimal("0.0000"),
            is_gst_charged=is_gst_charged,
            description=description.strip(),
            f5_supply_box=f5_supply_box,
            f5_purchase_box=f5_purchase_box,
            f5_tax_box=f5_tax_box,
            is_input=is_input,
            is_output=is_output,
            is_active=True,
            effective_from=timezone.localdate(),
            **kwargs
        )

        return tax_code

    @staticmethod
    def update_tax_code(org_id: UUID, tax_code_id: UUID, **updates) -> TaxCode:
        """
        Update tax code.
        """
        tax_code = TaxCodeService.get_tax_code(org_id, tax_code_id)

        # P16/BE-M6: system (global) tax-code rows are not updateable —
        # the rls_update_tax_code policy's WITH CHECK (org_id = current)
        # refuses any write that leaves org_id NULL, so the previously
        # allowed description/is_active edits surfaced as unhandled
        # InsufficientPrivilege 500s under the application role. Mirror
        # deactivate_tax_code: system rows are read-only through the API.
        if tax_code.org_id is None:
            raise ValidationError(
                "System tax codes are maintained globally and cannot be "
                "updated. Create an organisation-specific tax code to "
                "shadow it (same code, your own effective window)."
            )

        for key, value in updates.items():
            if hasattr(tax_code, key):
                setattr(tax_code, key, value)

        tax_code.save()
        return tax_code

    @staticmethod
    def deactivate_tax_code(org_id: UUID, tax_code_id: UUID) -> TaxCode:
        """
        Deactivate a custom tax code.
        """
        tax_code = TaxCodeService.get_tax_code(org_id, tax_code_id)
        if tax_code.org_id is None:
            raise ValidationError("System tax codes cannot be deactivated.")

        tax_code.is_active = False
        tax_code.save()
        return tax_code

    @staticmethod
    def validate_tax_code_for_invoice(
        org_id: UUID,
        tax_code_id: UUID,
        amount: Decimal,
        is_bcrs_deposit: bool = False
    ) -> dict[str, Any]:
        """
        Validate tax code for an invoice line.
        """
        tax_code = TaxCodeService.get_tax_code(org_id, tax_code_id)

        if not tax_code.is_active:
            raise ValidationError(f"Tax code '{tax_code.code}' is not active.")

        if is_bcrs_deposit:
            return {
                "valid": True,
                "tax_code": tax_code.code,
                "rate": Decimal("0.0000"),
                "gst_amount": Decimal("0.0000"),
                "total_amount": amount,
            }

        if tax_code.rate is not None and tax_code.is_gst_charged:
            gst_amount = (amount * tax_code.rate).quantize(Decimal("0.0001"))
            total_amount = amount + gst_amount
        else:
            gst_amount = Decimal("0.0000")
            total_amount = amount

        return {
            "valid": True,
            "tax_code": tax_code.code,
            "rate": tax_code.rate,
            "gst_amount": gst_amount,
            "total_amount": total_amount,
            "f5_supply_box": tax_code.f5_supply_box,
            "f5_purchase_box": tax_code.f5_purchase_box,
            "f5_tax_box": tax_code.f5_tax_box,
        }

    @staticmethod
    def get_current_gst_rate(org_id: UUID, as_of_date: date | None = None) -> Decimal:
        """
        Get current GST rate (SR code).
        """
        sr_code = TaxCodeService.get_tax_code_by_code(org_id, "SR")
        if sr_code and sr_code.rate is not None:
            return sr_code.rate
        return Decimal("0.0900")

    @staticmethod
    def seed_default_tax_codes(org_id: UUID) -> list[TaxCode]:
        """
        Seed default IRAS tax codes for a new organisation.
        """
        created = []
        for code, config in IRAS_TAX_CODES.items():
            if TaxCode.objects.filter(org_id=org_id, code=code).exists():
                continue

            tax_code = TaxCode.objects.create(
                org_id=org_id,
                code=code,
                name=config["name"],
                rate=config["rate"],
                is_gst_charged=config["is_gst_charged"],
                is_input=config.get("is_input", False),
                is_output=config.get("is_output", False),
                is_claimable=config.get("is_claimable", True),
                description=config["description"],
                f5_supply_box=config.get("f5_supply_box"),
                f5_purchase_box=config.get("f5_purchase_box"),
                f5_tax_box=config.get("f5_tax_box"),
                is_active=True,
                effective_from=date(2024, 1, 1),
            )
            created.append(tax_code)
        return created

    @staticmethod
    def get_iras_tax_codes_info() -> dict[str, Any]:
        """
        Get information about IRAS-defined tax codes.
        """
        info = {}
        for code, config in IRAS_TAX_CODES.items():
            entry = {
                "name": config["name"],
                "rate": str(config["rate"].quantize(Decimal("0.01"))),
                "is_gst_charged": config["is_gst_charged"],
                "description": config["description"],
            }
            # F5 box mapping (supply side for output codes, purchase side
            # for input codes) expressed as the documented box label.
            if config.get("f5_supply_box"):
                entry["box_mapping"] = f"box{config['f5_supply_box']}"
            elif config.get("f5_purchase_box"):
                entry["box_mapping"] = f"box{config['f5_purchase_box']}"
            info[code] = entry
        return info
