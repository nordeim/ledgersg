"""P179 / Leg E (audit report 1's AUD-05 — the filing staleness gate
checks a different date basis from the one the F5 computation uses):

the staleness gate filters documents on ``issue_date`` (the
``document_date`` column) while the computation basis is
``COALESCE(tax_point_date, document_date)`` — and the payment
allocation flow (the IRAS earlier-of rule,
``payment_service.py:784-787``) moves a SALES document's
``tax_point_date`` BACK to an earlier payment date without touching
``issue_date``. Scenario: the June return is computed; then a payment
dated 28 June is allocated to an invoice dated 3 July — the invoice's
tax point moves INTO June and its ``updated_at`` is later than
``computed_at``, but the gate (inspecting only June-dated
``issue_date`` documents) does not see the change and the return FILES
with figures that omit that supply's output tax (Boxes 1/6
understated). Silent under-declaration on a statutory record.

The fix: the gate's document predicate moves to the computation's own
basis — ``tax_point_date`` in the period OR (``tax_point_date`` NULL
and ``issue_date`` in the period).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import (
    BankAccount,
    DocumentSequence,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
)
from tests.conftest import create_test_contact

# transaction=True (real commits): the staleness gate compares the DB's
# trigger-stamped ``updated_at`` (Postgres NOW() — the TRANSACTION START
# inside a wrapped test) against the Python-stamped ``computed_at``; in
# a single wrapped transaction the two clocks can never cross, so the
# scenario needs the production shape (each service call its own
# committed transaction).
pytestmark = pytest.mark.django_db(transaction=True)


def _base_return(org, *, status: str, computed_at=None) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 6, 1),
        period_end=date(2024, 6, 30),
        filing_due_date=date(2024, 6, 30) + timedelta(days=30),
        status=status,
        computed_at=computed_at,
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


@pytest.fixture
def moved_tax_point_fixture(
    test_organisation, test_user, test_accounts, test_fiscal_period
):
    """The AUD-05 world: a June COMPUTED return; a July-dated approved
    SALES invoice; the open fiscal periods (February/March 2024 + one
    covering today) so the allocation's clearing entries post; the bank
    account; the document sequences."""
    org = test_organisation
    for doc_type, prefix in [
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("PAYMENT_RECEIVED", "PAY-"),
        ("PAYMENT_MADE", "PAYM-"),
    ]:
        DocumentSequence.objects.get_or_create(
            org=org,
            document_type=doc_type,
            defaults={"prefix": prefix, "next_number": 1},
        )
    fy = test_fiscal_period.fiscal_year
    # June 2024 open — the 28-June payment's deposit entry posts there
    # (the fixture's own premise: the payment exists before the move).
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="June 2024",
        period_number=6,
        start_date=date(2024, 6, 1),
        end_date=date(2024, 6, 30),
        is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="July 2024",
        period_number=7,
        start_date=date(2024, 7, 1),
        end_date=date(2024, 7, 31),
        is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="August 2024",
        period_number=8,
        start_date=date(2024, 8, 1),
        end_date=date(2024, 8, 31),
        is_open=True,
    )
    _today = timezone.localdate()
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label=f"Today {_today.year}",
        period_number=9,
        start_date=_today.replace(day=1),
        end_date=_today.replace(day=28),
        is_open=True,
    )
    bank = BankAccount.objects.create(
        org=org,
        gl_account=test_accounts["1200"],
        account_name="P179 Staleness Bank",
        bank_name="Test Bank",
        account_number=f"001-{uuid.uuid4().int % 100000:05d}",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )
    contact = create_test_contact(org, is_customer=True)
    invoice = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"INV-P179-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 7, 3),
        due_date=date(2024, 8, 3),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    # transaction=True (real commits) + the SQL-first unmanaged models:
    # pytest-django's flush never touches the 7 domain schemas, so this
    # module owns its cleanup — the P147 precedent. The org delete must
    # bypass the journal immutability trigger (journal.line's
    # prevent_line_mutation raises on DELETE — a PRODUCTION doctrine the
    # test-DB teardown must not inherit), so the cleanup runs with
    # ``session_replication_role = replica`` (triggers + FK checks off —
    # the superuser test connection's own housekeeping mode): the org's
    # rows go, the world is gone, the next run starts clean.
    yield {
        "org": org,
        "user": test_user,
        "bank": bank,
        "contact": contact,
        "invoice": invoice,
    }
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SET session_replication_role = replica")
        cursor.execute(
            "DELETE FROM core.organisation WHERE id = %s", [str(org.id)]
        )
        cursor.execute("SET session_replication_role = DEFAULT")


class TestTheStalenessBasisP179:
    def test_a_tax_point_move_into_the_period_refuses_the_filing(
        self, moved_tax_point_fixture
    ):
        """RED at base: the payment is RECEIVED before the compute (its
        deposit entry predates computed_at — the journal half of the
        gate stays quiet); the ALLOCATION after the compute moves the
        3-July invoice's tax point to the 20-June payment date (the
        IRAS earlier-of move) — the June filing must refuse the stale
        computation (today it files with the understated Boxes 1/6)."""
        from apps.banking.services import PaymentService
        from apps.gst.services import GSTReturnService
        from common.exceptions import ValidationError

        fx = moved_tax_point_fixture
        # 1. the payment received FIRST (before the compute — the
        # deposit entry's created_at predates computed_at).
        payment = PaymentService.create_received(
            org_id=fx["org"].id,
            data={
                "contact_id": str(fx["contact"].id),
                "bank_account_id": str(fx["bank"].id),
                "payment_date": date(2024, 6, 20).isoformat(),
                "amount": "109.00",
                "currency": "SGD",
                "exchange_rate": "1.000000",
                "payment_method": "BANK_TRANSFER",
            },
            user_id=fx["user"].id,
        )
        # 2. the June return computed AFTER the receipt (the journal
        # half of the staleness gate stays quiet by construction).
        ret = _base_return(
            fx["org"],
            status="COMPUTED",
            computed_at=timezone.now() - timedelta(seconds=1),
        )
        # 3. the allocation AFTER the compute — the tax point moves
        # into June; the invoice's updated_at lands past computed_at.
        PaymentService.allocate(
            org_id=fx["org"].id,
            payment_id=payment.id,
            allocations=[
                {
                    "document_id": str(fx["invoice"].id),
                    "allocated_amount": Decimal("109.00"),
                }
            ],
            acknowledge_filed_period=False,
        )
        invoice = InvoiceDocument.objects.get(pk=fx["invoice"].pk)
        assert invoice.tax_point_date == date(2024, 6, 20), (
            "the fixture's own premise: the IRAS earlier-of move landed"
        )
        # 4. the filing of the June return must REFUSE (the staleness
        # gate sees the tax-point-basis write).
        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=fx["org"].id,
                return_id=ret.id,
                filed_by_id=fx["user"].id,
            )
        assert "recompute" in str(excinfo.value).lower(), (
            "the stale-computation refusal with its remedy"
        )

    def test_the_gate_source_uses_the_tax_point_basis(self) -> None:
        """The source pin: the staleness predicate reads the
        computation's own COALESCE basis (a Q(tax_point_date__range) |
        Q(tax_point_date__isnull, issue_date__range) shape), never a
        bare issue_date filter."""
        from pathlib import Path

        source = Path("apps/gst/services/return_service.py").read_text(
            encoding="utf-8"
        )
        body = source.split("def file_return")[1].split("\n    def ")[0]
        stale_block = body.split("the staleness gate")[1].split("review gate")[0]
        assert "tax_point_date__range" in stale_block, (
            "the gate's predicate carries the tax-point half of the basis"
        )
        assert (
            "tax_point_date__isnull=True" in stale_block
            and "issue_date__range" in stale_block
        ), "the NULL-fallback half (the COALESCE mirror)"
        assert "issue_date__gte" not in stale_block, (
            "the bare issue_date filter is gone (AUD-05)"
        )
