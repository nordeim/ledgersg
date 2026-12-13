"""P119 — the Peppol PINT-SG identity reconciliation (audit 2, H-01).

The 2026-12-07 independent audit (finding H-01, Verified) caught the repo
pinning its Peppol identity in two places that disagreed:
``xml_generator_service.py`` / ``xml_mapping_service.py`` pin
``ProfileID = urn:peppol:bis:billing`` while the canonical p34 credit-note
fixture asserts ``<cbc:ProfileID>urn:peppol:pint:billing-1@sg-1</…>`` — the
CustomizationID value repeated in the ProfileID slot.

The primary sources settle the direction (fetched live 2026-12-07):

- the OpenPeppol PINT-SG rulebook —
  https://docs.peppol.eu/poac/sg/pint-sg/bis — "CustomizationID
  urn:peppol:pint:billing-1@sg-1, ProfileID urn:peppol:bis:billing
  (Invoice and credit note)";
- IMDA's own InvoiceNow TX2 data-specification annex —
  https://www.imda.gov.sg/-/media/imda/files/programme/nationwide-e-invoicing-framework/invoicenow-technical-playbook/tx2---annex---data-specifications.pdf

The CODE pin is correct (P95 was right); the p34 FIXTURE is the drift.
This gate pins the three surfaces to the primary-source pair so they
cannot drift apart again — the audit's "reconcile to the primary source
in one constant, align the fixture, gate the equality" fix.
"""

from pathlib import Path

from apps.peppol.services.xml_generator_service import XMLGeneratorService
from apps.peppol.services.xml_mapping_service import XMLMappingService

BACKEND_ROOT = Path(__file__).resolve().parents[2]
P34_FIXTURE = (
    BACKEND_ROOT / "apps" / "peppol" / "tests" / "test_credit_note_completeness_p34.py"
)

PROFILE_ID = "urn:peppol:bis:billing"
CUSTOMIZATION_ID = "urn:peppol:pint:billing-1@sg-1"


class TestPintSGIdentityEqualityP119:
    def test_the_generator_pins_the_primary_source_pair(self) -> None:
        assert XMLGeneratorService.PROFILE_ID == PROFILE_ID, (
            "the generator's ProfileID pin (docs.peppol.eu/poac/sg/pint-sg/bis: "
            "urn:peppol:bis:billing)"
        )

    def test_the_mapper_pins_the_primary_source_pair(self) -> None:
        assert XMLMappingService.PROFILE_ID == PROFILE_ID
        assert XMLMappingService.CUSTOMIZATION_ID == CUSTOMIZATION_ID, (
            "the Singapore PINT customization (the @sg-1 regional variant)"
        )

    def test_generator_and_mapper_pin_the_same_pair(self) -> None:
        """The two ProfileID pin sites must never disagree again (the
        audit's exact finding was two sites carrying different values;
        the generator sources its CustomizationID from the mapper's
        mapped_data, so the ProfileID pair is the dedupe surface)."""
        assert XMLGeneratorService.PROFILE_ID == XMLMappingService.PROFILE_ID

    def test_the_p34_fixture_carries_the_primary_source_pair(self) -> None:
        """The canonical credit-note fixture's expected ProfileID aligns
        with the generator/mapper pin (the pre-P119 fixture repeated the
        CustomizationID in the ProfileID slot — the audit's internal
        inconsistency)."""
        text = P34_FIXTURE.read_text()
        assert (
            f'"profile_id": "{PROFILE_ID}",' in text
        ), "the fixture's mapped profile_id must be the primary-source ProfileID"
        assert (
            f'"customization_id": "{CUSTOMIZATION_ID}",' in text
        ), "the fixture's mapped customization_id must be the @sg-1 variant"
        assert (
            f"<cbc:ProfileID>{PROFILE_ID}</cbc:ProfileID>" in text
        ), "the fixture's expected XML must carry the primary-source ProfileID"
        assert (
            f"<cbc:CustomizationID>{CUSTOMIZATION_ID}</cbc:CustomizationID>" in text
        ), "the fixture's expected XML must carry the @sg-1 customization"

    def test_the_mapper_cites_the_primary_sources(self) -> None:
        """The pin's authority is inspectable: the mapper carries the
        OpenPeppol rulebook + IMDA TX2 annex citations (the audit's
        'reconcile to the primary source' leg)."""
        text = (
            BACKEND_ROOT / "apps" / "peppol" / "services" / "xml_mapping_service.py"
        ).read_text()
        assert "docs.peppol.eu/poac/sg/pint-sg/bis" in text, (
            "the OpenPeppol PINT-SG rulebook citation"
        )
        assert "imda.gov.sg" in text, "the IMDA TX2 data-specification citation"
