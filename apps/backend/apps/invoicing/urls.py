"""
Invoicing URL configuration.

Routes for contacts and invoice documents.
"""

from django.urls import path

# P102/M-03: the PDPA contact sub-resources (the views live at
# apps/core/views/pdpa.py — the service seam is apps.core.services).
from apps.core.views.pdpa import (
    ContactConsentListCreateView,
    ContactConsentWithdrawView,
    ContactDNCCheckView,
    ContactEraseView,
    ContactMarketingClearanceView,
)

from .views import (
    ContactDetailView,
    ContactListCreateView,
    DocumentSummaryView,
    # Phase 2: Invoice workflow operations
    InvoiceApproveView,
    InvoiceDocumentDetailView,
    InvoiceDocumentListCreateView,
    InvoiceDocumentStatusView,
    InvoiceInvoiceNowStatusView,
    InvoiceLineAddView,
    InvoiceLineRemoveView,
    InvoicePDFView,
    InvoiceSendInvoiceNowView,
    InvoiceSendView,
    InvoiceVoidView,
    QuoteConvertView,
    ValidStatusTransitionsView,
)

app_name = "invoicing"

urlpatterns = [
    # Contacts
    path("contacts/", ContactListCreateView.as_view(), name="contact-list-create"),
    path("contacts/<uuid:contact_id>/", ContactDetailView.as_view(), name="contact-detail"),
    # P102/M-03 — the PDPA contact sub-resources: the consent history
    # (GET/POST), the withdrawal, the DNC clearance probe, and the
    # retention-floor-aware erasure.
    path(
        "contacts/<uuid:contact_id>/consents/",
        ContactConsentListCreateView.as_view(),
        name="contact-consents",
    ),
    path(
        "contacts/<uuid:contact_id>/consents/<uuid:consent_id>/withdraw/",
        ContactConsentWithdrawView.as_view(),
        name="contact-consent-withdraw",
    ),
    path(
        "contacts/<uuid:contact_id>/marketing-clearance/",
        ContactMarketingClearanceView.as_view(),
        name="contact-marketing-clearance",
    ),
    # P152/H-03: the DNC-check evidence write
    path(
        "contacts/<uuid:contact_id>/dnc-check/",
        ContactDNCCheckView.as_view(),
        name="contact-dnc-check",
    ),
    path(
        "contacts/<uuid:contact_id>/erase/",
        ContactEraseView.as_view(),
        name="contact-erase",
    ),
    # Documents
    path("documents/", InvoiceDocumentListCreateView.as_view(), name="document-list-create"),
    path("documents/summary/", DocumentSummaryView.as_view(), name="document-summary"),
    path(
        "documents/status-transitions/",
        ValidStatusTransitionsView.as_view(),
        name="status-transitions",
    ),
    path(
        "documents/<uuid:document_id>/", InvoiceDocumentDetailView.as_view(), name="document-detail"
    ),
    path(
        "documents/<uuid:document_id>/status/",
        InvoiceDocumentStatusView.as_view(),
        name="document-status",
    ),
    path(
        "documents/<uuid:document_id>/lines/",
        InvoiceLineAddView.as_view(),
        name="document-line-add",
    ),
    path(
        "documents/<uuid:document_id>/lines/<uuid:line_id>/",
        InvoiceLineRemoveView.as_view(),
        name="document-line-remove",
    ),
    # Phase 2: Document workflow operations
    path(
        "documents/<uuid:document_id>/approve/",
        InvoiceApproveView.as_view(),
        name="document-approve",
    ),
    path("documents/<uuid:document_id>/void/", InvoiceVoidView.as_view(), name="document-void"),
    path("documents/<uuid:document_id>/pdf/", InvoicePDFView.as_view(), name="document-pdf"),
    path("documents/<uuid:document_id>/send/", InvoiceSendView.as_view(), name="document-send"),
    path(
        "documents/<uuid:document_id>/send-invoicenow/",
        InvoiceSendInvoiceNowView.as_view(),
        name="document-send-invoicenow",
    ),
    path(
        "documents/<uuid:document_id>/invoicenow-status/",
        InvoiceInvoiceNowStatusView.as_view(),
        name="document-invoicenow-status",
    ),
    # Quote conversion
    path("quotes/convert/", QuoteConvertView.as_view(), name="quote-convert"),
]
