"""P95 — the PINT-SG identity repair (audit A03 + A19).

The 2026-12-05 independent audit (finding A03, High) verified that the
generated Peppol XML is not specification-conformant:

* ``profile_id`` is set to ``urn:peppol:pint:billing-1@sg-1`` —
  identical to ``customization_id`` — while PINT-SG requires
  ``ProfileID = urn:peppol:bis:billing``;
* ``TAX_CATEGORY_MAP`` emits the generic codes ``S/Z/E/O/K`` — the
  Singapore list (PINT-SG GST-cat, docs.peppol.eu/poac/sg) is ``SR,
  SRCA-S, SRCA-C, SROVR, SROVR-RS, SROVR-LVG, SRRC, SRLVG, ZR, ES33,
  ESN33, DS, OS, NA, NG`` — and ``RS → "K"`` is the EU
  intra-community-supply category, wrong for Singapore reverse charge
  (``SRRC``);
* ``float(tax_code.rate)`` (L262) contradicts the project's no-floats
  rule (A19).

This module pins the repaired identity: the ProfileID/customization
pair, the Singapore category for every seeded code, the fail-closed
unknown-code path, and the Decimal rate.
"""

from datetime import date
from decimal import Decimal
from uuid import uuid4 as _uuid4

import pytest

from apps.core.models import InvoiceLine, TaxCode
from apps.peppol.services.xml_mapping_service import XMLMappingService
from tests.conftest import create_test_contact, create_test_invoice


@pytest.fixture
def pint_fixture(test_organisation, test_accounts, test_fiscal_period):
    """One invoice per seeded tax-code class, shareable via lines."""
    return {"org": test_organisation, "accounts": test_accounts}


def _tax_code(org, code, **kwargs):
    defaults = {
        "org": org,
        "code": code,
        "name": code,
        "description": code,
        "rate": Decimal("0.09"),
        "is_gst_charged": True,
        "is_input": False,
        "is_output": True,
        "is_claimable": True,
        "is_active": True,
        "effective_from": date(2024, 1, 1),
    }
    defaults.update(kwargs)
    return TaxCode.objects.create(**defaults)


@pytest.mark.django_db
def test_profile_id_is_the_pint_sg_profile(pint_fixture):
    """RED for A03: ProfileID must be ``urn:peppol:bis:billing`` (the
    PINT profile) — the customization carries the SG variant."""
    org = pint_fixture["org"]
    contact = create_test_contact(org)
    invoice = create_test_invoice(
        org, contact, document_number=f"INV-P95-{_uuid4().hex[:6].upper()}"
    )
    mapped = XMLMappingService.map_invoice_to_ubl(invoice)
    assert mapped["profile_id"] == "urn:peppol:bis:billing", (
        f"PINT-SG requires ProfileID = urn:peppol:bis:billing — got "
        f"{mapped['profile_id']!r} (audit A03: the value was identical "
        f"to customization_id, which is the P95 RED shape)"
    )
    assert mapped["customization_id"] == "urn:peppol:pint:billing-1@sg-1", (
        "the customization stays the PINT-SG SG-1 variant"
    )


class TestSingaporeTaxCategories:
    """RED for A03: every seeded code maps to its Singapore PINT-SG
    category (never the generic S/Z/E/O/K — and RS is SRRC, not the EU
    intra-community K)."""

    @pytest.mark.parametrize("code,expected", [
        ("SR", "SR"),        # standard-rated supply
        ("ZR", "ZR"),        # zero-rated supply
        ("ES", "ESN33"),     # exempt supply (non-reg-33)
        ("OS", "OS"),        # out-of-scope
        ("TX", "SR"),        # taxable purchase (standard-rated local)
        ("TX-E", "SR"),      # taxable purchase, input denied (still SR)
        ("BL", "SR"),        # blocked input tax (Reg 26/27 — the charge
                             # is standard-rated; the denial is a claim
                             # matter, not a supply category)
        ("ZP", "ZR"),        # zero-rated purchase
        ("RS", "SRRC"),      # reverse charge (NOT the EU "K")
    ])
    @pytest.mark.django_db
    def test_seeded_code_maps_to_singapore_category(
        self, pint_fixture, code, expected
    ):
        tc = _tax_code(pint_fixture["org"], code)
        assert XMLMappingService._get_tax_category(tc) == expected, (
            f"{code} must map to the Singapore PINT-SG category "
            f"{expected} — got "
            f"{XMLMappingService._get_tax_category(tc)!r}"
        )

    @pytest.mark.django_db
    def test_no_tax_code_is_the_singapore_out_of_scope(self, pint_fixture):
        """A line without a tax code maps to OS (the Singapore code,
        not the generic O)."""
        assert XMLMappingService._get_tax_category(None) == "OS"

    @pytest.mark.django_db
    def test_unknown_code_fails_closed(self, pint_fixture):
        """An unmapped code raises — never silently emits a category it
        does not know (the old default 'O' guessed; the fail-closed
        doctrine rejects)."""
        tc = _tax_code(pint_fixture["org"], "XX-UNKNOWN")
        with pytest.raises(ValueError, match="XX-UNKNOWN"):
            XMLMappingService._get_tax_category(tc)


@pytest.mark.django_db
def test_tax_totals_carry_decimal_rates(pint_fixture):
    """RED for A19: the tax-total rate must be a Decimal — never a
    float (the project's no-floats rule; bandit-safe)."""
    org = pint_fixture["org"]
    contact = create_test_contact(org)
    invoice = create_test_invoice(
        org, contact, document_number=f"INV-P95-{_uuid4().hex[:6].upper()}"
    )
    sr = _tax_code(org, "SR")
    InvoiceLine.objects.create(
        org=org,
        document=invoice,
        line_number=1,
        description="std",
        account=pint_fixture["accounts"]["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=sr,
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )
    totals = XMLMappingService._calculate_tax_totals(invoice)
    for category in totals["tax_categories"]:
        assert isinstance(category["rate"], Decimal), (
            f"tax-category rate must be Decimal — got "
            f"{type(category['rate']).__name__} (audit A19)"
        )
