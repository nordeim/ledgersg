"""
XML Mapping Service for InvoiceNow/Peppol integration.

Maps LedgerSG InvoiceDocument to UBL 2.1 PINT-SG data structure.
"""

from decimal import Decimal
from typing import Any

from apps.core.models import Contact, InvoiceDocument, InvoiceLine, Organisation, TaxCode
from apps.peppol.peppol_profiles import (
    CUSTOMIZATION_ID as _SHARED_CUSTOMIZATION_ID,
)
from apps.peppol.peppol_profiles import PROFILE_ID as _SHARED_PROFILE_ID


class XMLMappingService:
    """
    Maps InvoiceDocument to UBL 2.1 PINT-SG data structure.

    This service converts LedgerSG invoice data to a dictionary structure
    that can be used to generate UBL 2.1 XML for Peppol transmission.
    """

    # Singapore tax code to PINT-SG GST category mapping.
    #
    # P95/A03: the pre-P95 map emitted the GENERIC codes (S/Z/E/O/K) —
    # the Singapore list (PINT-SG GST-cat,
    # docs.peppol.eu/poac/sg — "Aligned-TaxCategoryCodes") is
    # SR, SRCA-S, SRCA-C, SROVR, SROVR-RS, SROVR-LVG, SRRC, SRLVG,
    # ZR, ES33, ESN33, DS, OS, NA, NG — and "RS → K" was the EU
    # intra-community-supply category (wrong for Singapore reverse
    # charge, which is SRRC). Every mapping below is chosen against the
    # official code list:
    #   - SR/ZR/OS map to themselves (standard/zero-rated/out-of-scope);
    #   - ES → ESN33 (the generic exempt supply; ES33 is reserved for
    #     the reg-33 listed categories, which the seeded ES code does
    #     not distinguish);
    #   - TX/TX-E/BL → SR (a taxable or blocked purchase is a
    #     standard-rated local supply from the supplier's side — the
    #     input-tax denial is a claim matter, not a supply category);
    #   - ZP → ZR (zero-rated purchase);
    #   - RS → SRRC (the reverse-charge regime for B2B imported
    #     services).
    # Unknown codes FAIL CLOSED (see _get_tax_category) — never a
    # silently-wrong category.
    TAX_CATEGORY_MAP = {
        "SR": "SR",  # Standard-rated (9%)
        "ZR": "ZR",  # Zero-rated (0%)
        "ES": "ESN33",  # Exempt (non-reg-33)
        "OS": "OS",  # Out-of-scope
        "TX": "SR",  # Taxable purchase (standard-rated local supply)
        "TX-E": "SR",  # Taxable purchase — input tax denied (still SR)
        "BL": "SR",  # Blocked input tax (Reg 26/27 — the charge is standard-rated)
        "ZP": "ZR",  # Zero-rated purchase
        "RS": "SRRC",  # Reverse charge (B2B imported services)
    }

    # P95/A03: the PINT-SG profile identity — ProfileID is the PINT
    # billing profile (urn:peppol:bis:billing); the customization
    # carries the SG-1 variant. The pre-P95 shape set ProfileID equal
    # to the customization id, which a conformant Access Point rejects.
    #
    # P119 (audit 2 H-01 — the identity reconciled to the primary
    # sources, fetched live 2026-12-07): the OpenPeppol PINT-SG
    # rulebook — https://docs.peppol.eu/poac/sg/pint-sg/bis — "Element
    # cbc:CustomizationID, Element cbc:ProfileID. Invoice and credit
    # note. urn:peppol:pint:billing-1@sg-1 / urn:peppol:bis:billing";
    # and IMDA's own InvoiceNow TX2 data-specification annex
    # (imda.gov.sg — tx2-annex-data-specifications.pdf) carries the same
    # pair. The p34 fixture now matches (it had repeated the
    # customization id in the ProfileID slot — the audit's internal
    # inconsistency); tests/peppol/test_pint_sg_identity_p119.py gates
    # the equality.
    #
    # P129 (audit 2's H-01, the code half): the pair is SINGLE-SOURCED
    # from apps.peppol.peppol_profiles (the audit's "reconcile to the
    # primary source in ONE shared constant" fix) — the pre-P129
    # two-file duplication is structurally gone; the P129 identity
    # gate (tests/peppol/test_peppol_profile_identity_p129.py) pins
    # the identity to the shared module.
    PROFILE_ID = _SHARED_PROFILE_ID
    CUSTOMIZATION_ID = _SHARED_CUSTOMIZATION_ID

    @staticmethod
    def map_invoice_to_ubl(invoice: InvoiceDocument) -> dict[str, Any]:
        """
        Convert InvoiceDocument to UBL 2.1 data structure.

        Args:
            invoice: InvoiceDocument instance

        Returns:
            Dictionary containing UBL 2.1 mapped data

        Raises:
            ValueError: If required Peppol fields are missing
        """

        # Get related objects
        org = invoice.org
        contact = invoice.contact

        # Validate mandatory fields
        XMLMappingService._validate_peppol_requirements(invoice, org, contact)

        # Map to UBL structure
        return {
            # Document Header
            "ubl_version": "2.1",
            "customization_id": XMLMappingService.CUSTOMIZATION_ID,
            "profile_id": XMLMappingService.PROFILE_ID,
            "document_id": invoice.document_number,
            "issue_date": invoice.issue_date.isoformat() if invoice.issue_date else None,
            "due_date": invoice.due_date.isoformat() if invoice.due_date else None,
            "document_type": "CREDIT_NOTE"
            if invoice.document_type == "SALES_CREDIT_NOTE"
            else "INVOICE",
            # Currency
            "currency": invoice.currency or "SGD",
            # P36/BE-P36-H2: the tax currency is the DOCUMENT currency — the
            # tax is computed from the same line amounts (never a divergent
            # denomination). The generator omits the element when equal (the
            # UBL semantic: it exists to declare a DIFFERENT tax currency).
            "tax_currency": invoice.currency or "SGD",
            # P37/BE-P37-L1: the document's notes ride as cbc:Note (the
            # BT-22 analog; the PINT-SG BR-111-GST-SG warning expects a
            # taxable credit note to carry a reason note). The guarded
            # emission — an empty notes field emits nothing, so every
            # notes-empty document keeps its exact bytes.
            "note": (invoice.notes or "").strip() or None,
            # P37/BE-P37-H1: the original-invoice reference — the DB layer
            # REQUIRES related_document_id for every credit note (P14/H-4,
            # quoting the IRAS rule "A credit note must show the number and
            # date of the original tax invoice"); the IRAS InvoiceNow e-Tax
            # Guide §11.6 says the business "should indicate the number and
            # date of the original invoice… when submitting credit note data
            # to IRAS". The pre-P37 mapper dropped the reference entirely —
            # the transmitted credit note could not be matched to the
            # invoice it corrects.
            "billing_reference": XMLMappingService._map_billing_reference(invoice),
            # Supplier (AccountingSupplierParty)
            "supplier": XMLMappingService._map_supplier(org),
            # Customer (AccountingCustomerParty)
            "customer": XMLMappingService._map_customer(contact),
            # Payment Terms
            "payment_terms": XMLMappingService._map_payment_terms(invoice),
            # Tax Totals
            "tax_totals": XMLMappingService._calculate_tax_totals(invoice),
            # Monetary Totals
            "monetary_totals": {
                "line_extension_amount": str(invoice.total_excl or 0),
                "tax_exclusive_amount": str(invoice.total_excl or 0),
                "tax_inclusive_amount": str(invoice.total_incl or 0),
                "payable_amount": str((invoice.total_incl or 0) - (invoice.amount_paid or 0)),
                "prepaid_amount": str(invoice.amount_paid or 0),
            },
            # Invoice Lines
            "lines": [XMLMappingService._map_line(line) for line in invoice.lines.all()],
        }

    @staticmethod
    def _map_billing_reference(invoice: InvoiceDocument) -> dict[str, Any] | None:
        """P37/BE-P37-H1 — the original-invoice reference (IBG-03).

        Maps the DB's related_document into the PINT BillingReference
        shape: the preceding invoice number (IBT-025) and its issue date
        (IBT-026). The service layer enforces related_document_id for
        every credit note (P14/H-4 — the IRAS "number and date of the
        original tax invoice" rule), so a credit note created through
        DocumentService always carries it; the guarded None return keeps
        invoices (and hand-built payloads) reference-free.

        Args:
            invoice: InvoiceDocument instance

        Returns:
            {"id": <original document_number>, "issue_date": <iso date>}
            or None when no related document is set.
        """
        if not invoice.related_document_id:
            return None
        original = invoice.related_document
        if original is None:
            return None
        return {
            "id": original.document_number,
            "issue_date": (original.issue_date.isoformat() if original.issue_date else None),
        }

    @staticmethod
    def _validate_peppol_requirements(
        invoice: InvoiceDocument, org: Organisation, contact: Contact
    ) -> None:
        """
        Validate mandatory fields for Peppol compliance.

        Args:
            invoice: InvoiceDocument instance
            org: Organisation instance
            contact: Contact instance

        Raises:
            ValueError: If required fields are missing
        """
        errors = []

        # Supplier UEN is required
        if not org.uen:
            errors.append("Supplier UEN is required for Peppol transmission")

        # GST registration number if GST-registered
        if org.gst_registered and not org.gst_reg_number:
            errors.append("GST registration number required for GST-registered supplier")

        # Document number is required
        if not invoice.document_number:
            errors.append("Document number is required")

        # Issue date is required
        if not invoice.issue_date:
            errors.append("Issue date is required")

        if errors:
            raise ValueError("; ".join(errors))

    @staticmethod
    def _map_supplier(org: Organisation) -> dict[str, Any]:
        """
        Map Organisation to supplier party structure.

        Args:
            org: Organisation instance

        Returns:
            Supplier dictionary for UBL
        """
        return {
            "name": org.legal_name or org.name,
            "uen": org.uen,
            "gst_registration": org.gst_reg_number if org.gst_registered else None,
            "address": {
                "street": org.address_line_1 or "",
                "street2": org.address_line_2 or "",
                "city": org.city or "Singapore",
                "postal_code": org.postal_code or "",
                "country": org.country or "SG",
            },
            # P106 (audit 1's M-05, both defects): the explicit participant
            # ID wins even when UEN is empty — the pre-P106 expression
            # `A or B if org.uen else None` parsed as `(A or B) if org.uen
            # else None`, silently DISCARDING an operator's explicit ID for
            # exactly those orgs. The UEN fallback renders IMDA's Singapore
            # form `0195:SGUEN<UEN>` (the scheme is 0195 = Singapore UEN,
            # rendered with the SGUEN prefix — Peppol Directory/SAP guides;
            # the unprefixed `0195:<UEN>` is not an addressable endpoint).
            "peppol_id": org.peppol_participant_id or (f"0195:SGUEN{org.uen}" if org.uen else None),
        }

    @staticmethod
    def _map_customer(contact: Contact) -> dict[str, Any]:
        """
        Map Contact to customer party structure.

        Args:
            contact: Contact instance

        Returns:
            Customer dictionary for UBL
        """
        return {
            "name": contact.legal_name or contact.name,
            "uen": contact.uen,
            "gst_registration": contact.gst_reg_number if contact.is_gst_registered else None,
            "address": {
                "street": contact.address_line_1 or "",
                "street2": contact.address_line_2 or "",
                "city": contact.city or "Singapore",
                "postal_code": contact.postal_code or "",
                "country": contact.country or "SG",
            },
            "peppol_id": contact.peppol_id,
        }

    @staticmethod
    def _map_payment_terms(invoice: InvoiceDocument) -> dict[str, Any]:
        """
        Map invoice payment terms.

        Args:
            invoice: InvoiceDocument instance

        Returns:
            Payment terms dictionary
        """
        return {
            "payment_due_date": invoice.due_date.isoformat() if invoice.due_date else None,
            "payment_means": "BANK_TRANSFER",  # Default, can be customized
        }

    @staticmethod
    def _calculate_tax_totals(invoice: InvoiceDocument) -> dict[str, Any]:
        """
        Calculate tax totals grouped by tax rate.

        Args:
            invoice: InvoiceDocument instance

        Returns:
            Tax totals dictionary with categories
        """
        # Group by tax code
        tax_by_code: dict[str, dict[str, Any]] = {}

        for line in invoice.lines.all():
            # Skip BCRS deposit lines
            if line.is_bcrs_deposit:
                continue

            tax_code = line.tax_code
            code_str = tax_code.code if tax_code else "OS"
            # P95/A19: the rate stays a Decimal — the project's
            # no-floats rule (float() was the audit's hygiene finding).
            rate = Decimal(str(tax_code.rate)) if tax_code else Decimal("0")

            if code_str not in tax_by_code:
                tax_by_code[code_str] = {
                    "code": code_str,
                    "rate": rate,
                    "taxable_amount": Decimal("0"),
                    "tax_amount": Decimal("0"),
                    "category": XMLMappingService._get_tax_category(tax_code),
                }

            tax_by_code[code_str]["taxable_amount"] += line.line_amount or 0
            tax_by_code[code_str]["tax_amount"] += line.gst_amount or 0

        # Build tax categories list
        tax_categories = [
            {
                "code": data["code"],
                "rate": data["rate"],
                "taxable_amount": str(data["taxable_amount"]),
                "tax_amount": str(data["tax_amount"]),
                "category": data["category"],
            }
            for data in tax_by_code.values()
        ]

        return {
            "tax_categories": tax_categories,
            "total_tax_amount": str(invoice.gst_total or 0),
        }

    @staticmethod
    def _map_line(line: InvoiceLine) -> dict[str, Any]:
        """
        Map invoice line to UBL format.

        Args:
            line: InvoiceLine instance

        Returns:
            Line dictionary for UBL
        """
        tax_code = line.tax_code

        return {
            "line_id": str(line.line_number),
            "description": line.description or "",
            "quantity": str(line.quantity or 1),
            "unit_code": "EA",  # Default to Each
            "unit_price": str(line.unit_price or 0),
            "line_extension_amount": str(line.line_amount or 0),
            "tax_amount": str(line.gst_amount or 0),
            "tax_rate": str(line.tax_rate or 0),
            "tax_category": XMLMappingService._get_tax_category(tax_code),
            "is_bcrs_deposit": line.is_bcrs_deposit,
        }

    @staticmethod
    def _get_tax_category(tax_code: TaxCode | None) -> str:
        """
        Map a Singapore tax code to its PINT-SG GST category.

        Args:
            tax_code: TaxCode instance or None

        Returns:
            The Singapore PINT-SG category code (SR, ZR, ESN33, OS,
            SRRC, …)

        Raises:
            ValueError: the tax code is not in TAX_CATEGORY_MAP — an
                unmapped code FAILS CLOSED rather than silently emitting
                a category it does not know (the pre-P95 default "O"
                guessed; a wrong category forwarded to IRAS is worse
                than a refused transmission).
        """
        if not tax_code:
            return "OS"  # out of scope (the Singapore category)

        category = XMLMappingService.TAX_CATEGORY_MAP.get(tax_code.code)
        if category is None:
            raise ValueError(
                f"Tax code {tax_code.code!r} has no PINT-SG category "
                f"mapping — add it to TAX_CATEGORY_MAP (the fail-closed "
                f"doctrine: never emit a guessed category to the Access "
                f"Point)."
            )
        return category
