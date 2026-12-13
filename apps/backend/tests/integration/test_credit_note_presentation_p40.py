"""
P40/BE-P40-H2: the original-invoice reference on the detail surface.

The P39 deferred register registered "the API detail serializer omits
related_document (the original-invoice reference the PDF carries is
invisible in the web surface — no broken promise, presentation
semantics only)". This session's live probes confirmed it — and found
the wider gap: the invoices list hardcodes type=SALES_INVOICE, so the
credit-note detail page is reachable ONLY by pasting its URL (a phantom
surface). The register's "presentation semantics only" framing missed
that NO path reaches the page at all.

The reference truth everywhere else:
  - the LIST serializer carries related_document_id (P9/C-6 — the
    quotes CONVERTED badge gates on it);
  - the CREATE serializer accepts related_document_id (P14/H-4 — the
    service REQUIRES it for *_CREDIT_NOTE, enforcing same-contact +
    the cumulative-credit cap);
  - the customer-facing PDF renders the "Original Invoice" block since
    P37 (the IRAS requirement: "a credit note must show the number and
    date of the original tax invoice").
The detail response — the surface the operator's web page consumes —
omits it entirely: the operator cannot see which invoice a credit note
corrects without downloading the PDF.

RED gates (the base tree): the detail serializer + the HTTP detail
response carry no related_document — the key is absent, both asserts
KeyError/fail on the base tree for exactly the right reason.

Controls (PASS on the base tree, must stay green): every existing
detail field keeps its value on the invoice path (the P6/F-11
amount_paid/amount_due pins re-asserted from this spec) and the LIST
serializer still carries related_document_id (the P9/C-6 pin).

Query-parity gate: the credit-note detail endpoint must issue the SAME
bounded set of SELECTs as the invoice detail endpoint (the P29
discipline extended to the reference join — select_related, not a
per-row walk).
"""

from __future__ import annotations

import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework import status

from apps.invoicing.serializers import InvoiceDocumentDetailSerializer
from apps.invoicing.services import DocumentService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

# The fiscal window the test_fiscal_period fixture opens (January 2024).
OPEN_PERIOD_DATE = datetime.date(2024, 1, 15)


def _credit_note_pair(org, contact=None):
    """An APPROVED original invoice + its credit note (the P14/H-4
    contract: same contact, cumulative credit under the original cap)."""
    contact = contact or create_test_contact(org)
    original = create_test_invoice(
        org,
        contact,
        status="APPROVED",
        issue_date=OPEN_PERIOD_DATE,
        due_date=OPEN_PERIOD_DATE + datetime.timedelta(days=30),
    )
    credit_note = create_test_invoice(
        org,
        contact,
        status="APPROVED",
        document_type="SALES_CREDIT_NOTE",
        related_document=original,
        issue_date=OPEN_PERIOD_DATE,
        due_date=OPEN_PERIOD_DATE + datetime.timedelta(days=30),
    )
    return original, credit_note


# ---------------------------------------------------------------------------
# RED gates — the reference on the detail surface
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestRelatedDocumentOnDetailSerializer:
    """The detail serializer exposes the original-invoice reference."""

    def test_detail_serializer_carries_related_document(self, test_organisation) -> None:
        """The serializer-level gate: a credit note serializes its
        original as {id, document_number, issue_date} (RED on the base
        tree: the key is absent from the serializer's fields)."""
        _, cn = _credit_note_pair(test_organisation)

        data = InvoiceDocumentDetailSerializer(cn).data

        assert "related_document" in data, (
            "the detail serializer must expose related_document — the "
            "operator surface needs the original-invoice reference the "
            "PDF has carried since P37"
        )
        related = data["related_document"]
        assert related["id"] == str(cn.related_document_id)
        assert related["document_number"] == cn.related_document.document_number
        assert related["issue_date"] == str(cn.related_document.issue_date)

    def test_http_detail_response_carries_the_real_original_number(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """The HTTP-level gate: GET /documents/{cn}/ returns the nested
        reference with the REAL original document number (RED on the
        base tree: the response JSON carries no related_document key)."""
        original, cn = _credit_note_pair(test_organisation)
        url = f"/api/v1/{test_organisation.id}/invoicing/documents/{cn.id}/"

        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()
        assert "related_document" in body, (
            "the document detail response must carry related_document — "
            "the web detail page cannot render the original-invoice "
            "reference without it"
        )
        related = body["related_document"]
        assert related["id"] == str(original.id)
        assert related["document_number"] == original.document_number
        assert related["issue_date"] == str(original.issue_date)

    def test_service_created_credit_note_serializes_its_original(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The create → detail journey: a credit note created through the
        SERVICE (the P14/H-4 validation path every real credit note
        rides) serializes its original reference on the detail surface
        (RED on the base tree: absent)."""
        contact = create_test_contact(test_organisation, email="p40-cn@example.sg")
        original = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_INVOICE",
            contact_id=contact.id,
            issue_date=OPEN_PERIOD_DATE,
            lines=[
                {
                    "description": "P40 original line",
                    "account_id": str(test_accounts["4000"].id),
                    "quantity": "10.0000",
                    "unit_price": "100.00",
                    "tax_code_id": str(test_tax_codes["SR"].id),
                }
            ],
            user_id=test_user.id,
        )
        # P100/A18: approve_document allocates the legal number and
        # returns the fresh instance — the pre-approval local carries the
        # stale reference.
        original = DocumentService.approve_document(
            org_id=test_organisation.id,
            document_id=original.id,
            user=test_user,
        )

        cn = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_CREDIT_NOTE",
            contact_id=contact.id,
            issue_date=OPEN_PERIOD_DATE,
            related_document_id=original.id,
            lines=[
                {
                    "description": "P40 credit line",
                    "account_id": str(test_accounts["4000"].id),
                    "quantity": "1.0000",
                    "unit_price": "100.00",
                    "tax_code_id": str(test_tax_codes["SR"].id),
                }
            ],
            user_id=test_user.id,
        )

        data = InvoiceDocumentDetailSerializer(cn).data
        assert "related_document" in data
        assert data["related_document"]["document_number"] == original.document_number
        assert data["related_document"]["id"] == str(original.id)


# ---------------------------------------------------------------------------
# Controls — the invoice path stays byte-identical (additive only)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestInvoicePathUnchanged:
    """The additive contract: every existing detail field keeps its value
    on the invoice path; the reference serializes null."""

    def test_invoice_detail_fields_unchanged(self, auth_client, test_user, test_organisation):
        """The P6/F-11 pins re-asserted from this spec: the invoice detail
        carries its payment state exactly as before (PASSES on the base
        tree; must stay green)."""
        contact = create_test_contact(test_organisation, email="p40-inv@example.sg")
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            total_excl=Decimal("1000.0000"),
            gst_total=Decimal("90.0000"),
            total_incl=Decimal("1090.0000"),
            amount_paid=Decimal("400.0000"),
        )
        url = f"/api/v1/{test_organisation.id}/invoicing/documents/{invoice.id}/"

        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()
        assert body["document_type"] == "SALES_INVOICE"
        assert body["amount_paid"] == "400.0000"
        # the P6/F-11 contract: amount_due is the DB generated column
        # semantics (total_incl - amount_paid), mirrored by the serializer
        assert body["amount_due"] == "690.0000"
        assert body["document_number"] == invoice.document_number

    def test_invoice_detail_reference_is_none(self, auth_client, test_user, test_organisation):
        """The additive gate: a plain invoice (no related document)
        serializes related_document null — never an error, never a
        partial object (PASSES on the base tree for the serializer's
        existing fields; the related_document key itself is the P40
        addition)."""
        contact = create_test_contact(test_organisation, email="p40-inv2@example.sg")
        invoice = create_test_invoice(test_organisation, contact, status="APPROVED")
        url = f"/api/v1/{test_organisation.id}/invoicing/documents/{invoice.id}/"

        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()
        assert body.get("related_document", None) is None

    def test_list_serializer_still_carries_related_document_id(self, test_organisation) -> None:
        """The P9/C-6 pin re-asserted: the LIST serializer keeps
        related_document_id (the quotes CONVERTED badge gates on it)
        (PASSES on the base tree; must stay green)."""
        from apps.invoicing.serializers import InvoiceDocumentListSerializer

        original, cn = _credit_note_pair(test_organisation)

        data = InvoiceDocumentListSerializer(cn).data
        assert str(data["related_document_id"]) == str(original.id)


# ---------------------------------------------------------------------------
# The query-parity gate — the reference rides the detail SELECT
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestCreditNoteDetailQueryParity:
    """The P29 discipline extended: a credit-note detail costs the SAME
    bounded SELECT set as an invoice detail (the reference arrives via
    select_related — never a per-row walk, never an extra round trip)."""

    DOCUMENT = 'invoicing"."document'

    def _detail_queries(self, auth_client, org, document):
        url = f"/api/v1/{org.id}/invoicing/documents/{document.id}/"
        with CaptureQueriesContext(connection) as ctx:
            response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK, response.data
        return [
            s
            for s in (q["sql"] for q in ctx.captured_queries)
            if self.DOCUMENT in s and s.lstrip().upper().startswith("SELECT")
        ]

    def test_credit_note_detail_costs_no_more_document_selects_than_invoice(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """The parity gate: the credit-note detail endpoint issues at most
        as many SELECTs touching the document table as the invoice detail
        endpoint (select_related absorbs the reference into the main
        SELECT; a lazy FK walk would add one)."""
        contact = create_test_contact(test_organisation, email="p40-parity@example.sg")
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            issue_date=OPEN_PERIOD_DATE,
            document_number="INV-P40-PARITY",
        )
        _, cn = _credit_note_pair(test_organisation, contact=contact)

        invoice_selects = self._detail_queries(auth_client, test_organisation, invoice)
        cn_selects = self._detail_queries(auth_client, test_organisation, cn)

        assert len(cn_selects) <= len(invoice_selects), (
            f"the credit-note detail issued {len(cn_selects)} SELECTs "
            f"touching the document table vs the invoice detail's "
            f"{len(invoice_selects)} — the reference must ride the "
            f"detail SELECT (select_related), not a separate fetch"
        )
