"""P227 / Leg A — the tax-code message-remedy gate (V9, this
session's own find): the refusal messages must point at remedies
the API actually offers.

The finding (confirmed at source): the P226 statutory-refusal
message says IRAS rates and F5 box mappings "change by new
effective-dated rows" — but the duplicate-code guard
(``tax_code_service.py``) refuses a second row for the same (org,
code) pair, so no new effective-dated band can ever be created for
a code the org already owns. The system-row refusal says "create an
organisation-specific tax code to shadow it (same code…)" — but the
reserved-code guard refuses EVERY system code string. Both messages
advertise dead ends; an operator with a wrong-rate custom code has
no self-service remedy the text points at.

The fix (P5): honest texts — the statutory family's immutability
names the REAL remedy (escalate through the catalogue process /
operator support; the editable family is name/description/
is_active), never the blocked paths. No behavior change: the guards
and the typed codes stay byte-identical.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import Organisation, TaxCode

pytestmark = pytest.mark.django_db


def _org_code(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org, code=f"SR{uuid.uuid4().hex[:4].upper()}",
        name="SR", description="standard rated",
        rate=Decimal("0.0900"), is_gst_charged=True, is_input=False,
        is_output=True, is_claimable=True, is_active=True,
        effective_from=date(2024, 1, 1), f5_supply_box=1, f5_tax_box=6,
    )


class TestTaxCodeMessageRemediesP227:
    """V9: the refusal texts carry live remedies only."""

    def test_the_statutory_refusal_does_not_advertise_the_blocked_band(
        self, test_organisation: Organisation
    ) -> None:
        """The write-once refusal names the honest remedy — never the
        'new effective-dated rows' path the duplicate-code guard
        blocks for an org-owned code."""
        from apps.gst.services.tax_code_service import TaxCodeService

        code = _org_code(test_organisation)
        with pytest.raises(Exception) as raised:
            TaxCodeService.update_tax_code(
                test_organisation.id, code.id, rate=Decimal("0.0500")
            )
        message = str(raised.value)
        assert "statutory" in message.lower()
        assert "effective-dated" not in message, (
            "the refusal must not advertise the new-effective-dated-"
            "row path — the duplicate-code guard blocks a second band "
            "for the same (org, code) pair (V9: the message's remedy "
            "is a dead end)"
        )

    def test_the_system_row_refusal_does_not_advertise_the_blocked_shadow(
        self, test_organisation: Organisation
    ) -> None:
        """The system-row refusal no longer suggests shadowing a
        reserved code string the create path refuses."""
        from apps.gst.services.tax_code_service import TaxCodeService

        system_row = TaxCode.objects.filter(
            org_id__isnull=True, code="SR"
        ).first()
        if system_row is None:
            pytest.skip("the SR system row is not seeded on this DB")
        with pytest.raises(Exception) as raised:
            TaxCodeService.update_tax_code(
                test_organisation.id, system_row.id, name="renamed"
            )
        message = str(raised.value)
        assert "shadow" not in message.lower(), (
            "the refusal must not advertise the shadow-code path — "
            "the reserved-code guard refuses every system code string "
            "(V9: the message's remedy is a dead end)"
        )

    def test_the_editable_family_is_still_named(
        self, test_organisation: Organisation
    ) -> None:
        """The refusal text keeps naming the family that IS editable
        (name/description/is_active) — the live remedy."""
        from apps.gst.services.tax_code_service import TaxCodeService

        code = _org_code(test_organisation)
        with pytest.raises(Exception) as raised:
            TaxCodeService.update_tax_code(
                test_organisation.id, code.id, rate=Decimal("0.0500")
            )
        message = str(raised.value).lower()
        assert "name" in message and "description" in message, (
            "the honest remedy — the editable family — stays named"
        )
