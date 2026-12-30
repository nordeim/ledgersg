"""P330 / Wave E2 — the child-ledger ORM/DDL org-FK parity (the
2026-12-29 audit reports 2/5's L-02 and report 4's §3.2 L-01, validated
against the LIVE catalog this session).

The drift: ``journal.line``, ``invoicing.document_line`` and
``banking.payment_allocation`` carry DDL org-FKs that REFUSE the delete
(``NO ACTION`` / ``RESTRICT``), while their ORM mirrors declared
``CASCADE`` (``JournalLine``/``InvoiceLine`` explicitly,
``PaymentAllocation`` through the ``TenantModel`` default). Django's
collector would delete the rows BEFORE the database's restriction ever
fired — unreachable today only because each parent's own FK is
``PROTECT``-mirrored (the P318/P324 waves), which is a defence the
children must not borrow. The P324 drift gate compared RESTRICT ↔
PROTECT only, so the NO ACTION members passed it unmirrored.

The fix: the three children declare PROTECT (the P282/P318/P324
convention); the drift gate widens to DDL RESTRICT ∪ NO ACTION ↔ ORM
PROTECT over every table that HAS an ORM model.
"""

from __future__ import annotations

import pytest
from django.apps import apps as django_apps
from django.db import connection

from apps.core.models import InvoiceLine, JournalLine, PaymentAllocation
from tests.banking.test_payment_org_protect_p324 import _org_fk_action

pytestmark = pytest.mark.django_db


class TestTheChildLedgerOrgFkParityP330:
    def test_e2a_the_three_children_declare_protect(self) -> None:
        for model in (JournalLine, InvoiceLine, PaymentAllocation):
            assert _org_fk_action(model) == "protect", (
                f"{model.__name__}.org must carry the ORM RESTRICT mirror "
                "(PROTECT) — its DDL org-FK refuses the delete"
            )

    def test_e2b_the_widened_sweep_no_refusing_ddl_fk_lacks_an_orm_protect(
        self,
    ) -> None:
        """The drift detector widened: every DDL org-FK that REFUSES
        the delete (RESTRICT ``r`` or NO ACTION ``a``) on a table that
        HAS an ORM model must carry the ORM PROTECT mirror, and every
        ORM PROTECT mirror must have a refusing DDL FK."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT n.nspname, c.relname, con.confdeltype "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE con.confrelid = 'core.organisation'::regclass "
                "AND con.contype = 'f'",
            )
            ddl_rows = {
                f"{schema}.{table}": action
                for schema, table, action in cursor.fetchall()
            }
        orm_actions = {
            model._meta.db_table.replace('"', ""): _org_fk_action(model)
            for model in django_apps.get_models()
        }
        refusing = {tbl for tbl, action in ddl_rows.items() if action in {"r", "a"}}
        modelled_refusing = {tbl for tbl in refusing if tbl in orm_actions}
        unmirrored = {
            tbl for tbl in modelled_refusing if orm_actions.get(tbl) != "protect"
        }
        assert not unmirrored, (
            "DDL-refusing org-FK tables (RESTRICT or NO ACTION) with an ORM "
            "model but NO ORM PROTECT mirror: "
            f"{sorted(unmirrored)} (catalog says: "
            f"{ {t: ddl_rows[t] for t in sorted(unmirrored)} })"
        )
        orphaned = {
            tbl
            for tbl, action in orm_actions.items()
            if action == "protect" and ddl_rows.get(tbl) not in {"r", "a"}
        }
        assert not orphaned, f"ORM PROTECT mirrors with NO refusing DDL FK: {sorted(orphaned)}"
