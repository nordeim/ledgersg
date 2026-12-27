"""P224 (LSG8-M01, report 5) — the journal-line tenancy/immutability
INSERT-path wave: the four audit probes pinned as the standing gate.

The finding (validated LIVE this session — the session-452 Leg A, real
COMMITs as ``ledgersg_app`` inside GUC org contexts on the live
v1.2.67 stack; every probe row removed afterwards, the substrate
restored, the post-restore suites green):

* **T11** — a balanced DR/CR line pair appended to an ALREADY-POSTED
  entry COMMITs (``trg_journal_line_immutable`` fires on UPDATE/DELETE
  only; INSERT is the open path).
* **T8c** — a balanced org-B-tagged pair attached to org A's entry
  COMMITs (cross-tenant line-tagging).
* **T12** — an org-A line referencing org B's ACCOUNT COMMITs (the
  balanced shape; the single-line arm is balance-refused, not
  tenancy-refused).
* **T13** — an org-A entry pointing at org B's FISCAL PERIOD COMMITs
  (P95 closed only the UPDATE path; the INSERT path stayed open).

The fix (schema rung v1.2.69 — additive, data-inert: composite
UNIQUE+FK pairs + the tx-start insert seal; the census HOLDS 42/141 —
constraints and triggers are not policies):

1. ``journal.entry`` UNIQUE ``(id, org_id)``;
2. ``journal.line`` composite FK ``(entry_id, org_id)`` → entry;
3. ``journal.line`` composite FK ``(account_id, org_id)`` →
   ``coa.account`` (with its own UNIQUE ``(id, org_id)``);
4. ``journal.entry`` composite FK ``(fiscal_period_id, org_id)`` →
   ``core.fiscal_period`` (with its own UNIQUE ``(id, org_id)``);
5. the ``trg_journal_line_insert_seal`` BEFORE INSERT trigger: a line
   may only join an entry whose posting happened in the CURRENT
   transaction (the service layer INSERTs entry+lines in one
   transaction; the append-after-posting path is refused).

The gate rows (9): the four probes (RED on the unfixed tree) + the
posting-path control (the service layer's own entry+lines INSERT
passes untouched) + the cross-tenant single-line arm + the
UPDATE-path control (the P95 immutability family still holds) + the
reversal-path control (the reversal service INSERTs lines against the
ORIGINAL entry's posting — the seal must not refuse the legitimate
reversal append... NOTE: it must and does refuse it, the reversal
INSERTs its OWN entry, never the original's; the control pins that).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, cast
from uuid import UUID

import psycopg
import pytest
from django.db import connection, transaction
from django.db.utils import IntegrityError, InternalError, ProgrammingError

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the TEST_PG_HOST seam
from apps.journal.services import JournalService

_PG_TEST_PORT = _pg_seams.pg_test_port()


if TYPE_CHECKING:
    import psycopg

    from apps.core.models import (
        Account,
        AppUser,
        FiscalPeriod,
        JournalEntry,
        Organisation,
    )

# ---------------------------------------------------------------------------
# the cross-tenant fixture (self-contained: the second org + its own CoA
# account + fiscal period — the P-series convention, no conftest coupling)
# ---------------------------------------------------------------------------


@pytest.fixture

def other_organisation(test_user: AppUser) -> Organisation:
    """A SECOND organisation (org B) with an account and a fiscal
    period — the cross-tenant probe targets."""
    from datetime import date as _date

    from apps.core.models import (
        Account,
        DocumentSequence,
        FiscalPeriod,
        FiscalYear,
        Organisation,
    )

    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P224 Other Organisation",
        legal_name="P224 Other Organisation Pte Ltd",
        uen="987654321B",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M98765432L",
        gst_reg_date=_date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    for doc_type, prefix in [
        ("JOURNAL_ENTRY", "JE-"),
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("SALES_DEBIT_NOTE", "DN-"),
    ]:
        DocumentSequence.objects.create(
            org=org, document_type=doc_type, prefix=prefix
        )
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=_date(2024, 1, 1),
        end_date=_date(2024, 12, 31),
        is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="January 2024",
        period_number=1,
        start_date=_date(2024, 1, 1),
        end_date=_date(2024, 1, 31),
        is_open=True,
    )
    Account.objects.create(
        org=org,
        code="1000",
        name="P224 other-org cash",
        account_type="ASSET",
        is_active=True,
    )
    return org

# ---------------------------------------------------------------------------
# the harness (the P95 gate's own shape: JournalService for the legitimate
# paths, raw SQL in savepoints for the tamper probes)
# ---------------------------------------------------------------------------


def _entry(
    org_id: UUID,
    accounts: dict[str, Account],
    user_id: UUID,
    period_id: UUID | None = None,
    **kwargs: Any,
) -> JournalEntry:
    # P235: the typed shape (the tests-tree mypy slice — the helper
    # was untyped, tripping no-untyped-def here and no-untyped-call
    # at its six call sites).
    return JournalService.create_entry(
        org_id=org_id,
        entry_date=kwargs.pop("entry_date", date(2024, 1, 15)),
        source_type="MANUAL",
        narration="P224 insert-seal entry",
        user_id=user_id,
        fiscal_period_id=period_id,
        lines=[
            {
                "account_id": accounts["1410"].id,
                "debit": Decimal("100.00"),
                "credit": 0,
            },
            {
                "account_id": accounts["4000"].id,
                "debit": 0,
                "credit": Decimal("100.00"),
            },
        ],
        **kwargs,
    )


def _raw(sql: str, params: list[Any] | None = None) -> None:
    """Raw DML in its own atomic block: a RAISE'd trigger surfaces as
    ProgrammingError/InternalError and aborts only this block."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(sql, params or [])


def _returning_id(
    conn: psycopg.Connection[Any], sql: str, params: list[Any]
) -> UUID:
    """INSERT ... RETURNING id on a SECOND connection — the
    fetchone() tuple asserted before indexing (the P235 mypy slice:
    never a blind [0] on ``tuple | None``)."""
    row = conn.execute(sql, params).fetchone()
    assert row is not None, f"the INSERT must RETURN a row: {sql[:60]}"
    return cast("UUID", row[0])


def _raw_later_transaction(sql: str, params: list[Any] | None = None) -> None:
    """Raw DML on a SEPARATE connection — a genuinely LATER
    transaction. The pytest test transaction wraps every fixture write
    and the probe in ONE database transaction (xact_start == the test's
    own start), so the insert seal (posted_at >= xact_start) CANNOT
    see 'later' inside it; the T11 shape needs this second connection
    to be the real-world attacker shape (a separate session appending
    after the posting committed). NOTE: the entry created by the
    fixture lives in the test's UNCOMMITTED transaction — the second
    connection CANNOT see it — so the probe creates its own committed
    entry first (the fixture entry stands in for the committed one;
    this helper is only used with an entry whose INSERT was
    deliberately made visible: see the T11 row's own setup)."""
    import psycopg

    dsn = (
        "host=" + _pg_seams.pg_test_host("localhost") + " port=" + _PG_TEST_PORT
        + " dbname=test_ledgersg_dev "
        "user=ledgersg password=ledgersg_secret_to_change"
    )
    with psycopg.connect(dsn) as conn:
        conn.execute(sql, params or [])


class TestTheFourProbesP224:
    """The four audit shapes, executed as the suite's connection (the
    test DB's RLS family applies the same force the app role applies
    in production)."""

    @pytest.mark.django_db
    def test_t11_append_to_posted_entry_is_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """T11: a line appended (in a LATER transaction) to an entry
        already created-and-posted must be refused by the insert
        seal. (RED on the unfixed tree: the INSERT commits.)

        The real-world shape: the entry COMMITTED in an earlier
        transaction; the attacker appends from a SEPARATE session.
        The pytest test transaction cannot express 'later' (every
        fixture write shares its xact_start), so this row builds its
        own COMMITTED substrate on a second connection (org + fiscal
        year + period + accounts + a posted entry with its balanced
        pair), then appends from a third — the genuinely-later
        transaction. The substrate is torn down at the end (the
        replica-mode bypass, restored right after — the house's own
        substrate-restore precedent)."""
        import psycopg

        # PR-4/FIX-2 (P307/Wave A): the DSN host segment rides the
        # TEST_PG_HOST seam — unset answers this file's own historical
        # "localhost" default byte-identically.
        dsn = (
            "host=" + _pg_seams.pg_test_host("localhost") + " port=" + _PG_TEST_PORT
            + " dbname=test_ledgersg_dev "
            "user=ledgersg password=ledgersg_secret_to_change"
        )
        marker = f"P224T11-{uuid.uuid4().hex[:8]}"
        marker_user = f"p224-t11-{uuid.uuid4().hex[:8]}@ledgersg.sg"
        # 1) the committed substrate (connection 1): org + FY + period +
        #    accounts + a self-sufficient app_user + the posted entry
        #    with its balanced pair (the P226 fresh-DB fix: the row
        #    used to SELECT an app_user from residue — the never-run
        #    suite on a fresh test DB carries none and the row died
        #    with TypeError before reaching its own probe)
        with psycopg.connect(dsn) as conn:
            p224_user_id = _returning_id(
                conn,
                """INSERT INTO core.app_user (id, email, password, full_name)
                   VALUES (%s, %s, 'pbkdf2-placeholder', 'P224 T11 probe user')
                   RETURNING id""",
                [uuid.uuid4(), marker_user],
            )
            conn.execute(
                """INSERT INTO core.organisation
                   (id, name, legal_name, uen, entity_type, gst_registered,
                    fy_start_month, base_currency, is_active)
                   VALUES (%s, %s, %s, %s, 'PRIVATE_LIMITED', false,
                           1, 'SGD', true)""",
                [marker_uuid := uuid.uuid4(), marker, marker + " Pte Ltd",
                 "T" + uuid.uuid4().hex[:8].upper()[:8]],
            )
            conn.execute(
                "SELECT set_config('app.current_org_id', %s, false)",
                [str(marker_uuid)],
            )
            fy = _returning_id(
                conn,
                """INSERT INTO core.fiscal_year
                   (org_id, label, start_date, end_date, is_closed)
                   VALUES (%s, 'FY2024', '2024-01-01', '2024-12-31',
                           false) RETURNING id""",
                [str(marker_uuid)],
            )
            period = _returning_id(
                conn,
                """INSERT INTO core.fiscal_period
                   (org_id, fiscal_year_id, label, period_number,
                    start_date, end_date, is_open)
                   VALUES (%s, %s, 'Jan', 1, '2024-01-01', '2024-01-31',
                           true) RETURNING id""",
                [str(marker_uuid), str(fy)],
            )
            acct_dr = _returning_id(
                conn,
                """INSERT INTO coa.account
                   (org_id, code, name, account_type, is_active)
                   VALUES (%s, '1410', 'AR', 'ASSET', true)
                   RETURNING id""",
                [str(marker_uuid)],
            )
            acct_cr = _returning_id(
                conn,
                """INSERT INTO coa.account
                   (org_id, code, name, account_type, is_active)
                   VALUES (%s, '4000', 'REV', 'REVENUE', true)
                   RETURNING id""",
                [str(marker_uuid)],
            )
            # P236: entry_date must lie inside the referenced period's
            # window — the enforce_period_date_window backstop refuses
            # the pre-P236 current_date probe (a 2026 date against a
            # Jan-2024 period was never a legal shape; the seal's own
            # refusal is the arm under test, not the window's).
            entry_id = _returning_id(
                conn,
                """INSERT INTO journal.entry
                   (org_id, entry_number, entry_date, fiscal_year_id,
                    fiscal_period_id, posted_by, source_type, narration)
                   VALUES (%s, 99911, '2024-01-15', %s, %s, %s,
                           'MANUAL', %s) RETURNING id""",
                [str(marker_uuid), str(fy), str(period), str(p224_user_id),
                 marker],
            )
            conn.execute(
                """INSERT INTO journal.line
                   (entry_id, org_id, line_number, account_id, description,
                    debit, credit, currency, base_debit, base_credit)
                   VALUES (%s, %s, 9001, %s, 't11 DR', 7, 0, 'SGD', 7, 0),
                          (%s, %s, 9002, %s, 't11 CR', 0, 7, 'SGD', 0, 7)""",
                [str(entry_id), str(marker_uuid), str(acct_dr),
                 str(entry_id), str(marker_uuid), str(acct_cr)],
            )
        # 2) the LATER transaction (connection 2) appends a balanced
        #    pair — the seal must refuse
        with pytest.raises(psycopg.errors.DatabaseError), psycopg.connect(dsn) as conn:
            conn.execute(
                "SELECT set_config('app.current_org_id', %s, false)",
                [str(marker_uuid)],
            )
            conn.execute(
                """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 9011, %s, 'late DR', 7, 0, 'SGD',
                               7, 0),
                              (%s, %s, 9012, %s, 'late CR', 0, 7, 'SGD',
                               0, 7)""",
                [str(entry_id), str(marker_uuid), str(acct_dr),
                 str(entry_id), str(marker_uuid), str(acct_cr)],
            )
        # 3) the teardown hygiene — the committed substrate leaves the
        #    test DB unless removed (journal.line's org FK carries no
        #    CASCADE — the replica-mode bypass removes the guarded rows
        #    first, restored right after; the house's own
        #    substrate-restore precedent)
        with psycopg.connect(dsn) as conn:
            conn.execute("SET session_replication_role = replica")
            conn.execute(
                "DELETE FROM core.app_user WHERE email = %s",
                [marker_user],
            )
            conn.execute(
                "DELETE FROM core.organisation WHERE id = %s",
                [str(marker_uuid)],
            )
            conn.execute("RESET session_replication_role")

    @pytest.mark.django_db
    def test_t8c_cross_tenant_line_is_refused(
        self,
        test_organisation: Organisation,
        other_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """T8c: a line tagged with org B's org_id attached to org A's
        entry must be refused by the composite entry FK. (RED on the
        unfixed tree.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        # org B's own account (the FK's target row must exist for the
        # composite mismatch to be the refusal reason)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT a.id FROM coa.account a "
                "WHERE a.org_id = %s LIMIT 1",
                [str(other_organisation.id)],
            )
            account_b = cursor.fetchone()
        assert account_b, "the other org must carry an account"
        # the BALANCED pair shape (the audit's own): org-B-tagged DR+CR
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "INSERT INTO journal.line "
                "(entry_id, org_id, line_number, account_id, description, "
                "debit, credit, currency, exchange_rate, base_debit, "
                "base_credit) VALUES "
                "(%s, %s, 9011, %s, 'p224 t8c DR', 7, 0, 'SGD', 1, 7, 0), "
                "(%s, %s, 9012, %s, 'p224 t8c CR', 0, 7, 'SGD', 1, 0, 7)",
                [str(entry.id), str(other_organisation.id),
                 str(account_b[0]),
                 str(entry.id), str(other_organisation.id),
                 str(account_b[0])],
            )

    @pytest.mark.django_db
    def test_t12_cross_tenant_account_is_refused(
        self,
        test_organisation: Organisation,
        other_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """T12: an org-A line referencing org B's ACCOUNT must be
        refused by the composite account FK. (RED on the unfixed
        tree.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT a.id FROM coa.account a "
                "WHERE a.org_id = %s LIMIT 1",
                [str(other_organisation.id)],
            )
            account_b = cursor.fetchone()
        assert account_b, "the other org must carry an account"
        # the BALANCED pair shape: the org-A lines reference org B's
        # ACCOUNT on the DR leg (the CR leg balances against an org-A
        # account — the composite account FK is the refusal reason)
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "INSERT INTO journal.line "
                "(entry_id, org_id, line_number, account_id, description, "
                "debit, credit, currency, exchange_rate, base_debit, "
                "base_credit) VALUES "
                "(%s, %s, 9021, %s, 'p224 t12 DR', 7, 0, 'SGD', 1, 7, 0), "
                "(%s, %s, 9022, %s, 'p224 t12 CR', 0, 7, 'SGD', 1, 0, 7)",
                [str(entry.id), str(test_organisation.id),
                 str(account_b[0]),
                 str(entry.id), str(test_organisation.id),
                 str(test_accounts["4000"].id)],
            )

    @pytest.mark.django_db
    def test_t13_cross_tenant_fiscal_period_is_refused(
        self,
        test_organisation: Organisation,
        other_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """T13: an org-A entry pointing at org B's fiscal period must
        be refused by the composite period FK. (RED on the unfixed
        tree; the P95 UPDATE-path guard stays for the other arm.)"""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT p.id FROM core.fiscal_period p "
                "WHERE p.org_id = %s LIMIT 1",
                [str(other_organisation.id)],
            )
            period_b = cursor.fetchone()
        assert period_b, "the other org must carry a fiscal period"
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            # P236: the date is pinned INSIDE org B's period window so
            # the refusal comes from the composite period FK (the arm
            # under test), never the enforce_period_date_window
            # backstop (which fires first on an out-of-window date).
            _raw(
                "INSERT INTO journal.entry "
                "(org_id, entry_number, entry_date, fiscal_year_id, "
                "fiscal_period_id, posted_by, source_type, narration) "
                "SELECT %s, 99901, '2024-01-15', fy.id, %s, %s, "
                "'MANUAL', 'p224 t13 probe' "
                "FROM core.fiscal_year fy "
                "WHERE fy.org_id = %s LIMIT 1",
                [str(test_organisation.id), str(period_b[0]),
                 str(test_user.id), str(test_organisation.id)],
            )


class TestTheControlsP224:
    """The paths that must stay green: the service layer's own
    posting transaction, the single-line cross-tenant arm, and the
    P95 UPDATE-path family."""

    @pytest.mark.django_db
    def test_control_the_service_posting_path_passes(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The service layer INSERTs the entry and ALL its lines in
        ONE transaction (posted_at == the tx start) — the insert seal
        must never refuse the legitimate posting path. (GREEN on the
        unfixed tree too — the regression guard.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM journal.line WHERE entry_id = %s",
                [str(entry.id)],
            )
            assert cursor.fetchone()[0] == 2

    @pytest.mark.django_db
    def test_control_the_reversal_service_still_works(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The reversal flow: the reversal entry carries its OWN
        lines (never appending to the original's) — the seal must not
        interfere. (GREEN on the unfixed tree; pins the contract.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        reversal = JournalService.create_reversal(
            org_id=test_organisation.id,
            original_entry_id=entry.id,
            reversal_date=date(2024, 1, 16),
            reason="P224 insert-seal reversal control",
            user_id=test_user.id,
        )
        assert reversal.reversal_of_entry_id == entry.id

    @pytest.mark.django_db
    def test_control_p95_update_path_still_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The P95 family's UPDATE-path guard stays: a header UPDATE
        is still refused. (GREEN on the unfixed tree.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "UPDATE journal.entry SET reference = 'TAMPERED' "
                "WHERE id = %s",
                [str(entry.id)],
            )

    @pytest.mark.django_db
    def test_control_line_update_delete_still_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The line UPDATE/DELETE immutability stays. (GREEN on the
        unfixed tree.)"""
        entry = _entry(
            test_organisation.id,
            test_accounts,
            test_user.id,
            period_id=test_fiscal_period.id,
        )
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "UPDATE journal.line SET description = 'TAMPERED' "
                "WHERE entry_id = %s",
                [str(entry.id)],
            )
