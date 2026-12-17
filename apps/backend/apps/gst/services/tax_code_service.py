"""
Tax Code service for LedgerSG GST module.

Manages GST tax codes including:
- Listing tax codes (seeded + custom)
- Creating custom tax codes
- Validating tax codes for invoices
- Getting current GST rate

P123 (audit 1's M-01): the SQL-seeded SYSTEM rows are the single
source of truth for the IRAS catalogue — this module no longer carries
its own constant dict (the pre-P123 IRAS_TAX_CODES drifted from the
schema seed: IM was per-org only, ZP/EP/OP/RS/TX-RE/TX-E were
SQL-only, and the two sources disagreed on ES). Every consumer — the
reserved-code guard, the org-creation seed and the IRAS-info accessor
— reads the system rows via :func:`get_system_tax_codes`.
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import UUID

from django.utils import timezone

from apps.core.models import TaxCode
from common.exceptions import DuplicateResource, ResourceNotFound, ValidationError

# The org-creation seed's deliberate 8-code core (the P109 scope note:
# partially-exempt filers opt in to the residual / reverse-charge
# codes by using them — the seed stops here).
ORG_SEED_CORE_CODES = ("SR", "ZR", "ES", "OS", "TX", "IM", "BL", "NA")


def get_system_tax_codes() -> dict[str, dict[str, Any]]:
    """The current system tax-code catalogue (the single source).

    The SQL seed (database_schema.sql §14e) is authoritative; this
    accessor reads the live current-band system rows (``org_id IS
    NULL``, open-ended, active, not deleted) — never a hand-listed
    constant — so the catalogue and its F5 box mappings can only
    change through the schema (and the parity gate
    tests/gst/test_tax_code_catalogue_parity_p123.py fails when
    either the seed or the DB drifts).
    """
    catalogue: dict[str, dict[str, Any]] = {}
    rows = TaxCode.objects.filter(
        org_id__isnull=True,
        effective_to__isnull=True,
        is_active=True,
        deleted_at__isnull=True,
    ).order_by("display_order", "code")
    for row in rows:
        catalogue[row.code] = {
            "name": row.name or row.code,
            "rate": row.rate or Decimal("0.0000"),
            "is_gst_charged": row.is_gst_charged,
            "is_input": row.is_input,
            "is_output": row.is_output,
            "is_claimable": row.is_claimable,
            "description": row.description or "",
            "f5_supply_box": row.f5_supply_box,
            "f5_purchase_box": row.f5_purchase_box,
            "f5_tax_box": row.f5_tax_box,
        }
    return catalogue


class TaxCodeService:
    """Service class for tax code operations."""

    @staticmethod
    def list_tax_codes(
        org_id: UUID | None,
        is_active: bool | None = None,
        is_gst_charged: bool | None = None,
        include_system: bool = True,
        code: str | None = None,
        effective_on: date | None = None,
    ) -> list[TaxCode]:
        """
        List tax codes for an organisation — ``org_id=None`` reads the
        system rows only (the P123 parity gate's view).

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
    def resolve_rate(org_id: UUID, tax_code_id: UUID, on_date: date) -> Decimal:
        """P96/A10 (audit H-01): the ``(code, date) -> rate`` seam.

        The dated row is the ONLY rate source: the row named by
        ``tax_code_id`` must be in force on ``on_date`` or the call FAILS
        CLOSED (a wrong rate is worse than an error — the B-3/H-04
        doctrine). This mirrors ``gst.calculate``'s SQL semantics
        (effective-window lookup, newest row wins) so the Python and SQL
        rate resolutions can never diverge — two implementations, one
        truth.
        """
        tax_code = TaxCodeService.get_tax_code(org_id, tax_code_id)
        if not TaxCodeService.is_effective(tax_code, on_date):
            raise ValidationError(
                f"Tax code {tax_code.code} is not effective on "
                f"{on_date.isoformat()} — no rate is in force on that date; "
                "use the rate row in force on the document date.",
                code="tax_code_not_effective",
            )
        return tax_code.rate or Decimal("0.00")

    @staticmethod
    def get_tax_code_by_code(org_id: UUID, code: str, as_of: date | None = None) -> TaxCode | None:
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
                    Q(code=code.upper()) & (Q(org_id=org_id) | Q(org_id__isnull=True)),
                    is_active=True,
                    deleted_at__isnull=True,
                )
                .filter(Q(effective_from__isnull=True) | Q(effective_from__lte=as_of))
                .filter(Q(effective_to__isnull=True) | Q(effective_to__gte=as_of))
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
        **kwargs: Any,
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

        # P123/M-01: the reservation covers EVERY system code (the
        # pre-P123 hand-list covered only the 8 Python-constant codes,
        # so an org could create a custom RS / TX-RE that shadowed the
        # system row — the audit's exact gap).
        if TaxCode.objects.filter(org_id__isnull=True, code=code).exists():
            raise ValidationError(f"Tax code '{code}' is reserved.")

        if not (is_input or is_output or code == "NA"):
            raise ValidationError("Tax code must be an input code, an output code, or 'NA'.")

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
            **kwargs,
        )

        return tax_code

    # P226 (LSG10-M01, the 2026-12-16 report 2): the statutory field
    # family — value-changes refuse on org-owned rows (write-once; a
    # rate edit in place retroactively changes every future computation
    # that resolves the code and silently disagrees with every FILED
    # return computed under the old rate). IRAS rates change by
    # effective-dated rows (the system SR trio 9/8/7%), never by
    # mutation. A no-op resubmission of the identical value is NOT a
    # change and stays legal (idempotent client re-submissions).
    STATUTORY_FIELDS = (
        "code",
        "rate",
        "f5_supply_box",
        "f5_purchase_box",
        "f5_tax_box",
        "is_gst_charged",
        "effective_from",
        "effective_to",
        "is_input",
        "is_output",
    )

    @staticmethod
    def update_tax_code(
        org_id: UUID, tax_code_id: UUID, **updates: Any
    ) -> TaxCode:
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
                "updated. Correct a wrong-rate catalogue row through the "
                "tax-code catalogue process (operator escalation) — the "
                "editable family on your OWN rows is name/description/"
                "is_active."
            )

        # P226 (LSG10-M01): the write-once guard — the SERVICE seam (not
        # just the serializer), so the mass-assignment hole stays closed
        # for any future caller. The audit's live repro: PATCH
        # {"rate": "0.0500"} re-aimed the org's SR row 9% -> 5% while
        # the description still read 9%.
        for key in TaxCodeService.STATUTORY_FIELDS:
            if key not in updates:
                continue
            new_value = updates[key]
            old_value = getattr(tax_code, key)
            if new_value != old_value and not (
                new_value is None and old_value is None
            ):
                raise ValidationError(
                    f"'{key}' is a statutory tax-code field and cannot be "
                    "changed in place — every FILED return computed under "
                    "the old value would silently disagree. A wrong-rate "
                    "row is corrected by creating a NEW code entry under "
                    "a NEW (non-reserved) code string (or escalating "
                    "through the tax-code catalogue process); the "
                    "editable family is name/description/is_active.",
                    code="statutory_field_immutable",
                )

        # P236/V5: the no-op save skip — a PATCH whose every applied
        # update equals the row's current value writes NOTHING (the
        # pre-P236 shape bumped updated_at on a no-op resubmission,
        # the LSG15-M10 timestamp-write finding; the idempotent
        # re-submission stays legal AND stampless).
        changed = False
        for key, value in updates.items():
            if hasattr(tax_code, key):
                old_value = getattr(tax_code, key)
                setattr(tax_code, key, value)
                if old_value != value and not (
                    old_value is None and value is None
                ):
                    changed = True

        if not changed:
            return tax_code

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
    def seed_default_tax_codes(org_id: UUID) -> list[TaxCode]:
        """
        Seed default IRAS tax codes for a new organisation.

        P123/M-01: the copies are seeded FROM the system rows (the
        single source) — same deliberate 8-code core, values carried
        from the catalogue the schema seeds, so an org's copy can
        never disagree with the system row it shadows.
        """
        created = []
        system_rows = {
            row.code: row
            for row in TaxCode.objects.filter(
                org_id__isnull=True,
                code__in=ORG_SEED_CORE_CODES,
                effective_to__isnull=True,
                is_active=True,
                deleted_at__isnull=True,
            )
        }
        for code in ORG_SEED_CORE_CODES:
            if TaxCode.objects.filter(org_id=org_id, code=code).exists():
                continue
            source = system_rows[code]
            tax_code = TaxCode.objects.create(
                org_id=org_id,
                code=code,
                name=source.name or code,
                rate=source.rate,
                is_gst_charged=source.is_gst_charged,
                is_input=source.is_input,
                is_output=source.is_output,
                is_claimable=source.is_claimable,
                description=source.description or "",
                f5_supply_box=source.f5_supply_box,
                f5_purchase_box=source.f5_purchase_box,
                f5_tax_box=source.f5_tax_box,
                is_active=True,
                effective_from=source.effective_from or date(2024, 1, 1),
            )
            created.append(tax_code)
        return created

    @staticmethod
    def get_iras_tax_codes_info() -> dict[str, Any]:
        """
        Get information about IRAS-defined tax codes.

        P123/M-01: the map covers the WHOLE current system catalogue
        (from :func:`get_system_tax_codes`) — the pre-P123 constant
        served only its own 8 codes.
        """
        info = {}
        for code, config in get_system_tax_codes().items():
            entry = {
                "name": config["name"],
                "rate": str(config["rate"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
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
