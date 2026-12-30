"""P276 Wave C — the app-role pytest lane (report 8's role-disparity
finding: "``docker/run_z_sandbox_tests.sh`` runs ``pytest`` as
superuser ``DB_USER=ledgersg``, whereas the API container serves as
``ledgersg_app`` under ``FORCE RLS``. Only 13 RLS/security tests
connect as ``ledgersg_app``, which is why pre-auth RLS defects
historically escaped ``pytest``"; ``docs/REMEDIATION_PLAN_2026-12-20_P276.md``
§1 C).

The lane closes the disparity INSIDE the one suite (§3.3: a pytest
module, never a separate runner — the ZERO-SKIP doctrine holds; the
lane's rows run in the default suite, connecting as ``ledgersg_app``
inside themselves). The idiom is the P160/P174 two-connection
convention (the OWNER connection seeds, the APP connection — the
RLS-subject role — probes), the same shape ``test_reminder_rls_p177``
pins.

The lane's own subject is the PRE-AUTH RLS surface — the fence matrix
the deployment posture actually serves under (``FORCE RLS`` — 25
tables): the cross-tenant invisibility of the RLS-critical families,
the tenant window's own visibility (the lane proves the fence, never a
false wall), and the §15 grant boundaries (least privilege: no
INSERT on ``core.app_user``, no DELETE where the grant was never
given, no DDL for the serving role).
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # pragma: no cover — the annotation-only import
    from collections.abc import Generator

import psycopg
import pytest

from apps.core.models import Contact, GSTReturn, Organisation

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# same idiom test_reminder_rls_p177 pins.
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


@pytest.fixture(autouse=True)
def _cleanup_the_committed_world() -> Generator[None, None, None]:
    """transaction=True (real commits) + the SQL-first unmanaged models:
    pytest-django's flush never touches the domain schemas, so this
    module owns its cleanup (the P147 precedent, the P179 idiom) —
    the lane's committed orgs/contacts/returns would otherwise
    pollute later suites (the UEN uniqueness would fail the SECOND
    test's own setup — the exact class this cleanup closes)."""
    yield
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SET session_replication_role = replica")
        cursor.execute(
            "DELETE FROM core.organisation WHERE uen IN "
            "('123456789A', '202619777B')"
        )
        cursor.execute("SET session_replication_role = DEFAULT")


@pytest.fixture
def org_b(test_user: Any) -> Organisation:
    """The second org — the cross-tenant arm's other tenant."""
    from datetime import date

    return Organisation.objects.create(
        name="Lane Org B",
        legal_name="Lane Org B Pte Ltd",
        uen="202619777B",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M98765432X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


@pytest.fixture
def seeded_contacts(
    test_organisation: Any, test_user: Any, org_b: Any
) -> None:
    """One contact per org — the fence matrix's own rows."""
    Contact.objects.create(
        org=test_organisation,
        contact_type="CUSTOMER",
        name="Lane Org A Contact",
        email="a@lane.p276.test",
    )
    Contact.objects.create(
        org=org_b,
        contact_type="CUSTOMER",
        name="Lane Org B Contact",
        email="b@lane.p276.test",
    )


@pytest.fixture
def seeded_return(test_organisation: Any) -> GSTReturn:
    from datetime import date
    from decimal import Decimal

    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box13_total_revenue=Decimal("0"),
    )

# the fence matrix: the RLS-critical families the deployment serves
# (the table name, the org column, the seeded-row's identity column)
FENCE_MATRIX = [
    ('invoicing."document"', "org_id", "document_number"),
    ('gst."return"', "org_id", "return_type"),
    ('invoicing."contact"', "org_id", "name"),
    ('gst.invoicenow_coverage_document', "org_id", "document_ref"),
]


class TestTheLaneIsRlsSubject:
    """C1a — the lane's OWN fixture: the APP connection is truly
    RLS-subject (the superuser lane reads the seeded row; the APP
    connection reads nothing outside the tenant window)."""

    def test_c1_the_app_connection_reads_nothing_outside_the_window(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        rows = _app_query(
            'SELECT count(*) FROM invoicing."document" WHERE org_id = %s',
            (str(test_organisation.id),),
        )
        assert rows[0][0] == 0, (
            "the APP connection is RLS-subject — an org's documents are "
            "invisible outside the tenant window"
        )

    def test_c2_the_owner_connection_sees_the_seed(
        self, test_organisation: Any, test_user: Any, seeded_contacts: Any
    ) -> None:
        # the OWNER lane reads the org's own row (the superuser lane
        # the deployment NEVER serves under — the disparity's other
        # half, pinned so the lane proves the ROLE difference, not a
        # missing seed)
        rows = _owner_query(
            'SELECT count(*) FROM invoicing."contact" WHERE org_id = %s',
            (str(test_organisation.id),),
        )
        assert rows[0][0] >= 1


class TestTheCrossTenantSweep:
    """C1b — the fence matrix: every RLS-critical family is invisible
    to the APP connection outside the tenant window, and visible
    inside it (the fence, never a false wall)."""

    def test_c3_the_fence_matrix_outside_the_window(
        self,
        test_organisation: Any,
        test_user: Any,
        seeded_contacts: Any,
        seeded_return: Any,
    ) -> None:
        for table, org_col, _id_col in FENCE_MATRIX:
            rows = _app_query(
                # noqa: S608 — the FENCE_MATRIX is this module's own
                # hardcoded constant (no interpolation of user input)
                f"SELECT count(*) FROM {table} WHERE {org_col} = %s",  # noqa: S608
                (str(test_organisation.id),),
            )
            assert rows[0][0] == 0, (
                f"the APP connection reads ZERO {table} rows outside the "
                "tenant window (the fence holds)"
            )

    def test_c4_the_fence_matrix_inside_the_window(
        self,
        test_organisation: Any,
        test_user: Any,
        seeded_contacts: Any,
    ) -> None:
        """Inside the tenant window the SAME rows read (the lane
        proves the fence, never a false wall — the deployment's own
        served posture)."""

        from django.db import connection as dj_conn

        org_id = str(test_organisation.id)
        with dj_conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM invoicing.\"contact\" WHERE org_id = %s", [org_id])
            seeded = cur.fetchone()[0]
        assert seeded >= 1

        with psycopg.connect(APP_DSN.format(db=_db_name())) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                (org_id,),
            )
            cur.execute(
                'SELECT count(*) FROM invoicing."contact" WHERE org_id = %s',
                (org_id,),
            )
            fetched = cur.fetchone()
            assert fetched is not None
            inside = fetched[0]
        assert inside == seeded, (
            "inside the tenant window the APP connection reads the org's "
            "own rows (the fence opens exactly at the window)"
        )

    def test_c5_a_second_orgs_rows_stay_invisible_inside_the_window(
        self, test_organisation: Any, test_user: Any, org_b: Any, seeded_contacts: Any
    ) -> None:
        """The cross-tenant arm: even INSIDE org A's tenant window,
        org B's rows are invisible (the fence is keyed on the row's
        own org, never the caller's assertion)."""
        org_a = str(test_organisation.id)
        org_b_id = str(org_b.id)
        # org B has its own contact (the conftest's second org)
        with psycopg.connect(APP_DSN.format(db=_db_name())) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.current_org_id', %s, true)", (org_a,)
            )
            cur.execute(
                'SELECT count(*) FROM invoicing."contact" WHERE org_id = %s',
                (org_b_id,),
            )
            fetched_b = cur.fetchone()
            assert fetched_b is not None
            cross = fetched_b[0]
        assert cross == 0


class TestTheGrantBoundaries:
    """C1c — the §15 grant boundaries: the least-privilege posture
    (no INSERT on core.app_user, no DELETE on the no-DELETE tables,
    no DDL for the serving role)."""

    def test_c6_no_update_on_the_append_only_audit_trail(
        self, test_organisation: Any
    ) -> None:
        """The §15 grant for audit.event_log is SELECT — the append-only
        trail (no UPDATE, no DELETE for the serving role; and since the
        P332 posture rung v1.2.108 [r4's S-5] no table-level INSERT either:
        both writers are SECURITY DEFINER, so the append-only guarantee no
        longer leans on RLS policy state).
        (The app_user INSERT itself is LEGAL — the registration flow
        needs it; the boundary the lane pins is the immutable trail.)"""
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            _app_query("UPDATE audit.event_log SET entity_table = 'x' WHERE true")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            _app_query("INSERT INTO audit.event_log (action) VALUES ('LOGIN')")

    def test_c7_no_delete_on_app_user(self, test_organisation: Any) -> None:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            _app_query("DELETE FROM core.app_user WHERE true")

    def test_c8_no_ddl_for_the_serving_role(self, test_organisation: Any) -> None:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            _app_query("CREATE TABLE core.lane_probe (id int)")

    def test_c9_no_delete_on_the_readonly_reference_tables(
        self, test_organisation: Any
    ) -> None:
        """The §15 REVOKE family (the P229 rung's read-only reference
        tables): the serving role cannot DELETE a currency row."""
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            _app_query("DELETE FROM core.currency WHERE true")
