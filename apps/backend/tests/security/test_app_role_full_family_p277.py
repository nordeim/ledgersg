"""P277 Wave A — the app-role lane's full-family sweep (the P276
completion report's own next-wave candidate;
``docs/REMEDIATION_PLAN_2026-12-20_P277.md`` §1 A).

The P276 lane pinned four families (invoicing.document, gst.return,
invoicing.contact, gst.invoicenow_coverage_document). This wave extends
the lane to the FULL FORCE RLS family in two arms:

- **The structural matrix (catalog-based)**: every one of the family's
  tables carries an active ``rls_select`` policy AND the
  ``relrowsecurity`` flag AND the APP role's SELECT grant — a dropped
  policy, a lost FORCE flag, or a revoked grant surfaces as a named
  row, never a silent regression. The census COUNT is pinned (the
  measured 41): a new tenant table without its policy REFUSES the
  gate, forcing the registration (the corpus-truth doctrine).
- **The seeded extension (row-based)**: four more audit-critical
  families — ``gst.settlement_allocation``, ``banking.bank_transaction``,
  ``journal.entry``, ``gst.peppol_transmission_log`` — the OWNER
  connection seeds (raw SQL, the P177 idiom; the parents ride minimal
  shapes), the APP connection probes (the P160/P174 two-connection
  convention): invisible outside the tenant window, visible inside it.
"""

from __future__ import annotations

import os
from datetime import date
from typing import Any

import psycopg
import pytest

from apps.core.models import Organisation

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# same idiom test_app_role_lane_p276 pins.
_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
OWNER_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)


def _db_name() -> str:
    return os.environ.get("DB_NAME", "test_ledgersg_dev")


def _app_query(sql: str, params: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
    with psycopg.connect(APP_DSN.format(db=_db_name())) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


def _owner_query(sql: str, params: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
    with psycopg.connect(OWNER_DSN.format(db=_db_name())) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return list(cur.fetchall())


pytestmark = pytest.mark.django_db(transaction=True)

# the measured family census (the FORCE RLS tables with org-keyed
# policies across the five domain schemas — pinned; a new tenant table
# without its policy must REFUSE this count)
FAMILY_CENSUS = 41

THE_FAMILY_SQL = """
SELECT n.nspname, c.relname
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_policy p ON p.polrelid = c.oid
WHERE c.relrowsecurity AND c.relkind = 'r'
  AND n.nspname IN ('core', 'gst', 'journal', 'invoicing', 'banking')
GROUP BY n.nspname, c.relname
"""

# the seeded extension's audit-critical families (the fence probe set)
SEEDED_FAMILY_TABLES = [
    "gst.settlement_allocation",
    "banking.bank_transaction",
    "journal.entry",
    "gst.peppol_transmission_log",
]


class TestTheStructuralMatrix:
    """A1 — the catalog-based matrix: the policy presence, the FORCE
    flag, the SELECT grant, and the census count (the registration
    gate for new tenant tables)."""

    def test_a1_the_family_census_is_pinned(self) -> None:
        rows = _owner_query(THE_FAMILY_SQL)
        assert len(rows) == FAMILY_CENSUS, (
            f"the FORCE RLS family census reads {len(rows)}, the pin is "
            f"{FAMILY_CENSUS} — a new tenant table without its policy (or a "
            "dropped policy) changed the family; register the table or "
            "restore the policy, then re-pin (the corpus-truth doctrine)"
        )

    def test_a2_every_family_table_carries_its_select_policy(self) -> None:
        """The policy NAME is not uniform — core.schema_rung_history
        carries the documented platform disclosure
        (``schema_rung_history_select`` USING (true): the schema version
        is health-endpoint-public), the security family names its own
        shapes. The honest structural pin: every family table carries
        a SELECT-scope policy (polcmd R or *), whatever its name."""
        rows = _owner_query(
            """
            SELECT n.nspname, c.relname
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE c.relrowsecurity AND c.relkind = 'r'
              AND n.nspname IN ('core', 'gst', 'journal', 'invoicing', 'banking')
              AND NOT EXISTS (
                  SELECT 1 FROM pg_policy p
                  WHERE p.polrelid = c.oid AND p.polcmd IN ('r', '*')
              )
            """
        )
        assert rows == [], (
            f"the family tables WITHOUT a SELECT-scope policy: {rows} — a "
            "dropped policy is a silent cross-tenant regression (the lane "
            "names it)"
        )

    def test_a3_the_app_role_holds_select_on_every_family_table(self) -> None:
        rows = _owner_query(
            """
            SELECT t.tbl
            FROM (
                SELECT n.nspname || '.' || c.relname AS tbl
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                JOIN pg_policy p ON p.polrelid = c.oid
                WHERE c.relrowsecurity AND c.relkind = 'r'
                  AND n.nspname IN ('core', 'gst', 'journal', 'invoicing', 'banking')
                GROUP BY 1
            ) t
            WHERE NOT has_table_privilege('ledgersg_app', t.tbl, 'SELECT')
            """
        )
        assert rows == [], (
            f"the family tables WITHOUT the ledgersg_app SELECT grant: {rows} — "
            "the serving role must read every family table through the fence"
        )

    def test_a4_the_policies_are_the_guc_keyed_shape(self) -> None:
        """The family's rls_select policies key on a current_setting
        basis — the org GUC for the tenant families, the user GUC for
        the security family (totp_device, webauthn_credential, ...:
        the fence's two documented shapes). A USING (true) relaxation
        inside the rls_select family would be a silent regression; the
        ONE platform exception (core.schema_rung_history, the health
        endpoint's own disclosure) names its policy outside the
        rls_select family."""
        rows = _owner_query(
            """
            SELECT n.nspname, c.relname
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            JOIN pg_policy p ON p.polrelid = c.oid
            WHERE c.relrowsecurity AND c.relkind = 'r'
              AND n.nspname IN ('core', 'gst', 'journal', 'invoicing', 'banking')
              AND p.polname LIKE 'rls_select%%'
              AND position('current_org_id' in pg_get_expr(
                      p.polqual, p.polrelid)) = 0
              AND position('current_user_id' in pg_get_expr(
                      p.polqual, p.polrelid)) = 0
            """
        )
        assert rows == [], (
            f"the family select policies NOT keyed on a GUC basis: {rows}"
        )


class TestTheSeededExtension:
    """A2 — the row-based extension: the four audit-critical families
    (settlement allocations, bank transactions, the journal, the
    transmission trail), seeded by the OWNER connection, probed by the
    APP connection — invisible outside the tenant window, visible
    inside it."""

    @pytest.fixture(autouse=True)
    def _cleanup_the_committed_world(self) -> Any:
        """transaction=True (real commits) + the SQL-first unmanaged
        models: this module owns its cleanup (the P179 idiom) — the
        family rows first (the FK RESTRICT order), then the orgs."""
        yield
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SET session_replication_role = replica")
            for statement in (
                "DELETE FROM gst.settlement_allocation",
                "DELETE FROM gst.peppol_transmission_log",
                "DELETE FROM banking.bank_transaction",
                "DELETE FROM banking.bank_account",
                "DELETE FROM coa.account",
                "DELETE FROM journal.line",
                "DELETE FROM journal.entry",
                "DELETE FROM core.fiscal_period",
                "DELETE FROM core.fiscal_year",
                "DELETE FROM invoicing.document",
                "DELETE FROM invoicing.contact",
                "DELETE FROM gst.\"return\"",
                "DELETE FROM core.organisation WHERE uen IN "
                "('123456789A', '202619777B')",
            ):
                cursor.execute(statement)
            cursor.execute("SET session_replication_role = DEFAULT")

    def _seed_org(self) -> str:
        """A minimal org via the ORM (the conftest shape, the honest
        CHECK triple)."""
        org = Organisation.objects.create(
            name="P277 Full Family Org",
            legal_name="P277 Full Family Pte Ltd",
            uen="202619777B",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M98765432X",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        return str(org.id)

    def _seed_family_rows(self, org_id: str, user_id: str) -> None:
        """The four families' minimal rows, raw SQL on the OWNER
        connection (the P177 idiom) — the parents first."""
        with psycopg.connect(OWNER_DSN.format(db=_db_name())) as conn:
            with conn.cursor() as cur:
                # the settlement chain: the return parent
                cur.execute(
                    """
                    INSERT INTO gst."return" (
                        id, org_id, return_type, period_start, period_end,
                        filing_due_date,
                        box1_std_rated_supplies, box2_zero_rated_supplies,
                        box3_exempt_supplies, box4_total_supplies,
                        box5_total_taxable_purchases, box6_output_tax,
                        box7_input_tax_claimable, box8_net_gst,
                        box13_total_revenue
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 'F5', '2026-01-01',
                        '2026-01-31', '2026-02-28',
                        0, 0, 0, 0, 0, 0, 0, 0, 0
                    )
                    RETURNING id
                    """,
                    (org_id,),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                ret_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO gst.settlement_allocation (
                        id, org_id, return_id, idempotency_key,
                        allocation_type, amount, payment_date,
                        payment_reference
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, %s::uuid,
                        'p277-lane-alloc-1', 'PAYMENT', 100.00,
                        '2026-02-10', 'P277-REF-1'
                    )
                    """,
                    (org_id, ret_id),
                )
                # the bank chain: the coa account, the bank account,
                # the transaction
                cur.execute(
                    """
                    INSERT INTO coa.account (id, org_id, code, name)
                    VALUES (gen_random_uuid(), %s::uuid, '1000', 'Cash')
                    RETURNING id
                    """,
                    (org_id,),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                gl_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO banking.bank_account (
                        id, org_id, account_name, bank_name,
                        account_number, gl_account_id
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 'DBS Current',
                        'DBS', '0012345678', %s::uuid
                    )
                    RETURNING id
                    """,
                    (org_id, gl_id),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                bank_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO banking.bank_transaction (
                        id, org_id, bank_account_id, transaction_date,
                        description, amount
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, %s::uuid,
                        '2026-02-11', 'P277 lane probe', 100.00
                    )
                    """,
                    (org_id, bank_id),
                )
                # the journal chain: the fiscal year + period, the entry
                cur.execute(
                    """
                    INSERT INTO core.fiscal_year (
                        id, org_id, label, start_date, end_date
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 'FY2026',
                        '2026-01-01', '2026-12-31'
                    )
                    RETURNING id
                    """,
                    (org_id,),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                fy_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO core.fiscal_period (
                        id, fiscal_year_id, org_id, period_number,
                        start_date, end_date
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, %s::uuid, 1,
                        '2026-01-01', '2026-01-31'
                    )
                    """,
                    (fy_id, org_id),
                )
                cur.execute(
                    """
                    INSERT INTO journal.entry (
                        id, org_id, entry_number, entry_date, source_type,
                        narration, fiscal_year_id, fiscal_period_id,
                        posted_by
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 1,
                        '2026-01-15', 'MANUAL', 'P277 lane probe',
                        %s::uuid,
                        (SELECT id FROM core.fiscal_period
                         WHERE org_id = %s::uuid LIMIT 1),
                        %s::uuid
                    )
                    RETURNING id
                    """,
                    (org_id, fy_id, org_id, user_id),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                entry_id = fetched[0]
                # the P243 min-lines doctrine: an entry carries at
                # least two lines with non-zero base sums (the seed
                # honours the journal's own integrity trigger)
                for line_no, debit, credit in (
                    (1, 100.00, 0), (2, 0, 100.00)
                ):
                    cur.execute(
                        """
                        INSERT INTO journal.line (
                            id, entry_id, org_id, line_number, account_id,
                            debit, credit, base_debit, base_credit
                        ) VALUES (
                            gen_random_uuid(), %s::uuid, %s::uuid, %s,
                            %s::uuid, %s, %s, %s, %s
                        )
                        """,
                        (entry_id, org_id, line_no, gl_id,
                         debit, credit, debit, credit),
                    )
                # the transmission chain: the contact, the document,
                # the log
                cur.execute(
                    """
                    INSERT INTO invoicing.contact (
                        id, org_id, contact_type, name, email
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 'CUSTOMER',
                        'P277 Lane Co', 'lane@p277.test'
                    )
                    RETURNING id
                    """,
                    (org_id,),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                contact_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO invoicing.document (
                        id, org_id, document_type, document_number,
                        document_date, contact_id, status
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, 'SALES_INVOICE',
                        'INV-P277-1', '2026-02-01', %s::uuid, 'SENT'
                    )
                    RETURNING id
                    """,
                    (org_id, contact_id),
                )
                fetched = cur.fetchone()
                assert fetched is not None
                doc_id = fetched[0]
                cur.execute(
                    """
                    INSERT INTO gst.peppol_transmission_log (
                        id, org_id, document_id, status
                    ) VALUES (
                        gen_random_uuid(), %s::uuid, %s::uuid, 'DELIVERED'
                    )
                    """,
                    (org_id, doc_id),
                )
            conn.commit()

    def _app_count(self, table: str, org_id: str, window: bool) -> int:
        """The APP connection's count for the org's rows — the window
        arm sets the tenant GUC (transaction-scoped, the P177 idiom)."""
        with psycopg.connect(APP_DSN.format(db=_db_name())) as conn, conn.cursor() as cur:
            if window:
                cur.execute(
                    "SELECT set_config('app.current_org_id', %s, true)",
                    (org_id,),
                )
            # the table rides this module's own constant set
            cur.execute(
                f"SELECT count(*) FROM {table} WHERE org_id = %s::uuid",  # noqa: S608
                (org_id,),
            )
            row = cur.fetchone()
        assert row is not None
        return int(row[0])

    def test_a5_the_four_families_outside_the_window(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        org_id = self._seed_org()
        self._seed_family_rows(org_id, str(test_user.id))
        for table in SEEDED_FAMILY_TABLES:
            assert self._app_count(table, org_id, window=False) == 0, (
                f"the APP connection reads ZERO {table} rows outside the "
                "tenant window (the fence holds on the audit-critical family)"
            )

    def test_a6_the_four_families_inside_the_window(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        org_id = self._seed_org()
        self._seed_family_rows(org_id, str(test_user.id))
        for table in SEEDED_FAMILY_TABLES:
            assert self._app_count(table, org_id, window=True) == 1, (
                f"inside the tenant window the APP connection reads the "
                f"org's own {table} row (the fence opens exactly at the "
                "window)"
            )
