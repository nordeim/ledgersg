"""
Peppol URL configuration.

Routes for InvoiceNow/Peppol integration endpoints.
"""

from django.urls import path

from .views import (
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
