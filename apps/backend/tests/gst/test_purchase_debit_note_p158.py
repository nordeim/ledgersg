"""P158/Leg C — audit 1's L-08: the buyer-side debit-note netting (the
IRAS-confirmed semantics), across the two truths + the books + both
subledger surfaces.

L-08's own wording (re-validated at source this session): "Only
`*_CREDIT_NOTE` is sign −1; `PURCHASE_DEBIT_NOTE` adds to purchases,
whereas IRAS says deduct 'debit notes issued' (buyer-issued) from Box
5/7. Confirm the domain meaning of the type; document or invert."

**The domain confirmation (decisive)** — the IRAS "Invoicing Customers"
page (updated 2026-11-02, rendered and read this session): a debit note
"is a document that you issue to a supplier from whom credit is due"
and "must show the same details required for credit notes" — the
BUYER's PURCHASE_DEBIT_NOTE records credit due FROM the supplier (a
shortage, a return, a price dispute on top of an undisputed invoice
amount) and REDUCES purchases exactly like a credit note. The SELLER's
SALES_DEBIT_NOTE keeps the additive direction (it increases what the
customer owes — the P11/C-1 "invoice direction" doctrine holds on the
sales side).

The contract this file pins (RED first, then GREEN):

- **The F5 boxes net the PDN** — Boxes 5/7 (the audit's named boxes)
  and the RC feed Boxes 14/1/6 (the same IRAS semantics govern Box 14;
  and the PCN-RC netting divergence between the two truths — the
  P148 "two truths, one basis" violation class — closes in the same
  arm).
- **The GL posts the PCN's exact legs** — Dr AP, Cr expense, Cr
  GST-input: the liability nets.
- **Both subledger surfaces net the PDN** — the aged payables and the
  dashboard's outstanding payables (the mirrored-surfaces contract),
  per-document against the PDN's related bill, floored at 0, the P47
  allocation doctrine; the orphan (no related_document) never nets.
- **The composition with Leg B** — a PDN against an RS-AT purchase
  nets the fully-claimable attributable input tax.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from django.db import connection

from apps.core.models import Contact, GSTReturn, InvoiceDocument, InvoiceLine, TaxCode
from apps.gst.services import GSTCalculationService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation

pytestmark = pytest.mark.django_db


def _hex() -> str:
    return uuid4().hex[:6]


def _code(org, *, code, is_claimable=True, is_reverse_charge=False):
    """A purchase-side tax code with the P158-relevant flags."""
    return TaxCode.objects.create(
        org=org,
        code=code,
        name=code,
        description=f"P158 {code}",
        rate=Decimal("0.0900"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=is_claimable,
        is_reverse_charge=is_reverse_charge,
        f5_purchase_box=5,
        f5_tax_box=7,
        is_active=True,
        effective_from=date(2023, 6, 1),
    )


def _purchase(
    org,
    contact,
    tax_code,
    account,
    net,
    gst,
    *,
    doc_type="PURCHASE_INVOICE",
    issue=date(2024, 1, 10),
    related=None,
):
    doc = create_test_invoice(
        org,
        contact,
        document_type=doc_type,
        issue_date=issue,
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"{doc_type[:3]}-P158-{_hex()}",
        currency="SGD",
        related_document=related,
    )
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        account=account,
        description=f"P158 {tax_code.code} line",
        quantity=Decimal("1"),
        unit_price=net,
        tax_code=tax_code,
        tax_rate=Decimal("0.0900"),
        line_amount=net,
        gst_amount=gst,
        total_amount=net + gst,
        base_line_amount=net,
        base_gst_amount=gst,
    )
    return doc


def _boxes(org, start="2024-01-01", end="2024-01-31"):
    return GSTCalculationService.get_f5_box_amounts(org.id, start, end)


def _twin(org, start="2024-01-01", end="2024-01-31") -> GSTReturn:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT gst.compute_f5_return(%s, %s, %s)",
            [str(org.id), start, end],
        )
        return GSTReturn.objects.get(id=cursor.fetchone()[0])


# ---------------------------------------------------------------------------
# 1. the F5 boxes — the Python truth
# ---------------------------------------------------------------------------


class TestThePythonTruthP158:
    def test_the_pdn_nets_from_boxes_5_and_7(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The audit's named boxes: a 1,000+90 PI and a 200+18 PDN
        correcting it → Box 5 = 800.00, Box 7 = 72.00 (the buyer's
        debit note records credit due from the supplier)."""
        contact = create_test_contact(test_organisation, name="Supply Ltd")
        tx = _code(test_organisation, code="TX")
        pi = _purchase(
            test_organisation, contact, tx, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _purchase(
            test_organisation, contact, tx, test_accounts["6100"],
            Decimal("200.00"), Decimal("18.00"),
            doc_type="PURCHASE_DEBIT_NOTE", related=pi,
        )
        boxes = _boxes(test_organisation)
        assert boxes["box5"] == "800.00", (
            "Box 5 nets the PDN — the pre-P158 shape added it "
            f"(got {boxes['box5']})"
        )
        assert boxes["box7"] == "72.00"

    def test_the_pdn_rc_line_nets_from_boxes_14_1_6(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The same IRAS semantics govern the RC feed: a PDN carrying a
        500+45 RS line nets Boxes 14/1/6 (the buyer un-self-charges
        the returned service)."""
        contact = create_test_contact(test_organisation, name="RC Ltd")
        rs = _code(
            test_organisation, code="RS", is_claimable=False,
            is_reverse_charge=True,
        )
        pi = _purchase(
            test_organisation, contact, rs, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _purchase(
            test_organisation, contact, rs, test_accounts["6100"],
            Decimal("500.00"), Decimal("45.00"),
            doc_type="PURCHASE_DEBIT_NOTE", related=pi,
        )
        boxes = _boxes(test_organisation)
        assert boxes["box14"] == "500.00", (
            "the RC value nets the PDN: 1000 - 500 (the pre-P158 shape "
            f"added it; got {boxes['box14']})"
        )
        assert boxes["box1"] == "500.00"
        assert boxes["box6"] == "45.00"

    def test_the_sales_debit_note_keeps_the_additive_direction(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The SELLER's debit note keeps the invoice direction (P11/C-1):
        it INCREASES what the customer owes — the sales-side pin the
        flip must not touch."""
        contact = create_test_contact(test_organisation, name="Cust Ltd")
        sr = TaxCode.objects.create(
            org=test_organisation,
            code="SR",
            name="Standard-Rated",
            description="P158 SR",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            is_claimable=True,
            f5_supply_box=1,
            f5_tax_box=6,
            is_active=True,
            effective_from=date(2023, 6, 1),
        )
        _purchase(
            test_organisation, contact, sr, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
            doc_type="SALES_INVOICE",
        )
        _purchase(
            test_organisation, contact, sr, test_accounts["6100"],
            Decimal("200.00"), Decimal("18.00"),
            doc_type="SALES_DEBIT_NOTE",
        )
        boxes = _boxes(test_organisation)
        assert boxes["box1"] == "1200.00"
        assert boxes["box6"] == "108.00"


# ---------------------------------------------------------------------------
# 2. the SQL twin — the parity + the pre-existing RC divergence
# ---------------------------------------------------------------------------


class TestTheSQLTwinP158:
    def _substrate(self, org, accounts):
        """PI (TX 1,000+90) + PDN (TX 200+18) + PCN (RS 300+27): the
        parity substrate — the PDN shape AND the PCN-RC divergence in
        one period."""
        contact = create_test_contact(org, name="Parity Ltd")
        tx = _code(org, code="TX")
        rs = _code(
            org, code="RS", is_claimable=False, is_reverse_charge=True
        )
        pi = _purchase(org, contact, tx, accounts["6100"],
                       Decimal("1000.00"), Decimal("90.00"))
        _purchase(org, contact, tx, accounts["6100"],
                  Decimal("200.00"), Decimal("18.00"),
                  doc_type="PURCHASE_DEBIT_NOTE", related=pi)
        _purchase(org, contact, rs, accounts["6100"],
                  Decimal("300.00"), Decimal("27.00"),
                  doc_type="PURCHASE_CREDIT_NOTE", related=pi)
        return pi

    def test_the_pcn_rc_line_nets_from_box_14_in_both_truths(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The pre-existing divergence this leg closes: the Python
        truth has ALWAYS netted a PCN's RC line from Box 14 (the sign
        column) while the twin summed it POSITIVELY — two truths, two
        answers on the same books (the P148 violation class)."""
        self._substrate(test_organisation, test_accounts)
        py = _boxes(test_organisation)
        assert py["box14"] == "-300.00", (
            "the Python truth nets the PCN's RC line (the sign column)"
        )
        twin = _twin(test_organisation)
        assert twin.box14_reverse_charge_supplies == Decimal("-300.00"), (
            "the twin must net the PCN's RC line like the Python truth "
            f"(the pre-P158 block summed it positively; got "
            f"{twin.box14_reverse_charge_supplies})"
        )

    def test_the_twin_agrees_on_the_pdn_shape(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """Two truths, one basis: over the mixed substrate the twin
        and the Python truth agree on every PDN-affected box."""
        self._substrate(test_organisation, test_accounts)
        py = _boxes(test_organisation)
        twin = _twin(test_organisation)
        assert twin.box5_total_taxable_purchases == Decimal(py["box5"])
        assert twin.box7_input_tax_claimable == Decimal(py["box7"])
        assert twin.box14_reverse_charge_supplies == Decimal(py["box14"])
        assert twin.box1_std_rated_supplies == Decimal(py["box1"])
        assert twin.box6_output_tax == Decimal(py["box6"])
        # the honest headline: Box 5 = 1000 - 200 - 300 (the PDN's TX
        # line AND the PCN's RS line — RS maps f5_purchase_box 5 —
        # both net); Box 7 = 90 - 18 (the RS portion never claims);
        # Box 14 = -300 (the PCN's RS line, netted by BOTH truths)
        assert py["box5"] == "500.00"
        assert py["box7"] == "72.00"
        assert py["box14"] == "-300.00"


# ---------------------------------------------------------------------------
# 3. the GL posting — the PCN's exact legs
# ---------------------------------------------------------------------------


class TestTheGLPostingP158:
    def test_the_pdn_posts_the_pcn_exact_legs(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The buyer's PDN posts the PCN's legs: Dr AP (the liability
        nets), Cr expense, Cr GST-input — the P11/C-1 'debit notes
        keep invoice direction' comment named the SALES-side truth; the
        purchase side nets (the IRAS confirmation)."""
        from tests.invariants.test_gl_f5_reconciliation_p106 import _gl

        contact = create_test_contact(test_organisation, name="GL PDN Ltd")
        tx = _code(test_organisation, code="TX")
        pi = _purchase(
            test_organisation, contact, tx, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        pdn = _purchase(
            test_organisation, contact, tx, test_accounts["6100"],
            Decimal("200.00"), Decimal("18.00"),
            doc_type="PURCHASE_DEBIT_NOTE", related=pi,
        )
        JournalService.post_invoice(test_organisation.id, pdn, user_id=test_user.id)
        assert _gl(test_organisation.id, "2100") == Decimal("218.00"), (
            "AP DEBITS by the full PDN — the liability nets (the "
            "pre-P158 shape credited it)"
        )
        assert _gl(test_organisation.id, "6100") == Decimal("-200.00")
        assert _gl(test_organisation.id, "1600") == Decimal("-18.00"), (
            "the claimable input tax CREDITS back out of 1600"
        )

    def test_the_pdn_rc_line_nets_the_rc_self_charge(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The RC legs flip with the rest: a PDN carrying an RS line
        debits 2600 (the self-charge comes back) and the capitalised
        non-claimable portion credits the expense."""
        from tests.invariants.test_gl_f5_reconciliation_p106 import _gl

        contact = create_test_contact(test_organisation, name="GL RC Ltd")
        rs = _code(
            test_organisation, code="RS", is_claimable=False,
            is_reverse_charge=True,
        )
        pi = _purchase(
            test_organisation, contact, rs, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        pdn = _purchase(
            test_organisation, contact, rs, test_accounts["6100"],
            Decimal("500.00"), Decimal("45.00"),
            doc_type="PURCHASE_DEBIT_NOTE", related=pi,
        )
        JournalService.post_invoice(test_organisation.id, pdn, user_id=test_user.id)
        assert _gl(test_organisation.id, "2600") == Decimal("45.00"), (
            "the RC self-charge DEBITS back (the returned service's "
            "output tax)"
        )
        assert _gl(test_organisation.id, "6100") == Decimal("-545.00"), (
            "the expense credits the line AND its capitalised "
            "non-claimable RC GST (500 + 45)"
        )


# ---------------------------------------------------------------------------
# 4. the subledger — the aged report + the dashboard (mirrored surfaces)
# ---------------------------------------------------------------------------


def _bill(org, contact, number, total, paid="0.0000", doc_type="PURCHASE_INVOICE",
          related=None, issue=date(2024, 3, 1), due=date(2024, 4, 15)):
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=number,
        contact=contact,
        issue_date=issue,
        due_date=due,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal(total) / Decimal("1.09"),
        total_incl=Decimal(total),
        amount_paid=Decimal(paid),
        status="APPROVED",
        related_document=related,
    )


class TestTheSubledgerP158:
    def _fixture(self, org):
        contact = Contact.objects.create(
            org=org, contact_type="SUPPLIER", name="Subledger Ltd",
            is_supplier=True, is_active=True,
        )
        bill = _bill(org, contact, "PUR-SL-1", "1090.0000")
        pdn = _bill(
            org, contact, "PDN-SL-1", "90.0000",
            doc_type="PURCHASE_DEBIT_NOTE", related=bill,
        )
        return contact, bill, pdn

    def test_the_aged_payables_net_the_pdn(self, test_organisation) -> None:
        """The P47 allocation doctrine extends to the buyer's debit
        note: the unapplied PDN nets against ITS original bill (the
        related_document pairing), in the original's own bucket."""
        from apps.reporting.services.aged_service import get_aged_report

        contact, bill, pdn = self._fixture(test_organisation)
        report = get_aged_report(
            test_organisation.id, "payables", date(2024, 3, 31)
        )
        # the totals are the service's own 4dp-string shape (the _fmt
        # quantize) — 1,090 - 90: the PDN's unapplied credit nets its
        # original bill (the pre-P158 shape counted the PDN at face
        # value as its own payable row).
        assert report["totals"]["outstanding_total"] == "1000.0000", (
            f"got {report['totals']['outstanding_total']}"
        )
        assert len(report["results"]) == 1, "one supplier row (the netted pair)"

    def test_the_dashboard_payables_net_the_pdn_identically(
        self, test_organisation: Organisation
    ) -> None:
        """The mirrored-surfaces contract: the dashboard's outstanding
        payables nets the same PDN the aged report nets."""
        from apps.reporting.services.dashboard_service import DashboardService

        contact, bill, pdn = self._fixture(test_organisation)
        total = DashboardService().query_outstanding_payables(
            str(test_organisation.id)
        )
        # the money() 4dp shape — the dashboard must agree with the aged
        # report on the same books.
        assert total == Decimal("1000.0000"), (
            f"the dashboard must agree with the aged report (got {total})"
        )
    def test_the_orphan_pdn_never_nets(self, test_organisation) -> None:
        """A PDN with NO related_document is an orphan: the P47 pairing
        is the netting's own basis, so it never nets — and it no longer
        counts as a face-value payable either (the honest absence; the
        allocation is the operator's correction step)."""
        from apps.reporting.services.aged_service import get_aged_report

        contact = Contact.objects.create(
            org=test_organisation, contact_type="SUPPLIER", name="Orphan Ltd",
            is_supplier=True, is_active=True,
        )
        _bill(test_organisation, contact, "PUR-OR-1", "1090.0000")
        _bill(
            test_organisation, contact, "PDN-OR-1", "90.0000",
            doc_type="PURCHASE_DEBIT_NOTE", related=None,
        )
        report = get_aged_report(
            test_organisation.id, "payables", date(2024, 3, 31)
        )
        assert report["totals"]["outstanding_total"] == "1090.0000", (
            "the unpaired PDN neither nets (no related_document) nor "
            "counts as its own payable (the P158 flip)"
        )


# ---------------------------------------------------------------------------
# 5. the composition with Leg B — the RS-AT interplay
# ---------------------------------------------------------------------------


class TestTheLegCompositionP158:
    def test_the_rsat_pdn_nets_the_claimable_input_tax(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The two legs of this sprint compose: a PDN against an
        RS-AT purchase nets the fully-claimable attributable input tax
        out of Box 7 (and the RC self-charge out of Boxes 14/1/6)."""
        from tests.gst.test_rc_attribution_p158 import _adopt_rsat

        contact = create_test_contact(test_organisation, name="Compose Ltd")
        rsat = _adopt_rsat(test_organisation)
        pi = _purchase(
            test_organisation, contact, rsat, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _purchase(
            test_organisation, contact, rsat, test_accounts["6100"],
            Decimal("300.00"), Decimal("27.00"),
            doc_type="PURCHASE_DEBIT_NOTE", related=pi,
        )
        boxes = _boxes(test_organisation)
        assert boxes["box7"] == "63.00", (
            "the attributable RC claims 90 then nets 27 back (the PDN "
            f"composition; got {boxes['box7']})"
        )
        assert boxes["box14"] == "700.00"
        assert boxes["box1"] == "700.00"
        assert boxes["box6"] == "63.00"
