"""P255 — the coverage property-call regression pin + the P249 typing
tail's gate (docs/REMEDIATION_PLAN_2026-12-19_P255.md).

The z-mirror's P254 refresh (the owner's `7a1223e2`) exposed the
genuine runtime bug my P249 wave shipped: ``coverage_position``
called ``is_configured`` — a ``@property`` — WITH PARENS, raising
``TypeError: 'bool' object is not callable`` for every org holding a
Peppol settings row (the coverage read broke for exactly the
configured orgs the ledger serves). The owner's fix (the parens
removed) is validated live; this module pins the regression the
codebase lacked:

- a1: the CONFIGURED org through the REAL ``coverage_position`` —
  no TypeError, the honest ``ap_configured=True`` (the row that
  would have been RED at ``fcc551e7`` — P249's own defect).
- a2 (control): the no-settings org still reads ``ap_configured=False``
  (the P249 r6 row's own posture, pinned here beside it).
- a3 (source discipline): the paren-call bug class can't return —
  no ``.is_configured()`` call site anywhere in apps/.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from apps.peppol.models import OrganisationPeppolSettings

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

AP_KIT = {
    "is_active": True,
    "access_point_provider": "storecove",
    "access_point_api_url": "https://api.storecove.example/v1",
    "access_point_api_key": "p255-sealed-at-save-not-read-here",
    "access_point_legal_entity_id": "12345678",
}


def _configured_org(org: Organisation) -> Organisation:
    """An org holding a TRUTHY Peppol settings row — the exact shape
    the parens bug broke (the property reads the sealed key as
    present; the fixture never asserts on the sealed value)."""
    settings_row, _ = OrganisationPeppolSettings.objects.get_or_create(
        org=org
    )
    for field, value in AP_KIT.items():
        setattr(settings_row, field, value)
    settings_row.save()  # the P97 seal at write (the fixture's own path)
    settings_row.refresh_from_db()
    return org



def _make_return(org: Organisation) -> Any:
    """The P249 module's own _make_return shape (the empty F5 row —
    the position read needs only the return's identity + dates)."""
    from datetime import date as _date

    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=_date(2026, 1, 1),
        period_end=_date(2026, 3, 31),
        filing_due_date=_date(2026, 4, 30),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
    )

def test_a1_the_configured_org_reads_the_position(
    test_organisation: Any,
) -> None:
    from apps.peppol.services.coverage_service import coverage_position

    org = _configured_org(test_organisation)
    # THE regression row: a configured settings row through the real
    # read — at fcc551e7 this raised TypeError ('bool' object is not
    # callable) BEFORE any position came back
    position = coverage_position(org, _make_return(org))
    assert position["activation"]["ap_configured"] is True, (
        "the configured org's coverage read must return the honest "
        "ap_configured=True — the P249 parens bug broke this read "
        "for every configured org (the z-mirror's genuine find)"
    )


def test_a2_the_no_settings_org_reads_false(
    test_organisation: Any,
) -> None:
    from apps.peppol.services.coverage_service import coverage_position

    # the control: no settings row → the P249 r6 posture unchanged
    assert not OrganisationPeppolSettings.objects.exists()
    position = coverage_position(test_organisation, _make_return(test_organisation))
    assert position["activation"]["ap_configured"] is False


def test_a3_no_paren_call_sites_remain() -> None:
    """The source-discipline row: the bug class can't return — no
    ``.is_configured()`` paren call anywhere in apps/ (the property
    is accessed, never called)."""
    apps_root = Path(__file__).resolve().parents[2] / "apps"
    offenders: list[str] = []
    for py in apps_root.rglob("*.py"):
        text = py.read_text(encoding="utf-8")
        if ".is_configured()" in text:
            offenders.append(str(py))
    assert offenders == [], (
        f"paren-call sites found on the is_configured @property: "
        f"{offenders} — the property is accessed, never called "
        "(the P249 bug class)"
    )
