"""P81/PEPPOL — the Storecove DocumentSubmission contract-truth suite.

The P81 context (the external audit report 2's F-01, spec-verified against
Storecove's OpenAPI v2.0.1 and re-verified in this repo's source): the
adapter's ``_prepare_payload`` emitted an INVENTED contract — ``document``
carrying ``type``/``format``/``content``/``encoding`` keys that do not exist
in the real API, a raw (non-base64) XML string, a top-level ``recipient``
object, an invented ``sender.client_id`` — and no ``legalEntityId``, no
``routing``, no ``idempotencyGuid``. Every real transmission would 400/422.
The suite was green because every test mocked HTTP and none asserted the
payload's shape.

These tests pin the REAL DocumentSubmission contract:

    POST /api/v2/document_submissions
    {
      "document": {
        "documentType": "Invoice" | "CreditNote",       # required
        "rawDocumentData": {"document": "<base64 XML>"}  # required
      },
      "legalEntityId": <int>,                            # mandatory
      "routing": {"eIdentifiers": [{"scheme": "...", "id": "..."}]},
      "idempotencyGuid": "<uuid>"                        # retry-safe
    }

RED-first: every test here fails against the pre-P81 adapter by
construction (the old payload has none of these keys).
"""

from __future__ import annotations

import base64
import unittest
from unittest.mock import MagicMock, patch

from apps.peppol.services.ap_storecove_adapter import StorecoveAdapter

XML = "<Invoice xmlns=\"urn:oasis:names:specification:ubl:schema:xsd:Invoice-2\"/>"


def make_adapter(**overrides) -> StorecoveAdapter:
    """The P81 construction shape: legal_entity_id replaces client_id."""
    kwargs: dict = {
        "api_key": "test-key",
        "legal_entity_id": 12345,
        "base_url": "https://api.storecove.com",
        "idempotency_guid": "11111111-1111-1111-1111-111111111111",
    }
    kwargs.update(overrides)
    return StorecoveAdapter(**kwargs)


class StorecovePayloadContractTests(unittest.TestCase):
    """T1: the payload IS the real DocumentSubmission."""

    def test_payload_has_no_invented_keys(self) -> None:
        """The pre-P81 keys must be gone entirely (format/content/encoding/
        recipient/sender are not in the OpenAPI contract)."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        doc = payload["document"]
        for invented in ("format", "content", "encoding", "type"):
            self.assertNotIn(invented, doc)
        for invented in ("recipient", "sender"):
            self.assertNotIn(invented, payload)

    def test_payload_document_is_sendable_document_shape(self) -> None:
        """document = {documentType, rawDocumentData.document(base64)}."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        doc = payload["document"]
        self.assertIn("documentType", doc)
        self.assertEqual(doc["documentType"], "Invoice")
        self.assertIn("rawDocumentData", doc)
        raw = doc["rawDocumentData"]["document"]
        # base64 round-trips to the original XML
        self.assertEqual(base64.b64decode(raw).decode(), XML)

    def test_payload_carries_legal_entity_id(self) -> None:
        """legalEntityId is mandatory in the real contract (the auditor's
        spec cross-check); the pre-P81 adapter sent none."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        self.assertEqual(payload["legalEntityId"], 12345)

    def test_payload_routing_parsed_from_peppol_id(self) -> None:
        """routing.eIdentifiers carries the parsed scheme+participant —
        not the hardcoded 0195 of the pre-P81 adapter."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        eids = payload["routing"]["eIdentifiers"]
        self.assertEqual(len(eids), 1)
        self.assertEqual(eids[0]["scheme"], "0195")
        self.assertEqual(eids[0]["id"], "202312345A")

    def test_payload_routing_non_default_scheme(self) -> None:
        """A non-0195 participant id (e.g. 0088 EAN) routes with its own
        scheme — the P81 parse, not the hardcoded one."""
        payload = make_adapter()._prepare_payload(XML, "0088:5790001111111")
        eids = payload["routing"]["eIdentifiers"]
        self.assertEqual(eids[0]["scheme"], "0088")
        self.assertEqual(eids[0]["id"], "5790001111111")

    def test_payload_carries_idempotency_guid(self) -> None:
        """idempotencyGuid: a Celery retry after a TIMEOUT resubmits the
        SAME guid → the AP returns 422 (duplicate) instead of double-
        delivering a real invoice (audit F-15)."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        self.assertEqual(
            payload["idempotencyGuid"], "11111111-1111-1111-1111-111111111111"
        )

    def test_credit_note_is_typed_credit_note(self) -> None:
        """F-03: a credit note is declared CreditNote at the AP boundary —
        the pre-P81 adapter hardcoded "Invoice" for ALL documents."""
        payload = make_adapter()._prepare_payload(
            XML, "0195:202312345A", document_type="SALES_CREDIT_NOTE"
        )
        self.assertEqual(payload["document"]["documentType"], "CreditNote")

    def test_invoice_type_default_is_invoice(self) -> None:
        """The no-explicit-type call defaults to Invoice (the pre-P81
        callers' shape)."""
        payload = make_adapter()._prepare_payload(XML, "0195:202312345A")
        self.assertEqual(payload["document"]["documentType"], "Invoice")


class StorecoveAuthProbeTests(unittest.TestCase):
    """T2a: the F-15 authenticate() 404 misread closed."""

    def _run(self, status: int) -> bool:
        adapter = make_adapter()
        resp = MagicMock()
        resp.status_code = status
        with patch.object(adapter.session, "get", return_value=resp):
            return adapter.authenticate()

    def test_404_is_not_authentication(self) -> None:
        """A misconfigured base URL (404 at the probe path) must NOT
        report as authenticated — the pre-P81 adapter returned True."""
        self.assertFalse(self._run(404))

    def test_200_is_authentication(self) -> None:
        self.assertTrue(self._run(200))

    def test_401_is_not_authentication(self) -> None:
        self.assertFalse(self._run(401))


if __name__ == "__main__":
    unittest.main()
