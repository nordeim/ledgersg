"""P106 — the small hardening set (audit 1's L-01/L-02/L-03, audit 2's
H-04 part 1; this session's own F-0 find is pinned by the existing
P101 default-keying test, which is RED on a fresh documented .env).

* **L-01** — ``csp_report_view`` is an unauthenticated, CSRF-exempt
  endpoint that logged the FULL attacker-controlled JSON with no size
  cap: a log-flooding / log-forging surface. The P106 contract: an
  8 KB read cap (over-cap → calm 204, nothing logged), a whitelisted
  field subset for the log line, never the raw payload.
* **L-02** — ``OrganisationDetail.delete`` returned 204 No Content
  WITH a JSON body (RFC 9110 §9.3.5: a 204 response has no body;
  clients/proxies may drop or choke). The P106 contract: a bodyless
  204.
* **L-03** — the invoice PDF heading fell through to the RAW enum
  (``SALES_DEBIT_NOTE``) for every type outside the two map arms. The
  P106 contract: an explicit human label for every posting document
  type; the raw enum never renders.
* **H-04 part 1** — the journal serializers' balance checks carried
  the pre-v1.2.7 0.0001 tolerance while the DB contract (P96/A17,
  ``journal.validate_balance``) has been EXACT since v1.2.7: a
  0.0001-imbalance entry passed validation then died at COMMIT with a
  500-class error. The P106 contract: exact equality, both in
  ``validate()`` and the ``balanced`` totals field.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from apps.journal.serializers import JournalEntryCreateSerializer
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db


class TestCspReportHardening:
    def test_an_oversized_report_is_ignored_calmly(self) -> None:
        from rest_framework.test import APIRequestFactory

        from apps.core.views.security import csp_report_view

        factory = APIRequestFactory()
        huge = b"x" * (8 * 1024 + 1)
        request = factory.post(
            "/api/v1/security/csp-report/",
            data=huge,
            content_type="application/json",
        )

        response = csp_report_view(request)

        assert response.status_code == 204, "the CSP endpoint stays 204-calm on any input"

    def test_the_log_line_never_carries_the_raw_payload(self, monkeypatch) -> None:
        import logging

        from rest_framework.test import APIRequestFactory

        from apps.core.views import security as security_module
        from apps.core.views.security import csp_report_view

        # P103 precedent (the full-suite logger-orphaning class): capture
        # through a FRESH logger installed as the module's own attribute —
        # a sibling test's dictConfig can orphan the configured logger
        # tree, but the module attribute always points at the object the
        # view calls.
        captured: list[logging.LogRecord] = []

        class _Capture(logging.Handler):
            def emit(self, record):
                captured.append(record)

        fresh_logger = logging.getLogger("p106.csp.capture")
        fresh_logger.handlers.clear()
        fresh_logger.addHandler(_Capture())
        fresh_logger.propagate = False
        monkeypatch.setattr(security_module, "logger", fresh_logger)

        forged = {
            "csp-report": {
                "document-uri": "https://app.example/ledger",
                "violated-directive": "script-src 'self'",
                "effective-directive": "script-src",
                "blocked-uri": "https://evil.example/forged.js",
                "status-code": 200,
                # attacker-forged noise that must NEVER reach the log line
                "forged-field": "<script>alert(1)</script>" + "A" * 400,
            }
        }
        factory = APIRequestFactory()
        request = factory.post("/api/v1/security/csp-report/", data=forged, format="json")

        try:
            csp_report_view(request)
        finally:
            fresh_logger.removeHandler(_Capture())

        logged = " ".join(r.getMessage() for r in captured)
        assert "forged-field" not in logged, (
            "the log line must carry the whitelisted subset only — the raw "
            "payload is a log-forging surface"
        )
        assert "blocked-uri" in logged or "violated-directive" in logged, (
            "the whitelisted fields DO reach the log (the monitoring value stays)"
        )


class TestOrganisationDeleteBody:
    def test_delete_returns_a_bodyless_204(self, auth_client, test_organisation) -> None:
        response = auth_client.delete(f"/api/v1/{test_organisation.id}/")

        assert response.status_code == 204
        assert not response.content, (
            "a 204 response carries no body (RFC 9110 §9.3.5) — clients and "
            "proxies may drop or choke on body-carrying 204s"
        )

    def test_the_organisation_is_still_deactivated(self, auth_client, test_organisation) -> None:
        auth_client.delete(f"/api/v1/{test_organisation.id}/")
        test_organisation.refresh_from_db()
        assert test_organisation.is_active is False


class TestPdfHeadingMap:
    def _render(self, org, invoice):
        from django.template.loader import render_to_string

        from apps.invoicing.services.document_service import DocumentService

        context = DocumentService._get_pdf_context(org.id, invoice.id)
        return render_to_string("invoicing/invoice_pdf.html", context)

    def test_debit_note_renders_a_human_label(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            document_type="SALES_DEBIT_NOTE",
            issue_date=date(2024, 6, 1),
        )
        from apps.invoicing.services.document_service import DocumentService

        DocumentService.add_line(
            org_id=test_organisation.id,
            document_id=invoice.id,
            account_id=test_accounts["4000"].id,
            description="Debit note line",
            quantity=Decimal("1"),
            unit_price=Decimal("10.00"),
            tax_code_id=test_tax_codes["SR"].id,
        )

        rendered = self._render(test_organisation, invoice)

        assert "SALES_DEBIT_NOTE" not in rendered, (
            "the raw enum must never render on a statutory document"
        )
        assert "DEBIT NOTE" in rendered.upper(), "the heading carries the human label"

    def test_purchase_invoice_renders_a_human_label(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        invoice = create_test_invoice(
            test_organisation,
            contact,
            document_type="PURCHASE_INVOICE",
            issue_date=date(2024, 6, 1),
        )
        from apps.invoicing.services.document_service import DocumentService

        DocumentService.add_line(
            org_id=test_organisation.id,
            document_id=invoice.id,
            account_id=test_accounts["6100"].id,
            description="Purchase line",
            quantity=Decimal("1"),
            unit_price=Decimal("10.00"),
            tax_code_id=test_tax_codes["TX"].id,
        )

        rendered = self._render(test_organisation, invoice)

        assert "PURCHASE_INVOICE" not in rendered
        assert "INVOICE" in rendered.upper()


class TestJournalSerializerExactBalance:
    """H-04 part 1: the serializer advertises exactly what the DB enforces."""

    def test_a_subquantum_imbalance_is_rejected_at_validation(self) -> None:
        a, b = uuid4(), uuid4()
        serializer = JournalEntryCreateSerializer(
            data={
                "entry_date": "2024-06-01",
                "source_type": "MANUAL",
                "narration": "subquantum imbalance",
                "lines": [
                    {"account_id": str(a), "debit": "100.0001", "credit": "0.0000"},
                    {"account_id": str(b), "debit": "0.0000", "credit": "100.0000"},
                ],
            }
        )
        assert not serializer.is_valid(), (
            "the pre-P106 0.0001 tolerance waved this through to a 500-class "
            "COMMIT failure — the DB contract (v1.2.7) is EXACT"
        )
        assert "Debits" in str(serializer.errors)

    def test_an_exactly_balanced_entry_validates(self) -> None:
        a, b = uuid4(), uuid4()
        serializer = JournalEntryCreateSerializer(
            data={
                "entry_date": "2024-06-01",
                "source_type": "MANUAL",
                "narration": "balanced",
                "lines": [
                    {"account_id": str(a), "debit": "100.0001", "credit": "0.0000"},
                    {"account_id": str(b), "debit": "0.0000", "credit": "100.0001"},
                ],
            }
        )
        assert serializer.is_valid(), serializer.errors

    def test_the_totals_field_agrees_with_the_exact_contract(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        from apps.journal.serializers import JournalEntryDetailSerializer

        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 15),
            source_type="MANUAL",
            narration="the totals pin",
            lines=[
                {
                    "account_id": test_accounts["1200"].id,
                    "debit": Decimal("100.0001"),
                    "credit": Decimal("0.00"),
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": Decimal("0.00"),
                    "credit": Decimal("100.0001"),
                },
            ],
            user_id=test_user.id,
        )

        totals = JournalEntryDetailSerializer().get_totals(entry)
        assert totals["balanced"] is True, "an exactly-balanced entry reports balanced"
        assert totals["total_debits"] == totals["total_credits"]
