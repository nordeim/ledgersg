"""P106 — the GL↔F5 reconciliation invariants (audit 1's H-01/H-02/M-01).

The 2026-12-06 independent audit (report 1) reproduced, by execution,
that the general ledger and the GST F5 return diverge for exactly the
two scenarios the suite never modelled:

- **H-01 (reverse charge, `RS`)**: `post_invoice` treats an RC purchase
  like any ordinary purchase — Cr AP for `total_incl` (net + the
  self-assessed GST), Dr GST Input, NOTHING to GST Output. Under IRAS
  reverse charge the overseas supplier charges no GST; the customer
  self-accounts (Dr Input / Cr Output) and AP is the NET amount only.
  F5 reports the RC output tax in Box 6 — the statutory figure and the
  books disagree for every RC business, and a user who "pays the AP"
  overpays the foreign supplier.
- **H-02 (blocked/denied input tax, `BL`/`TX-E`)**: the posting sums
  GST for every line irrespective of `tax_code.is_claimable` into the
  GST Input ASSET. Non-claimable input tax is a COST (added to the
  expense), never a receivable from IRAS — the GL overstates current
  assets and understates profit.
- **M-01 (Box 13)**: the F5 query feeds reverse-charged PURCHASES into
  Box 13 (total revenue) — a period containing only an RC purchase
  reports phantom revenue.

This file is the audit's Appendix-A probe made permanent: the fixture
mixes `TX` (claimable), `BL` (blocked) and `RS` (reverse charge)
purchases plus an `SR` sale, posts them through the PRODUCTION path
(`JournalService.post_invoice`), and asserts the GL↔F5 identities that
make the books defensible at an IRAS GST audit:

    ∑GL(1600) == Box 7            (claimable input tax only)
    ∑GL(2600) == Box 6            (output tax incl. the RC self-charge)
    ∑GL(1600) − ∑GL(2600) == −Box 8
    AP for an RC invoice == net   (the supplier never charged the GST)
"""

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    FiscalPeriod,
    InvoiceDocument,
    Organisation,
    TaxCode,
)
from apps.core.models.invoice_line import InvoiceLine
from apps.gst.services.calculation_service import GSTCalculationService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

NET = Decimal("100.00")
GST = Decimal("9.00")
RC_NET = Decimal("1000.00")
RC_GST = Decimal("90.00")


def _tax_code(
    org: Organisation,
    *,
    code: str,
    is_claimable: bool,
    is_reverse_charge: bool = False,
) -> TaxCode:
    """A purchase-side tax code with the P106-relevant flags."""
    return TaxCode.objects.create(
        org=org,
        code=code,
        name=code,
        description=f"P106 {code}",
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
    org: Organisation,
    user: AppUser,
    contact: Contact,
    account: Account,
    tax_code: TaxCode,
    net: Decimal,
    gst: Decimal,
    *,
    number: str | None = None,
    doc_type: str = "PURCHASE_INVOICE",
) -> InvoiceDocument:
    invoice = create_test_invoice(
        org,
        contact,
        document_type=doc_type,
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=number or f"PUR-{uuid4_hex()}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org,
        document=invoice,
        line_number=1,
        account=account,
        description=f"P106 {tax_code.code} line",
        quantity=Decimal("1"),
        unit_price=net,
        tax_code=tax_code,
        tax_rate=Decimal("0.0900"),
        line_amount=net,
        gst_amount=gst,
        total_amount=net + gst,
    )
    JournalService.post_invoice(org.id, invoice, user_id=user.id)
    return invoice


def uuid4_hex() -> str:
    import uuid

    return uuid.uuid4().hex[:12]


def _gl(org_id: UUID, code: str) -> Decimal:
    """The SGD GL movement of an account (Σ debit − Σ credit)."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT COALESCE(SUM(l.debit), 0) - COALESCE(SUM(l.credit), 0)
            FROM journal.line l
            JOIN coa.account a ON a.id = l.account_id
            JOIN journal.entry e ON e.id = l.entry_id
            WHERE e.org_id = %s AND a.code = %s
            """,
            [str(org_id), code],
        )
        return Decimal(cursor.fetchone()[0]) or Decimal("0")


def _f5(
    org: Organisation,
    start: str = "2024-01-01",
    end: str = "2024-01-31",
) -> dict[str, Any]:
    return GSTCalculationService.get_f5_box_amounts(org.id, start, end)


class TestReverseChargePosting:
    """H-01: the RC self-accounting posts BOTH sides; AP is net only."""

    def test_rc_purchase_posts_both_gst_sides(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)

        _purchase(test_organisation, test_user, contact, test_accounts["6100"], rs, RC_NET, RC_GST)

        assert _gl(test_organisation.id, "1600") == RC_GST, (
            "the claimable RC input tax debits 1600 (RS is seeded claimable)"
        )
        assert _gl(test_organisation.id, "2600") == -RC_GST, (
            "the RC self-charge must CREDIT GST Output — F5 Box 6 carries it, "
            "so the books must too (the pre-P106 posting left 2600 at zero)"
        )

    def test_rc_purchase_ap_is_net_only(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)

        _purchase(test_organisation, test_user, contact, test_accounts["6100"], rs, RC_NET, RC_GST)

        assert _gl(test_organisation.id, "2100") == -(RC_NET), (
            "AP is credited NET only — the overseas supplier never charged the "
            "self-assessed GST (the pre-P106 posting credited 1090)"
        )

    def test_rc_purchase_expense_carries_the_net(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)

        _purchase(test_organisation, test_user, contact, test_accounts["6100"], rs, RC_NET, RC_GST)

        assert _gl(test_organisation.id, "6100") == RC_NET, "the expense carries the net cost"

    def test_rc_purchase_credit_note_reverses_every_leg(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)

        _purchase(
            test_organisation,
            test_user,
            contact,
            test_accounts["6100"],
            rs,
            RC_NET,
            RC_GST,
            doc_type="PURCHASE_CREDIT_NOTE",
        )

        assert _gl(test_organisation.id, "2100") == RC_NET, "the credit note DEBITS AP net"
        assert _gl(test_organisation.id, "1600") == -RC_GST, "the credit note credits 1600 back"
        assert _gl(test_organisation.id, "2600") == RC_GST, "the credit note debits 2600 back"
        assert _gl(test_organisation.id, "6100") == -RC_NET


class TestBlockedInputTaxPosting:
    """H-02: non-claimable input GST is a cost, not a receivable."""

    def test_blocked_gst_lands_in_expense_not_1600(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        bl = _tax_code(test_organisation, code="BL", is_claimable=False)

        _purchase(test_organisation, test_user, contact, test_accounts["6100"], bl, NET, GST)

        assert _gl(test_organisation.id, "1600") == Decimal("0"), (
            "blocked input tax is NOT a receivable from IRAS (the pre-P106 "
            "posting debited 1600 for it)"
        )
        assert _gl(test_organisation.id, "6100") == NET + GST, (
            "the blocked GST is capitalised into the expense cost"
        )

    def test_blocked_gst_credit_note_reverses_expense(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        bl = _tax_code(test_organisation, code="BL", is_claimable=False)

        _purchase(
            test_organisation,
            test_user,
            contact,
            test_accounts["6100"],
            bl,
            NET,
            GST,
            doc_type="PURCHASE_CREDIT_NOTE",
        )

        assert _gl(test_organisation.id, "6100") == -(NET + GST)
        assert _gl(test_organisation.id, "1600") == Decimal("0")

    def test_claimable_purchase_posting_unchanged(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        tx = _tax_code(test_organisation, code="TX", is_claimable=True)

        _purchase(test_organisation, test_user, contact, test_accounts["6100"], tx, NET, GST)

        assert _gl(test_organisation.id, "1600") == GST
        assert _gl(test_organisation.id, "2100") == -(NET + GST)
        assert _gl(test_organisation.id, "6100") == NET


class TestGlF5Reconciliation:
    """The Appendix-A probe, permanent: the identities an IRAS GST audit
    asks for first (the GST control accounts tie to the filed return)."""

    @pytest.fixture
    def mixed_book(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> Organisation:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        tx = _tax_code(test_organisation, code="TX", is_claimable=True)
        bl = _tax_code(test_organisation, code="BL", is_claimable=False)
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)

        _purchase(
            test_organisation,
            test_user,
            contact,
            test_accounts["6100"],
            tx,
            NET,
            GST,
            number="PUR-TX",
        )
        _purchase(
            test_organisation,
            test_user,
            contact,
            test_accounts["6100"],
            bl,
            NET,
            GST,
            number="PUR-BL",
        )
        _purchase(
            test_organisation,
            test_user,
            contact,
            test_accounts["6100"],
            rs,
            RC_NET,
            RC_GST,
            number="PUR-RS",
        )

        # the sales side: SR 200 + 18 keeps the return non-degenerate
        customer = create_test_contact(test_organisation, contact_type="CUSTOMER")
        sale = create_test_invoice(
            test_organisation,
            customer,
            document_type="SALES_INVOICE",
            issue_date=date(2024, 1, 10),
            due_date=date(2024, 2, 10),
            status="APPROVED",
            total_excl=Decimal("200.00"),
            gst_total=Decimal("18.00"),
            total_incl=Decimal("218.00"),
            document_number="INV-P106",
            currency="SGD",
        )
        InvoiceLine.objects.create(
            org=test_organisation,
            document=sale,
            line_number=1,
            account=test_accounts["4000"],
            description="P106 SR sale",
            quantity=Decimal("1"),
            unit_price=Decimal("200.00"),
            tax_code=test_tax_codes["SR"],
            tax_rate=Decimal("0.0900"),
            line_amount=Decimal("200.00"),
            gst_amount=Decimal("18.00"),
            total_amount=Decimal("218.00"),
        )
        JournalService.post_invoice(test_organisation.id, sale, user_id=test_user.id)
        return test_organisation

    def test_gst_input_equals_box7(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        gl_1600 = _gl(mixed_book.id, "1600")
        assert gl_1600 == Decimal(f5["box7"]), (
            f"GL 1600 ({gl_1600}) must equal F5 Box 7 ({f5['box7']}) — "
            "claimable input tax only (the blocked GST and the net cost never enter)"
        )

    def test_gst_output_equals_box6(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        gl_2600 = -_gl(mixed_book.id, "2600")
        assert gl_2600 == Decimal(f5["box6"]), (
            f"GL 2600 credit ({gl_2600}) must equal F5 Box 6 ({f5['box6']}) — "
            "the RC self-charge posts to GST Output exactly as the return reports it"
        )

    def test_gl_net_gst_equals_negative_box8(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        net_gst_gl = _gl(mixed_book.id, "1600") + _gl(mixed_book.id, "2600")
        assert net_gst_gl == -Decimal(f5["box8"]), (
            f"∑GL(1600) − ∑GL(2600) ({net_gst_gl}) must equal −Box 8 "
            f"({Decimal(f5['box8'])}) — the GST control accounts reconcile to the return"
        )

    def test_box13_excludes_reverse_charge_purchases(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        assert Decimal(f5["box13"]) == Decimal("200.00"), (
            f"Box 13 is REVENUE ({f5['box13']} here) — an RC purchase is not "
            "revenue; only the SR sale's 200.00 may appear"
        )

    def test_box7_excludes_the_blocked_gst(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        # TX 9.00 + RS 90.00 claimable; the BL 9.00 is excluded (P11 held)
        assert Decimal(f5["box7"]) == Decimal("99.00")  # TX 9 + RS 90; BL excluded

    def test_box6_carries_the_rc_self_charge(self, mixed_book: Organisation) -> None:
        f5 = _f5(mixed_book)
        # SR output 18.00 + the RC self-charge 90.00
        assert Decimal(f5["box6"]) == Decimal("108.00")  # SR 18 + the RC self-charge


class TestBox13PurchaseOnlyPeriod:
    """M-01's minimal reproduction: a period with ONLY an RC purchase."""

    def test_rc_only_period_reports_zero_revenue(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        contact = create_test_contact(test_organisation, contact_type="SUPPLIER")
        rs = _tax_code(test_organisation, code="RS", is_claimable=True, is_reverse_charge=True)
        _purchase(test_organisation, test_user, contact, test_accounts["6100"], rs, RC_NET, RC_GST)

        f5 = _f5(test_organisation)
        assert Decimal(f5["box13"]) == Decimal("0.00"), (
            f"an RC purchase is not revenue — Box 13 must be 0 (got {f5['box13']})"
        )
