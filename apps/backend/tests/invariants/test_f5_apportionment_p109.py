"""P109/A+B — the partial-exemption apportionment batch (schema v1.2.17).

R1-M-02 (re-validated 2026-12-07 against the P108 code): the audits'
biggest open statutory gap — no input-tax apportionment for
partially-exempt businesses. The statutory basis re-verified THIS
session against the primary source (IRAS e-Tax Guide *GST: Partial
Exemption and Input Tax Recovery*, 6th ed., fetched + text-extracted):

- para 2.4 — residual input tax is "input tax that cannot be directly
  identified as incurred in the making of either taxable or exempt
  supplies"; it "has to be apportioned" ("input tax apportionment");
- the standard method — apportion the residual using **(Value of
  taxable supplies / Value of total supplies)**;
- para 7.2 — the ratio "must be rounded off to the nearest whole
  number" (the worked examples: 95%; 86.48% → 86%);
- para 3.2 (reg 28, the De Minimis rule) — the total value of all
  exempt supplies ≤ **an average of $40,000 a month** AND ≤ **5% of
  the total value of all taxable and exempt supplies** → all input
  tax claimable (reg 26/27 disallowed still excluded).

The contract this file pins (RED first, then GREEN):

- **The schema (v1.2.17)**: `gst.tax_code` gains
  `is_residual_input_tax` + the TX-RE system seed (residual: Box 5
  YES, Box 7 never by code — the claim is the ratio's job);
  `gst.return` gains the attribution block (`residual_input_tax`,
  `apportionment_rate`, `apportioned_input_tax`,
  `de_minimis_satisfied`); the P109 idempotent block ships both;
  **35 domain objects / 117 policies UNCHANGED**.
- **The raw pool**: `get_f5_box_amounts` exposes the residual GST
  total (base columns, tax-point basis, posting types, signs — the
  standing conventions); raw Box 7 keeps the claimable-only shape
  (a residual code is is_claimable = FALSE — excluded by
  construction, the fail-closed posture).
- **The application**: `generate_f5` applies the standard method
  under its row lock — Box 7 gains the apportioned residual, Box 8
  (and 18/20) recompute after the addition, and the four attribution
  columns land on the row (the stored workings the audit demanded).
- **The de-minimis flag**: the reg-28 test computed from the
  return's own boxes — disclosure only, never an auto-claim.
- **The SQL twin parity**: `gst.compute_f5_return` carries the same
  seams (the residual query, the ROUND rate, the apportioned Box 7,
  the four INSERT columns) — two truths, one basis.
- **The GL invariant extension**: the P106 posting split keeps a
  residual code's GST in the expense cost (fail-closed) — so the
  reconciliation reads `∑GL(1600) + apportioned == Box 7` pre-filing
  (P310: the FILING seam now posts the adjustment itself — Dr 1600 /
  Cr the pool's expense accounts — so after every FILED return the
  reconciliation tightens to `∑GL(1600) == Box 7`; the operator
  journal remains the backstop for a closed-period filing).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from uuid import UUID

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTCalculationService, GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _residual_code(org: Organisation, **kwargs: Any) -> TaxCode:
    """A TX-RE mirror: input, 9%, non-claimable, Box 5, residual."""
    defaults = {
        "org": org,
        "code": f"TR{uuid_hex()}",
        "name": "TX-RE mirror",
        "description": "Residual input tax (apportioned)",
        "rate": Decimal("0.09"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "is_claimable": False,
        "is_residual_input_tax": True,
        "f5_purchase_box": 5,
        "f5_tax_box": 7,
        "is_active": True,
        "effective_from": date(2024, 1, 1),
    }
    defaults.update(kwargs)
    return TaxCode.objects.create(**defaults)


def uuid_hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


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
        description="P109 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=amount,
        gst_amount=gst,
        total_amount=amount + gst,
        base_line_amount=amount,
        base_gst_amount=gst,
    )


def _purchase(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    issue: date = date(2024, 1, 10),
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        issue_date=issue,
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"PUR-P109-{uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _sale(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    issue: date = date(2024, 1, 15),
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=issue,
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P109-{uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _es_code(org: Organisation) -> TaxCode:
    """An exempt-supply output code (Box 3)."""
    return TaxCode.objects.create(
        org=org,
        code=f"ES{uuid_hex()}",
        name="Exempt mirror",
        description="Exempt supply",
        rate=Decimal("0.0000"),
        is_gst_charged=False,
        is_input=False,
        is_output=True,
        is_claimable=True,
        f5_supply_box=3,
        f5_tax_box=None,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _sr_code(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org,
        code=f"SR{uuid_hex()}",
        name="SR mirror",
        description="Standard-rated supply",
        rate=Decimal("0.0900"),
        is_gst_charged=True,
        is_input=False,
        is_output=True,
        is_claimable=True,
        f5_supply_box=1,
        f5_tax_box=6,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _tx_code(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org,
        code=f"TX{uuid_hex()}",
        name="TX mirror",
        description="Taxable purchase",
        rate=Decimal("0.0900"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=True,
        f5_purchase_box=5,
        f5_tax_box=7,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _draft_return(
    org: Organisation,
    start: date = date(2024, 1, 1),
    end: date = date(2024, 1, 31),
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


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


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.17)
# ---------------------------------------------------------------------------


class TestSchemaP109:
    def test_the_schema_header_is_v1217(self) -> None:
        # P110 in-step: v1.2.17 -> v1.2.18 (the fresh-boot ordering fix —
        # the derived-version doctrine). P111 in-step: v1.2.18 ->
        # v1.2.19. P119 in-step: v1.2.19 -> v1.2.20 (the statutory-record
        # immutability layer). P120 in-step: v1.2.20 -> v1.2.21 (the
        # reverse-charge attribution). P121 in-step: v1.2.21 -> v1.2.22
        # (the period-lock DB trigger).
        header = re.search(r"Version:\s+([\d.]+)", _schema_sql())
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
        # P310 in-step: the v1.2.102 apportionment-posting rung re-pin
        # (journal.entry.source_type gains GST_APPORTIONMENT — the
        # filing seam's adjustment provenance).
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version (v1.2.31)"
        )

    def test_the_changelog_carries_the_v1217_row(self) -> None:
        assert "v1.2.17 (2026-12-07)" in _schema_sql(), (
            "the VERSION CHANGELOG must document the P109 apportionment batch"
        )

    def test_tax_code_gains_the_residual_flag(self) -> None:
        sql = _schema_sql()
        assert "is_residual_input_tax" in sql, (
            "gst.tax_code must carry the residual flag"
        )
        m = re.search(
            r"is_residual_input_tax\s+BOOLEAN\s+NOT NULL\s+DEFAULT FALSE",
            sql,
        )
        assert m, "the inline column must be NOT NULL DEFAULT FALSE"

    def test_the_txre_system_seed_is_present(self) -> None:
        sql = _schema_sql()
        assert "'TX-RE'" in sql, "the TX-RE residual code must be seeded"
        # the seed carries the Box 5 purchase box (unlike TX-E's NULL —
        # residual purchases BELONG in Box 5) and the residual flag
        # P123 in-step: the catalogue seed gained the name column (the
        # pre-P123 rows carried only code + description before the rate)
        txre_block = re.search(
            r"\('TX-RE',\s*'[^']+',\s*'[^']+',\s*0\.0900,.*?\);", sql, re.DOTALL
        )
        assert txre_block, "the TX-RE seed row must parse"

    def test_the_return_table_gains_the_attribution_block(
        self,
        test_organisation: Organisation,
) -> None:
        names = {
            row[0]
            for row in _columns("gst", "return")
        }
        for column in (
            "residual_input_tax",
            "apportionment_rate",
            "apportioned_input_tax",
            "de_minimis_satisfied",
        ):
            assert column in names, f"gst.return.{column} must exist"

    def test_the_apportionment_rate_is_a_bounded_whole_percent(self) -> None:
        sql = _schema_sql()
        assert "chk_apportionment_rate" in sql, (
            "the rate CHECK must exist (0..100 — the whole percent)"
        )
        m = re.search(
            r"CONSTRAINT chk_apportionment_rate CHECK \([^)]*\)", sql
        )
        assert m and "100" in m.group(0), "the bound must be 0..100"

    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P109 batch is columns + a seed row: the object and policy
        counts are UNCHANGED. The object count derives from the schema
        FILE (the P91 doctrine — Django's migrate adds core-schema
        infra tables at suite time, so a live count is order-dependent);
        the live policy pin filters the seven domain schemas."""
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

    def test_the_idempotent_block_ships_the_upgrade_path(self) -> None:
        sql = _schema_sql()
        block = re.search(
            r"-- P109\..*?(?=\n--\s*\n--\s*P10|\Z)", sql, re.DOTALL
        )
        assert block, "the P109 idempotent block must exist"
        body = block.group(0)
        for statement in (
            "ALTER TABLE gst.tax_code\n    ADD COLUMN IF NOT EXISTS is_residual_input_tax",
            "ALTER TABLE gst.return\n    ADD COLUMN IF NOT EXISTS residual_input_tax",
            "ADD COLUMN IF NOT EXISTS apportionment_rate",
            "ADD COLUMN IF NOT EXISTS apportioned_input_tax",
            "ADD COLUMN IF NOT EXISTS de_minimis_satisfied",
            "WHERE NOT EXISTS",
        ):
            assert statement in body, f"the block must ship: {statement}"


def _columns(schema: str, table: str) -> list[tuple[Any, ...]]:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT column_name, data_type, column_default, is_nullable "
            "FROM information_schema.columns "
            "WHERE table_schema = %s AND table_name = %s",
            [schema, table],
        )
        rows: list[tuple[Any, ...]] = list(cursor.fetchall())
        return rows


# ---------------------------------------------------------------------------
# 2. the residual pool (the raw aggregation)
# ---------------------------------------------------------------------------


class TestResidualPool:
    def test_a_residual_line_never_claims_box7_rawly(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _purchase(
            org, contact, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["box7"] == "0.00", "the residual GST never claims Box 7 by code"
        assert boxes["residual_input_tax"] == "9.00", (
            "the raw pool exposes the residual GST total"
        )

    def test_a_residual_purchase_feeds_box5(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _purchase(
            org, contact, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["box5"] == "100.00", (
            "residual purchases BELONG in Box 5 (the TX-E contrast)"
        )

    def test_a_residual_credit_note_nets_the_pool(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        code = _residual_code(org)
        _purchase(org, contact, code, test_accounts["5000"], Decimal("100.00"), Decimal("9.00"))
        credit = create_test_invoice(
            org,
            contact,
            document_type="PURCHASE_CREDIT_NOTE",
            issue_date=date(2024, 1, 20),
            due_date=date(2024, 2, 20),
            status="APPROVED",
            total_excl=Decimal("40.00"),
            gst_total=Decimal("3.60"),
            total_incl=Decimal("43.60"),
            document_number=f"CRN-P109-{uuid_hex()}",
            currency="SGD",
        )
        _line(org, credit, code, test_accounts["5000"], Decimal("40.00"), Decimal("3.60"))
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["residual_input_tax"] == "5.40", (
            "credit notes net the residual pool (the sign column)"
        )

    def test_a_plain_claimable_purchase_does_not_feed_the_pool(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        _purchase(
            org, contact, _tx_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["residual_input_tax"] == "0.00"
        assert boxes["box7"] == "9.00"


# ---------------------------------------------------------------------------
# 3. the standard method (the rate math — IRAS para 7.2)
# ---------------------------------------------------------------------------


class TestTheStandardMethod:
    def test_the_guide_own_example_rounds_down_to_the_whole_percent(self) -> None:
        # 1,000,000 taxable / 1,065,000 total → 93.90…% → 94
        rate, apportioned = GSTCalculationService.compute_apportionment(
            taxable=Decimal("1000000.00"),
            exempt=Decimal("65000.00"),
            residual=Decimal("700.00"),
        )
        assert rate == 94
        assert apportioned == Decimal("658.00"), "700 × 94% = 658"

    def test_the_half_rounds_up(self) -> None:
        rate, _ = GSTCalculationService.compute_apportionment(
            taxable=Decimal("94.50"),
            exempt=Decimal("5.50"),
            residual=Decimal("10.00"),
        )
        assert rate == 95, "94.5 → 95 (nearest whole, half up)"

    def test_the_8648_example_rounds_to_86(self) -> None:
        # the guide's own worked example: 86.48% → 86%
        rate, _ = GSTCalculationService.compute_apportionment(
            taxable=Decimal("4600000.00"),
            exempt=Decimal("719000.00"),
            residual=Decimal("100.00"),
        )
        assert rate == 86

    def test_no_exempt_supplies_gives_the_full_rate(self) -> None:
        rate, apportioned = GSTCalculationService.compute_apportionment(
            taxable=Decimal("1000.00"),
            exempt=Decimal("0.00"),
            residual=Decimal("9.00"),
        )
        assert rate == 100
        assert apportioned == Decimal("9.00")

    def test_exempt_only_gives_the_zero_rate(self) -> None:
        rate, apportioned = GSTCalculationService.compute_apportionment(
            taxable=Decimal("0.00"),
            exempt=Decimal("1000.00"),
            residual=Decimal("9.00"),
        )
        assert rate == 0
        assert apportioned == Decimal("0.00")

    def test_no_supplies_at_all_leaves_the_rate_unset(self) -> None:
        rate, apportioned = GSTCalculationService.compute_apportionment(
            taxable=Decimal("0.00"),
            exempt=Decimal("0.00"),
            residual=Decimal("9.00"),
        )
        assert rate is None, "no supplies — no attribution basis (fail-closed)"
        assert apportioned == Decimal("0.00")

    def test_the_apportioned_amount_quantizes_to_the_cent(self) -> None:
        rate, apportioned = GSTCalculationService.compute_apportionment(
            taxable=Decimal("1.00"),
            exempt=Decimal("1.00"),
            residual=Decimal("0.01"),
        )
        assert rate == 50
        assert apportioned == Decimal("0.01"), "0.01 × 50% = 0.005 → 0.01 (HALF_UP)"


# ---------------------------------------------------------------------------
# 4. the de-minimis flag (reg 28 — the disclosure)
# ---------------------------------------------------------------------------


class TestDeMinimisFlag:
    def test_within_both_thresholds_sets_the_flag(self) -> None:
        assert GSTCalculationService.compute_de_minimis(
            exempt=Decimal("1000.00"),
            taxable=Decimal("100000.00"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
        )

    def test_exactly_five_percent_satisfies_the_rule(self) -> None:
        # 5,000 / 100,000 = exactly 5% — "does not exceed" includes the boundary
        assert GSTCalculationService.compute_de_minimis(
            exempt=Decimal("5000.00"),
            taxable=Decimal("95000.00"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
        )

    def test_over_five_percent_fails(self) -> None:
        assert not GSTCalculationService.compute_de_minimis(
            exempt=Decimal("5000.01"),
            taxable=Decimal("94999.99"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
        )

    def test_the_40k_average_is_per_month_of_the_period(self) -> None:
        # a QUARTER (Jan–Mar): the average is measured over 3 months —
        # 130,000 / 3 > 40,000 fails; 120,000 / 3 = 40,000 satisfies
        # (with the ratio leg also satisfied: 120,000 / 2,500,000 = 4.8%)
        assert not GSTCalculationService.compute_de_minimis(
            exempt=Decimal("130000.00"),
            taxable=Decimal("1000000.00"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 3, 31),
        )
        assert GSTCalculationService.compute_de_minimis(
            exempt=Decimal("120000.00"),
            taxable=Decimal("2380000.00"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 3, 31),
        )

    def test_no_exempt_supplies_never_sets_the_flag(self) -> None:
        assert not GSTCalculationService.compute_de_minimis(
            exempt=Decimal("0.00"),
            taxable=Decimal("100000.00"),
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
        )


# ---------------------------------------------------------------------------
# 5. generate_f5 — the application under the row lock
# ---------------------------------------------------------------------------


class TestGenerateF5AppliesApportionment:
    def test_box7_gains_the_apportioned_residual(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        customer = create_test_contact(org, is_customer=True)
        supplier = create_test_contact(org, is_customer=False)
        # the book: SR sale 1,000 + 90; ES sale 650 (exempt); TX purchase
        # 200 + 18; TX-RE purchase 100 + 9 (residual)
        _sale(
            org, customer, _sr_code(org), test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _sale(
            org, customer, _es_code(org), test_accounts["4000"],
            Decimal("650.00"), Decimal("0.00"),
        )
        _purchase(
            org, supplier, _tx_code(org), test_accounts["5000"],
            Decimal("200.00"), Decimal("18.00"),
        )
        _purchase(
            org, supplier, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )

        row = _draft_return(org)
        # P193 in-step re-aim: the 18 = 8 restatement is the IGDS
        # organisation's derivation (report 2's H-03 — the general filer
        # leaves the IGDS section blank); this row's arithmetic (the
        # apportionment itself) is unchanged under either flag, the
        # restatement identity needs the IGDS org.
        org.igds_approved = True
        # P221 in-step: the flip carries its evidence (chk_igds_evidence)
        org.igds_approval_reference = "IGDS-P109-0001"
        org.igds_approval_date = date(2026, 1, 1)
        org.save(
            update_fields=[
                "igds_approved",
                "igds_approval_reference",
                "igds_approval_date",
            ]
        )
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)

        # taxable 1,000 / total 1,650 → 60.61% → 61 (nearest whole)
        assert result.apportionment_rate == 61
        # residual 9.00 × 61% = 5.49
        assert result.residual_input_tax == Decimal("9.0000")
        assert result.apportioned_input_tax == Decimal("5.49")
        # Box 7 = the claimable 18.00 + the apportioned 5.49
        assert result.box7_input_tax_claimable == Decimal("23.4900")
        # Box 8 recomputes AFTER the addition (the DB CHECK pins it)
        assert result.box8_net_gst == Decimal("90.00") - Decimal("23.49")
        assert result.box18_net_gst_copy == result.box8_net_gst

    def test_the_attribution_block_lands_on_the_row(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        customer = create_test_contact(org, is_customer=True)
        supplier = create_test_contact(org, is_customer=False)
        _sale(
            org, customer, _sr_code(org), test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _sale(
            org, customer, _es_code(org), test_accounts["4000"],
            Decimal("650.00"), Decimal("0.00"),
        )
        _purchase(
            org, supplier, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        fresh = GSTReturn.objects.get(id=result.id)
        assert fresh.residual_input_tax == Decimal("9.0000")
        assert fresh.apportionment_rate == 61
        assert fresh.apportioned_input_tax == Decimal("5.49")
        assert fresh.status == "COMPUTED"

    def test_the_de_minimis_flag_is_stored_when_satisfied(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        customer = create_test_contact(org, is_customer=True)
        supplier = create_test_contact(org, is_customer=False)
        # exempt 1,000 vs taxable 100,000 → 0.99% < 5%, 1,000 < 40,000/mo
        _sale(
            org, customer, _sr_code(org), test_accounts["4000"],
            Decimal("100000.00"), Decimal("9000.00"),
        )
        _sale(
            org, customer, _es_code(org), test_accounts["4000"],
            Decimal("1000.00"), Decimal("0.00"),
        )
        _purchase(
            org, supplier, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert result.de_minimis_satisfied is True
        # the flag DISCLOSES; the computed Box 7 keeps the apportioned figure
        assert result.apportionment_rate == 99
        assert result.box7_input_tax_claimable == Decimal("8.91")

    def test_zero_supplies_leaves_the_rate_unset(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        supplier = create_test_contact(org, is_customer=False)
        _purchase(
            org, supplier, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert result.apportionment_rate is None
        assert result.apportioned_input_tax == Decimal("0.0000")
        assert result.box7_input_tax_claimable == Decimal("0.0000")

    def test_a_return_without_residual_codes_keeps_the_old_shape(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        supplier = create_test_contact(org, is_customer=False)
        _purchase(
            org, supplier, _tx_code(org), test_accounts["5000"],
            Decimal("200.00"), Decimal("18.00"),
        )

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert result.box7_input_tax_claimable == Decimal("18.0000")
        assert result.residual_input_tax == Decimal("0.0000")
        assert result.apportioned_input_tax == Decimal("0.0000")


# ---------------------------------------------------------------------------
# 6. the SQL twin parity (two truths, one basis)
# ---------------------------------------------------------------------------


class TestSqlTwinParity:
    def test_the_twin_aggregates_the_residual_and_apportions(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
) -> None:
        org = test_organisation
        customer = create_test_contact(org, is_customer=True)
        supplier = create_test_contact(org, is_customer=False)
        _sale(
            org, customer, _sr_code(org), test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        _sale(
            org, customer, _es_code(org), test_accounts["4000"],
            Decimal("650.00"), Decimal("0.00"),
        )
        _purchase(
            org, supplier, _tx_code(org), test_accounts["5000"],
            Decimal("200.00"), Decimal("18.00"),
        )
        _purchase(
            org, supplier, _residual_code(org), test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(org.id), "2024-01-01", "2024-01-31"],
            )
            return_id = cursor.fetchone()[0]
        row = GSTReturn.objects.get(id=return_id)
        assert row.residual_input_tax == Decimal("9.0000")
        assert row.apportionment_rate == 61
        assert row.apportioned_input_tax == Decimal("5.49")
        assert row.box7_input_tax_claimable == Decimal("23.4900"), (
            "the twin's Box 7 includes the apportioned residual"
        )
        assert row.box8_net_gst == Decimal("66.5100")

    def test_the_twin_function_body_carries_the_seams(self) -> None:
        sql = _schema_sql()
        fn = re.search(
            r"CREATE OR REPLACE FUNCTION gst\.compute_f5_return.*?\$\$;",
            sql,
            re.DOTALL,
        )
        assert fn, "the function must exist"
        body = fn.group(0)
        assert "is_residual_input_tax" in body, (
            "the twin must aggregate the residual pool"
        )
        assert "v_apportioned" in body, "the twin must apply the apportionment"
        assert "de_minimis" in body.lower(), "the twin must compute the reg-28 flag"


# ---------------------------------------------------------------------------
# 7. the GL↔F5 invariant extension (the P106 doctrine, residual-aware)
# ---------------------------------------------------------------------------


class TestGlF5ResidualInvariant:
    def test_gst_input_plus_apportioned_equals_box7(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
) -> None:
        """The P106 posting split capitalises a residual code's GST into
        the expense cost (fail-closed: no attribution, no 1600 leg) —
        so the reconciliation reads ∑GL(1600) + apportioned == Box 7.
        The operator books the input-tax adjustment journal to move the
        claimable portion (the IRAS annual-adjustment practice)."""
        from apps.journal.services import JournalService

        org = test_organisation
        supplier = create_test_contact(org, is_customer=False)
        customer = create_test_contact(org, is_customer=True)

        tx = _tx_code(org)
        txre = _residual_code(org)
        sale = _sale(
            org, customer, _sr_code(org), test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        exempt_sale = _sale(
            org, customer, _es_code(org), test_accounts["4000"],
            Decimal("650.00"), Decimal("0.00"),
        )
        p_tx = _purchase(
            org, supplier, tx, test_accounts["5000"],
            Decimal("200.00"), Decimal("18.00"),
        )
        p_txre = _purchase(
            org, supplier, txre, test_accounts["5000"],
            Decimal("100.00"), Decimal("9.00"),
        )
        for doc in (sale, exempt_sale, p_tx, p_txre):
            JournalService.post_invoice(org.id, doc, user_id=test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)

        gl_1600 = _gl(org.id, "1600")
        # GL 1600 carries the CLAIMABLE leg only (18.00); the residual
        # GST sits in the expense (5100-family account 5000) until the
        # operator adjustment
        assert gl_1600 == Decimal("18.00")
        assert gl_1600 + result.apportioned_input_tax == result.box7_input_tax_claimable, (
            "the residual-aware reconciliation: ∑GL(1600) + apportioned == Box 7"
        )
