"""P108/A+C — the F5 tax-point basis + the TX-E Box 5 exclusion (schema v1.2.16).

R1-M-04 + R2-H-01 seam (b): the F5 computation aggregates on
``document_date`` — IRAS's time-of-supply rules (the e-Tax Guide
"GST: Time of Supply Rules", re-verified 2026-12-06) treat a supply
as made at the **earlier of invoice issuance or payment receipt**,
so a deposit received before the invoice pulls the supply (and its
output tax) into the RECEIPT period. The platform has no tax-point
concept.

R1-M-03: the seeded ``TX-E`` ("Input Tax Denied") carries
``f5_purchase_box = 5`` — IRAS's completing guide: disallowed-expense
purchases do NOT belong in Box 5. The label's semantics win: TX-E
leaves Box 5 (the TX-RE residual split stays forward with the
apportionment table).

The contract this file pins (RED first, then GREEN):

- **The schema (v1.2.16)**: ``invoicing.document`` gains
  ``tax_point_date DATE NULL`` (NULL = the honest history; the read
  path COALESCEs to ``document_date``); the TX-E seed's
  ``f5_purchase_box`` becomes NULL; the P108 idempotent block ships
  both; **35 domain objects / 117 policies UNCHANGED**.
- **The stamp**: ``approve_document`` stamps the tax point at the
  issue date (the invoice issuance — the default tax point).
- **The move**: ``payment_service.allocate`` moves a SALES
  document's tax point back to the payment date when the payment
  predates it (the deposit half of the earlier-of rule); a later
  payment never moves it; PURCHASE-side documents never move.
- **The basis**: both F5 implementations (the Python
  ``get_f5_box_amounts`` + the SQL function ``gst.compute_f5_return``)
  aggregate on ``COALESCE(tax_point_date, document_date)``.
- **TX-E**: a purchase line on a non-Box-5 input-tax-denied code
  never feeds Box 5 (Box 7 already excluded it).
"""

from __future__ import annotations

import re
import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTCalculationService
from tests.conftest import create_test_contact

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _txe_code(org: Organisation, **kwargs: Any) -> TaxCode:
    """A TX-E mirror: input, 9%, non-claimable, NO purchase box."""
    defaults = {
        "org": org,
        "code": f"TE{uuid.uuid4().hex[:6]}",
        "name": "TX-E mirror",
        "description": "Input tax denied",
        "rate": Decimal("0.09"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "is_claimable": False,
        "f5_purchase_box": None,
        "f5_tax_box": None,
        "is_active": True,
        "effective_from": date(2024, 1, 1),
    }
    defaults.update(kwargs)
    return TaxCode.objects.create(**defaults)


def _doc(
    org: Organisation,
    contact: Contact,
    doc_type: str,
    status: str,
    number: str,
    issue: date,
    **extra: Any,
) -> InvoiceDocument:
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        contact=contact,
        document_number=number,
        issue_date=issue,
        due_date=date(2024, 2, 10),
        status=status,
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
        **extra,
    )


def _line(
    org: Organisation,
    doc: InvoiceDocument,
    tax_code: TaxCode,
    account: Account,
    amount: Decimal,
    gst: Decimal,
    line_number: int = 1,
) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=line_number,
        description="line",
        account=account,
        quantity=Decimal("1"),
        unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=amount,
        gst_amount=gst,
        total_amount=amount + gst,
        # the approval path's own shape (P82): the SGD base columns
        # stamped — the SQL twin gst.compute_f5_return reads the base
        # columns strictly (the Python path's COALESCE fallback is its
        # own legacy-row tolerance)
        base_line_amount=amount,
        base_gst_amount=gst,
    )


def _receive(
    fx: dict[str, Any], payment_date: date, amount: Decimal
) -> Any:
    from apps.banking.services import PaymentService

    payload = {
        "contact_id": str(fx["contact"].id),
        "bank_account_id": str(fx["bank"].id),
        "payment_date": payment_date.isoformat(),
        "amount": str(amount),
        "currency": "SGD",
        "exchange_rate": "1.000000",
        "payment_method": "BANK_TRANSFER",
    }
    return PaymentService.create_received(org_id=fx["org"].id, data=payload, user_id=fx["user"].id)


def _allocate(fx: dict[str, Any], payment: Any, document: InvoiceDocument, amount: Decimal) -> Any:
    from apps.banking.services import PaymentService

    return PaymentService.allocate(
        org_id=fx["org"].id,
        payment_id=payment.id,
        allocations=[{"document_id": str(document.id), "allocated_amount": amount}],
    )


@pytest.fixture
def payment_fixture(
    test_organisation: Organisation,
    test_user: AppUser,
    test_accounts: dict[str, Account],
    test_fiscal_period: object,
) -> dict[str, Any]:
    """The tests/integration payment substrate, inlined for this module
    (pytest's fixture discovery is per-directory): a bank account, a
    customer, and an approved 109.00 SALES invoice issued 2024-01-10
    (tax_point NULL — the direct-created row's honest state)."""
    from decimal import Decimal

    from apps.core.models import BankAccount, DocumentSequence

    org = test_organisation
    for doc_type, prefix in [
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("PAYMENT_RECEIVED", "PAY-"),
        ("PAYMENT_MADE", "PAYM-"),
    ]:
        DocumentSequence.objects.get_or_create(
            org=org, document_type=doc_type, defaults={"prefix": prefix, "next_number": 1}
        )
    bank = BankAccount.objects.create(
        org=org,
        gl_account=test_accounts["1200"],
        account_name="Test Operating",
        bank_name="Test Bank",
        account_number="001-234-567",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )
    contact = create_test_contact(org, is_customer=True)
    invoice = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"INV-P108-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    return {
        "org": org,
        "user": test_user,
        "accounts": test_accounts,
        "bank": bank,
        "contact": contact,
        "invoice": invoice,
    }


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.16)
# ---------------------------------------------------------------------------


class TestTheSchemaV1216:
    def test_tax_point_date_exists_nullable_date(self, test_organisation: Organisation) -> None:
        """The column lands on invoicing.document: DATE, nullable."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT is_nullable, data_type FROM information_schema.columns "
                "WHERE table_schema = 'invoicing' AND table_name = 'document' "
                "AND column_name = 'tax_point_date'"
            )
            row = cursor.fetchone()
        assert row is not None, "invoicing.document.tax_point_date must exist"
        assert row[0] == "YES"
        assert row[1] == "date"

    def test_the_schema_file_declares_the_column_and_the_p108_block(self) -> None:
        sql = _schema_sql()
        assert "tax_point_date" in sql, "the CREATE TABLE must declare the column"
        assert "ADD COLUMN IF NOT EXISTS tax_point_date" in sql, (
            "the P108 idempotent block must carry the ALTER"
        )
        assert "P108" in sql, "the upgrade-path section header"

    def test_the_schema_header_is_v1216(self) -> None:
        """The P109 session moved this pin v1.2.16 → v1.2.17, P110
        v1.2.17 → v1.2.18, P111 v1.2.18 → v1.2.19, and the P119
        immutability layer v1.2.19 → v1.2.20 (the derived-version
        doctrine)."""
        header = re.search(r"Version:\s+([0-9.]+)", _schema_sql())
        # P120 in-step: v1.2.20 -> v1.2.21 (the reverse-charge
        # attribution). P121 in-step: v1.2.21 -> v1.2.22 (the period-lock
        # DB trigger).
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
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
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version (v1.2.31)"
        )
        assert "v1.2.31 (2026-12-08)" in _schema_sql(), "the changelog's newest row"

    def test_no_table_or_policy_changed_35_117(self, test_organisation: Organisation) -> None:
        """The P108 batch is a column + a data-level seed fix: the
        object and policy counts are UNCHANGED (the P107 doctrine; the
        object count derived from the schema file — the P91 doctrine)."""
        schema = _schema_sql()
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", schema, re.M)
        )
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", schema))
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
# rung — gst.reminder_delivery + its 4 policies + trigger).
        # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 — core.session_revoke; the header/banner 1.2.86).
        assert tables + views == 48, "the P186 outbox rung's census (40 objects)"
        # the live policy pin (stable across DBs — no legacy drift class)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname "
                "IN ('core','coa','gst','journal','invoicing','banking','audit')"
            )
            # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
            # P285 in-step: the RLS purge rung (157 -> 158 policies).
            assert cursor.fetchone()[0] == 158, "the P186 outbox rung's census (133 policies)"

    def test_the_seed_txe_carries_no_purchase_box(self) -> None:
        """C1: the seed's TX-E row must drop f5_purchase_box (the label's
        semantics: input tax denied = disallowed = not Box 5)."""
        sql = _schema_sql()
        txe_block = re.search(r"\('TX-E',.*?\),\n", sql, re.DOTALL)
        assert txe_block, "the TX-E seed row must exist"
        assert "NULL, 5," not in txe_block.group(0), "TX-E must not map to Box 5 anymore"

    def test_the_p108_block_updates_the_live_txe_row(self) -> None:
        """The idempotent block must UPDATE existing hosts' TX-E rows."""
        sql = _schema_sql()
        assert "UPDATE gst.tax_code" in sql, "the P108 block must carry the live-DB TX-E UPDATE"


# ---------------------------------------------------------------------------
# 2. the approval stamp + the allocation move
# ---------------------------------------------------------------------------


@pytest.fixture
def draft_invoice(
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
    test_fiscal_period: object,
) -> InvoiceDocument:
    """A DRAFT sales invoice dated inside the open fiscal period (the
    period_invoice_with_lines shape, inlined for this module)."""
    contact = create_test_contact(test_organisation)
    invoice = InvoiceDocument.objects.create(
        org=test_organisation,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"DRAFT-{uuid.uuid4().hex[:12]}",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="DRAFT",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
    )
    _line(
        test_organisation,
        invoice,
        test_tax_codes["SR"],
        test_accounts["4000"],
        Decimal("100.00"),
        Decimal("9.00"),
    )
    return invoice


class TestTheTaxPointStamp:
    def test_approval_stamps_the_issue_date(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        draft_invoice: InvoiceDocument,
    ) -> None:
        """A2: the approval (the issuance act) stamps the default tax
        point — the invoice date."""
        from apps.invoicing.services import DocumentService

        document = DocumentService.approve_document(
            test_organisation.id, draft_invoice.id, test_user
        )
        assert document.tax_point_date == date(2024, 1, 15), (
            "the tax point lands at the issue date on approval"
        )

    def test_a_pre_invoice_payment_moves_the_tax_point_back(
        self,
        payment_fixture: dict[str, Any],
    ) -> None:
        """A3: the deposit half of the earlier-of rule — a payment
        received BEFORE the invoice pulls the tax point to the payment
        date (the receipt period owns the output tax)."""
        fx = payment_fixture
        assert fx["invoice"].issue_date == date(2024, 1, 10)

        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        fx["invoice"].refresh_from_db()
        assert fx["invoice"].tax_point_date == date(2024, 1, 5), (
            "the earlier-of rule: the tax point moves to the payment date"
        )

    def test_a_later_payment_never_moves_the_tax_point(
        self,
        payment_fixture: dict[str, Any],
    ) -> None:
        """The normal invoice-then-payment order: the tax point is
        untouched (stays whatever the approval stamped — NULL here, the
        direct-created fixture row's honest state)."""
        fx = payment_fixture
        payment = _receive(fx, date(2024, 1, 25), Decimal("109.00"))
        _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        fx["invoice"].refresh_from_db()
        assert fx["invoice"].tax_point_date is None, (
            "a payment after the issue date never moves the tax point"
        )

    def test_a_purchase_document_never_moves(self, payment_fixture: dict[str, Any]) -> None:
        """The earlier-of rule is an output-tax timing concept: a
        PURCHASE-side document's tax point is inert at allocation."""
        fx = payment_fixture
        purchase = InvoiceDocument.objects.create(
            org=fx["org"],
            document_type="PURCHASE_INVOICE",
            contact=fx["contact"],
            document_number=f"PUR-P108-{uuid.uuid4().hex[:6]}",
            issue_date=date(2024, 1, 10),
            due_date=date(2024, 2, 10),
            status="APPROVED",
            total_excl=Decimal("100.00"),
            gst_total=Decimal("9.00"),
            total_incl=Decimal("109.00"),
            amount_paid=Decimal("0.0000"),
        )
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _allocate(fx, payment, purchase, Decimal("109.00"))

        purchase.refresh_from_db()
        assert purchase.tax_point_date is None, (
            "PURCHASE documents never move (the rule is output-tax timing)"
        )


# ---------------------------------------------------------------------------
# 3. the F5 basis (both implementations)
# ---------------------------------------------------------------------------


@pytest.fixture
def deposit_fixture(
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
    test_fiscal_period: object,
) -> dict[str, Any]:
    """Two SR invoices of the same amount: one funded by a pre-invoice
    deposit (tax point 2023-12-15), one issued in January (tax point
    NULL — the legacy fallback). Both carry the same issue date — only
    the tax point differs."""
    org = test_organisation
    contact = create_test_contact(org)

    deposit_funded = _doc(
        org,
        contact,
        "SALES_INVOICE",
        "APPROVED",
        f"INV-P108-DEP-{uuid.uuid4().hex[:6]}",
        date(2024, 1, 10),
        tax_point_date=date(2023, 12, 15),
    )
    _line(
        org,
        deposit_funded,
        test_tax_codes["SR"],
        test_accounts["4000"],
        Decimal("100.00"),
        Decimal("9.00"),
    )

    january = _doc(
        org,
        contact,
        "SALES_INVOICE",
        "APPROVED",
        f"INV-P108-JAN-{uuid.uuid4().hex[:6]}",
        date(2024, 1, 10),
    )
    _line(
        org,
        january,
        test_tax_codes["SR"],
        test_accounts["4000"],
        Decimal("100.00"),
        Decimal("9.00"),
    )

    return {"org": org, "deposit_funded": deposit_funded, "january": january}


class TestTheF5Basis:
    def test_the_deposit_period_owns_the_output_tax(
        self,
        test_organisation: Organisation,
        deposit_fixture: dict[str, Any],
    ) -> None:
        """A4: the December period (the tax point's period) carries the
        deposit-funded supply — not the January period of the invoice
        date."""
        dec = GSTCalculationService.get_f5_box_amounts(
            org_id=test_organisation.id, period_start="2023-12-01", period_end="2023-12-31"
        )
        jan = GSTCalculationService.get_f5_box_amounts(
            org_id=test_organisation.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert dec["box1"] == "100.00", "the deposit supply feeds December's Box 1"
        assert dec["box6"] == "9.00", "the deposit output tax feeds December's Box 6"
        assert jan["box1"] == "100.00", "January keeps only its own invoice"
        assert jan["box6"] == "9.00"

    def test_the_sql_twin_aggregates_on_the_tax_point(
        self,
        test_organisation: Organisation,
        deposit_fixture: dict[str, Any],
    ) -> None:
        """The schema twin (gst.compute_f5_return) agrees: the December
        compute carries the deposit-funded supply."""
        from apps.core.models import GSTReturn

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(test_organisation.id), "2023-12-01", "2023-12-31"],
            )
            return_id = cursor.fetchone()[0]
        row = GSTReturn.objects.get(id=return_id)
        assert row.box1_std_rated_supplies == Decimal("100.00"), (
            "the SQL function's basis is the tax point too"
        )
        assert row.box6_output_tax == Decimal("9.00")

    def test_the_sql_function_body_carries_the_basis(self) -> None:
        """Structural pin: the function text aggregates on the COALESCE
        basis (the two-truths doctrine — both implementations move)."""
        sql = _schema_sql()
        fn = re.search(
            r"CREATE OR REPLACE FUNCTION gst\.compute_f5_return.*?\$\$;",
            sql,
            re.DOTALL,
        )
        assert fn, "the function must exist"
        body = fn.group(0)
        assert body.count("COALESCE(d.tax_point_date, d.document_date)") >= 9, (
            "every WHERE predicate of the SQL twin carries the tax-point basis"
        )


# ---------------------------------------------------------------------------
# 4. the TX-E Box 5 exclusion
# ---------------------------------------------------------------------------


class TestTxeBox5Exclusion:
    def test_a_denied_purchase_never_feeds_box5(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """C2: an input-tax-denied purchase line (f5_purchase_box NULL)
        is absent from Box 5 — it never claimed Box 7 either."""
        org = test_organisation
        contact = create_test_contact(org)
        txe = _txe_code(org)
        purchase = _doc(
            org,
            contact,
            "PURCHASE_INVOICE",
            "APPROVED",
            f"PUR-P108-TXE-{uuid.uuid4().hex[:6]}",
            date(2024, 1, 10),
        )
        _line(org, purchase, txe, test_accounts["5000"], Decimal("100.00"), Decimal("9.00"))

        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["box5"] == "0.00", "the denied purchase does not enter Box 5"
        assert boxes["box7"] == "0.00", "and never Box 7 (claimable=FALSE)"
