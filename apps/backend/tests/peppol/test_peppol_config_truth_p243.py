"""P243 — the ADR-6 family (the Storecove configuration truth): the
five 2026-12-18 external audit reports' legalEntityId rows
(``_18_1#M07``, ``_18_3#M09``, ``_18_5#M11`` —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,3,5}.md``).

The pre-fix posture (validated at source): ``is_configured`` checks
only ``is_active`` + ``access_point_provider`` +
``access_point_api_url`` + ``access_point_api_key`` — the P81 column
``access_point_legal_entity_id`` (Storecove's MANDATORY
DocumentSubmission field) is never consulted. A partially-configured
Storecove org reads ``status=configured``, initiates a transmission
that generates and validates the full XML, and only then fails at the
AP boundary — an avoidable FAILED log after real work, with an
operator message that never names the missing field.

The fix (ADR-P243 §ADR-6): the provider-aware completeness — a
Storecove org without a positive ``access_point_legal_entity_id``
reads ``is_configured = False``, and the pre-dispatch seam's
NOT_CONFIGURED failure names the missing field BEFORE any XML
generation or AP call.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, Organisation
from apps.peppol.models import OrganisationPeppolSettings

pytestmark = pytest.mark.django_db


def _org(name_suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P243 Peppol Org {name_suffix}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"20261{name_suffix[:5]}P".ljust(9, "P")[:9],
    )


def _storecove_settings(
    org: Organisation, *, legal_entity_id: str | None
) -> OrganisationPeppolSettings:
    return OrganisationPeppolSettings.objects.create(
        org=org,
        is_active=True,
        access_point_provider="storecove",
        access_point_api_url="https://api.storecove.com",
        access_point_api_key="sealed-key-material",
        access_point_legal_entity_id=legal_entity_id,
    )


class TestTheStorecoveConfigurationTruthP243:
    def test_e1_partial_storecove_config_reads_unconfigured(self) -> None:
        """The headline row: a Storecove org missing the mandatory
        ``legalEntityId`` reads ``is_configured = False``. RED on the
        unfixed tree where the property returns True."""
        org = _org("e1xxxxx")
        settings = _storecove_settings(org, legal_entity_id=None)
        assert settings.is_configured is False, (
            "a Storecove org without access_point_legal_entity_id is "
            "NOT configured — the AP requires legalEntityId on every "
            "DocumentSubmission (P81's own contract)"
        )

    def test_e2_the_complete_config_control(self) -> None:
        """The control: all four Storecove fields present →
        ``is_configured = True`` (byte-unchanged for the complete
        shape)."""
        org = _org("e2xxxxx")
        settings = _storecove_settings(org, legal_entity_id="12345")
        assert settings.is_configured is True

    def test_e3_the_pre_dispatch_refusal_names_the_field(self) -> None:
        """The pre-dispatch seam: the partial config's transmission
        refuses BEFORE any XML generation or AP call, and the failure
        names the missing field (the operator's remedy is the field
        name, not a provider 4xx after the work)."""
        from apps.peppol.services.transmission_service import (
            TransmissionService,
        )
        from apps.core.models import InvoiceDocument
        from apps.peppol.models import PeppolTransmissionLog

        org = _org("e3xxxxx")
        _storecove_settings(org, legal_entity_id=None)
        user = AppUser.objects.create(
            id=uuid4(), email=f"p243-e3-{uuid4().hex[:6]}@example.com",
            full_name="P243 E3", is_active=True,
            email_verified_at=dj_tz.now(),
        )
        from apps.core.models import Contact
        contact = Contact.objects.create(
            org=org, name="P243 E3 Customer", contact_type="CUSTOMER",
            email="p243-e3@example.com", is_customer=True,
        )
        invoice = InvoiceDocument.objects.create(
            org=org,
            contact=contact,
            document_type="SALES_INVOICE",
            document_number="P243-E3-INV",
            status="APPROVED",
            issue_date=dj_tz.now().date(),
            total_excl=__import__("decimal").Decimal("100.00"),
            total_incl=__import__("decimal").Decimal("109.00"),
            gst_total=__import__("decimal").Decimal("9.00"),
            currency="SGD",
        )
        log = PeppolTransmissionLog.objects.create(
            org=org,
            document=invoice,
            status="PENDING",
        )
        service = TransmissionService()
        with pytest.raises(ValueError) as raised:
            service.execute_transmission_for_log(str(log.id))
        message = str(raised.value)
        assert "access_point_legal_entity_id" in message, (
            "the refusal must NAME the missing field — the operator's "
            f"remedy: {message!r}"
        )
        log.refresh_from_db()
        assert log.status == "FAILED"
        assert "access_point_legal_entity_id" in (log.error_message or "")

    def test_e4_the_non_storecove_control(self) -> None:
        """The control: the provider-specific arm — a non-Storecove
        provider's completeness never demanded the Storecove field
        (its own provider contract governs)."""
        org = _org("e4xxxxx")
        settings = OrganisationPeppolSettings.objects.create(
            org=org,
            is_active=True,
            access_point_provider="other-ap",
            access_point_api_url="https://ap.example.com",
            access_point_api_key="key",
            access_point_legal_entity_id=None,
        )
        assert settings.is_configured is True
