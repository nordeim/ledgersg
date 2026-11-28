"""
P39/BE-P39-H1+H2+L1: the emailed-PDF credit-note gates.

The P38 deferred register registered "the emailed-PDF gate for credit
notes" with the rationale "the UI advertises NO email affordance for
credit notes (no broken promise — unlike the InvoiceNow button of H1)".
That rationale is factually wrong: canSend (invoice-detail-client.tsx)
gates on !isQuote + !isDraft + !isVoid + contact.email — NOT on the
credit-note type — so the plain Send button RENDERS ENABLED on every
APPROVED credit note whose contact carries an email (live-probed on the
demo CN-00001: two enabled buttons, "Send" and "Send via InvoiceNow").
The backend send_email (the P18/BE-L5 gate, calibrated pre-P37 when the
PDF template rendered the raw enum as the heading) refuses every
non-SALES_INVOICE — live-probed: POST /documents/{CN-00001}/send/ → 400
"Only SALES_INVOICE documents can be emailed as tax invoices."

The P37 pass made the credit-note PDF presentation truthful (the
"CREDIT NOTE" heading + the "Original Invoice" block) — the gate's own
stated rationale ("the emailed PDF is a rendered TAX INVOICE") expired
when the attachment stopped being one. The sibling the widening makes
mandatory in the SAME sprint: the email presentation layer is
invoice-hardcoded end to end (the subject "Invoice {number}", the body
"your invoice" / "Amount Due:", the response copy "Invoice email …") —
widening the gate without that pass would email a credit note mislabelled
as an invoice (the P38 raw-type-in-a-costume lesson). Plus the latent
L1: the email body renders "Due Date: {{ due_date }}" unguarded — a
PATCHed-to-NULL due_date emails "Due Date: None" (the PDF template
guards; the email never got the pass).

Gate ordering (the P38 plan's own step): the type gate fires BEFORE the
status and recipient gates, so the DRAFT/VOID-CN and no-recipient gates
are RED on the base tree too (they stop at the type gate, never reaching
the gate the assert names). The controls (quote, inbound types, the
invoice-path message + subject byte-stability) PASS on the base tree and
must stay green.
"""

import datetime
from unittest.mock import Mock, patch

import pytest
from django.core import mail
from rest_framework import status
from rest_framework.test import APIClient

from apps.invoicing.services.document_service import DocumentService
from apps.invoicing.tasks import _send_invoice_email
from tests.conftest import create_test_contact, create_test_invoice

# The emailable set — the two types whose PDF presentation is
# credit-note/invoice truthful today (P37). Quotes are quotations (their
# own template + copy review), PURCHASE_* documents are inbound, and
# SALES_DEBIT_NOTE has no UI affordance and no P37-grade presentation.
EMAILABLE_TYPES = ("SALES_INVOICE", "SALES_CREDIT_NOTE")

# The fiscal window the test_fiscal_period fixture opens (January 2024).
OPEN_PERIOD_DATE = datetime.date(2024, 1, 15)


def _auth(api_client: APIClient, user):
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client


def _credit_note(org, status="APPROVED", contact=None):
    """An APPROVED credit note carrying everything the email needs: a
    contact with an email and — per the P14/H-4 service contract every
    service-created credit note satisfies — the original invoice."""
    contact = contact or create_test_contact(org)
    original = create_test_invoice(org, contact, status="APPROVED")
    return create_test_invoice(
        org,
        contact,
        status=status,
        document_type="SALES_CREDIT_NOTE",
        related_document=original,
        issue_date=OPEN_PERIOD_DATE,
        due_date=OPEN_PERIOD_DATE + datetime.timedelta(days=30),
    )


# ---------------------------------------------------------------------------
# RED gates — the workflow (the gate widening)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestCreditNoteEmailWorkflowGate:
    """The P18/BE-L5 type gate widens to the emailable set."""

    def test_approved_credit_note_is_emailable(
        self, test_organisation
    ):
        """The service-level gate: an APPROVED SALES_CREDIT_NOTE queues
        the email task and returns the type-true message (RED on the
        base tree: the Only-SALES_INVOICE refusal)."""
        cn = _credit_note(test_organisation)

        with patch(
            "apps.invoicing.tasks.send_invoice_email_task.delay"
        ) as mock_delay:
            mock_delay.return_value = Mock(id="task-123")
            result = DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=cn.id,
                email_data={"to": ["customer@example.com"]},
            )

        assert result["sent"] is True
        assert result["recipients"] == ["customer@example.com"]
        assert mock_delay.called, "the real Celery task must be queued"
        assert (
            result["message"]
            == "Credit note email has been queued for sending."
        )

    def test_http_send_on_credit_note_is_200(
        self, api_client, test_user, test_organisation
    ):
        """The HTTP-level gate: POST send on the APPROVED credit note
        answers 200 with sent=true (RED on the base tree: 400 — the
        live-probe-confirmed P18/BE-L5 refusal)."""
        cn = _credit_note(test_organisation)
        _auth(api_client, test_user)

        url = (
            f"/api/v1/{test_organisation.id}/invoicing/"
            f"documents/{cn.id}/send/"
        )
        with patch(
            "apps.invoicing.tasks.send_invoice_email_task.delay"
        ) as mock_delay:
            mock_delay.return_value = Mock(id="task-123")
            response = api_client.post(
                url, {"to": ["customer@example.com"]}, format="json"
            )

        assert response.status_code == status.HTTP_200_OK, response.data
        assert response.data["sent"] is True

    def test_draft_credit_note_is_refused_naming_the_status(
        self, test_organisation
    ):
        """The status gate must fire for credit notes too — the refusal
        names the STATUS (RED on the base tree: the DRAFT credit note
        never passes the type gate, so the refusal names the type
        instead)."""
        cn = _credit_note(test_organisation, status="DRAFT")

        with pytest.raises(Exception, match=r"(?i)status.*draft"):
            DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=cn.id,
                email_data={"to": ["customer@example.com"]},
            )

    def test_void_credit_note_is_refused_naming_the_status(
        self, test_organisation
    ):
        """The P18/BE-L5 VOID pin, re-pinned from the credit-note side:
        the refusal names the STATUS (RED on the base tree: stops at the
        type gate)."""
        cn = _credit_note(test_organisation, status="VOID")

        with pytest.raises(Exception, match=r"(?i)status.*void"):
            DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=cn.id,
                email_data={"to": ["customer@example.com"]},
            )

    def test_credit_note_without_recipient_or_contact_email_is_refused(
        self, test_organisation
    ):
        """The recipient gate must fire for credit notes too — a contact
        without an email and no explicit `to` is refused naming the
        recipients (RED on the base tree: stops at the type gate)."""
        contact = create_test_contact(test_organisation, email=None)
        cn = _credit_note(test_organisation, contact=contact)

        with pytest.raises(Exception, match=r"(?i)recipient"):
            DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=cn.id,
                email_data={},
            )


# ---------------------------------------------------------------------------
# RED gates — the presentation (the email truth)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestCreditNoteEmailPresentation:
    """The subject + body carry the document's own noun (the P37 PDF
    pattern, applied to the email layer the widening makes mandatory)."""

    def test_credit_note_subject_carries_the_noun(self, test_organisation):
        """The subject: "Credit note CN-… from {org}" (RED on the base
        tree: "Invoice CN-… from …" — the mislabelling class)."""
        cn = _credit_note(test_organisation)

        _send_invoice_email(
            str(test_organisation.id), str(cn.id), ["customer@example.com"]
        )

        assert len(mail.outbox) == 1
        message = mail.outbox[0]
        assert message.subject == (
            f"Credit note {cn.document_number} from {test_organisation.name}"
        )

    def test_credit_note_body_carries_the_noun_and_total(
        self, test_organisation
    ):
        """The body: "your credit note", "Total:" — never "your invoice",
        never "Amount Due:" (RED on the base tree: invoice-hardcoded
        copy)."""
        cn = _credit_note(test_organisation)

        _send_invoice_email(
            str(test_organisation.id), str(cn.id), ["customer@example.com"]
        )

        message = mail.outbox[0]
        body = message.body
        assert "your credit note" in body
        assert "your invoice" not in body
        assert "Total:" in body
        assert "Amount Due:" not in body
        # the html alternative carries the noun too
        html = message.alternatives[0][0]
        assert "your credit note" in html
        assert "your invoice" not in html

    def test_null_due_date_renders_no_line_and_no_none(
        self, test_organisation
    ):
        """The L1 gate: a document PATCHed to a NULL due_date emails a
        body with no "Due Date: None" and no bare "None" (RED on the
        base tree: the unguarded template render)."""
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            due_date=None,
        )

        _send_invoice_email(
            str(test_organisation.id), str(invoice.id), ["customer@example.com"]
        )

        message = mail.outbox[0]
        assert "Due Date:" not in message.body
        assert "None" not in message.body


# ---------------------------------------------------------------------------
# Controls — PASS on the base tree and must stay green
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestEmailGateControlsP39:
    """The never-expiring refusals + the invoice-path byte-stability."""

    def test_quote_is_still_refused_naming_the_type(
        self, test_organisation
    ):
        """A quotation is not a fiscal document — the refusal names the
        type (the P18-class semantic gate; PASS on the base tree)."""
        contact = create_test_contact(test_organisation)
        quote = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            document_type="SALES_QUOTE",
        )

        with pytest.raises(Exception, match=r"SALES_QUOTE"):
            DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=quote.id,
                email_data={"to": ["customer@example.com"]},
            )

    @pytest.mark.parametrize(
        "doc_type", ["PURCHASE_INVOICE", "PURCHASE_CREDIT_NOTE"]
    )
    def test_inbound_types_are_still_refused(
        self, test_organisation, doc_type
    ):
        """Documents this org RECEIVES must not ride its outbound email
        presentation (PASS on the base tree)."""
        contact = create_test_contact(test_organisation)
        document = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            document_type=doc_type,
        )

        with pytest.raises(Exception, match=doc_type):
            DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=document.id,
                email_data={"to": ["customer@example.com"]},
            )

    def test_invoice_response_message_is_byte_identical(
        self, test_organisation
    ):
        """The invoice-path response copy stays byte-identical (the
        test_invoice_operations.py:227 pin, re-pinned here; PASS on the
        base tree)."""
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation, contact, status="APPROVED"
        )

        with patch(
            "apps.invoicing.tasks.send_invoice_email_task.delay"
        ) as mock_delay:
            mock_delay.return_value = Mock(id="task-123")
            result = DocumentService.send_email(
                org_id=test_organisation.id,
                document_id=invoice.id,
                email_data={"to": ["customer@example.com"]},
            )

        assert (
            result["message"]
            == "Invoice email has been queued for sending."
        )

    def test_invoice_subject_is_byte_identical(self, test_organisation):
        """The invoice-path subject stays byte-identical (PASS on the
        base tree)."""
        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation, contact, status="APPROVED"
        )

        _send_invoice_email(
            str(test_organisation.id), str(invoice.id), ["customer@example.com"]
        )

        message = mail.outbox[0]
        assert message.subject == (
            f"Invoice {invoice.document_number} from {test_organisation.name}"
        )
