"""
Transmission Service for InvoiceNow/Peppol integration.

Orchestrates the complete transmission workflow:
1. Retrieve invoice and organization settings
2. Generate UBL 2.1 XML from invoice
3. Validate XML against PINT-SG rules
4. Send to Access Point provider
5. Update transmission log
6. Handle retries and errors
"""

from collections.abc import Iterable
from typing import Any
from uuid import UUID

from django.utils import timezone

from apps.core.models import InvoiceDocument, Organisation
from apps.peppol.models import OrganisationPeppolSettings, PeppolTransmissionLog
from apps.peppol.services.ap_adapter_base import (
    APAdapterBase,
    TransmissionResult,
    TransmissionStatus,
)
from apps.peppol.services.ap_storecove_adapter import StorecoveAdapter
from apps.peppol.services.xml_generator_service import XMLGeneratorService
from apps.peppol.services.xml_mapping_service import XMLMappingService
from apps.peppol.services.xml_validation_service import XMLValidationService
from common.exceptions import ValidationError


def _format_validation_error_messages(errors: Iterable[Any]) -> str:
    """Join validation errors into one message, tolerant of both shapes.

    P35/BE-P35-H2: the real validator returns a list of DICTS
    ({"message": ..., "line": ..., "column": ...} for XSD errors,
    {"message": ..., "location": ...} for Schematron errors) while the
    historical mocks and the legacy "errors" key carried plain strings —
    "; ".join() on the dict shape raised TypeError, and the outer
    except converted a VALIDATION_ERROR into an INTERNAL_ERROR carrying
    the Python error string. The formatter accepts dicts (joining their
    message values), strings, and mixed lists.
    """
    parts: list[str] = []
    for error in errors:
        if isinstance(error, dict):
            parts.append(str(error.get("message", error)))
        else:
            parts.append(str(error))
    return "; ".join(parts)


class TransmissionService:
    """
    Service for orchestrating Peppol invoice transmission.

    Coordinates the complete workflow from invoice retrieval
    through XML generation, validation, and transmission to AP.

    Usage:
        service = TransmissionService()

        # Transmit an invoice
        log = service.transmit_invoice(invoice_id, org_id)

        # Retry a failed transmission
        log = service.retry_transmission(transmission_log_id)

        # Queue for async processing
        task_id = service.queue_for_transmission(invoice_id, org_id)
    """

    def __init__(self) -> None:
        """Initialize transmission service with XML services."""
        self.mapping_service: XMLMappingService = XMLMappingService()
        self.generator_service: XMLGeneratorService = XMLGeneratorService()
        self.validation_service: XMLValidationService = XMLValidationService()

    def execute_transmission_for_log(self, transmission_log_id: str) -> PeppolTransmissionLog:
        """
        Execute the transmission workflow against an EXISTING log row.

        This is the seam the Celery task and the manual send endpoint use:
        the caller (approval flow or send-invoicenow) creates the log first
        so it owns the id it can poll; this method drives that same row
        through XML generation, validation and the AP adapter.

        P5/C-2: the task previously called transmit_invoice() with the LOG id
        where an INVOICE id was expected — the auto-transmit path could
        never succeed and left the pre-created log PENDING forever.

        Args:
            transmission_log_id: UUID of the PENDING PeppolTransmissionLog

        Returns:
            PeppolTransmissionLog: the same row, updated with the result

        Raises:
            ValueError: If the log, invoice or organisation is not found
        """
        from apps.core.models import InvoiceDocument, Organisation

        try:
            log = PeppolTransmissionLog.objects.get(id=transmission_log_id)
        except PeppolTransmissionLog.DoesNotExist as exc:
            raise ValueError(f"Transmission log {transmission_log_id} not found") from exc

        try:
            invoice = InvoiceDocument.objects.get(id=log.document_id)
        except InvoiceDocument.DoesNotExist as exc:
            raise ValueError(f"Invoice {log.document_id} not found") from exc

        try:
            org = Organisation.objects.get(id=log.org_id)
        except Organisation.DoesNotExist as exc:
            raise ValueError(f"Organization {log.org_id} not found") from exc

        settings = OrganisationPeppolSettings.objects.filter(org_id=log.org_id).first()
        if not settings or not settings.is_configured:
            # P243 (ADR-6): the refusal NAMES the missing field when
            # the provider is Storecove and the legal entity id is
            # the gap (the audits' ask — the operator's remedy is the
            # field name, not a provider 4xx after the XML work).
            missing = "access point settings"
            if settings is not None and not settings.is_configured:
                provider = (settings.access_point_provider or "").lower()
                legal = (settings.access_point_legal_entity_id or "").strip()
                if provider == "storecove" and not legal:
                    missing = (
                        "access_point_legal_entity_id (the Storecove "
                        "DocumentSubmission contract's mandatory "
                        "legalEntityId)"
                    )
            log.status = "FAILED"
            log.error_code = "NOT_CONFIGURED"
            log.error_message = (
                f"Organisation is not configured for Peppol transmission: "
                f"missing {missing}"
            )
            log.response_at = timezone.now()
            log.save()
            raise ValueError(
                f"Organization {log.org_id} is not configured for Peppol "
                f"transmission — missing {missing}. Configure it in the "
                "Peppol settings first."
            )

        log.status = "TRANSMITTING"
        log.save()

        try:
            result = self._execute_transmission(
                invoice=invoice, org=org, log=log, settings=settings
            )
            self._update_log_with_result(log, result)
            return log
        except Exception as e:  # noqa: BLE001 — the FAILED-state terminal catch: the transmission contract records EVERY failure on the log row (the typed set above handles the known classes)
            log.status = "FAILED"
            log.error_code = "INTERNAL_ERROR"
            log.error_message = str(e)
            log.response_at = timezone.now()
            log.save()
            raise

    def transmit_invoice(self, invoice_id: str, org_id: str) -> PeppolTransmissionLog:
        """
        Transmit an invoice via Peppol.

        Main method for synchronously transmitting an invoice.
        This method blocks until transmission completes or fails.

        Workflow:
        1. Retrieve invoice and organization
        2. Check Peppol configuration
        3. Create transmission log entry
        4. Generate UBL 2.1 XML
        5. Validate XML
        6. Send to AP
        7. Update log with result

        Args:
            invoice_id: UUID of the invoice to transmit
            org_id: UUID of the organization

        Returns:
            PeppolTransmissionLog: The updated transmission log entry

        Raises:
            ValueError: If organization not configured for Peppol
            ValueError: If invoice not found
        """
        from apps.core.models import InvoiceDocument, Organisation

        # Get invoice and organization
        try:
            invoice = InvoiceDocument.objects.get(id=invoice_id)
        except InvoiceDocument.DoesNotExist as exc:
            raise ValueError(f"Invoice {invoice_id} not found") from exc

        # P163 (the typing slice): org_id is str here (the Celery task
        # passes it as str) — the queryset lookups take UUID; the same
        # boundary coercion the views slice established.
        org_uuid = UUID(str(org_id))
        try:
            org = Organisation.objects.get(id=org_uuid)
        except Organisation.DoesNotExist as exc:
            raise ValueError(f"Organization {org_id} not found") from exc

        # Check Peppol configuration
        settings = OrganisationPeppolSettings.objects.filter(org_id=org_uuid).first()

        if not settings or not settings.is_configured:
            raise ValueError(
                f"Organization {org_id} is not configured for Peppol transmission. "
                "Please configure access point settings first."
            )

        # P251 (the P243 ADR-4 transmission half, per
        # docs/REMEDIATION_PLAN_2026-12-18_P251.md §2.1; the audits'
        # M06/M07 "UEN verification is not a statutory-use gate"
        # family): the UEN statutory-use gate on the InvoiceNow
        # egress — the file gate's own idiom (the P208 four-eyes
        # precedent). Knob ON: a PENDING or effectively-EXPIRED claim
        # refuses typed BEFORE the transmission-log row is created
        # and before any XML generation or adapter call (the refused
        # attempt leaves no transmission evidence); VERIFIED and
        # LEGACY (the pre-rung bridge, the grandfather doctrine)
        # proceed; knob OFF (the default) keeps the demo/sandbox
        # posture.
        from apps.core.services.org_policy_service import (
            require_verified_uen_enabled,
        )

        if require_verified_uen_enabled(org_uuid):
            from apps.core.services import uen_claim_service

            position = uen_claim_service.get_uen_claim_position(org)
            if position["claim_status"] in ("PENDING", "EXPIRED"):
                raise ValidationError(
                    "The organisation's UEN reservation is "
                    f"{position['claim_status']} — an unverified "
                    "reservation cannot reach the InvoiceNow "
                    "transmission workflow (require_verified_uen_filing "
                    "is on). Have an operator verify the claim "
                    "(uen_claim_admin --verify) or turn the policy "
                    "off.",
                    code="uen_claim_unverified",
                )

        # Create transmission log
        log = PeppolTransmissionLog.objects.create(
            org_id=org_id,
            document_id=invoice_id,
            status="TRANSMITTING",
            access_point_provider=settings.access_point_provider,
            attempt_number=1,
        )

        try:
            # Execute transmission
            result = self._execute_transmission(
                invoice=invoice, org=org, log=log, settings=settings
            )

            # Update log with result
            self._update_log_with_result(log, result)

            return log

        except Exception as e:  # noqa: BLE001 — the FAILED-state terminal catch: the transmission contract records EVERY failure on the log row (the typed set above handles the known classes)
            # Handle unexpected errors
            log.status = "FAILED"
            log.error_code = "INTERNAL_ERROR"
            log.error_message = str(e)
            log.response_at = timezone.now()
            log.save()
            raise

    def _execute_transmission(
        self,
        invoice: InvoiceDocument,
        org: Organisation,
        log: PeppolTransmissionLog,
        settings: OrganisationPeppolSettings,
    ) -> TransmissionResult:
        """
        Execute the transmission workflow.

        Private method that handles the actual transmission steps:
        - XML generation
        - Validation
        - AP transmission

        Args:
            invoice: InvoiceDocument instance
            org: Organisation instance
            log: PeppolTransmissionLog instance
            settings: OrganisationPeppolSettings instance

        Returns:
            TransmissionResult from AP adapter
        """
        # Step 1: Map invoice to UBL structure
        ubl_data = self.mapping_service.map_invoice_to_ubl(invoice)

        # Step 2: Generate XML — P34/BE-P34-H1(b): the VALIDATOR dispatches
        # by document type exactly as the generator always has. The
        # pre-P34 code validated the CreditNote root against the INVOICE
        # XSD (validate_invoice_xml) — a CreditNote document can never
        # pass it, so every real credit-note transmission was marked
        # FAILED before reaching the access point.
        if invoice.document_type == "SALES_CREDIT_NOTE":
            xml_payload = self.generator_service.generate_credit_note_xml(ubl_data)
            validation_result = self.validation_service.validate_credit_note_xml(xml_payload)
        else:
            xml_payload = self.generator_service.generate_invoice_xml(ubl_data)
            validation_result = self.validation_service.validate_invoice_xml(xml_payload)

        # Calculate hash for audit
        xml_hash = self.generator_service.calculate_xml_hash(xml_payload)
        log.xml_payload_hash = xml_hash
        log.save()

        # Step 3: the validation result from the type-aware dispatch above
        if not validation_result.get("is_valid", False):
            # P10/M-4: read the keys the validator actually writes
            # (schema_errors / schematron_errors) — the old "errors" read
            # surfaced every XSD failure as "Unknown validation error",
            # hiding the real detail (and the P9/S-3 fail-closed message).
            # "errors" stays as a legacy fallback for older mock shapes.
            # P35/BE-P35-H2: the join goes through the shape-tolerant
            # formatter — the raw "; ".join() raised TypeError on the
            # real dict shape, converting VALIDATION_ERROR into an
            # INTERNAL_ERROR carrying the Python error string.
            errors = (
                validation_result.get("schema_errors")
                or validation_result.get("schematron_errors")
                or validation_result.get("errors")
                or ["Unknown validation error"]
            )
            return TransmissionResult.failure(
                error_code="VALIDATION_ERROR",
                error_message=_format_validation_error_messages(errors),
                status=self._get_status_for_error("VALIDATION_ERROR"),
            )

        # Step 4: Get AP adapter
        adapter = self.get_adapter_for_org(str(org.id), settings)

        # Step 5: Get recipient Peppol ID
        recipient_peppol_id = self._get_recipient_peppol_id(invoice)
        if not recipient_peppol_id:
            return TransmissionResult.failure(
                error_code="MISSING_PEPPOL_ID",
                error_message="Recipient does not have a Peppol ID configured",
                status=self._get_status_for_error("MISSING_PEPPOL_ID"),
            )

        # Step 6: Send to AP (P81: the document type threads through so
        # a credit note is declared CreditNote at the AP boundary)
        result = adapter.send_invoice(xml_payload, recipient_peppol_id, invoice.document_type)

        return result

    def _update_log_with_result(
        self, log: PeppolTransmissionLog, result: TransmissionResult
    ) -> None:
        """
        Update transmission log with transmission result.

        Args:
            log: PeppolTransmissionLog to update
            result: TransmissionResult from AP adapter
        """
        if result.success:
            # P81 (audit F-02): a successful AP call is ACCEPTANCE —
            # the adapter now returns TRANSMITTING on 201 (DELIVERED
            # only from a confirmed status check). The log carries the
            # adapter's truthful status instead of writing DELIVERED
            # on acceptance (the pre-P81 premature-DELIVERED).
            log.status = result.status.value
            log.peppol_message_id = result.message_id
            log.response_code = "201"
            # P81 (audit F-02): schedule the delivery-status poll —
            # the check_transmission_status_task existed but nothing
            # ever enqueued it, so a recipient-side REJECTED/FAILED
            # verdict could never land (the poll task re-enqueues
            # itself on a backoff while the message is still in
            # flight, so a single ETA +60s dispatch is enough here).
            if result.message_id:
                from apps.peppol.tasks import check_transmission_status_task

                check_transmission_status_task.apply_async(
                    args=[str(result.message_id), str(log.org_id)],
                    countdown=60,
                )
            # P21/BE-M4: stamp the evidence column the void/unallocate
            # restore reads ("SENT" if document.invoicenow_sent_at else
            # "APPROVED" — the P16/L2 design). Nothing ever wrote it, so
            # the branch was dead code. Stamp-once semantics via the
            # isnull filter; the document status is deliberately NOT
            # touched (APPROVED stays — the evidence column is consulted
            # only at restore time).
            from apps.core.models import InvoiceDocument

            InvoiceDocument.objects.filter(
                id=log.document_id,
                invoicenow_sent_at__isnull=True,
            ).update(invoicenow_sent_at=timezone.now())
        else:
            # P163 (the typing slice): the result's error fields are
            # Optional (str | None); the model's CharField/TextField are
            # blank=True (NOT null=True) — the DB contract is the empty
            # string, never NULL. The honest coercion at the seam.
            error_code: str = result.error_code or ""
            error_message: str = result.error_message or ""
            log.status = result.status.value
            log.error_code = error_code
            log.error_message = error_message
            log.response_code = self._get_http_code_for_error(error_code or None)

        log.response_at = timezone.now()
        log.save()

    def get_adapter_for_org(
        self, org_id: str, settings: OrganisationPeppolSettings | None = None
    ) -> APAdapterBase:
        """
        Get appropriate AP adapter for organization.

        Currently supports Storecove. Future adapters can be added here.

        Args:
            org_id: Organization UUID
            settings: Optional pre-fetched settings

        Returns:
            APAdapterBase instance

        Raises:
            ValueError: If no supported AP provider configured
        """
        if settings is None:
            settings = OrganisationPeppolSettings.objects.filter(
                org_id=UUID(str(org_id))
            ).first()

            if not settings:
                raise ValueError(f"Peppol settings not found for organization {org_id}")

        provider = settings.access_point_provider.lower()

        if provider == "storecove":
            # P81: the real DocumentSubmission contract needs the
            # legalEntityId (mandatory) and benefits from the
            # retry-safe idempotencyGuid — the adapter is constructed
            # with both (the pre-P81 shape sent the invented
            # sender.client_id instead).
            # P97/A15+H-02: the egress seam — the stored key UNSEALS here
            # (the envelope's read side; legacy plaintext passes through)
            # and the endpoint's host must be on the AP_URL_ALLOWLIST
            # (fail closed: the transmission egress only ever contacts
            # the documented Access Point hosts — the SSRF surface stays
            # shut even if a stored URL is wrong or hostile).
            from urllib.parse import urlparse

            from django.conf import settings as django_settings

            from common.ap_crypto import unseal

            base_url = settings.access_point_api_url or "https://api.storecove.com"
            host = (urlparse(base_url).hostname or "").lower()
            allowlist = [
                h.strip().lower()
                for h in getattr(django_settings, "AP_URL_ALLOWLIST", [])
                if h and h.strip()
            ]
            if not allowlist or host not in allowlist:
                raise ValueError(
                    f"The Access Point endpoint {base_url} is not on the "
                    "AP_URL_ALLOWLIST (the allowed hosts: "
                    f"{', '.join(allowlist) or '(none set)'}). The egress is "
                    "refused — only the documented AP hosts are contactable."
                )
            # P243's null=True conformance widened the column type
            # (the DDL's nullable shape); the is_configured gate above
            # guarantees the Storecove non-None — narrow for mypy.
            legal_id = settings.access_point_legal_entity_id
            assert legal_id is not None
            return StorecoveAdapter(
                api_key=unseal(settings.access_point_api_key),
                legal_entity_id=legal_id,
                base_url=base_url,
                client_id=settings.access_point_client_id,
            )
        else:
            raise ValueError(
                f"Unsupported AP provider: {settings.access_point_provider}. "
                "Supported providers: Storecove"
            )

    def retry_transmission(self, transmission_log_id: str) -> PeppolTransmissionLog:
        """
        Retry a failed transmission.

        Increments attempt counter and re-transmits the invoice.

        Args:
            transmission_log_id: UUID of the transmission log entry

        Returns:
            PeppolTransmissionLog: Updated transmission log entry

        Raises:
            ValueError: If transmission log not found
            ValueError: If max retries exceeded
        """
        from apps.core.models import InvoiceDocument, Organisation

        # Get existing log
        try:
            log = PeppolTransmissionLog.objects.get(id=transmission_log_id)
        except PeppolTransmissionLog.DoesNotExist as exc:
            raise ValueError(f"Transmission log {transmission_log_id} not found") from exc

        # Check if retryable
        if log.status not in ["FAILED", "REJECTED"]:
            raise ValueError(
                f"Cannot retry transmission with status {log.status}. "
                "Only FAILED or REJECTED transmissions can be retried."
            )

        # Get settings
        settings = OrganisationPeppolSettings.objects.filter(org_id=log.org_id).first()

        if not settings:
            raise ValueError(f"Peppol settings not found for organization {log.org_id}")

        # Check max retries
        if log.attempt_number >= settings.transmission_retry_attempts:
            raise ValueError(
                f"Maximum retry attempts ({settings.transmission_retry_attempts}) exceeded"
            )

        # Get invoice
        try:
            invoice = InvoiceDocument.objects.get(id=log.document_id)
        except InvoiceDocument.DoesNotExist as exc:
            raise ValueError(f"Invoice {log.document_id} not found") from exc

        try:
            org = Organisation.objects.get(id=log.org_id)
        except Organisation.DoesNotExist as exc:
            raise ValueError(f"Organization {log.org_id} not found") from exc

        # Increment attempt counter
        log.attempt_number += 1
        log.status = "TRANSMITTING"
        log.error_code = ""
        log.error_message = ""
        log.save()

        # Re-execute transmission
        try:
            result = self._execute_transmission(invoice, org, log, settings)
            self._update_log_with_result(log, result)
            return log
        except Exception as e:  # noqa: BLE001 — the FAILED-state terminal catch: the transmission contract records EVERY failure on the log row (the typed set above handles the known classes)
            log.status = "FAILED"
            log.error_code = "INTERNAL_ERROR"
            log.error_message = str(e)
            log.response_at = timezone.now()
            log.save()
            raise

    def _get_recipient_peppol_id(self, invoice: InvoiceDocument) -> str | None:
        """
        Get recipient Peppol ID from invoice contact.

        Args:
            invoice: InvoiceDocument instance

        Returns:
            Peppol participant ID or None if not configured
        """
        if invoice.contact and invoice.contact.peppol_id:
            return invoice.contact.peppol_id
        return None

    def _get_status_for_error(self, error_code: str) -> TransmissionStatus:
        """
        Map error code to transmission status.

        Args:
            error_code: Error code from transmission

        Returns:
            TransmissionStatus: Status enum value
        """
        retryable_errors = ["TIMEOUT", "NETWORK_ERROR", "RATE_LIMITED"]

        if error_code in retryable_errors:
            return TransmissionStatus.FAILED
        else:
            return TransmissionStatus.REJECTED

    def _get_http_code_for_error(self, error_code: str | None) -> str:
        """
        Map error code to HTTP status code.

        Args:
            error_code: Error code from transmission

        Returns:
            HTTP status code as string
        """
        code_map = {
            "AUTH_ERROR": "401",
            "VALIDATION_ERROR": "400",
            "PEPPOL_VALIDATION_ERROR": "422",
            "RATE_LIMITED": "429",
            "TIMEOUT": "504",
            "NETWORK_ERROR": "503",
            "INTERNAL_ERROR": "500",
            "MISSING_PEPPOL_ID": "400",
        }
        # P163: the key is Optional at the seam — the honest default
        return code_map.get(error_code or "", "500")
