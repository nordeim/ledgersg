"""
Asynchronous tasks for Invoicing module.
"""

import logging
from typing import Any
from uuid import UUID

from celery import shared_task
from celery.app.task import Task
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from apps.core.models import InvoiceDocument, Organisation
from apps.invoicing.services import DocumentService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_invoice_email_task(
    self: Task,
    org_id: str,
    document_id: str,
    recipients: list[str],
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
) -> Any:
    """
    Background task to generate the PDF and email the document.

    P39/BE-P39-H1: the emailable set is {SALES_INVOICE,
    SALES_CREDIT_NOTE} — the send_email gate owns the set; the task
    renders the document's own noun (P39/BE-P39-H2).

    P8/G-6: cc/bcc travel with the send contract — they were validated by
    the API since P7 but silently dropped here.

    P17/BE-H3: a Celery worker has no middleware — every tenant-table
    SELECT policy is `org_id = core.current_org_id()` and the GUC is NULL
    on a worker, so without opening the tenant context here the task
    sees zero rows and retries to death while the API already answered
    `{"sent": true}` (dev/test never see it: eager mode runs inside the
    request transaction where the middleware set the GUC).
    """
    from common.tenant_context import tenant_context

    try:
        with tenant_context(org_id):
            return _send_invoice_email(org_id, document_id, recipients, cc, bcc)
    except ObjectDoesNotExist as exc:
        # P18/BE-L3: the org/document vanishing mid-flight is a PERMANENT
        # failure — retrying 3x60s cannot make a deleted row reappear,
        # and the API already answered {"sent": true} when the task was
        # queued. Terminal result, no retry.
        logger.error(
            "Invoice email task: org or document no longer exists "
            f"(org={org_id}, document={document_id}) — terminal, not retried"
        )
        return {
            "success": False,
            "sent": False,
            "error": f"Resource no longer exists: {exc}",
            "terminal": True,
        }
    except Exception as exc:  # noqa: BLE001 — the task's terminal catch: EVERY failure retries (the celery contract); the typed set above handles the known classes
        logger.error("Error sending invoice email %s: %s", document_id, exc)
        raise self.retry(exc=exc, countdown=60) from exc


def _send_invoice_email(
    org_id: str,
    document_id: str,
    recipients: list[str],
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
) -> dict[str, Any]:
    """The send itself, executed under the org's RLS context.

    P39/BE-P39-H2: the subject + body carry the document's own noun
    (the P37 PDF-heading pattern, applied to the email layer) — a credit
    note emailed with the subject "Invoice CN-…" was the mislabelling
    class the widening made mandatory to fix in the same sprint.
    """
    # P168: the task payload arrives serialized (str) — coerce to the
    # UUID the models' lookups actually want (the explicit form of what
    # the ORM was silently doing).
    org_uuid = UUID(org_id)
    org = Organisation.objects.get(id=org_uuid)
    document = InvoiceDocument.objects.get(id=UUID(document_id), org_id=org_uuid)
    contact = document.contact

    # The noun from the central type registry — only the emailable types
    # reach this task (the send_email gate owns the set).
    from apps.invoicing.services.document_service import DOCUMENT_TYPES

    noun = DOCUMENT_TYPES[document.document_type]["email_noun"]
    is_credit_note = document.document_type == "SALES_CREDIT_NOTE"

    context = {
        "org_name": org.name,
        "contact_name": contact.name,
        "document_number": document.document_number,
        "total_amount": document.total_incl,
        "currency": org.base_currency,
        "due_date": document.due_date,
        "noun": noun,
        "is_credit_note": is_credit_note,
    }

    subject = f"{noun.capitalize()} {document.document_number} from {org.name}"
    text_content = render_to_string("invoicing/email/invoice_email.txt", context)
    html_content = render_to_string("invoicing/email/invoice_email.html", context)

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=recipients,
        cc=cc or [],
        bcc=bcc or [],
    )
    email.attach_alternative(html_content, "text/html")

    # Attach PDF
    pdf_stream = DocumentService.generate_pdf(UUID(org_id), UUID(document_id))
    email.attach(f"{document.document_number}.pdf", pdf_stream.getvalue(), "application/pdf")

    # P197: the generic outbox row is this send's TRANSPORT evidence —
    # queued BEFORE the send (in this task's own transaction + tenant
    # window), stamped AFTER. The INVOICE kind is dispatch-exempt (the
    # PDF attachment is task-owned; the generic transport never
    # re-sends a degraded body) — the task's own retry semantics stay
    # the caller's.
    from apps.core.models import EmailOutbox
    from apps.core.services import email_outbox_service

    outbox_row = email_outbox_service.queue_email(
        EmailOutbox.KIND_INVOICE,
        recipients[0],
        subject,
        text_content,
        org=org,
    )
    email.send()
    email_outbox_service._stamp_sent(outbox_row)
    logger.info(
        f"Successfully sent {noun} {document.document_number} ({document_id}) to {recipients}"
    )

    return {"status": "sent", "document_id": document_id}
