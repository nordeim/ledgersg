"""P95 — the F5 base-currency truth (audit A01 + A02's F5 side).

The 2026-12-05 independent audit (finding A01, High) verified that
``get_f5_box_amounts`` sums ``dl.line_amount`` / ``dl.gst_amount`` —
DOCUMENT-currency columns — while the SGD reporting columns
(``base_line_amount`` / ``base_gst_amount``, stamped at approval by
``journal_service.py:546-563``) exist, are populated, and are never read
by the F5 path. IRAS requires the return in SGD; the SQL function
``gst.compute_f5_return`` already reads the base columns — the Python
path must agree (one implementation basis, one truth).

A02's F5 side (the reverse-charge contract): an RS-coded purchase
feeds Boxes 5/7/14 today but contributes nothing to Box 6 (RC output
tax) and its value never enters Box 1 — IRAS states the Box 14 value
must also be included in Box 1 ("Completing GST Returns"); reverse
charge output tax is accounted in Box 6.
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import InvoiceDocument, InvoiceLine, TaxCode
from apps.gst.services import GSTCalculationService
from tests.conftest import create_test_contact


@pytest.fixture
def fx_fixture(test_organisation, test_accounts, test_fiscal_period):
    """A USD sales invoice at a non-1.0 rate + an RS purchase, both with
    the SGD base columns stamped (the approval path's own shape)."""
    org = test_organisation

    sr = TaxCode.objects.create(
        org=org,
        code=f"SR{uuid.uuid4().hex[:4]}",
        name="SR",
        description="Standard rated",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=False,
        is_output=True,
        is_claimable=True,
        is_active=True,
        effective_from=date(2024, 1, 1),
        f5_supply_box=1,
        f5_tax_box=6,
    )
    rs = TaxCode.objects.create(
        org=org,
        code=f"RS{uuid.uuid4().hex[:4]}",
        name="RS",
        description="Reverse charge",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=True,
        is_reverse_charge=True,
        is_active=True,
        effective_from=date(2024, 1, 1),
        f5_purchase_box=5,
        f5_tax_box=7,
    )

    contact = create_test_contact(org)

    # A USD sales invoice: 1,000.00 USD at 1.350000 → 1,350.00 SGD
    # (the base_* columns are the approval path's own stamps).
    usd_doc = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"INV-FX-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 3, 10),
        due_date=date(2024, 4, 10),
        status="APPROVED",
        currency="USD",
        exchange_rate=Decimal("1.350000"),
        base_subtotal=Decimal("1350.00"),
        base_total_gst=Decimal("121.50"),
        base_total_amount=Decimal("1471.50"),
    )
    InvoiceLine.objects.create(
        org=org,
        document=usd_doc,
        line_number=1,
        description="USD consulting",
        account=test_accounts["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("1000.00"),
        tax_code=sr,
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("1000.00"),
        gst_amount=Decimal("90.00"),
        total_amount=Decimal("1090.00"),
        base_line_amount=Decimal("1350.00"),
        base_gst_amount=Decimal("121.50"),
        base_total_amount=Decimal("1471.50"),
    )

    # An RS purchase: 400.00 SGD net + 36.00 SGD RC GST (SGD document —
    # base columns equal the line columns).
    rs_doc = InvoiceDocument.objects.create(
        org=org,
        document_type="PURCHASE_INVOICE",
        contact=contact,
        document_number=f"PUR-RC-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 3, 12),
        due_date=date(2024, 4, 12),
        status="APPROVED",
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        base_subtotal=Decimal("400.00"),
        base_total_gst=Decimal("36.00"),
        base_total_amount=Decimal("436.00"),
    )
    InvoiceLine.objects.create(
        org=org,
        document=rs_doc,
        line_number=1,
        description="overseas service (reverse charge)",
        account=test_accounts["5000"],
        quantity=Decimal("1"),
        unit_price=Decimal("400.00"),
        tax_code=rs,
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("400.00"),
        gst_amount=Decimal("36.00"),
        total_amount=Decimal("436.00"),
        base_line_amount=Decimal("400.00"),
        base_gst_amount=Decimal("36.00"),
        base_total_amount=Decimal("436.00"),
    )

    return {"sr": sr, "rs": rs, "usd_doc": usd_doc, "rs_doc": rs_doc}


@pytest.mark.django_db
def test_f5_boxes_are_sgd_base_amounts(test_organisation, fx_fixture):
    """RED for A01: a USD document's boxes must be its SGD base amounts —
    never the document-currency figures (IRAS: the return is in SGD)."""
    boxes = GSTCalculationService.get_f5_box_amounts(
        org_id=test_organisation.id,
        period_start="2024-03-01",
        period_end="2024-03-31",
    )
    # Box 1 = the SGD bases: the USD invoice's 1,350.00 + the fixture's
    # RS purchase's 400.00 (A02: the Box 14 value is included in Box 1)
    # = 1,750.00 (the document-currency figures 1,000 + 400 = 1,400.00
    # are the RED expectation — the audit's mixed-currency box).
    assert boxes["box1"] == "1750.00", (
        f"Box 1 must aggregate the SGD base_line_amount "
        f"(1,350.00 + 400.00 = 1,750.00), not the document-currency "
        f"line_amount (1,400.00) — got {boxes['box1']} (audit A01)"
    )
    # Box 6 = the SGD base GST: the USD invoice's 121.50 + the RC
    # output tax 36.00 (A02) = 157.50 (not the USD 90.00)
    assert boxes["box6"] == "157.50", (
        f"Box 6 must aggregate the SGD base_gst_amount (121.50) plus the "
        f"RC output tax (36.00), not the document-currency gst_amount "
        f"(90.00) — got {boxes['box6']}"
    )
    # P183 premise flip (ADR-P183): Box 13 itself is now the P&L basis
    # (the GL journal read — these ORM fixtures post no journals, so the
    # GL figure is 0); the document-sum rides the disclosed
    # reconciliation key — THIS module's FX truth (the SGD base of the
    # supplies). The P106/M-01 correction carries over verbatim on the
    # document basis: the RC purchase's 400.00 never feeds it.
    assert boxes["box13_document_basis"] == "1350.00", (
        f"the document-sum Box 13 must be the SGD base of the SUPPLIES "
        f"only — the RC purchase is not revenue (audit 1's M-01) — "
        f"got {boxes['box13_document_basis']}"
    )
    assert boxes["box13"] == "0.00", (
        f"the GL basis is 0 for an unposted fixture — got {boxes['box13']}"
    )


@pytest.mark.django_db
def test_reverse_charge_purchase_feeds_boxes_1_5_6_7_14(test_organisation, fx_fixture):
    """RED for A02 (F5 side): the RC purchase's net value enters Box 1
    and Box 14, its GST enters Box 6 (RC output tax) and Box 7 (the
    entitled claim) — IRAS: the Box 14 value is included in Box 1."""
    boxes = GSTCalculationService.get_f5_box_amounts(
        org_id=test_organisation.id,
        period_start="2024-03-01",
        period_end="2024-03-31",
    )
    assert boxes["box14"] == "400.00", "the RC value must reach Box 14"
    assert boxes["box5"] == "400.00", "the RC purchase must reach Box 5"
    # A01's USD invoice also feeds Box 1: 1,350.00 + 400.00 = 1,750.00
    assert boxes["box1"] == "1750.00", (
        f"Box 1 must include the RC value (IRAS: Box 14 ⊂ Box 1) — "
        f"expected 1750.00 (1,350.00 USD invoice base + 400.00 RC), "
        f"got {boxes['box1']}"
    )
    # Box 6: the USD invoice's 121.50 + the RC output tax 36.00
    assert boxes["box6"] == "157.50", (
        f"Box 6 must include the RC output tax (36.00) — expected 157.50, got {boxes['box6']}"
    )
    # Box 7: the entitled RC claim 36.00
    assert boxes["box7"] == "36.00", f"Box 7 must carry the entitled RC claim — got {boxes['box7']}"
    # Box 8 = 157.50 - 36.00
    assert boxes["box8"] == "121.50"
