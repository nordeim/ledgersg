"""P227 / Leg A — the output-encoding gate (V11, the 2026-12-16
report 2's LSG10-I02, dropped by the P226 triage — closed with
evidence this wave): every HTML-rendering surface (the invoice PDF,
the quote PDF, the invoice email) must ESCAPE stored payloads.

The finding (validated at source): a contact name carrying HTML
markup is returned verbatim by the API (JSON — safe by
construction) and flows into the WeasyPrint/email templates through
Django's ``render_to_string``. The templates carry NO
``autoescape off`` and NO ``|safe`` filters — the escaping is
structural — but nothing PINS it: a future template edit (one
``|safe`` on a name interpolation) would silently open the stored
markup injection. The audit's ask: an output-encoding test per
renderer.

The rows: a hostile ``<script>``/attribute-payload contact name
renders ESCAPED in every HTML surface (the assertion reads the
rendered HTML string — the same input the PDF/email writer
consumes). This is a PIN (green on the unfixed tree): the
structural safety gets its evidence, and the regression (a future
``|safe``) goes RED here first.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from django.template.loader import render_to_string

from apps.core.models import Contact, Organisation

pytestmark = pytest.mark.django_db

_HOSTILE_NAME = 'Bad "<script>alert(1)</script>" & Co'


def _hostile_contact(org: Organisation) -> Contact:
    return Contact.objects.create(
        org=org,
        name=_HOSTILE_NAME,
        contact_type="CUSTOMER",
        email="billing@example.com",
        is_active=True,
    )


# P235: the typed shape (the tests-tree mypy slice)
def _pdf_context(
    test_organisation: Organisation, doc_type: str
) -> dict[str, Any]:
    """The production context shape for the invoice/quote PDF
    templates (``DocumentService._get_pdf_context``'s own keys — the
    minimal fixture the templates interpolate)."""
    from tests.conftest import create_test_invoice

    hostile = _hostile_contact(test_organisation)
    doc = create_test_invoice(
        test_organisation,
        hostile,
        document_type=doc_type,
        issue_date=date(2026, 1, 15),
        due_date=date(2026, 2, 15),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        document_number=f"INV-P227-{uuid.uuid4().hex[:6].upper()}",
        currency="SGD",
    )
    return {
        "org": test_organisation,
        "document": doc,
        "contact": hostile,
        "lines": [],
        "totals": {
            "subtotal": Decimal("100.00"),
            "gst": Decimal("9.00"),
            "total": Decimal("109.00"),
        },
    }


class TestHTMLOutputEncodingP227:
    """V11/I02: the stored markup never reaches the rendered HTML as
    markup."""

    @pytest.mark.parametrize(
        "template", ["invoicing/invoice_pdf.html", "invoicing/quote_pdf.html"]
    )
    def test_the_pdf_templates_escape_the_hostile_name(
        self, test_organisation: Organisation, template: str
    ) -> None:
        doc_type = (
            "SALES_QUOTE" if "quote" in template else "SALES_INVOICE"
        )
        context = _pdf_context(test_organisation, doc_type)
        html = render_to_string(template, context)
        assert "<script>alert(1)</script>" not in html, (
            f"{template} rendered the stored script tag as live "
            "markup — the contact name must be escaped"
        )
        assert "&lt;script&gt;" in html, (
            f"{template} must carry the ESCAPED form of the hostile "
            "name (the autoescape contract)"
        )

    def test_the_email_template_escapes_the_hostile_name(
        self, test_organisation: Organisation
    ) -> None:
        # the production context shape (apps/invoicing/tasks.py's own
        # keys)
        html = render_to_string(
            "invoicing/email/invoice_email.html",
            {
                "org_name": test_organisation.name,
                "contact_name": _HOSTILE_NAME,
                "document_number": "INV-P227-1",
                "total_amount": Decimal("109.00"),
                "currency": "SGD",
                "due_date": date(2026, 2, 15),
                "noun": "invoice",
                "is_credit_note": False,
            },
        )
        assert "<script>alert(1)</script>" not in html
        assert "&lt;script&gt;" in html

    def test_the_templates_carry_no_autoescape_exceptions(self) -> None:
        """The structural pin: no template in the invoicing tree
        disables autoescape or marks an interpolation safe — the
        class-level guard behind the per-renderer rows."""
        from pathlib import Path

        template_dir = (
            Path(__file__).resolve().parents[2]
            / "apps"
            / "invoicing"
            / "templates"
            / "invoicing"
        )
        offenders: list[str] = []
        for path in template_dir.rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            if "autoescape off" in text or "|safe" in text:
                offenders.append(str(path.relative_to(template_dir)))
        assert not offenders, (
            f"the invoicing templates must not disable autoescape or "
            f"mark interpolations safe (the V11 output-encoding "
            f"contract): {offenders}"
        )
