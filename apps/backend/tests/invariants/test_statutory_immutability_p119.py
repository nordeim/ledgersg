"""P119 — the statutory-record DB-immutability layer (audit 1, H-02).

The 2026-12-07 independent audit (finding H-02, High, **Verified at the
DB layer**) showed the journal's immutability triggers stop at the
journal: a FILED ``gst.return`` row could be rewritten and deleted at
SQL level with no exception and no DELETE audit row, ``journal.entry``
headers could be deleted (lines were protected, headers not), and
``invoicing.document``/``document_line`` carried only audit and
``updated_at`` triggers. The existing suite asserted the *service-layer*
refusal only (``test_filed_return_immutability.py``) — the audit's exact
reproduction.

This suite pins the DB layer itself (schema v1.2.20, the §13b block):

- a FILED/AMENDED ``gst.return`` row is immutable except the
  amendment transition (FILED→AMENDED + notes, byte-identical
  otherwise);
- a FILED/AMENDED return cannot be DIRECTLY deleted — but the
  org-level FK cascade still passes (the test/GC cleanup path,
  separated by ``pg_trigger_depth()``);
- ``journal.entry`` headers cannot be directly deleted (corrections
  are reversals);
- ``ledgersg_app`` holds no DELETE privilege on the statutory tables
  at all (belt-and-braces under the triggers);
- posted document lines cannot be mutated and the legal number
  cannot change once issued (number-at-approval, DB-enforced).
"""

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

import psycopg
import pytest
from django.conf import settings
from django.db import IntegrityError, connection, transaction
from django.db.utils import InternalError, ProgrammingError
from django.test import TransactionTestCase

from apps.core.models import (
    Account,
    AppUser,
    GSTReturn,
    InvoiceDocument,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTReturnService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

# ─────────────────────────────────────────────────────────────────────────────
# helpers
# ─────────────────────────────────────────────────────────────────────────────


@pytest.fixture
def filed_return(
    test_organisation: Organisation, test_user: AppUser
) -> GSTReturn:
    """A COMPUTED return filed for January 2024 (the P14 fixture shape)."""
    ret = GSTReturn.objects.create(
        org_id=test_organisation.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="COMPUTED",
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )
    return GSTReturnService.file_return(
        org_id=test_organisation.id,
        return_id=ret.id,
        filed_by_id=test_user.id,
        filing_reference="IRAS-REF-P119",
    )


@pytest.fixture
def approved_invoice(
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
    test_fiscal_period: Any,
) -> InvoiceDocument:
    """An APPROVED sales invoice carrying one SR line (the direct-ORM
    shape — the trigger guards row state, not how it got there)."""
    from apps.core.models import InvoiceLine

    contact = create_test_contact(test_organisation)
    doc = create_test_invoice(
        test_organisation,
        contact,
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="APPROVED",
        document_number="INV-P119-001",
    )
    InvoiceLine.objects.create(
        org=test_organisation,
        document=doc,
        line_number=1,
        description="P119 posted line",
        account=test_accounts["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=test_tax_codes["SR"],
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )
    return doc


@pytest.fixture
def draft_invoice(
    test_organisation: Organisation,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
    test_fiscal_period: Any,
) -> InvoiceDocument:
    """A DRAFT invoice carrying one line (the editable state)."""
    from apps.core.models import InvoiceLine

    contact = create_test_contact(test_organisation)
    doc = create_test_invoice(
        test_organisation,
        contact,
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
    )
    InvoiceLine.objects.create(
        org=test_organisation,
        document=doc,
        line_number=1,
        description="P119 draft line",
        account=test_accounts["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=test_tax_codes["SR"],
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )
    return doc


def _raw(stmt: str, params: list[Any] | None = None) -> Any:
    # a savepoint per probe: a rejected statement aborts the surrounding
    # transaction otherwise and every later query fails with
    # InFailedSqlTransaction instead of the assertion we want (the P95
    # suite's own lesson).
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(stmt, params or [])


def _journal_entry(
    org_id: UUID, accounts: dict[str, Account], user_id: UUID
) -> Any:
    return JournalService.create_entry(
        org_id=org_id,
        entry_date=date(2024, 1, 15),
        source_type="MANUAL",
        narration="P119 immutability entry",
        user_id=user_id,
        lines=[
            {"account_id": accounts["1410"].id, "debit": Decimal("100.00"), "credit": 0},
            {"account_id": accounts["4000"].id, "debit": 0, "credit": Decimal("100.00")},
        ],
    )


# ─────────────────────────────────────────────────────────────────────────────
# gst.return — the statutory record of what was filed with IRAS
# ─────────────────────────────────────────────────────────────────────────────


class TestFiledReturnDBImmutabilityP119:
    @pytest.mark.django_db
    def test_filed_return_sql_update_is_refused(self, filed_return: GSTReturn) -> None:
        """H-02's exact reproduction: the audit's probe UPDATEd a FILED
        row's box6_output_tax at SQL level and it succeeded. At v1.2.20
        the DB refuses."""
        with pytest.raises((ProgrammingError, InternalError)):
            _raw(
                "UPDATE gst.return SET box6_output_tax = 1.00 WHERE id = %s",
                [str(filed_return.id)],
            )

    @pytest.mark.django_db
    def test_amend_transition_sql_update_passes(self, filed_return: GSTReturn) -> None:
        """The sole legitimate writer of a FILED row: the amendment
        transition (FILED→AMENDED + the notes trail), byte-identical
        otherwise — the amend_return service's own write shape."""
        _raw(
            "UPDATE gst.return SET status = 'AMENDED', notes = "
            "COALESCE(notes || E'\n', '') || '[p119] Amendment: operator request' "
            "WHERE id = %s",
            [str(filed_return.id)],
        )
        row = GSTReturn.objects.get(id=filed_return.id)
        assert row.status == "AMENDED"
        assert row.box6_output_tax == Decimal("90.00")  # figures untouched

    @pytest.mark.django_db
    def test_amend_return_service_still_passes(
        self,
        test_organisation: Organisation,
        filed_return: GSTReturn,
    ) -> None:
        """The service path (amend_return) keeps working under the
        trigger — the ORM's full-row save must land inside the allowed
        transition."""
        amended = GSTReturnService.amend_return(
            org_id=test_organisation.id,
            return_id=filed_return.id,
            reason="P119 regression probe",
        )
        assert amended.status == "AMENDED"
        assert "P119 regression probe" in (amended.notes or "")

    @pytest.mark.django_db
    def test_amended_return_sql_update_is_refused(self, filed_return: GSTReturn) -> None:
        """AMENDED is statutory history too — nothing may touch it, not
        even another amendment transition (a second amendment files a new
        F5/F7 row)."""
        GSTReturnService.amend_return(
            org_id=filed_return.org_id, return_id=filed_return.id, reason="first"
        )
        with pytest.raises((ProgrammingError, InternalError)):
            _raw(
                "UPDATE gst.return SET notes = 'TAMPERED' WHERE id = %s",
                [str(filed_return.id)],
            )

    @pytest.mark.django_db
    def test_filed_return_direct_delete_is_refused(self, filed_return: GSTReturn) -> None:
        """The audit's DELETE probe: deleting the FILED row succeeded at
        v1.2.19. At v1.2.20 the direct statement is refused."""
        with pytest.raises((ProgrammingError, InternalError)):
            _raw("DELETE FROM gst.return WHERE id = %s", [str(filed_return.id)])

    @pytest.mark.django_db
    def test_draft_return_direct_delete_passes(self, test_organisation: Organisation) -> None:
        """A DRAFT is not statutory — the recompute/cleanup path keeps
        working."""
        draft = GSTReturn.objects.create(
            org_id=test_organisation.id,
            period_start=date(2024, 2, 1),
            period_end=date(2024, 2, 29),
            filing_due_date=date(2024, 3, 31),
            status="DRAFT",
        )
        _raw("DELETE FROM gst.return WHERE id = %s", [str(draft.id)])
        assert not GSTReturn.objects.filter(id=draft.id).exists()

    @pytest.mark.django_db
    def test_org_delete_with_filed_return_is_refused(
        self,
        test_organisation: Organisation,
        filed_return: GSTReturn,
    ) -> None:
        """P278 (the v1.2.93 retention rung, report 2's LSG26-M05): the
        org-level FK cascade is now ON DELETE RESTRICT — the org with a
        FILED return REFUSES deletion (the IRAS five-year retention
        doctrine; the archived-org path is the honest cessation). The
        pre-P278 cascade deleted the filed return with the org — that
        doctrine is superseded."""
        with pytest.raises(IntegrityError):
            _raw(
                "DELETE FROM core.organisation WHERE id = %s",
                [str(test_organisation.id)],
            )
        # the filed return SURVIVES the refused attempt — the statutory
        # evidence never rides an org-level cascade
        assert GSTReturn.objects.filter(id=filed_return.id).exists()
        assert Organisation.objects.filter(id=test_organisation.id).exists()


# ─────────────────────────────────────────────────────────────────────────────
# journal.entry — headers join their lines in the immutability contract
# ─────────────────────────────────────────────────────────────────────────────


class TestJournalEntryDeleteGuardP119:
    @pytest.mark.django_db
    def test_direct_delete_is_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: Any,
    ) -> None:
        entry = _journal_entry(test_organisation.id, test_accounts, test_user.id)
        with pytest.raises((ProgrammingError, InternalError)):
            _raw("DELETE FROM journal.entry WHERE id = %s", [str(entry.id)])
        # the entry survives — corrections are reversals
        _raw("SELECT 1 FROM journal.entry WHERE id = %s", [str(entry.id)])

    @pytest.mark.django_db
    def test_org_delete_with_entries_is_fk_restricted(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: Any,
    ) -> None:
        """The existing protection, documented: journal.line's org FK is
        RESTRICT — an org carrying entries cannot be deleted at all (no
        cascade path to journal.entry exists). The direct-delete guard
        is therefore the only remaining hole, and v1.2.20 closes it."""
        from django.db.utils import IntegrityError

        _journal_entry(test_organisation.id, test_accounts, test_user.id)
        # a savepoint absorbs the broken-transaction state the refused
        # DELETE leaves behind (the _raw helper's lesson)
        with (
            pytest.raises(IntegrityError),
            transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "DELETE FROM core.organisation WHERE id = %s",
                [str(test_organisation.id)],
            )


# ─────────────────────────────────────────────────────────────────────────────
# invoicing.document / document_line — posted figures are the issued record
# ─────────────────────────────────────────────────────────────────────────────


class TestPostedDocumentGuardsP119:
    @pytest.mark.django_db
    def test_posted_line_update_is_refused(self, approved_invoice: InvoiceDocument) -> None:
        line = approved_invoice.lines.first()
        assert line is not None, "the invoice carries its line"
        assert approved_invoice.status == "APPROVED"
        with pytest.raises((ProgrammingError, InternalError)):
            _raw(
                "UPDATE invoicing.document_line SET line_amount = 1.00 "
                "WHERE id = %s",
                [str(line.id)],
            )

    @pytest.mark.django_db
    def test_draft_line_update_passes(self, draft_invoice: InvoiceDocument) -> None:
        line = draft_invoice.lines.first()
        assert line is not None, "the draft carries its line"
        assert draft_invoice.status == "DRAFT"
        _raw(
            "UPDATE invoicing.document_line SET description = 'edited in draft' "
            "WHERE id = %s",
            [str(line.id)],
        )

    @pytest.mark.django_db
    def test_posted_document_number_update_is_refused(
        self,
        approved_invoice: InvoiceDocument,
    ) -> None:
        assert approved_invoice.status == "APPROVED"
        with pytest.raises((ProgrammingError, InternalError)):
            _raw(
                "UPDATE invoicing.document SET document_number = 'INV-TAMPERED' "
                "WHERE id = %s",
                [str(approved_invoice.id)],
            )

    @pytest.mark.django_db
    def test_document_status_changes_still_pass(self, approved_invoice: InvoiceDocument) -> None:
        """The status machine (VOID, SENT, payments) must keep moving on
        posted documents — only the figure/number columns are frozen."""
        _raw(
            "UPDATE invoicing.document SET status = 'SENT' WHERE id = %s",
            [str(approved_invoice.id)],
        )
        assert InvoiceDocument.objects.get(id=approved_invoice.id).status == "SENT"


# ─────────────────────────────────────────────────────────────────────────────
# the serving role's privileges — belt-and-braces under the triggers
# ─────────────────────────────────────────────────────────────────────────────


class TestAppRoleDeletePrivilegesP119(TransactionTestCase):
    """H-02's fix leg 3: REVOKE DELETE on the statutory tables from
    ledgersg_app. The psycopg read is a SECOND connection, so the rows
    under probe must be committed (TransactionTestCase)."""

    def _connect_app_role(self) -> Any:
        db = settings.DATABASES["default"]
        # The schema (§15) provisions ledgersg_app with the placeholder
        # password; tests rely on the documented dev default.
        return psycopg.connect(
            host=db["HOST"],
            port=db["PORT"],
            dbname=db["NAME"],
            user="ledgersg_app",
            password="CHANGE_ME_IN_PRODUCTION",
        )

    def test_app_role_cannot_delete_statutory_rows(self) -> None:
        with self._connect_app_role() as conn:
            for table in ("gst.return", "journal.entry"):
                with (
                    self.assertRaises(psycopg.errors.InsufficientPrivilege),
                    conn.cursor() as cur,
                ):
                    cur.execute(f"DELETE FROM {table} WHERE false")  # noqa: S608 — constant table names
                # the refused statement aborts the transaction — reset it
                # so the next probe sees its own refusal, not the residue
                conn.rollback()
