"""
Peppol URL configuration.

Routes for InvoiceNow/Peppol integration endpoints.
"""

from django.urls import path

from .views import (
    InvoiceNowCoverageEvidenceView,
    InvoiceNowCoverageSupersedeView,
    InvoiceNowCoverageView,
    PeppolAckIngestView,
    PeppolExceptionQueueView,
    PeppolSettingsView,
    PeppolTransmissionLogView,
)

app_name = "peppol"

urlpatterns = [
    path("transmission-log/", PeppolTransmissionLogView.as_view(), name="peppol-transmission-log"),
    path("settings/", PeppolSettingsView.as_view(), name="peppol-settings"),
]

# P103/M-08: the IRAS-ack reconciliation pair
urlpatterns += [
    path("acks/", PeppolAckIngestView.as_view(), name="peppol-ack-ingest"),
    path("exception-queue/", PeppolExceptionQueueView.as_view(), name="peppol-exception-queue"),
]

# P249/LSG16-H03: the GST InvoiceNow coverage ledger — the distinct
# compliance ledger (sales AND purchases, non-Peppol documents, the
# earlier-of deadline, the never-submitted coverage).
urlpatterns += [
    path(
        "invoice-now-coverage/",
        InvoiceNowCoverageView.as_view(),
        name="peppol-invoicenow-coverage",
    ),
    # P275 Wave D: the manual-evidence UPGRADE seam (the one-shot
    # evidence fill — POST-only, the append-only doctrine's own shape)
    path(
        "invoice-now-coverage/evidence/",
        InvoiceNowCoverageEvidenceView.as_view(),
        name="peppol-invoicenow-coverage-evidence",
    ),
    # P279 (report 2's LSG26-H06): the manual declaration's controlled
    # correction — the successor row + the audited terminal flip
    path(
        "invoice-now-coverage/<uuid:declaration_id>/supersede/",
        InvoiceNowCoverageSupersedeView.as_view(),
        name="peppol-invoicenow-coverage-supersede",
    ),
]
