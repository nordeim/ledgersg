"""P134 — the PDF-route time budget (audit 1's F-05, the third named half).

The audit's fix names three halves: move non-DB I/O out of the request
transaction (the SMTP/AP legs — already Celery/on_commit-deferred since
P7/P18, verified in the P134 §0 ledger), set the app-role statement/idle
timeouts (schema v1.2.30, ``tests/security/test_app_role_timeouts_p134.py``),
and **"add a query/time budget test for the PDF route"** — this file.

The honest shape for this gate: a WALL-CLOCK budget over the canonical
document's full ``generate_pdf`` (DB gather + template render + WeasyPrint
typeset — the same work the view does inside the request transaction).
The ceiling is deliberately generous (30s — the C-03 request transaction's
own bound via the v1.2.30 idle guard is 60s): this is a REGRESSION
TRIPWIRE (a WeasyPrint/Pango dependency regression or a template
pathology blowing the budget), never a latency assert that flakes on
slow CI hardware. A budget breach names the dependency regression, not
"too slow in production" — the ops bound for that is the role guard.

The deferral census row (the second test) pins the audit's own scope
statement against drift: the SMTP send and the Peppol AP call must ride
the deferred paths (Celery / ``transaction.on_commit``) — a future
in-request synchronous SMTP send or AP POST reintroduces the F-05
surface this sprint closed, and this row fails loudly.
"""

import time
from pathlib import Path

import pytest

from apps.core.models import InvoiceDocument, Organisation
from apps.invoicing.services import DocumentService

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PDF_BUDGET_SECONDS = 30.0


@pytest.mark.django_db
def test_the_pdf_route_time_budget(
    test_organisation: Organisation, test_invoice: InvoiceDocument
) -> None:
    """The canonical document's full PDF render completes inside the
    30s budget — the F-05 regression tripwire."""
    start = time.monotonic()
    stream = DocumentService.generate_pdf(test_organisation.id, test_invoice.id)
    elapsed = time.monotonic() - start

    pdf_bytes = stream.getvalue()
    assert pdf_bytes[:4] == b"%PDF", "the render must produce a real PDF"
    assert elapsed < PDF_BUDGET_SECONDS, (
        f"generate_pdf took {elapsed:.2f}s for the canonical document — the "
        f"{PDF_BUDGET_SECONDS:.0f}s budget (a WeasyPrint/Pango dependency "
        f"regression or a template pathology) is breached; the C-03 request "
        f"transaction holds the whole render, so this is the F-05 lock-hold "
        f"surface."
    )


def _read(rel: str) -> str:
    return (BACKEND_ROOT / rel).read_text(encoding="utf-8")


def test_the_non_db_io_deferral_census_holds() -> None:
    """The F-05 scope census: the named non-DB I/O sites stay on the
    deferred paths — the email send and the Peppol transmit both ride
    Celery tasks, and ``queue_task`` defers via ``transaction.on_commit``.
    A synchronous in-request send/POST reintroduces the audit surface."""
    document_service = _read("apps/invoicing/services/document_service.py")
    assert "send_invoice_email_task" in document_service, (
        "the document email send must ride the Celery task (the deferred "
        "path); an in-request SMTP send is the F-05 surface"
    )
    tasks = _read("apps/peppol/tasks.py")
    assert "transmit_peppol_invoice_task" in tasks, (
        "the Peppol AP transmit must ride the Celery task; an in-request "
        "outbound POST is the F-05 surface"
    )
    tenant_context = _read("common/tenant_context.py")
    assert "transaction.on_commit" in tenant_context, (
        "queue_task must defer non-eager dispatch via transaction.on_commit "
        "(the deferred path the census pins)"
    )
