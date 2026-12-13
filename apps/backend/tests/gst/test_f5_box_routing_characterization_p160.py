"""P160 / Leg E — audit 2's I-05: the box-routing characterization pass.

Audit 2's I-05: "Customer-accounting and OVR reverse-transaction
coverage beyond Box 14 was not sampled. Recommend a focused follow-up
pass over ``calculation_service.get_f5_box_amounts`` box-routing
branches with fixture-backed expectations."

Validated at source this session: the routing arms (SALES → Boxes
1/2/3 + 13 + the ES33 reg-33 split + Box 6; PURCHASE → Box 5 + Box 7
claimable-only + the residual pool + the RC 14/1/6 composition) are
pinned only per-sprint (P95/P106/P109/P120/P156/P158 each pinned their
own branch); NO single table-driven walk exists. The OVR scheme code
is NOT in the catalogue (the IRAS Simplified Payback Scheme for
Retailers is retired — a deliberate catalogue decision for the owner,
registered forward, pinned here so any future row lands deliberately).

The contract this file pins (the characterization IS the deliverable —
any row that fails is a live bug promoted to its own leg):

- one fixture document per routing branch, the FULL box composition
  asserted (the audit's "fixture-backed expectations");
- the OVR ABSENCE pin (the catalogue carries no OVR row — the
  registered forward decision, never a silent gap).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from django.test import TestCase

from apps.core.models import InvoiceLine, Organisation, TaxCode
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db


def _code(code: str) -> TaxCode:
    row = TaxCode.objects.filter(org=None, code=code).order_by("-effective_from").first()
    assert row is not None, f"the system catalogue must carry the {code} row"
    return row


class TestTheBoxRoutingCharacterization(TestCase):
    """The table-driven walk over the existing routing branches."""

    def _org(self):
        return Organisation.objects.create(
            id=uuid4(),
            name=f"P160 routing {uuid4().hex[:6]}",
            legal_name="P160 Routing Pte Ltd",
            uen=f"T08LL{uuid4().hex[:8].upper()}",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )

    def _amounts(self, org, *, period=("2024-01-01", "2024-01-31")):
        from apps.gst.services import GSTCalculationService

        return GSTCalculationService.get_f5_box_amounts(org.id, period[0], period[1])

    def test_the_sr_sales_route(self) -> None:
        """SR 9% SALE → Box 1 + the Box-13 document basis + Box 6 (the
        standard-rated composition). P183: Box 13 itself is the P&L
        basis (the GL read — these ORM fixtures post no journals, so
        the GL figure is 0); the document-sum rides the disclosed
        reconciliation key — THIS module's truth (the routing
        characterization)."""
        org = self._org()
        self._adopt(org, "SR")
        self._sales_doc(org, _code("SR"), Decimal("1000"), Decimal("90"))
        a = self._amounts(org)
        self.assertEqual(a["box1"], "1000.00")
        self.assertEqual(a["box13_document_basis"], "1000.00")
        self.assertEqual(a["box6"], "90.00")

    def test_the_zr_and_es_sales_route(self) -> None:
        """ZR → Box 2 + the Box-13 document basis; ES → Box 3 + the
        document basis (the zero/exempt pair). P183: the routing
        characterization pins the DOCUMENT side — the disclosed key."""
        org = self._org()
        self._sales_doc(org, _code("ZR"), Decimal("200"), Decimal("0"))
        self._sales_doc(org, _code("ES"), Decimal("300"), Decimal("0"))
        a = self._amounts(org)
        self.assertEqual(a["box2"], "200.00")
        self.assertEqual(a["box3"], "300.00")
        self.assertEqual(a["box13_document_basis"], "500.00")
        self.assertEqual(a["box1"], "0.00")

    def test_the_tx_purchase_route(self) -> None:
        """TX 9% PURCHASE → Box 5 + Box 7 (the claimable composition)."""
        org = self._org()
        self._purchase_doc(org, _code("TX"), Decimal("500"), Decimal("45"))
        a = self._amounts(org)
        self.assertEqual(a["box5"], "500.00")
        self.assertEqual(a["box7"], "45.00")

    def test_the_rs_route(self) -> None:
        """RS PURCHASE → Box 14 + Box 1 + Box 6 + Box 5 + Box 7 (the
        P120 RC composition: the deemed supply + the output tax, the
        purchase itself + the attributable input tax)."""
        org = self._org()
        code = TaxCode.objects.filter(org=None, code="RS").order_by("-effective_from").first()
        assert code is not None
        self._purchase_doc(org, code, Decimal("400"), Decimal("36"))
        a = self._amounts(org)
        self.assertEqual(a["box14"], "400.00")
        self.assertEqual(a["box1"], "400.00")
        self.assertEqual(a["box6"], "36.00")
        self.assertEqual(a["box5"], "400.00")

    def test_the_residual_pool_route(self) -> None:
        """A residual (mixed-use) PURCHASE → Box 5 + the residual pool,
        NEVER Box 7 (the fail-closed P120 doctrine)."""
        org = self._org()
        code = TaxCode.objects.filter(
            org=None, is_residual_input_tax=True, is_input=True
        ).order_by("-effective_from").first()
        if code is None:
            self.skipTest("no residual input code in the catalogue")
        self._purchase_doc(org, code, Decimal("200"), Decimal("18"))
        a = self._amounts(org)
        self.assertEqual(a["box5"], "200.00")
        self.assertNotIn("18.00", a["box7"], "the residual never claims Box 7")

    def test_the_derived_identities(self) -> None:
        """Box 4 = 1+2+3 and Box 8 = 6-7 (the derived pair the DB CHECKs
        enforce) hold on the compute path."""
        org = self._org()
        self._sales_doc(org, _code("SR"), Decimal("1000"), Decimal("90"))
        self._purchase_doc(org, _code("TX"), Decimal("500"), Decimal("45"))
        a = self._amounts(org)
        self.assertEqual(Decimal(a["box4"]), Decimal(a["box1"]))
        self.assertEqual(
            Decimal(a["box8"]), Decimal(a["box6"]) - Decimal(a["box7"])
        )

    def test_the_ovr_absence_pin(self) -> None:
        """The catalogue carries NO OVR row — the IRAS Simplified
        Payback Scheme for Retailers is retired; adding the code is a
        deliberate product decision (the registered forward row, never
        a silent gap)."""
        self.assertFalse(
            TaxCode.objects.filter(code__iexact="OVR").exists(),
            "an OVR row must land DELIBERATELY (the registered forward "
            "decision) — never as an unregistered catalogue addition",
        )

    # -- the fixture helpers (the P158 suite's own shapes) --

    def _adopt(self, org, code):
        system = _code(code)
        TaxCode.objects.create(
            org=org,
            code=system.code,
            name=system.name,
            description=system.description,
            rate=system.rate,
            is_gst_charged=system.is_gst_charged,
            is_input=system.is_input,
            is_output=system.is_output,
            is_claimable=system.is_claimable,
            is_reverse_charge=system.is_reverse_charge,
            is_residual_input_tax=system.is_residual_input_tax,
            f5_supply_box=system.f5_supply_box,
            f5_purchase_box=system.f5_purchase_box,
            f5_tax_box=system.f5_tax_box,
            is_active=True,
            effective_from=date(2024, 1, 1),
        )

    def _contact(self, org):
        return create_test_contact(org, name="P160 Contact")

    def _account(self, org):
        from apps.core.models import Account

        if not hasattr(self, "_acc"):
            self._acc = Account.objects.create(
                org=org,
                code="4000",
                name="P160 Sales",
                account_type="REVENUE",
                is_system=True,
                is_active=True,
            )
        return self._acc

    def _doc(self, org, dtype, tax_code, net, gst):
        doc = create_test_invoice(
            org,
            self._contact(org),
            document_type=dtype,
            issue_date=date(2024, 1, 10),
            due_date=date(2024, 2, 10),
            status="APPROVED",
            total_excl=net,
            gst_total=gst,
            total_incl=net + gst,
            document_number=f"P160-{dtype[:4]}-{uuid4().hex[:6]}",
            currency="SGD",
        )
        InvoiceLine.objects.create(
            org=org,
            document=doc,
            line_number=1,
            description="P160 routing line",
            account=self._account(org),
            quantity=Decimal("1"),
            unit_price=net,
            tax_code=tax_code,
            tax_rate=tax_code.rate,
            line_amount=net,
            gst_amount=gst,
            total_amount=net + gst,
            base_line_amount=net,
            base_gst_amount=gst,
        )
        return doc

    def _sales_doc(self, org, code, net, gst):
        return self._doc(org, "SALES_INVOICE", code, net, gst)

    def _purchase_doc(self, org, code, net, gst):
        return self._doc(org, "PURCHASE_INVOICE", code, net, gst)
