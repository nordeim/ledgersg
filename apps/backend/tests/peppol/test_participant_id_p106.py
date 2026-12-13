"""P106 — the Peppol participant identity (audit 1's M-05, both defects).

The 2026-12-06 independent audit (report 1, M-05) verified by code read
AND by executing the expression:

* **Defect 1 (format)**: the sender endpoint is derived as
  ``0195:<UEN>`` — IMDA's Singapore participant identifier is
  ``0195:SGUEN<UEN>`` (re-verified this session against Peppol
  Directory, SAP's InvoiceNow guides and the OpenPeppol code lists:
  0195 = Singapore UEN identifier, rendered ``0195:SGUEN12345678A``).
  The same unprefixed form appears in the schema comment and the
  adapter/contact docstrings.
* **Defect 2 (precedence)**: ``org.peppol_participant_id or
  f"0195:{org.uen}" if org.uen else None`` parses as
  ``(A or B) if org.uen else None`` — an org with an explicit
  participant ID and an empty UEN derives **None**, silently discarding
  the operator's explicit ID (wrong or missing sender endpoint on
  every invoice for exactly those orgs).

This module pins the repaired derivation and the generator's
server-side ProfileID pin (audit 2's H-02 cheap half: the caller-
supplied ``mapped_data`` no longer decides the profile).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from apps.peppol.services.xml_generator_service import XMLGeneratorService
from apps.peppol.services.xml_mapping_service import XMLMappingService

if TYPE_CHECKING:
    from apps.core.models import Account, FiscalPeriod, Organisation

pytestmark = pytest.mark.django_db


class TestParticipantIdDerivation:
    def test_explicit_participant_id_survives_an_empty_uen(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """Defect 2's exact shape: explicit ID + empty UEN — the
        pre-P106 expression returned None (the ID silently discarded)."""
        test_organisation.peppol_participant_id = "0195:SGUEN201912345A"
        test_organisation.uen = ""
        test_organisation.save()

        supplier = XMLMappingService._map_supplier(test_organisation)

        assert supplier["peppol_id"] == "0195:SGUEN201912345A", (
            "an explicit peppol_participant_id must win even when UEN is "
            f"empty (got {supplier['peppol_id']!r} — the operator's explicit "
            "endpoint was discarded by the operator-precedence bug)"
        )

    def test_uen_fallback_renders_the_sguen_form(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """Defect 1: the fallback derives IMDA's 0195:SGUEN<UEN> form."""
        test_organisation.peppol_participant_id = ""
        test_organisation.uen = "201912345A"
        test_organisation.save()

        supplier = XMLMappingService._map_supplier(test_organisation)

        assert supplier["peppol_id"] == "0195:SGUEN201912345A", (
            f"the UEN fallback must render 0195:SGUEN<UEN> (got "
            f"{supplier['peppol_id']!r} — the unprefixed form is not an "
            "addressable Peppol endpoint for Singapore UENs)"
        )

    def test_neither_uen_nor_explicit_id_is_none(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        test_organisation.peppol_participant_id = ""
        test_organisation.uen = ""
        test_organisation.save()

        supplier = XMLMappingService._map_supplier(test_organisation)

        assert supplier["peppol_id"] is None

    def test_explicit_id_wins_over_a_populated_uen(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        test_organisation.peppol_participant_id = "0195:0607000000"
        test_organisation.uen = "201912345A"
        test_organisation.save()

        supplier = XMLMappingService._map_supplier(test_organisation)

        assert supplier["peppol_id"] == "0195:0607000000"


class TestGeneratorProfilePin:
    """Audit 2's H-02 (cheap half): the ProfileID is a server-side
    constant, never the caller's dict — a hand-built mapped_data cannot
    downgrade the document to a non-PINT profile."""

    def test_the_generator_pins_the_profile_id(self) -> None:
        generator = XMLGeneratorService()
        mapped = {
            "document_id": "INV-P106",
            "issue_date": "2024-06-01",
            "currency": "SGD",
            # the hostile/caller-supplied profile — must NOT decide the output
            "profile_id": "urn:example:not-pint",
            "customization_id": XMLMappingService.CUSTOMIZATION_ID,
            "ubl_version": "2.1",
        }

        xml = generator.generate_invoice_xml(mapped)

        assert "urn:peppol:bis:billing" in xml, (
            "the generator must pin ProfileID to the PINT profile — the "
            "caller-supplied value must not decide it"
        )
        assert "urn:example:not-pint" not in xml, (
            "the caller-supplied profile must never reach the document"
        )
