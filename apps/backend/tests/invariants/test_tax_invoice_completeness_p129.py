"""P129 — the full tax-invoice completeness gate (audit 1's F-03).

The 2026-12-08 independent audit (finding F-03, Medium): "Approval
validates only the supplier's registration window. Nothing checks that,
for a GST-registered supplier issuing a **full tax invoice** (total
incl. GST above S$1,000), the customer's name **and address** are
present. The PDF prints ``{{ contact.address_line_1|default:"" }}``, so
a missing address renders silently as a blank line under 'Bill To'."

The regulatory basis (IRAS "Invoicing Customers"): a full tax invoice
must carry the customer's name and address; the simplified tax invoice
(no customer details) is allowed only when the total incl. GST does
not exceed S$1,000.

The audit's fix — executed here as the RED-first contract: "At
``approve_document`` for ``SALES_INVOICE`` where ``org.gst_registered``
and ``total_incl > 1000``, require ``contact.name`` and an address, with
a typed 400; add tests for the threshold boundary (1000.00 vs
1000.01)."

The boundary rows (the arithmetic is the P128 HALF_UP contract):
- 1 x 917.43 at SR 9% — GST 82.57 (917.43 x 0.09 = 82.5687 -> 82.57),
  total incl. 1000.00 EXACTLY: the simplified carve-out holds (approval
  succeeds without an address);
- 1 x 917.44 at SR 9% — GST 82.57 (82.5696 -> 82.57), total incl.
  1000.01: the full tax-invoice gate applies — the RED row.
"""

from datetime import date
from decimal import Decimal
from uuid import UUID

import pytest
from django.db import connection

from apps.core.models import (
    AppUser,
    Contact,
    FiscalPeriod,
    FiscalYear,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from apps.invoicing.services import DocumentService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _seed_coa(org_id: UUID, gst_registered: bool = True) -> None:
    """Seed the REAL chart via the SQL function (the live path)."""
    from apps.core.models import DocumentSequence

    DocumentSequence.objects.filter(org_id=org_id).delete()
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.seed_default_chart_of_accounts(%s, %s)",
            [str(org_id), gst_registered],
        )


def _fy_and_period(org: Organisation) -> None:
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="Jan 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )


def _sr_tax_code(org: Organisation) -> TaxCode:
    existing = TaxCode.objects.filter(org=org, code="SR", effective_from=date(2024, 1, 1)).first()
    if existing:
        return existing
    return TaxCode.objects.create(
        org=org,
        code="SR",
        description="Standard Rate",
        rate=Decimal("0.0900"),
        is_input=False,
        is_output=True,
        is_claimable=True,
        f5_supply_box=1,
        f5_tax_box=6,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _zr_tax_code(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org,
        code="ZR",
        description="Zero Rate",
        rate=Decimal("0.0000"),
        is_input=False,
        is_output=True,
        is_claimable=True,
        f5_supply_box=2,
        f5_tax_box=6,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _draft_document(
    org: Organisation,
    document_type: str,
    with_address: bool,
    name: str = "F-03 Customer",
) -> InvoiceDocument:
    contact = Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name=name,
        email="f03@x.sg",
        address_line_1="1 Boundary Rd" if with_address else "",
    )
    return DocumentService.create_document(
        org_id=org.id,
        document_type=document_type,
        contact_id=contact.id,
        issue_date=date(2024, 1, 15),
    )


def _ensure_chart_and_period(org: Organisation) -> None:
    """Idempotent substrate: the chart + the open period exist ONCE per
    org (the credit-note row mints two documents through the same
    seed — the P128 single-call pattern would collide on
    uq_account_org_code)."""
    from apps.core.models import Account

    if not Account.objects.filter(org_id=org.id, code="4000").exists():
        _seed_coa(org.id, gst_registered=True)
    if not FiscalPeriod.objects.filter(org_id=org.id).exists():
        _fy_and_period(org)


def _sr_line_totaling(
    org: Organisation, document: InvoiceDocument, unit_price: str
) -> InvoiceLine:
    """One SR line whose total incl. GST lands where the row needs it."""
    _ensure_chart_and_period(org)
    tax_code = _sr_tax_code(org)
    from apps.core.models import Account

    revenue = Account.objects.get(org=org, code="4000")
    return DocumentService.add_line(
        org_id=org.id,
        document_id=document.id,
        account_id=revenue.id,
        description="F-03 boundary row",
        quantity=Decimal("1"),
        unit_price=Decimal(unit_price),
        tax_code_id=tax_code.id,
    )


class TestFullTaxInvoiceCompletenessP129:
    """F-03: the approval gate for full tax invoices above S$1,000."""

    def test_over_threshold_without_address_is_refused(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The RED row — total incl. 1000.01, no customer address: the
        approval must raise the typed ValidationError (the house 400)."""
        document = _draft_document(
            test_organisation, "SALES_INVOICE", with_address=False
        )
        _sr_line_totaling(test_organisation, document, "917.44")
        document.refresh_from_db()
        assert document.total_incl == Decimal("1000.01"), (
            f"the row's precondition: total incl. exactly 1000.01 "
            f"(got {document.total_incl})"
        )
        with pytest.raises(ValidationError) as excinfo:
            DocumentService.approve_document(
                test_organisation.id, document.id, test_user
            )
        assert "address" in str(excinfo.value).lower()

    def test_the_boundary_total_without_address_is_allowed(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The both-modes pin — total incl. EXACTLY 1000.00: the
        simplified-invoice carve-out (no customer details required)."""
        document = _draft_document(
            test_organisation, "SALES_INVOICE", with_address=False
        )
        _sr_line_totaling(test_organisation, document, "917.43")
        document.refresh_from_db()
        assert document.total_incl == Decimal("1000.00")
        approved = DocumentService.approve_document(
            test_organisation.id, document.id, test_user
        )
        assert approved.status == "APPROVED"

    def test_over_threshold_with_address_is_approved(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The compliant row — name + address at 1000.01: approval
        succeeds (the gate is satisfied, the legal number allocates)."""
        document = _draft_document(
            test_organisation, "SALES_INVOICE", with_address=True
        )
        _sr_line_totaling(test_organisation, document, "917.44")
        document.refresh_from_db()
        assert document.total_incl == Decimal("1000.01")
        approved = DocumentService.approve_document(
            test_organisation.id, document.id, test_user
        )
        assert approved.status == "APPROVED"
        assert approved.document_number.startswith("INV-")

    def test_unregistered_org_over_threshold_is_allowed(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """Not a tax invoice: an unregistered org cannot charge GST (the
        P14 gate refuses GST-charging lines), so the F-03 gate must NOT
        apply — a ZR invoice over 1000 without an address approves."""
        test_organisation.gst_registered = False
        test_organisation.save(update_fields=["gst_registered"])
        _seed_coa(test_organisation.id, gst_registered=False)
        _fy_and_period(test_organisation)
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="ZR No-Address Cust",
            email="zr@x.sg",
            address_line_1="",
        )
        document = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_INVOICE",
            contact_id=contact.id,
            issue_date=date(2024, 1, 15),
        )
        from apps.core.models import Account

        revenue = Account.objects.get(org=test_organisation, code="4000")
        DocumentService.add_line(
            org_id=test_organisation.id,
            document_id=document.id,
            account_id=revenue.id,
            description="Zero-rated export",
            quantity=Decimal("1"),
            unit_price=Decimal("1200.00"),
            tax_code_id=_zr_tax_code(test_organisation).id,
        )
        document.refresh_from_db()
        assert document.total_incl == Decimal("1200.00")
        approved = DocumentService.approve_document(
            test_organisation.id, document.id, test_user
        )
        assert approved.status == "APPROVED"

    def test_credit_note_over_threshold_is_allowed(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """A credit note is not the F-03 instrument: the IRAS rule speaks
        to tax invoices; the credit note keeps its own P37 reference
        contract. Over the threshold without an address: approved."""
        # The P14/H-4 contract: a credit note must reference its original
        # invoice — mint one first.
        original = _draft_document(
            test_organisation, "SALES_INVOICE", with_address=True
        )
        _sr_line_totaling(test_organisation, original, "917.44")
        DocumentService.approve_document(
            test_organisation.id, original.id, test_user
        )
        document = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_CREDIT_NOTE",
            contact_id=original.contact_id,
            issue_date=date(2024, 1, 20),
            related_document_id=original.id,
        )
        contact = Contact.objects.get(id=original.contact_id)
        contact.address_line_1 = ""
        contact.save(update_fields=["address_line_1"])
        _sr_line_totaling(test_organisation, document, "917.44")
        document.refresh_from_db()
        assert document.total_incl == Decimal("1000.01")
        approved = DocumentService.approve_document(
            test_organisation.id, document.id, test_user
        )
        assert approved.status == "APPROVED"

    def test_a_whitespace_name_cannot_slip_the_gate(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The defensive name check: a whitespace-only name is not a
        name. (The model requires the field, but blank content is
        representable; the gate strip-checks both halves.)"""
        document = _draft_document(
            test_organisation,
            "SALES_INVOICE",
            with_address=True,
            name="   ",
        )
        _sr_line_totaling(test_organisation, document, "917.44")
        document.refresh_from_db()
        assert document.total_incl == Decimal("1000.01")
        with pytest.raises(ValidationError) as excinfo:
            DocumentService.approve_document(
                test_organisation.id, document.id, test_user
            )
        assert "name" in str(excinfo.value).lower()
