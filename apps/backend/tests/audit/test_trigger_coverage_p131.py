"""P131 — the audit-coverage banking/invoicing rung (audit 2's M-01,
the first ladder rung).

The 2026-12-08 independent audit (report 2, finding M-01, Medium):
"DB audit coverage 14 of ~36 mutating tables … ~22 tables still
app-emit-only … Fix: continue ladder documents → journals → payments
→ banking, each with a RED-first direct-SQL test." Documents,
journals and payments have carried triggers since the P11 era; the
un-covered seam in the audit's own ladder order is the banking domain
plus the invoicing remainder.

P131 lands the four triggers (schema v1.2.27): banking.bank_account
(the import + reconciliation anchor), banking.bank_transaction (the
imported statement rows), banking.payment_allocation (the
cash-application movements) + invoicing.document_attachment (the
supporting files) — each the SAME generic SECURITY DEFINER
audit.log_change() the P126 six ride, re-added via DROP+CREATE (the
§13-ladder idempotence pattern). DB audit coverage: 14 → 18 tables.
"""

from __future__ import annotations

import uuid as _uuid
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection

from apps.core.models import AuditEventLog

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the four P131 tables: (trigger name, entity_table the audit row carries)
THE_FOUR = [
    ("trg_audit_bank_account", "bank_account"),
    ("trg_audit_bank_transaction", "bank_transaction"),
    ("trg_audit_payment_allocation", "payment_allocation"),
    ("trg_audit_document_attachment", "document_attachment"),
]


def _audit_rows(table: str) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(entity_table=table).order_by("id")
    )


def _bank_account(org, gl_account):
    from apps.core.models import BankAccount

    uid = _uuid.uuid4().hex[:8]
    return BankAccount.objects.create(
        org=org,
        account_name=f"DBS Current {uid}",
        bank_name="DBS",
        account_number=f"{uid}1234",
        gl_account=gl_account,
        currency="SGD",
        paynow_type=None,  # the P114 convention: NULL passes the CHECK
        is_active=True,
    )


# ---------------------------------------------------------------------------
# 1. the schema census — the four triggers ship, idempotent
# ---------------------------------------------------------------------------


class TestTheSchemaCensusP131:
    def test_the_four_triggers_exist_in_the_schema(self) -> None:
        """The drift pin: all four P131 triggers ship in
        database_schema.sql, each behind its §13-ladder idempotence
        DROP (the P119/P126 re-run contract)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for trigger, _table in THE_FOUR:
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent — no DROP IF EXISTS)"
            )
            assert f"CREATE TRIGGER {trigger}" in text, f"{trigger} missing"

    def test_the_changelog_names_v127(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "v1.2.27 (2026-12-08)" in text, (
            "the v1.2.27 changelog entry is missing"
        )
        assert "v1.2.28 (2026-12-08)" in text, (
            "the v1.2.28 changelog entry is missing (the P132 in-step)"
        )

    def test_the_live_db_carries_all_four_triggers(self) -> None:
        """The live census: the four triggers exist on the tables (the
        rung-applied DB — the same assertion shape as the P126
        coverage gate)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgname FROM pg_trigger WHERE tgname IN "
                "('trg_audit_bank_account','trg_audit_bank_transaction',"
                "'trg_audit_payment_allocation','trg_audit_document_attachment')"
            )
            names = {row[0] for row in cursor.fetchall()}
        assert names == {t for t, _ in THE_FOUR}, (
            f"the live DB trigger census — got {sorted(names)}"
        )


# ---------------------------------------------------------------------------
# 2. the per-table evidence — the audit's own direct-writer tests
# ---------------------------------------------------------------------------


class TestBankAccountCoverage:
    def test_the_create_update_delete_rows_land(self, test_organisation, test_accounts) -> None:
        """The direct-ORM writer on banking.bank_account: CREATE +
        UPDATE + DELETE each land the audit row, org-attributed, with
        the changed-field diff on the UPDATE."""
        org = test_organisation
        account = _bank_account(org, test_accounts["1200"])

        rows = _audit_rows("bank_account")
        assert any(
            r.action == "CREATE" and r.entity_id == account.id for r in rows
        ), "the CREATE row"

        account.account_name = "DBS Current (renamed)"
        account.save(update_fields=["account_name"])
        rows = _audit_rows("bank_account")
        update = [
            r for r in rows
            if r.action == "UPDATE" and r.entity_id == account.id
        ]
        assert update, "the UPDATE row"
        assert "account_name" in (update[-1].changed_fields or [])
        assert update[-1].org_id == org.id, "the org attribution"

        # Django nulls the instance pk after delete() — capture it first
        account_id = account.id
        account.delete()
        rows = _audit_rows("bank_account")
        assert any(
            r.action == "DELETE" and r.entity_id == account_id for r in rows
        ), "the DELETE row survives as evidence"


class TestBankTransactionCoverage:
    def test_the_create_row_lands_and_the_reconcile_update_diffs(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The direct writer on banking.bank_transaction (the imported
        statement row): CREATE lands; the reconciliation flag UPDATE
        carries the changed field — the auditor can reconstruct who
        reconciled what."""
        from apps.core.models import BankTransaction

        bank = _bank_account(test_organisation, test_accounts["1200"])
        txn = BankTransaction.objects.create(
            org=test_organisation,
            bank_account=bank,
            transaction_date=date(2026, 12, 1),
            description="P131 direct statement row",
            amount=Decimal("100.0000"),
        )
        assert any(
            r.action == "CREATE" and r.entity_id == txn.id
            for r in _audit_rows("bank_transaction")
        ), "the CREATE row"

        txn.is_reconciled = True
        txn.save(update_fields=["is_reconciled"])
        rows = _audit_rows("bank_transaction")
        update = [
            r for r in rows
            if r.action == "UPDATE" and r.entity_id == txn.id
        ]
        assert update and "is_reconciled" in (update[-1].changed_fields or [])
        assert update[-1].org_id == test_organisation.id


class TestPaymentAllocationCoverage:
    def test_the_allocation_write_lands_the_audit_row(
        self, test_organisation, test_accounts, test_user, test_invoice
    ):
        """The direct writer on banking.payment_allocation (the
        cash-application movement): the CREATE row lands, org
        attributed — the allocate/unallocate movements are
        reconstructable without reading the payment service's own
        emissions."""
        from apps.core.models import Payment, PaymentAllocation
        from tests.conftest import create_test_contact

        contact = create_test_contact(test_organisation)
        payment = Payment.objects.create(
            org=test_organisation,
            payment_type="RECEIVED",
            payment_number=f"PAY-{_uuid.uuid4().hex[:8]}",
            payment_date=date(2026, 12, 1),
            contact=contact,
            bank_account=_bank_account(test_organisation, test_accounts["1200"]),
            amount=Decimal("100.0000"),
            base_amount=Decimal("100.0000"),
            payment_method="BANK_TRANSFER",
            payment_reference="P131 direct payment",
        )
        allocation = PaymentAllocation.objects.create(
            org=test_organisation,
            payment=payment,
            document=test_invoice,
            allocated_amount=Decimal("100.0000"),
            base_allocated_amount=Decimal("100.0000"),
        )
        rows = _audit_rows("payment_allocation")
        assert any(
            r.action == "CREATE" and r.entity_id == allocation.id for r in rows
        ), "the allocation CREATE row"
        row = [r for r in rows if r.entity_id == allocation.id][-1]
        assert row.org_id == test_organisation.id, "the org attribution"


class TestDocumentAttachmentCoverage:
    def test_the_direct_sql_insert_lands_the_audit_row(
        self, test_organisation, test_user, test_invoice
    ):
        """The audit's own prescribed shape — a RED-first DIRECT-SQL
        writer (no model exists for the table): the raw INSERT leaves
        its evidence row, org-attributed."""
        attachment_id = _uuid.uuid4()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO invoicing.document_attachment (
                    id, document_id, org_id, file_name, file_type,
                    file_size_bytes, storage_path, uploaded_by
                ) VALUES (
                    %s, %s, %s, 'receipt.pdf', 'application/pdf',
                    2048, 's3://bucket/receipt.pdf', %s
                )
                """,
                [attachment_id, test_invoice.id, test_organisation.id,
                 test_user.id],
            )
        rows = _audit_rows("document_attachment")
        assert any(
            r.action == "CREATE" and r.entity_id == attachment_id for r in rows
        ), "the direct-SQL CREATE row"
        row = [r for r in rows if r.entity_id == attachment_id][-1]
        assert row.org_id == test_organisation.id
        assert (row.new_data or {}).get("file_name") == "receipt.pdf"
