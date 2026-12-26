"""P310 (Wave C) — the GL↔F5 apportionment truth: the filing seam
posts the adjustment (schema rung v1.2.102).

The 2026-12-26 audit reports 4/5's H-02/H-03 row (r4 verified live,
r5 prior-live): the F5 apportionment grows Box 7 by the apportioned
residual (return_service:1464) while the GL NEVER re-classes it —
the residual GST was capitalised into expense at posting (the P106
fail-closed split), so after a filing the ledger's 1600 misses the
apportioned amount exactly. r4's live exhibit: ledger 180 vs Box 7
264.60 — the 84.60 delta.

The fix lands the P109 register's own language ("the operator books
the input-tax adjustment journal") at the platform seam: the FILING
posts the adjustment (Dr 1600 / Cr the pool's expense accounts
pro-rata, largest-remainder to the exact total), the AMENDMENT posts
its reversal, and the reconciliation becomes ∑GL(1600) == Box 7
after every FILED return (the audit's own demanded test).
"""

from __future__ import annotations

import calendar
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
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTReturnService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def uuid_hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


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
        return Decimal(cursor.fetchone()[0]) or Decimal("0.00")


def _residual_code(org: Organisation, **kwargs: Any) -> TaxCode:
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


def _tx_code(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org,
        code=f"TX{uuid_hex()}",
        name="TX mirror",
        description="Standard input tax",
        rate=Decimal("0.09"),
        is_gst_charged=True,
        is_input=True,
        is_output=False,
        is_claimable=True,
        f5_purchase_box=5,
        f5_tax_box=7,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _es_code(org: Organisation) -> TaxCode:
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


def _line(
    org: Organisation,
    doc: InvoiceDocument,
    tax_code: TaxCode,
    account: Account,
    amount: Decimal,
    gst: Decimal,
    line_number: int = 1,
) -> None:
    from apps.core.models import InvoiceLine

    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=line_number,
        description="P310 line",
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
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"PUR-P310-{uuid_hex()}",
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
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P310-{uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _current_period(org: Organisation) -> FiscalPeriod:
    """An OPEN fiscal period covering TODAY (the filing-day posting
    target — the IRAS later-period adjustment practice: the GST-locked
    January period cannot carry the entry, the filing day's open
    books do)."""
    from django.utils import timezone

    from apps.core.models import FiscalYear

    today = timezone.localdate()
    fy, _ = FiscalYear.objects.get_or_create(
        org=org,
        label=f"FY{today.year}",
        defaults={
            "start_date": date(today.year, 1, 1),
            "end_date": date(today.year, 12, 31),
            "is_closed": False,
        },
    )
    period, _ = FiscalPeriod.objects.get_or_create(
        org=org,
        fiscal_year=fy,
        label=f"Current {today.strftime('%Y-%m')}",
        period_number=today.month,
        defaults={
            "start_date": today.replace(day=1),
            "end_date": date(
                today.year, today.month,
                calendar.monthrange(today.year, today.month)[1],
            ),
            "is_open": True,
        },
    )
    return period


def _draft_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


def _fixture(
    org: Organisation,
    accounts: dict[str, Account],
) -> tuple[InvoiceDocument, InvoiceDocument, InvoiceDocument, InvoiceDocument]:
    """The P109-class apportioning fixture: taxable 1000 + exempt 650
    supplies, a claimable TX purchase (18.00) and a TX-RE residual
    purchase (9.00) — the apportionment rate 1000/1650 = 61% →
    apportioned = round(9.00 × 61%) = 5.49."""
    supplier = create_test_contact(org, is_customer=False)
    customer = create_test_contact(org, is_customer=True)
    revenue = accounts["4000"]
    expense = accounts["5000"]

    sale = _sale(org, customer, _sr_code(org), revenue,
                 Decimal("1000.00"), Decimal("90.00"))
    exempt = _sale(org, customer, _es_code(org), revenue,
                   Decimal("650.00"), Decimal("0.00"))
    p_tx = _purchase(org, supplier, _tx_code(org), expense,
                     Decimal("200.00"), Decimal("18.00"))
    p_txre = _purchase(org, supplier, _residual_code(org), expense,
                       Decimal("100.00"), Decimal("9.00"))
    return sale, exempt, p_tx, p_txre


def _post_all(
    org: Organisation,
    docs: tuple[InvoiceDocument, ...],
    user_id: Any,
) -> None:
    for doc in docs:
        JournalService.post_invoice(org.id, doc, user_id=user_id)


class TestTheSchemaRungP310:
    def test_a1_the_schema_file_carries_the_v1_2_102_rung(self) -> None:
        """The CHECK gains GST_APPORTIONMENT; the banner pair reads
        v1.2.102; the §13 ladder block exists."""
        schema = _schema_sql()
        assert "GST_APPORTIONMENT" in schema, (
            "the source_type CHECK must carry the apportionment value"
        )
        assert schema.count("v1.2.102") >= 2, (
            "the banner pair (top AND end) must read v1.2.102"
        )
        assert "RUNG v1.2.102" in schema, "the §13 ladder block"

    def test_a2_the_live_db_carries_the_extended_check(self) -> None:
        """The live test DB's entry_source_type_check carries the new
        value (the rung applied — the p294/p295 convention)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'journal.entry'::regclass "
                "AND conname = 'entry_source_type_check'"
            )
            row = cursor.fetchone()
        assert row is not None and "GST_APPORTIONMENT" in row[0]


class TestTheFilingSeamAdjustment:
    def test_b1_the_filing_posts_the_reconciliation(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The audit's own demanded test: after a FILED return,
        ∑GL(1600) == Box 7 and ∑GL(2600) == Box 6 — the apportioned
        residual re-classes from expense to GST Input at the filing
        seam (RED at HEAD: the ledger misses the apportioned amount
        exactly — r4's live 84.60 exhibit class)."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0, "the fixture must apportion"

        gl_1600_pre = _gl(org.id, "1600")
        assert gl_1600_pre + apportioned == result.box7_input_tax_claimable, (
            "the pre-filing posture (the P106 doctrine, residual-aware)"
        )

        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P310-1",
        )
        assert filed.status == "FILED"

        gl_1600 = _gl(org.id, "1600")
        gl_2600 = _gl(org.id, "2600")
        assert gl_1600 == result.box7_input_tax_claimable, (
            "∑GL(1600) == Box 7 after the filing seam posts the adjustment"
        )
        assert gl_2600 == -(result.box6_output_tax), (
            "∑GL(2600) == −Box 6 — the liability's credit-balance "
            "movement (Dr − Cr) mirrors the output tax owed; the "
            "adjustment touches 1600 and the expense only"
        )

    def test_b2_the_amendment_reverses_the_adjustment(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The amendment seam posts the reversal — the corrections-
        are-reversals doctrine: after AMENDED, the apportionment
        entry's legs are reversed (the expense carries the residual
        cost again, 1600 back to the claimable-only figure)."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0
        GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P310-2",
        )
        gl_1600_filed = _gl(org.id, "1600")

        amended = GSTReturnService.amend_return(
            org_id=org.id, return_id=row.id,
            reason="P310 test amendment", filer_id=test_user.id,
        )
        assert amended.status == "AMENDED"
        assert _gl(org.id, "1600") == gl_1600_filed - apportioned, (
            "the reversal returns the apportioned amount to the expense — "
            "the corrections-are-reversals doctrine"
        )

    def test_b3_the_adjustment_entrys_own_shape(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The entry's provenance: source_type GST_APPORTIONMENT,
        source_id the return's id — the honest statutory posting
        (never MANUAL-laundered), balanced legs."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P310-3",
        )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT e.id, e.source_type, e.source_id, "
                "count(l.id) AS lines, "
                "SUM(l.debit) AS dr, SUM(l.credit) AS cr "
                "FROM journal.entry e LEFT JOIN journal.line l "
                "ON l.entry_id = e.id "
                "WHERE e.org_id = %s AND e.source_type = 'GST_APPORTIONMENT' "
                "GROUP BY e.id, e.source_type, e.source_id",
                [str(org.id)],
            )
            entries = cursor.fetchall()
        assert len(entries) == 1, "exactly one apportionment entry per return"
        entry = entries[0]
        assert str(entry[2]) == str(row.id), "the source_id is the return"
        assert Decimal(entry[4]) == Decimal(entry[5]) > 0, "balanced legs"
