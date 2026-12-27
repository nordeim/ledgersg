"""P99/A11 — the F5 Boxes 16–21 batch.

The independent audit's A11 ("F5 coverage gaps and form drift"): the
current IRAS F5 return carries boxes 1–21 — 16/17 cover imported
low-value goods (LVG) supplied as a redeliverer / electronic-marketplace
operator (16) or by the filer's own supply (17); 18 re-states the net GST
per Box 8; 19 carries the deferred import GST payable; 20 equals
Box 18 + Box 19 (the total tax to be paid to / claimed from IRAS); 21
carries the total value of goods imported under the scheme. The
pre-P99 codebase modelled 15 boxes at every layer (DDL, model,
serializer, the SQL function, the web panel) and had no whole-dollar
filing presentation (IRAS filing practice: non-tax value boxes are filed
in whole dollars — cents dropped, not rounded).

The contract this file pins (RED first, then GREEN):

- the six columns + the two derived-box CHECKs exist on gst.return;
- ``generate_f5`` WRITES box18 (== box8) and box20 (== box18 + box19);
- the SQL function ``gst.compute_f5_return`` writes box18 = box8;
- the CHECKs bite on a COMPUTED row (box18 != box8 → IntegrityError);
- the four manual boxes (16/17/19/21) file with override evidence and the
  derived boxes follow the filed figures;
- box18/box20 are never filer-settable (the allow-list);
- the detail payload carries all 21 boxes + the ``filing_amounts``
  whole-dollar presentation (value boxes drop cents toward zero; tax
  boxes keep exact figures).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import IntegrityError, connection
from django.db.utils import DataError

from apps.core.models import GSTReturn, InvoiceDocument, InvoiceLine, Organisation, TaxCode
from apps.gst.serializers import GSTReturnDetailSerializer
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError as LedgerSGValidationError
from tests.conftest import create_test_contact

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _tax_code(org, **kwargs):
    code = kwargs.pop("code")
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


@pytest.fixture
def f5_fixture(test_organisation, test_accounts):
    """A standard-rated sales document (100 + 9 GST) + a claimable
    purchase (200 + 18 GST) — the minimal book that makes box8 nonzero
    and the derived boxes observable."""
    org = test_organisation
    sr = _tax_code(org, code=f"SR{org.id.hex[:4]}", f5_supply_box=1, f5_tax_box=6)
    tx = _tax_code(
        org,
        code=f"TX{org.id.hex[:4]}",
        is_input=True,
        is_output=False,
        f5_purchase_box=5,
        f5_tax_box=7,
    )
    contact = create_test_contact(org)

    sales = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number="INV-P99-001",
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
    )
    InvoiceLine.objects.create(
        org=org,
        document=sales,
        line_number=1,
        description="line",
        account=test_accounts["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=sr,
        tax_rate=sr.rate,
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )

    purchase = InvoiceDocument.objects.create(
        org=org,
        document_type="PURCHASE_INVOICE",
        contact=contact,
        document_number="PUR-P99-001",
        issue_date=date(2024, 1, 12),
        due_date=date(2024, 2, 12),
        status="APPROVED",
    )
    InvoiceLine.objects.create(
        org=org,
        document=purchase,
        line_number=1,
        description="line",
        account=test_accounts["5000"],
        quantity=Decimal("1"),
        unit_price=Decimal("200.00"),
        tax_code=tx,
        tax_rate=tx.rate,
        line_amount=Decimal("200.00"),
        gst_amount=Decimal("18.00"),
        total_amount=Decimal("218.00"),
    )
    return {"sr": sr, "tx": tx}


@pytest.fixture
def gst_return_period(test_organisation):
    return GSTReturn.objects.create(
        org_id=test_organisation.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


# ─── 1. the schema shape ────────────────────────────────────────────


def test_the_six_box_columns_exist() -> None:
    """RED for A11: gst.return must carry box16–box21 as typed columns."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'gst' AND table_name = 'return'
              AND column_name IN (
                'box16_lvg_marketplace', 'box17_lvg_own_supply',
                'box18_net_gst_copy', 'box19_deferred_import_gst',
                'box20_total_tax', 'box21_imports_under_scheme'
              )
            """
        )
        found = dict(cursor.fetchall())
    assert len(found) == 6, f"expected 6 new box columns, found {sorted(found)}"
    assert set(found.values()) == {"numeric"}


def test_the_derived_box_check_constraints_exist() -> None:
    """RED for A11: the derived-box identities must be DB-enforced like
    chk_box4_total / chk_box8_net (status-gated — DRAFT rows are exempt)."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT conname FROM pg_constraint
            WHERE conrelid = 'gst.return'::regclass AND contype = 'c'
              AND conname IN ('chk_box18_net', 'chk_box20_total')
            """
        )
        names = {row[0] for row in cursor.fetchall()}
    assert names == {"chk_box18_net", "chk_box20_total"}


# ─── 2. the compute contract ──────────────────────────────────────


def test_generate_f5_writes_the_derived_boxes(test_organisation, f5_fixture, gst_return_period):
    """RED for A11: generate_f5 must WRITE box18 (= box8) and box20
    (= box18 + box19) — leaving them at the column default (0) violates
    the CHECK at status COMPUTED and understates the filing form."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    persisted = GSTReturn.objects.get(id=gst_return_period.id)

    # book truth: box6 9.00 - box7 18.00 = -9.00
    assert persisted.box8_net_gst == Decimal("-9.00")
    # P111 in-step: the IGDS gate — Boxes 18-21 are the IGDS section of
    # the F5; the default (non-IGDS) org leaves them at their zero
    # defaults (the fifteen-box general-filer shape). The IGDS branch:
    # an igds_approved org derives the pair.
    assert persisted.box18_net_gst_copy == Decimal("0")
    assert persisted.box19_deferred_import_gst == Decimal("0")
    assert persisted.box20_total_tax == Decimal("0")

    # the IGDS branch: approve the org for the scheme and recompute —
    # the derived pair lands (18 = box8; 20 = 18 + 19)
    from apps.core.models import Organisation as _Org

    # P221 in-step: the flip carries its evidence (chk_igds_evidence)
    _Org.objects.filter(id=test_organisation.id).update(
        igds_approved=True,
        igds_approval_reference="IGDS-P99-0001",
        igds_approval_date=date(2026, 1, 1),
    )
    GSTReturnService.generate_f5(
        org_id=test_organisation.id, return_id=gst_return_period.id, force_recalculate=True
    )
    persisted = GSTReturn.objects.get(id=gst_return_period.id)
    assert persisted.box18_net_gst_copy == persisted.box8_net_gst
    assert persisted.box20_total_tax == (
        persisted.box18_net_gst_copy + persisted.box19_deferred_import_gst
    )


def test_the_sql_function_writes_box18(test_organisation, f5_fixture):
    """RED for A11: gst.compute_f5_return's INSERT must write the
    derived boxes — a 15-box INSERT violates the new CHECK at status
    'COMPUTED' for any book with a nonzero box8."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT gst.compute_f5_return(%s, %s, %s)",
            [str(test_organisation.id), "2024-02-01", "2024-02-29"],
        )
        return_id = cursor.fetchone()[0]
    row = GSTReturn.objects.get(id=return_id)
    assert row.box18_net_gst_copy == row.box8_net_gst
    assert row.box20_total_tax == (row.box18_net_gst_copy + row.box19_deferred_import_gst)


def test_the_derived_box_check_bites(test_organisation, f5_fixture, gst_return_period):
    """RED for A11: the DB CHECK must refuse box18 != box8 on a COMPUTED
    row (the same discipline chk_box8_net applies)."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    with pytest.raises((IntegrityError, DataError)), connection.cursor() as cursor:
        cursor.execute(
            "UPDATE gst.return SET box18_net_gst_copy = box18_net_gst_copy + 1 WHERE id = %s",
            [str(gst_return_period.id)],
        )


# ─── 3. the filing path — the manual boxes with evidence ───────────


def test_filing_with_manual_boxes_and_the_derived_follow(
    test_user, test_organisation, f5_fixture, gst_return_period
):
    """RED for A11: boxes 16/17/19/21 file with override evidence; the
    derived box20 follows the FILED figures (box18 + box19) exactly as
    box4/box8 already follow theirs.
    P108: the review gate — the manual-box capture passes the human
    review transition first (the in-step pin update; the pre-P108 pin
    filed straight from COMPUTED).
    P206 (R1-F-01 / R4-R8-M1): the box19/box21 capture is now the
    IGDS-APPROVED filer's own section — the org flips to the approved
    posture first (IRAS: Boxes 18-21 are the IGDS section; the
    non-IGDS refusal is its own row below)."""
    # P221 in-step: the flip carries its evidence (chk_igds_evidence)
    Organisation.objects.filter(id=test_organisation.id).update(
        igds_approved=True,
        igds_approval_reference="IGDS-P99-0002",
        igds_approval_date=date(2026, 1, 1),
    )
    test_organisation.refresh_from_db()
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    # P319/A: the manual-box capture rides the REVIEW seam now (the
    # store-overrides-pre-review leg — the reviewer certifies the
    # figures that file); the file call is the plain filing of the
    # figures the reviewer saw.
    GSTReturnService.review_return(
        org_id=test_organisation.id,
        return_id=gst_return_period.id,
        reviewed_by_id=test_user.id,
        boxes={
            "box16_lvg_marketplace": Decimal("1000.00"),
            "box17_lvg_own_supply": Decimal("500.00"),
            "box19_deferred_import_gst": Decimal("80.00"),
            "box21_imports_under_scheme": Decimal("4000.00"),
        },
        override_reason="LVG OVR + deferred import GST under MES (A11 capture)",
    )
    filed = GSTReturnService.file_return(
        org_id=test_organisation.id,
        return_id=gst_return_period.id,
        filed_by_id=test_user.id,
        filing_reference="IRAS-ACK-99",
    )
    persisted = GSTReturn.objects.get(id=filed.id)

    assert persisted.status == "FILED"
    assert persisted.box16_lvg_marketplace == Decimal("1000.00")
    assert persisted.box17_lvg_own_supply == Decimal("500.00")
    assert persisted.box19_deferred_import_gst == Decimal("80.00")
    assert persisted.box21_imports_under_scheme == Decimal("4000.00")
    # the derived pair follows the filed figures
    assert persisted.box18_net_gst_copy == persisted.box8_net_gst
    assert persisted.box20_total_tax == (
        persisted.box18_net_gst_copy + persisted.box19_deferred_import_gst
    )
    # the evidence trail is in the notes (the P319 review-seam
    # trail's own shape)
    assert "REVIEWED FIGURES" in (persisted.notes or "")


# P235: the typed shape (the tests-tree mypy slice — the P206 row
# the post-pin sessions added unannotated)
def test_non_igds_box19_box21_filing_is_refused_p206(
    test_user: AppUser,
    test_organisation: Organisation,
    f5_fixture: dict[str, TaxCode],
    gst_return_period: GSTReturn,
) -> None:
    """P206 (audits 2026-12-13: R1-F-01 / R2-R9-L3 / R4-R8-M1): a
    NON-IGDS org's box19/box21 figures are the typed
    ``igds_section_requires_approval`` refusal — the pre-P206 shape
    filed the IGDS-only pair into the fifteen-box filer's immutable
    receipt (three audits' live proof). P319/A: the figures route
    through the REVIEW seam now — the refusal fires there (the
    reviewer's own write carries the same IGDS derivation gate)."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    with pytest.raises(LedgerSGValidationError) as raised:
        GSTReturnService.review_return(
            org_id=test_organisation.id,
            return_id=gst_return_period.id,
            reviewed_by_id=test_user.id,
            boxes={
                "box19_deferred_import_gst": Decimal("80.00"),
                "box21_imports_under_scheme": Decimal("4000.00"),
            },
            override_reason="the pre-P206 escape hatch's own shape",
        )
    assert raised.value.code == "igds_section_requires_approval"


def test_the_derived_boxes_are_never_filer_settable(
    test_user, test_organisation, f5_fixture, gst_return_period
):
    """RED for A11: box18/box20 are DERIVED (server-side, like box4/box8)
    — a filer-supplied value must be rejected by the allow-list."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    with pytest.raises(LedgerSGValidationError):
        GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=gst_return_period.id,
            filed_by_id=test_user.id,
            boxes={"box20_total_tax": Decimal("1.00")},
            override_reason="attempting to file a derived box directly",
        )


# ─── 4. the serializer — all 21 boxes + the filing presentation ────


def _detail_payload(gst_return_period):
    return GSTReturnDetailSerializer(gst_return_period).data


def test_the_detail_payload_carries_all_21_boxes(test_organisation, f5_fixture, gst_return_period):
    """RED for A11: the boxes dict must carry the six new keys beside
    the fifteen existing ones (ADDITIVE — no existing key changes)."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    boxes = _detail_payload(gst_return_period)["boxes"]
    expected = [
        "box1_std_rated_supplies",
        "box2_zero_rated_supplies",
        "box3_exempt_supplies",
        "box4_total_supplies",
        "box5_total_taxable_purchases",
        "box6_output_tax",
        "box7_input_tax_claimable",
        "box8_net_gst",
        "box9_imports_under_schemes",
        "box10_tourist_refund",
        "box11_bad_debt_relief",
        "box12_pre_reg_input_tax",
        "box13_total_revenue",
        "box14_reverse_charge_supplies",
        "box15_electronic_marketplace",
        "box16_lvg_marketplace",
        "box17_lvg_own_supply",
        "box18_net_gst_copy",
        "box19_deferred_import_gst",
        "box20_total_tax",
        "box21_imports_under_scheme",
        # P111: the IGDS applicability flag rides the boxes block LAST
        # (applicable / not_applicable — which form shape the filer holds)
        "igds_section",
    ]
    assert list(boxes.keys()) == expected


def test_the_filing_amounts_presentation(test_organisation, f5_fixture, gst_return_period):
    """RED for A11: filing_amounts — the whole-dollar filing presentation.
    IRAS filing practice (the F7-concession guidance): non-tax VALUE boxes
    (1, 2, 3, 5, 13, 14, 15, 16, 17, 21) are filed in whole dollars —
    cents dropped toward zero, never rounded up — while tax boxes keep
    their exact figures."""
    row = gst_return_period
    row.box1_std_rated_supplies = Decimal("1234.56")
    row.box5_total_taxable_purchases = Decimal("0.99")
    row.box6_output_tax = Decimal("9.00")
    row.box13_total_revenue = Decimal("-0.99")
    row.box17_lvg_own_supply = Decimal("150.75")
    row.save()  # DRAFT rows are CHECK-exempt — the identities do not apply

    payload = _detail_payload(row)
    filing = payload["filing_amounts"]

    # value boxes: whole dollars, cents dropped toward zero
    assert filing["box1_std_rated_supplies"] == "1234"
    assert filing["box5_total_taxable_purchases"] == "0"
    assert filing["box13_total_revenue"] == "0"
    assert filing["box17_lvg_own_supply"] == "150"
    # tax boxes: exact figures
    assert filing["box6_output_tax"] == "9.00"
    # the exact subledger figures stay in boxes
    assert payload["boxes"]["box1_std_rated_supplies"] == "1234.56"


def test_the_filing_amounts_covers_every_box(test_organisation, f5_fixture, gst_return_period):
    """RED for A11: every box key in `boxes` must appear in
    filing_amounts — a filer never meets an undisplayed box."""
    GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=gst_return_period.id)
    payload = _detail_payload(gst_return_period)
    # P111: the boxes block carries the igds_section applicability flag
    # (a presentation key, not a box) — the filing amounts cover the 21
    # BOX keys only.
    assert set(payload["filing_amounts"].keys()) == set(payload["boxes"].keys()) - {
        "igds_section"
    }
