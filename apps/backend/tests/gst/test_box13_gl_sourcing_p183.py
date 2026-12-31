"""P183 / audit 2's H-03 + audit 1's AUD-06 — Box 13's P&L sourcing.

The gap (validated at source at ``7f09fe1b``, the P182 forward register's
own registered head): ``get_f5_box_amounts`` feeds Box 13 from the
GST-mapped sales-document aggregation (the supply-box branch) while IRAS
defines Box 13 as the period's REVENUE figure from the profit-and-loss
account:

- the basis is the P&L operating revenue, not the supply-box routing —
  a journal crediting a REVENUE account (an accrual, a year-end
  adjustment) is P&L revenue the document-sum can never see, and a
  document line posted against a non-REVENUE account (a capital-asset
  sale) is NOT operating revenue even though the document-sum carries
  it;
- the IRAS exclusions are explicit: non-operating income such as income
  from sale/disposal of fixed assets, grants and gross receipts
  collected on behalf of others (the IRAS "Completing GST returns" page
  + the GST Reporting FAQ — the audit's own Verified citations);
- Box 13 may differ from Box 4 (the two bases are two statutes) and is
  the ONLY non-negative box (the P179 rule, held at the DB by
  ``chk_box13_nonnegative``).

The design (ADR-P183, ``docs/ADR-P183-box13-pl-sourcing.md``):

- Box 13 = the GL journal read: journal lines on REVENUE-typed accounts
  (``coa.account_type.code = 'REVENUE'`` — the seeded 4000/4100/4200/
  4300 family, resolved through the FK with the VARCHAR fallback),
  netted ``base_credit - base_debit`` (the SGD base columns), the entry
  date within the F5 window;
- the pre-P183 document-sum survives as the DISCLOSED reconciliation
  basis (``box13_document_basis``) + the variance
  (``box13_gl_variance``) — a non-zero variance WARNs (the P120
  legacy_fallback_rows pattern);
- the supply-side boxes (1-8, 14) are UNCHANGED — one return, two
  statutes.

The schema rung v1.2.51 (ADDITIVE-ONLY): ``gst."return"`` gains
``box13_document_basis`` + ``box13_gl_variance``; the census holds at
129/39/34 (no new tables, no new policies).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AccountSubType,
    AppUser,
    ExchangeRate,
    InvoiceLine,
)
from apps.gst.services.calculation_service import GSTCalculationService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import FiscalPeriod, Organisation, TaxCode

pytestmark = pytest.mark.django_db

PERIOD = ("2024-01-01", "2024-01-31")
ON = date(2024, 1, 15)          # inside the open fiscal period


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _amounts(org) -> dict:
    return GSTCalculationService.get_f5_box_amounts(
        org.id, PERIOD[0], PERIOD[1]
    )


def _posted_sale(
    org, contact, tax_code, account, net, gst, *, user_id=None, on=ON,
    document_type="SALES_INVOICE",
):
    """A sales document posted through the production path (the p106
    convention — the posting is the P&L truth)."""
    doc = create_test_invoice(
        org, contact, document_type=document_type,
        issue_date=on, due_date=on,
        status="APPROVED", total_excl=net, gst_total=gst,
        total_incl=net + gst,
        document_number=f"{document_type[:3]}-P183-{_hex()}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p183",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    JournalService.post_invoice(org.id, doc, user_id=user_id)
    return doc


def _uid() -> object:
    user = AppUser.objects.filter().first()
    return user.id if user else None


def _manual_journal(org, debit_account, credit_account, amount, *, on=ON):
    """A MANUAL journal entry (the journal-only book the document-sum can
    never see) — Dr debit_account / Cr credit_account, balanced."""
    return JournalService.create_entry(
        org.id,
        entry_date=on,
        source_type="MANUAL",
        narration=f"p183 {_hex()}",
        user_id=_uid(),
        lines=[
            {
                "account_id": debit_account.id,
                "debit": amount,
                "credit": Decimal("0"),
                "description": "p183 debit leg",
            },
            {
                "account_id": credit_account.id,
                "debit": Decimal("0"),
                "credit": amount,
                "description": "p183 credit leg",
            },
        ],
    )


def _fixed_asset_account(org):
    """A FIXED_ASSET-sub-typed GL account (the P182 capital-asset class —
    the document line that is NOT operating revenue)."""
    sub = AccountSubType.objects.get(code="FIXED_ASSET")
    account, _ = Account.objects.get_or_create(
        org=org, code="1530",
        defaults={
            "name": f"Computer Equipment P183 {_hex()}",
            "account_type": "ASSET",
            "account_sub_type": sub,
        },
    )
    return account


class TestThePlBasis:
    """Box 13 = the period's P&L operating revenue per the GL journal
    read (ADR-P183 rule 1)."""

    def test_posted_operating_revenue_ties(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A posted SR sale (line account 4000, the seeded REVENUE
        family): the GL basis and the document basis tie — the books and
        the documents agree on the ordinary sale."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"), user_id=test_user.id,
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("1000.00")
        assert Decimal(boxes["box13_document_basis"]) == Decimal("1000.00")
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("0.00")

    def test_journal_only_revenue_is_included(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A MANUAL journal crediting 4000 (an accrued revenue — the P&L
        truth the document-sum can never see): IN Box 13, the variance
        disclosed (audit 2's H-03: the subledger-vs-P&L divergence
        class)."""
        org = test_organisation
        _manual_journal(
            org, test_accounts["1410"], test_accounts["4000"],
            Decimal("250.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("250.00"), (
            "a journal crediting a REVENUE account is P&L revenue — "
            "Box 13 must carry it (the document-sum missed it)"
        )
        assert Decimal(boxes["box13_document_basis"]) == Decimal("0.00")
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("250.00")

    def test_a_grant_never_reaches_box13(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A grant posted to 7500 Foreign Exchange Gain (the conftest's
        OTHER_INCOME-typed account — the seeded type-7 family's
        representative): NOT operating revenue — excluded (the IRAS
        exclusion rides the account type)."""
        org = test_organisation
        _manual_journal(
            org, test_accounts["1410"], test_accounts["7500"],
            Decimal("500.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("0.00"), (
            "a grant posted to OTHER_INCOME is non-operating income — "
            "IRAS excludes it from Box 13"
        )

    def test_an_agency_receipt_never_reaches_box13(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """Gross receipts collected on behalf of others (posted to the
        liability family — 2510 Deposits Received): NOT revenue."""
        org = test_organisation
        _manual_journal(
            org, test_accounts["1410"], test_accounts["2510"],
            Decimal("300.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("0.00"), (
            "receipts collected for others post to liabilities — "
            "they are not Box 13 revenue"
        )

    def test_a_fixed_asset_disposal_never_reaches_box13(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The disposal proceeds posted against the other-income family
        (7500 — the conftest's OTHER_INCOME-typed account): the IRAS
        exclusion (income from sale/disposal of fixed assets) — never
        operating revenue."""
        org = test_organisation
        _manual_journal(
            org, test_accounts["1410"], test_accounts["7500"],
            Decimal("1200.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("0.00"), (
            "fixed-asset disposal proceeds are non-operating income — "
            "excluded from Box 13 by the account type"
        )

    def test_a_capital_asset_document_line_is_excluded_from_the_gl_basis(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A POSTED sales document line against a FIXED_ASSET-sub-typed
        account (the P182 capital-asset class): the document basis
        CARRIES it, the GL basis EXCLUDES it, the variance discloses it
        — one sale, two statutes, and the P&L is the revenue statute."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"], _fixed_asset_account(org),
            Decimal("1200.00"), Decimal("108.00"), user_id=test_user.id,
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("0.00"), (
            "a capital-asset sale's journal leg posts to the FIXED_ASSET "
            "account — never a REVENUE account — the GL basis excludes it"
        )
        assert Decimal(boxes["box13_document_basis"]) == Decimal("1200.00"), (
            "the document-sum still carries the sale (its own basis) — "
            "the disclosure keeps the reconciliation honest"
        )
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("-1200.00")

    def test_a_credit_note_nets_the_gl_revenue(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A posted credit note posts Dr REVENUE (the P11/C-1 reversal
        shape): the GL nets identically to the document basis — the
        books and the documents agree on the return."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"), user_id=test_user.id,
        )
        _posted_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("300.00"), Decimal("27.00"), user_id=test_user.id,
            document_type="SALES_CREDIT_NOTE",
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("700.00")
        assert Decimal(boxes["box13_document_basis"]) == Decimal("700.00")
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("0.00")

    def test_the_posted_usd_sale_lands_the_sgd_base(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A posted USD sale: the GL leg carries the SGD base columns
        (the P82 posting stamps them) — Box 13 is the SGD figure by
        construction, never the transaction currency."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        ExchangeRate.objects.create(
            org=org,
            currency_code="USD",
            rate_date=date(2024, 1, 14),
            rate=Decimal("1.350000"),
            source="manual",
        )
        doc = create_test_invoice(
            org, contact, document_type="SALES_INVOICE",
            issue_date=ON, due_date=ON, status="APPROVED",
            total_excl=Decimal("100.00"), gst_total=Decimal("9.00"),
            total_incl=Decimal("109.00"), currency="USD",
            document_number=f"INV-P183-FX-{_hex()}",
        )
        InvoiceLine.objects.create(
            org=org, document=doc, line_number=1, description="p183 fx",
            account=test_accounts["4000"], quantity=Decimal("1"),
            unit_price=Decimal("100.00"),
            tax_code=test_tax_codes["SR"], tax_rate=Decimal("0.0900"),
            line_amount=Decimal("100.00"), gst_amount=Decimal("9.00"),
            total_amount=Decimal("109.00"),
        )
        JournalService.post_invoice(org.id, doc, user_id=test_user.id)
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("135.00"), (
            "the GL basis is the SGD base columns (100 USD x 1.35 = "
            "135.00 SGD) — never the transaction currency"
        )


class TestTheReconciliationDisclosure:
    """The document-sum survives as the disclosed basis + the variance
    (ADR-P183 rule 3 — the P120 legacy_fallback_rows pattern)."""

    def test_the_mixed_book_payload(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """A posted sale (1000) + a journal-only accrual (250): the GL
        basis 1250, the document basis 1000, the variance 250 — all
        three keys on the payload."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"), user_id=test_user.id,
        )
        _manual_journal(
            org, test_accounts["1410"], test_accounts["4000"],
            Decimal("250.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box13"]) == Decimal("1250.00")
        assert Decimal(boxes["box13_document_basis"]) == Decimal("1000.00")
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("250.00")

    def test_the_supply_boxes_are_unchanged(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The supply-side boxes keep the document basis (one return,
        two statutes): the journal-only accrual never feeds Box 1, the
        capital-asset sale's line still feeds Box 1 + Box 6 (GST is due
        on it — the P182 one-sale-two-statutes pin)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _manual_journal(
            org, test_accounts["1410"], test_accounts["4000"],
            Decimal("250.00"),
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box1"]) == Decimal("0.00"), (
            "a journal-only accrual is not a SUPPLY — Box 1 keeps the "
            "document basis"
        )
        _posted_sale(
            org, contact, test_tax_codes["SR"], _fixed_asset_account(org),
            Decimal("1200.00"), Decimal("108.00"), user_id=test_user.id,
        )
        boxes = _amounts(org)
        assert Decimal(boxes["box1"]) == Decimal("1200.00"), (
            "the capital-asset sale's SUPPLY box still carries it — GST "
            "is due on the standard-rated sale (the P182 pin)"
        )
        assert Decimal(boxes["box6"]) == Decimal("108.00")


class TestTheTwinAndTheDdl:
    """The SQL twin agrees; the rung columns exist at the pinned
    v1.2.51."""

    def test_the_sql_twin_agrees_with_the_service(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The twin's Box 13 is the same GL read and its INSERT writes
        the two disclosed columns (one implementation basis, one
        truth)."""
        from apps.core.models import GSTReturn

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"), user_id=test_user.id,
        )
        _manual_journal(
            org, test_accounts["1410"], test_accounts["4000"],
            Decimal("250.00"),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(org.id), PERIOD[0], PERIOD[1]],
            )
            return_id = cursor.fetchone()[0]
        row = GSTReturn.objects.get(id=return_id)
        assert row.box13_total_revenue == Decimal("1250.0000"), (
            "the twin's Box 13 is the GL figure — the same read as the "
            "service's"
        )
        assert row.box13_document_basis == Decimal("1000.0000")
        assert row.box13_gl_variance == Decimal("250.0000")

    def test_the_ddl_gate_v1_2_49(self) -> None:
        """The rung columns exist on gst."return" at the pinned v1.2.53
        (the repin family's own information_schema convention)."""
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'gst' AND table_name = 'return' "
                "AND column_name IN "
                "('box13_document_basis', 'box13_gl_variance') "
                "ORDER BY column_name"
            )
            cols = [r[0] for r in cursor.fetchall()]
        assert cols == ["box13_document_basis", "box13_gl_variance"]
        header = ""
        with open("database_schema.sql", encoding="utf-8") as fh:
            for line in fh:
                if "Version:" in line:
                    header = line.strip()
                    break
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P236 in-step: v1.2.76 -> v1.2.77 (the journal trio's DB backstops rung — TRIGGER-BODY-ONLY).
# P239 in-step: v1.2.77 -> v1.2.78 (the settlement-allocation ledger
# rung — NEW TABLE + trigger + 3 policies; census -> 43/144).
# P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify UEN lifecycle
# rung — NEW TABLE core.uen_claim + trigger + 3 policies; census -> 44/147).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index rider — the
# one-live-record backstop on core.filing_break_glass; the census
# HOLDS at 45/150: an index adds neither a table nor a policy).
        # P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
        # header/banner 1.2.86).
        # P264 in-step: the v1.2.88 PR-merge rung re-pin (the coverage
        # is_manual provenance + the bank-identity indexes).
        # P265 in-step: the standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157) — P274
        # re-aims the header pin at v1.2.96 (the BUILD-side rung).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P318 in-step: the v1.2.104 ledger-seed rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "1.2.109" in header  # P325 in-step (the statutory-retention rung)
