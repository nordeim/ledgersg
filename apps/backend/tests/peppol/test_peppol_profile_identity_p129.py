"""P129 — the Peppol identity single-sourcing (audit 2's H-01, the code half).

The 2026-12-08 independent audit (finding H-01, High): "Both generator
and mapper pin ``PROFILE_ID = 'urn:peppol:bis:billing'`` as a
server-side constant, while every checked-in caller fixture feeds
``profile_id = 'urn:peppol:pint:billing-1@sg-1'`` … The generator
deliberately ignores the caller's dict (P106 pin), so emitted ProfileID
is BIS even when the payload says PINT-SG. CustomizationID passes
through, so documents can carry a PINT-SG CustomizationID beside a BIS
ProfileID." The audit's fix: "reconcile to the primary IMDA/Peppol
PINT-SG source in ONE shared constant, align generator + mapper, gate
XML-element equality with a parsing test."

Primary sources (re-fetched live this session, 2026-12-08):
- IRAS's e-Tax guide on the GST InvoiceNow requirement — "For PINT SG:
  ``urn:peppol:bis:billing`` (Auto-populated by software)";
- IRAS API Services Interface Specifications — the sample UBL carries
  ``<cbc:CustomizationID>urn:peppol:pint:billing-1@sg-1</cbc:…>`` +
  ``<cbc:ProfileID>urn:peppol:bis:billing</cbc:…>``;
- IMDA's InvoiceNow TX2 data-specification annex;
- the OpenPeppol PINT-SG rulebook (docs.peppol.eu/poac/sg/pint-sg/bis).

The VALUES were already correct (P95 pin + the P119 gate). This sprint
closes the three REMAINING defects: the two-file duplication of the
constant, the fixture inconsistency (the CustomizationID value in the
profile_id slot), and the missing XML-element equality gate (the old
``:149`` assertion is substring containment — satisfied via the
CustomizationID passthrough, the audit's own "weak gate" observation).

The live sandbox ``DELIVERED`` receipt (the H-01 live half) stays
registered forward: this sandbox has no route to a Peppol access point.
"""

from pathlib import Path

from lxml import etree

from apps.peppol.services.xml_generator_service import XMLGeneratorService
from apps.peppol.services.xml_mapping_service import XMLMappingService

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PEPPOL_TESTS = BACKEND_ROOT / "apps" / "peppol" / "tests"

NS_CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
NS_UBL = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
NS_CN = "urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2"

CANONICAL_PROFILE_ID = "urn:peppol:bis:billing"
CANONICAL_CUSTOMIZATION_ID = "urn:peppol:pint:billing-1@sg-1"


def _minimal_invoice_mapped_data() -> dict:
    """The generator's own minimal mapped payload (the p34 shape)."""
    return {
        "ubl_version": "2.1",
        "customization_id": CANONICAL_CUSTOMIZATION_ID,
        "profile_id": CANONICAL_PROFILE_ID,
        "document_id": "INV-P129-001",
        "issue_date": "2026-12-08",
        "due_date": "2027-01-08",
        "document_type": "INVOICE",
        "currency": "SGD",
        "tax_currency": "SGD",
        "supplier": {
            "name": "P129 Supplier Pte Ltd",
            "uen": "202312345A",
            "address": {"street": "1 Main St", "city": "Singapore", "country": "SG"},
        },
        "customer": {
            "name": "P129 Customer Corp",
            "uen": "202398765B",
            "address": {"street": "2 Oak St", "city": "Singapore", "country": "SG"},
        },
        "payment_terms": {"payment_due_date": "2027-01-08"},
        "tax_totals": {
            "tax_categories": [
                {
                    "category": "S",
                    "rate": 0.09,
                    "taxable_amount": "1000.00",
                    "tax_amount": "90.00",
                }
            ],
            "total_tax_amount": "90.00",
        },
        "monetary_totals": {
            "line_extension_amount": "1000.00",
            "tax_exclusive_amount": "1000.00",
            "tax_inclusive_amount": "1090.00",
            "payable_amount": "1090.00",
            "prepaid_amount": "0.00",
        },
        "lines": [
            {
                "line_id": "1",
                "description": "P129 boundary item",
                "quantity": "1",
                "unit_code": "EA",
                "unit_price": "1000.00",
                "line_extension_amount": "1000.00",
                "tax_amount": "90.00",
                "tax_rate": "0.09",
                "tax_category": "S",
            }
        ],
    }


def _minimal_credit_note_mapped_data() -> dict:
    """The p34 credit-note shape (P119-aligned profile slot)."""
    data = _minimal_invoice_mapped_data()
    data.update(
        {
            "document_id": "CN-P129-001",
            "document_type": "CREDIT_NOTE",
            "billing_reference": {"id": "INV-P129-001", "issue_date": "2026-12-01"},
        }
    )
    return data


def _element_text(root, local_name: str) -> str:
    """The element-level lookup: the FIRST cbc:<local_name> child's text."""
    matches = root.findall(f"{{{NS_CBC}}}{local_name}")
    assert matches, f"no cbc:{local_name} element in the generated document"
    return matches[0].text or ""


class TestPeppolProfileSingleSourcingP129:
    """H-01's code half: ONE shared constant, honoured everywhere."""

    def test_the_shared_profiles_module_exists(self) -> None:
        """The single source of truth: apps/peppol/peppol_profiles.py.

        RED at the P128 tree: the module does not exist — the pair was
        duplicated across the generator and the mapper (the audit's
        "two places that disagree" posture).
        """
        from apps.peppol import peppol_profiles  # noqa: F401 — the import IS the gate

        assert peppol_profiles.PROFILE_ID == CANONICAL_PROFILE_ID
        assert peppol_profiles.CUSTOMIZATION_ID == CANONICAL_CUSTOMIZATION_ID

    def test_the_generator_profile_id_is_single_sourced(self) -> None:
        """The generator's pin IS the shared module's constant (identity,
        not equality — the two-site duplication must be structurally
        gone)."""
        from apps.peppol import peppol_profiles

        assert XMLGeneratorService.PROFILE_ID is peppol_profiles.PROFILE_ID

    def test_the_mapper_constants_are_single_sourced(self) -> None:
        """The mapper's pins ARE the shared module's constants."""
        from apps.peppol import peppol_profiles

        assert XMLMappingService.PROFILE_ID is peppol_profiles.PROFILE_ID
        assert XMLMappingService.CUSTOMIZATION_ID is peppol_profiles.CUSTOMIZATION_ID

    def test_the_services_agree_with_the_shared_module(self) -> None:
        """The audit's own equality, now one step stronger: both services
        and the shared module carry the SAME canonical pair."""
        from apps.peppol import peppol_profiles

        assert XMLGeneratorService.PROFILE_ID == XMLMappingService.PROFILE_ID
        assert peppol_profiles.CUSTOMIZATION_ID == XMLMappingService.CUSTOMIZATION_ID

    def test_the_generator_emits_the_canonical_pair_on_invoices(self) -> None:
        """The audit's prescribed XML-ELEMENT equality gate — parsing, not
        substring containment. The emitted cbc:ProfileID text IS the
        canonical ProfileID and the emitted cbc:CustomizationID text IS
        the @sg-1 customization."""
        service = XMLGeneratorService()
        xml_string = service.generate_invoice_xml(_minimal_invoice_mapped_data())
        root = etree.fromstring(xml_string.encode("utf-8"))
        assert root.tag == f"{{{NS_UBL}}}Invoice"
        assert _element_text(root, "ProfileID") == CANONICAL_PROFILE_ID, (
            "the emitted cbc:ProfileID element must be the canonical "
            "urn:peppol:bis:billing (IRAS e-Tax guide + IMDA TX2 annex)"
        )
        assert _element_text(root, "CustomizationID") == CANONICAL_CUSTOMIZATION_ID, (
            "the emitted cbc:CustomizationID element must be the @sg-1 "
            "PINT customization"
        )

    def test_the_generator_emits_the_canonical_pair_on_credit_notes(self) -> None:
        """The same element-level gate on the CreditNote leg (the p34
        surface)."""
        service = XMLGeneratorService()
        xml_string = service.generate_credit_note_xml(
            _minimal_credit_note_mapped_data()
        )
        root = etree.fromstring(xml_string.encode("utf-8"))
        assert root.tag == f"{{{NS_CN}}}CreditNote"
        assert _element_text(root, "ProfileID") == CANONICAL_PROFILE_ID
        assert _element_text(root, "CustomizationID") == CANONICAL_CUSTOMIZATION_ID

    def test_every_peppol_fixture_profile_slot_is_canonical(self) -> None:
        """The audit's internal inconsistency, swept: every checked-in
        peppol fixture that feeds a ``profile_id`` slot carries the
        canonical ProfileID value — NOT the CustomizationID value the
        pre-P129 fixtures repeated there.

        RED at the P128 tree: 12+ fixtures carry the @sg-1 customization
        value in the profile_id slot.
        """
        offenders = []
        for path in sorted(PEPPOL_TESTS.glob("*.py")):
            text = path.read_text()
            needle = '"profile_id": "urn:peppol:pint:billing-1@sg-1"'
            if needle in text:
                offenders.append(path.name)
        assert not offenders, (
            "fixtures feeding the CustomizationID value in the profile_id "
            f"slot (the audit's internal inconsistency): {offenders}"
        )
