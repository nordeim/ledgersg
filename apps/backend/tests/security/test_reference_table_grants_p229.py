"""P229 — the §15 reference-table grant tightening (LSG10-I04, the
register's second addition, retired by this wave).

The finding (confirmed at source + on the live catalogue): the four
RLS-absent reference tables carry the blanket §15 DML grant
(``GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA …``)
— the app role holds DELETE on ``core.app_user`` (no runtime delete
path exists anywhere; the PDPA erasure redacts, never deletes the
row) and full DML on ``core.currency``, ``coa.account_type``,
``coa.account_sub_type`` (schema-seeded reference data; zero runtime
writes — the sole ``get_or_create`` on AccountType is a superuser-run
test).

The P229 §15 rung (v1.2.72 — grant edits are not policies; the census
HOLDS at 42/141):

- ``REVOKE DELETE ON core.app_user FROM ledgersg_app`` (register,
  profile updates and the MFA lifecycle keep INSERT/UPDATE; the ORM
  full-row SELECT keeps SELECT);
- ``REVOKE INSERT, UPDATE, DELETE`` on the three reference tables
  (SELECT stays — the ORM reads).

This file pins the rung's live-DB truth on the test database (both
gates and the scratch loads apply the same file): fail-closed
censuses through ``has_table_privilege`` — the grants the app role
holds are EXACTLY the runtime reality, no broader.
"""

from __future__ import annotations

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

# The four reference tables: the expected grant shape after the rung.
# None means "no privilege of that kind"; the tables are enumerated as
# (schema, table) pairs the §15 rung names.
REFERENCE_TABLES: dict[str, tuple[str, ...]] = {
    "core.currency": ("SELECT",),
    "coa.account_type": ("SELECT",),
    "coa.account_sub_type": ("SELECT",),
    "core.app_user": ("SELECT", "INSERT", "UPDATE"),
}
ALL_DML = ("SELECT", "INSERT", "UPDATE", "DELETE")


def _has_privilege(role: str, table: str, kind: str) -> bool:
    with connection.cursor() as cur:
        cur.execute("SELECT has_table_privilege(%s, %s, %s)", [role, table, kind])
        return bool(cur.fetchone()[0])


def _public_holds(table: str, kind: str) -> bool:
    """PUBLIC is a pseudo-grantee, not a role — the ACL census goes
    through information_schema (the superuser connection sees every
    grant)."""
    schema, _, name = table.partition(".")
    with connection.cursor() as cur:
        cur.execute(
            """
            SELECT 1 FROM information_schema.table_privileges
            WHERE grantee = 'PUBLIC'
              AND table_schema = %s AND table_name = %s
              AND privilege_type = %s
            """,
            [schema, name, kind],
        )
        return cur.fetchone() is not None


def _rls_absent_tables() -> set[str]:
    """The DOMAIN tables carrying ZERO policies (LEFT JOIN — an INNER
    join never surfaces the policy-less tables), EXCLUDING the
    documented Django framework residue (core.auth_* — the auth
    app's tables live in the core schema; never tenant data)."""
    with connection.cursor() as cur:
        cur.execute(
            """
            SELECT nspname || '.' || relname
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            LEFT JOIN pg_policy p ON p.polrelid = c.oid
            WHERE c.relkind = 'r'
              AND n.nspname IN ('core','coa','gst','journal','invoicing','banking')
              AND relname NOT LIKE 'auth\\_%'
            GROUP BY nspname, relname
            HAVING count(p.oid) = 0
            """
        )
        return {row[0] for row in cur.fetchall()}


class TestTheReferenceTableGrantsP229:
    """Rows a-e: the four tables' grant shape, the PUBLIC census, and
    the app_user DELETE revocation."""

    def test_a_core_currency_is_read_only_to_the_app_role(self) -> None:
        assert _has_privilege("ledgersg_app", "core.currency", "SELECT")
        for kind in ("INSERT", "UPDATE", "DELETE"):
            assert not _has_privilege("ledgersg_app", "core.currency", kind), (
                f"ledgersg_app must not hold {kind} on core.currency"
            )

    def test_b_coa_account_type_is_read_only_to_the_app_role(self) -> None:
        assert _has_privilege("ledgersg_app", "coa.account_type", "SELECT")
        for kind in ("INSERT", "UPDATE", "DELETE"):
            assert not _has_privilege("ledgersg_app", "coa.account_type", kind), (
                f"ledgersg_app must not hold {kind} on coa.account_type"
            )

    def test_c_coa_account_sub_type_is_read_only_to_the_app_role(self) -> None:
        assert _has_privilege("ledgersg_app", "coa.account_sub_type", "SELECT")
        for kind in ("INSERT", "UPDATE", "DELETE"):
            assert not _has_privilege(
                "ledgersg_app", "coa.account_sub_type", kind
            ), f"ledgersg_app must not hold {kind} on coa.account_sub_type"

    def test_d_core_app_user_has_no_delete(self) -> None:
        for kind in ("SELECT", "INSERT", "UPDATE"):
            assert _has_privilege("ledgersg_app", "core.app_user", kind), (
                f"ledgersg_app must hold {kind} on core.app_user (the runtime reality)"
            )
        assert not _has_privilege("ledgersg_app", "core.app_user", "DELETE"), (
            "ledgersg_app must never DELETE core.app_user rows "
            "(the PDPA erasure redacts; no runtime delete path exists)"
        )

    def test_e_public_holds_nothing_on_the_four(self) -> None:
        for table in REFERENCE_TABLES:
            for kind in ALL_DML:
                assert not _public_holds(table, kind), (
                    f"PUBLIC must hold nothing on {table} ({kind})"
                )

    def test_f_the_four_tables_are_exactly_these(self) -> None:
        """The census pin: the RLS-absent set is exactly the four — a
        fifth table losing its policies would silently join the class;
        this row fails first."""
        assert _rls_absent_tables() == set(REFERENCE_TABLES), (
            f"the RLS-absent set drifted: {_rls_absent_tables()!r}"
        )
