"""
Storecove Access Point Adapter for Peppol/InvoiceNow integration.

Implements the APAdapterBase interface for Storecove API integration.
Storecove is an IMDA-accredited Peppol Access Point provider.

API Documentation:
- Base URL: https://api.storecove.com/api/v2
- Authentication: API Key in Authorization header
- Endpoints:
  - POST /document_submissions - Submit invoice
  - GET /document_submissions/{id} - Check status
"""

import base64
from typing import Any

import requests

from apps.peppol.services.ap_adapter_base import (
    APAdapterBase,
    TransmissionResult,
    TransmissionStatus,
)


class StorecoveAdapter(APAdapterBase):
    """
    Storecove Access Point adapter for Peppol transmission.

    Implements the APAdapterBase interface to integrate with Storecove's
    REST API for sending and tracking Peppol invoices.

    Attributes:
        api_key: Storecove API key for authentication
        client_id: Storecove client identifier
        base_url: Storecove API base URL
        session: requests.Session for HTTP calls

    Example:
        adapter = StorecoveAdapter(
            api_key="your-api-key",
            client_id="your-client-id",
            base_url="https://api.storecove.com"
        )

        # Authenticate
        if adapter.authenticate():
            # Send invoice
            result = adapter.send_invoice(xml_payload, "0195:SGUEN202312345A")
            if result.success:
                logger.info("Message ID: %s", result.message_id)
    """

    def __init__(
        self,
        api_key: str,
        legal_entity_id: int | str,
        base_url: str = "https://api.storecove.com",
        idempotency_guid: str | None = None,
        client_id: str | None = None,
    ):
        """
        Initialize Storecove adapter with credentials.

        Args:
            api_key: Storecove API key
            legal_entity_id: Storecove legal entity ID (the real
                DocumentSubmission contract's mandatory legalEntityId —
                P81 replaced the invented sender.client_id with it)
            base_url: Storecove API base URL (defaults to production)
            idempotency_guid: the PeppolTransmissionLog id — sent as
                idempotencyGuid so a Celery retry after a TIMEOUT
                resubmits the same guid (the AP returns 422 duplicate
                instead of double-delivering a real invoice)
            client_id: retained for backward compatibility (unused by
                the real contract; the pre-P81 construction shape)
        """
        self.api_key = api_key
        self.legal_entity_id = legal_entity_id
        self.idempotency_guid = idempotency_guid
        # P81: kept for the pre-P81 call sites' signature compatibility
        # (transmission_service constructs with keyword args); not sent.
        self.client_id = client_id or ""
        self.base_url = base_url.rstrip("/")  # Remove trailing slash
        self.session = requests.Session()

        # Set default headers
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    def authenticate(self) -> bool:
        """
        Validate API credentials by making a test request.

        Makes a lightweight GET request to validate the API key
        is valid and the endpoint is reachable.

        Returns:
            True if authentication successful, False otherwise
        """
        try:
            # Make a lightweight request to validate credentials
            # Using a health check or status endpoint if available
            response = self.session.get(f"{self.base_url}/api/v2/", timeout=10)

            if response.status_code == 200:
                return True
            # P81 (audit F-15): 404 is NOT authentication — a
            # misconfigured base URL reports as unreachable, not as
            # "auth likely valid" (the pre-P81 read masked wrong URLs).
            elif response.status_code == 401:
                # Authentication failed
                return False
            else:
                # 404 (wrong base URL), 5xx (API down), anything else:
                # the probe could not validate the credentials.
                return False

        except requests.exceptions.RequestException:
            # Network errors or timeouts
            return False

    def send_invoice(
        self, xml_payload: str, peppol_id: str, document_type: str = "INVOICE"
    ) -> TransmissionResult:
        """
        Send invoice XML to Peppol network via Storecove API.

        Posts the XML invoice to Storecove's document_submissions
        endpoint. The XML should be a valid UBL 2.1 PINT-SG invoice.

        Args:
            xml_payload: Complete UBL 2.1 XML invoice as string
            peppol_id: Recipient's Peppol participant ID (e.g., "0195:SGUEN202312345A")

        Returns:
            TransmissionResult with status and message_id

        Raises:
            No exceptions raised - all errors returned in TransmissionResult
        """
        try:
            # Prepare Storecove API payload (P81: the document type
            # threads through so a credit note is declared CreditNote
            # at the AP boundary — audit F-03)
            payload = self._prepare_payload(xml_payload, peppol_id, document_type)

            # Send to Storecove
            response = self.session.post(
                f"{self.base_url}/api/v2/document_submissions", json=payload, timeout=30
            )

            # Parse response
            return self._parse_send_response(response)

        except requests.exceptions.Timeout:
            return TransmissionResult.failure(
                error_code="TIMEOUT",
                error_message="Request timed out after 30 seconds",
                status=TransmissionStatus.FAILED,
            )
        except requests.exceptions.RequestException as e:
            return TransmissionResult.failure(
                error_code="NETWORK_ERROR",
                error_message=f"Network error: {str(e)}",
                status=TransmissionStatus.FAILED,
            )

    def check_status(self, message_id: str) -> TransmissionResult:
        """
        Check transmission status for a previously sent message.

        Polls the Storecove API to get the current status of a
        document submission.

        Args:
            message_id: The Peppol message ID returned by send_invoice()

        Returns:
            TransmissionResult with current status
        """
        try:
            response = self.session.get(
                f"{self.base_url}/api/v2/document_submissions/{message_id}", timeout=10
            )

            return self._parse_status_response(response, message_id)

        except requests.exceptions.Timeout:
            return TransmissionResult.failure(
                error_code="TIMEOUT",
                error_message="Status check timed out",
                status=TransmissionStatus.FAILED,
            )
        except requests.exceptions.RequestException as e:
            return TransmissionResult.failure(
                error_code="NETWORK_ERROR",
                error_message=f"Network error checking status: {str(e)}",
                status=TransmissionStatus.FAILED,
            )

    def validate_connection(self) -> bool:
        """
        Validate API connectivity and configuration.

        Makes a lightweight request to verify the Storecove API
        endpoint is reachable and responding.

        Returns:
            True if API is reachable and responding, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v2/", timeout=5)

            # Consider 2xx or 404 as success (API is reachable)
            return response.status_code < 500

        except requests.exceptions.RequestException:
            return False

    def _prepare_payload(
        self,
        xml_payload: str,
        peppol_id: str,
        document_type: str = "INVOICE",
    ) -> dict[str, Any]:
        """
        Prepare the Storecove DocumentSubmission payload.

        P81 (audit report 2's F-01, spec-verified against Storecove's
        OpenAPI v2.0.1): the real POST /api/v2/document_submissions
        contract is DocumentSubmission — document.sendableDocument
        (documentType + base64 rawDocumentData), a mandatory
        legalEntityId, routing.eIdentifiers, and the retry-safe
        idempotencyGuid. The pre-P81 payload (type/format/content/
        encoding + top-level recipient/sender) was an invented contract:
        every real transmission would have been 400/422 at the AP, and
        the mock-HTTP tests never caught it.

        Args:
            xml_payload: UBL 2.1 XML invoice or credit note
            peppol_id: Recipient's full Peppol participant ID
                (e.g. "0195:SGUEN202312345A" — the scheme is parsed, not
                hardcoded; a "0088:..." EAN id routes with 0088)
            document_type: the document's type ("INVOICE" or
                "SALES_CREDIT_NOTE" — the InvoiceDocument.type_code
                vocabulary). A credit note is declared CreditNote at
                the AP boundary (audit F-03: the pre-P81 adapter
                hardcoded "Invoice" for ALL documents).

        Returns:
            Dictionary ready for JSON serialization — the real
            DocumentSubmission shape.
        """
        # parse scheme:participant from the full peppol id
        if ":" in peppol_id:
            scheme, participant = peppol_id.split(":", 1)
        else:
            scheme, participant = "0195", peppol_id

        document_type_ap = "CreditNote" if document_type == "SALES_CREDIT_NOTE" else "Invoice"

        payload: dict[str, Any] = {
            "document": {
                "documentType": document_type_ap,
                "rawDocumentData": {
                    # the real contract: base64-encoded XML
                    "document": base64.b64encode(xml_payload.encode("utf-8")).decode("ascii")
                },
            },
            # mandatory in the real contract (unless receiveGuid)
            "legalEntityId": self.legal_entity_id,
            "routing": {"eIdentifiers": [{"scheme": scheme, "id": participant}]},
        }
        # retry-safe: a Celery retry resubmits the same guid → the AP
        # returns 422 duplicate instead of double-delivering
        if self.idempotency_guid:
            payload["idempotencyGuid"] = self.idempotency_guid
        return payload

    def _parse_send_response(self, response: requests.Response) -> TransmissionResult:
        """
        Parse Storecove API response for document submission.

        Args:
            response: requests.Response from POST /document_submissions

        Returns:
            TransmissionResult with parsed status
        """
        try:
            data = response.json()
        except ValueError:
            data = {}

        if response.status_code == 201:
            # Success - document accepted by the AP. P81 (audit F-02):
            # 201 is AP ACCEPTANCE, not network delivery — the log goes
            # TRANSMITTING here and DELIVERED only when a status check
            # confirms it (the pre-P81 code wrote DELIVERED on 201).
            message_id = data.get("id") or data.get("message_id")
            # P170: the direct constructor — the classmethod factory
            # and the `success` bool field share a name (the product's
            # assertion vocabulary); the explicit kwargs are the same
            # sugar the factory provided, no shadowing at the call.
            return TransmissionResult(
                success=True,
                message_id=message_id,
                status=TransmissionStatus.TRANSMITTING,
                raw_response=data,
            )
        elif response.status_code == 400:
            # Bad request - validation error
            error_msg = data.get("message", "Invalid request")
            return TransmissionResult.failure(
                error_code="VALIDATION_ERROR",
                error_message=error_msg,
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )
        elif response.status_code == 401:
            # Authentication error
            return TransmissionResult.failure(
                error_code="AUTH_ERROR",
                error_message="Authentication failed - invalid API key",
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )
        elif response.status_code == 422:
            # Unprocessable - Peppol validation error
            error_msg = data.get("message", "Peppol validation failed")
            return TransmissionResult.failure(
                error_code="PEPPOL_VALIDATION_ERROR",
                error_message=error_msg,
                status=TransmissionStatus.REJECTED,
                raw_response=data,
            )
        elif response.status_code == 429:
            # Rate limited
            return TransmissionResult.failure(
                error_code="RATE_LIMITED",
                error_message="Rate limit exceeded - retry later",
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )
        else:
            # Server error or other
            return TransmissionResult.failure(
                error_code=f"HTTP_{response.status_code}",
                error_message=f"API error: {response.status_code}",
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )

    def _parse_status_response(
        self, response: requests.Response, message_id: str
    ) -> TransmissionResult:
        """
        Parse Storecove status check response.

        Args:
            response: requests.Response from GET /document_submissions/{id}
            message_id: The message ID being checked

        Returns:
            TransmissionResult with current status
        """
        try:
            data = response.json()
        except ValueError:
            data = {}

        if response.status_code == 200:
            status = data.get("status", "").lower()

            if status == "delivered":
                # P170: the direct constructor (the factory/field name
                # duality — same sugar, no shadowing). The status=DELIVERED
                # default is the factory's own contract, kept explicit.
                return TransmissionResult(
                    success=True,
                    message_id=message_id,
                    status=TransmissionStatus.DELIVERED,
                    raw_response=data,
                )
            elif status in ["failed", "rejected"]:
                return TransmissionResult.failure(
                    error_code="DELIVERY_FAILED",
                    error_message=data.get("error_message", "Delivery failed"),
                    status=TransmissionStatus.REJECTED,
                    raw_response=data,
                )
            else:
                # Still processing (pending, transmitting, etc.)
                return TransmissionResult(
                    success=False,
                    message_id=message_id,
                    status=TransmissionStatus.TRANSMITTING,
                    raw_response=data,
                )
        elif response.status_code == 404:
            return TransmissionResult.failure(
                error_code="NOT_FOUND",
                error_message=f"Message {message_id} not found",
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )
        else:
            return TransmissionResult.failure(
                error_code=f"HTTP_{response.status_code}",
                error_message=f"Status check failed: {response.status_code}",
                status=TransmissionStatus.FAILED,
                raw_response=data,
            )
