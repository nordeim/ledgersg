"""P201 (audit 2026-12-12_7 R5-M2) — the contact seam's two halves:

(a) the ROLE GATE on the document flow: ``DocumentService.create_document``
    fetched the contact with NO role check — a PURCHASE_* document
    accepted a customer-only contact (and a sales document a
    supplier-only one) with the wrong books silently accruing. The
    fix: the typed ``contact_not_supplier`` / ``contact_not_customer``
    refusals at the document seam.

(b) the ``contact_type`` MAPPING on create: the create serializer
    carried no ``contact_type`` — a client POSTing
    ``{"contact_type": "supplier"}`` got the default customer-only
    contact (both flags defaulted; DRF dropped the unknown key
    silently). The fix: the accepted-and-mapped vocabulary —
    ``customer`` / ``supplier`` / ``both`` — sets the flags honestly;
    absent keeps the documented default (customer).
"""

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import Account, Contact, InvoiceDocument, Organisation, TaxCode
from apps.invoicing.serializers import ContactCreateSerializer
from apps.invoicing.services import ContactService, DocumentService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


class TestContactTypeMappingP201:
    def test_supplier_maps_the_flags(self) -> None:
        """RED for R5-M2's second half: the pre-fix serializer dropped
        the unknown key — the flags stayed at the customer default (the
        web app's own use-contacts.ts sends this exact UPPERCASE word)."""
        serializer = ContactCreateSerializer(
            data={"name": "P201 Supplier", "contact_type": "SUPPLIER"}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_supplier"] is True
        assert serializer.validated_data["is_customer"] is False
        assert "contact_type" not in serializer.validated_data, (
            "the word maps to the flags and never passes through — the "
            "service derives the model column from the flags (the "
            "single-writer doctrine)"
        )

    def test_customer_maps_the_flags(self) -> None:
        serializer = ContactCreateSerializer(
            data={"name": "P201 Customer", "contact_type": "CUSTOMER"}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_customer"] is True
        assert serializer.validated_data["is_supplier"] is False

    def test_both_maps_the_flags(self) -> None:
        serializer = ContactCreateSerializer(
            data={"name": "P201 Both", "contact_type": "BOTH"}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_customer"] is True
        assert serializer.validated_data["is_supplier"] is True

    def test_the_entry_is_case_insensitive_and_normalized(self) -> None:
        """The lowercase entry normalizes to the DB CHECK's UPPERCASE
        vocabulary (the entry is tolerant, the stored value canonical)."""
        serializer = ContactCreateSerializer(
            data={"name": "P201 Lower", "contact_type": "supplier"}
        )
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_supplier"] is True

    def test_absent_keeps_the_documented_default(self) -> None:
        """The standing default survives: no contact_type, the
        customer-only shape (the standing API contract)."""
        serializer = ContactCreateSerializer(data={"name": "P201 Default"})
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["is_customer"] is True
        assert serializer.validated_data["is_supplier"] is False

    def test_an_unknown_word_is_refused(self) -> None:
        serializer = ContactCreateSerializer(
            data={"name": "P201 Bad", "contact_type": "vendor-partner"}
        )
        assert not serializer.is_valid()
        assert "contact_type" in serializer.errors


class TestDocumentRoleGateP201:
    def _contact(self, org: Organisation, *, supplier: bool) -> Contact:
        return ContactService.create_contact(
            org_id=org.id,
            name=f"P201 {'Supplier' if supplier else 'Customer'} Contact",
            is_customer=not supplier,
            is_supplier=supplier,
        )

    def _book(
        self,
        org: Organisation,
        contact: Contact,
        *,
        doc_type: str,
        accounts: dict[str, Account] | None = None,
        tax_codes: dict[str, TaxCode] | None = None,
    ) -> InvoiceDocument:
        # the purchase/sales sides post against their own books' lines
        account = (accounts or {}).get(
            "5000" if doc_type.startswith("PURCHASE") else "4000"
        )
        tax_code = (tax_codes or {}).get("SR")
        line: dict[str, object] = {
            "description": "P201 line",
            "quantity": Decimal("1"),
            "unit_price": Decimal("100.00"),
        }
        if account is not None:
            line["account_id"] = str(account.id)
        if tax_code is not None:
            line["tax_code_id"] = str(tax_code.id)
        return DocumentService.create_document(
            org_id=org.id,
            contact_id=contact.id,
            document_type=doc_type,
            issue_date=date(2026, 3, 5),
            lines=[line],
        )

    def test_a_purchase_bill_refuses_a_customer_only_contact(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """RED for R5-M2's first half: the pre-fix seam fetched the
        contact with no role check — the wrong books silently
        accrued."""
        contact = self._contact(test_organisation, supplier=False)
        with pytest.raises(ValidationError) as raised:
            self._book(test_organisation, contact, doc_type="PURCHASE_INVOICE")
        assert raised.value.code == "contact_not_supplier"

    def test_a_sales_invoice_refuses_a_supplier_only_contact(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        contact = self._contact(test_organisation, supplier=True)
        with pytest.raises(ValidationError) as raised:
            self._book(test_organisation, contact, doc_type="SALES_INVOICE")
        assert raised.value.code == "contact_not_customer"

    def test_a_both_ways_contact_files_both_sides(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The both-ways contact stays the honest shape for mixed
        relationships: both document families accept it."""
        contact = ContactService.create_contact(
            org_id=test_organisation.id,
            name="P201 Both Ways",
            is_customer=True,
            is_supplier=True,
        )
        bill = self._book(
            test_organisation,
            contact,
            doc_type="PURCHASE_INVOICE",
            accounts=test_accounts,
            tax_codes=test_tax_codes,
        )
        invoice = self._book(
            test_organisation,
            contact,
            doc_type="SALES_INVOICE",
            accounts=test_accounts,
            tax_codes=test_tax_codes,
        )
        assert bill.document_type == "PURCHASE_INVOICE"
        assert invoice.document_type == "SALES_INVOICE"
