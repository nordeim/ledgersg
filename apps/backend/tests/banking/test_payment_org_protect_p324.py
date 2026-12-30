"""P324 / Wave E — the Payment org-FK PROTECT mirror + the
ORM-versus-DDL alignment sweep (the 2026-12-28 audit report 5's M-5,
re-validated at source AND catalog this session).

The pre-fix posture (confirmed at source + live catalog on the P323
tree): ``Payment`` inherits ``org`` with ``on_delete=CASCADE`` from
``TenantModel`` (no override on the model) while the DDL constraint
``banking_payment_org_id_fkey`` says RESTRICT (``confdeltype='r'``,
verified in the live catalog) — the ORM/DDL mismatch the P318 wave
closed for ``threshold_snapshot``/``bank_transaction``/``journal_entry``
leaves Payment as the last member. The collector deletes the
statutory payment evidence BEFORE the DB restriction ever fires
(r1's dynamic-proof class on the threshold twin).

The fix (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave E): the
explicit ``org`` PROTECT override (the P282/P318 convention) + the
ORM-versus-``pg_constraint`` alignment sweep the audit's own fix asked
for (every DDL RESTRICT org-FK table has an ORM PROTECT mirror — and
every ORM PROTECT mirror a DDL RESTRICT — the drift detector, so no
future rung can reopen the class silently).
"""

from __future__ import annotations

import datetime
from decimal import Decimal

import pytest
from django.apps import apps as django_apps
from django.db import connection, models
from django.db.models import ProtectedError

from apps.core.models import (
    BankAccount,
    Contact,
    Organisation,
    Payment,
)

pytestmark = pytest.mark.django_db


def _org_fk_action(model: type[models.Model]) -> str | None:
    """The model's org FK on_delete action as a short code — None when
    the model carries no org FK. The action lives on the field's
    remote side in this Django (the P324 introspection: never the
    bare ``field.on_delete`` — the AttributeError on the non-FK and
    the reverse-relation shapes)."""
    for field in model._meta.get_fields():
        if field.is_relation and field.name == "org" and hasattr(field, "remote_field"):
            action = getattr(field.remote_field, "on_delete", None)
            if action is models.CASCADE:
                return "cascade"
            if action is models.PROTECT:
                return "protect"
            if action is models.RESTRICT:
                return "restrict"
            return "other"
    return None


class TestThePaymentOrgProtectMirrorP324:
    def test_e1_the_model_declares_protect(self) -> None:
        """The source pin: Payment's own org FK declares PROTECT (the
        P282 convention — the pre-fix inherited CASCADE)."""
        assert _org_fk_action(Payment) == "protect", (
            "the statutory payment record's org FK must carry the ORM "
            "RESTRICT mirror (PROTECT — the P318 family's last member)"
        )

    def test_e2_the_orm_ddl_alignment_sweep(self) -> None:
        """The drift detector (the audit's own demanded test): every
        DDL RESTRICT org-FK in the live catalog has an ORM PROTECT
        mirror, and every ORM PROTECT mirror a DDL RESTRICT — no
        direction of the mismatch can reopen silently."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT n.nspname, c.relname, con.confdeltype "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE con.confrelid = 'core.organisation'::regclass "
                "AND con.contype = 'f'",
            )
            # compose the qualified name in Python (never the SQL-side
            # string concat — the quoting mangling the first sweep shape)
            ddl_rows = {
                f"{schema}.{table}": action
                for schema, table, action in cursor.fetchall()
            }

        # the ORM side: every managed/unmanaged model's org FK
        # action. The SQL-First models declare db_table with the
        # schema-embedded quoting (``banking"."payment``) — strip the
        # quoting so the keys join against the catalog's plain
        # ``schema.table`` form.
        orm_actions: dict[str, str | None] = {}
        for model in django_apps.get_models():
            orm_actions[model._meta.db_table.replace('"', "")] = _org_fk_action(model)

        # P330/E2: only tables that HAVE an ORM model can drift — an
        # unmodelled table (invoicing.document_attachment) has no
        # collector to mirror
        ddl_restrict_tables = {
            tbl
            for tbl, action in ddl_rows.items()
            if action in {"r", "a"} and tbl in orm_actions
        }
        orm_protect_tables = {
            tbl for tbl, action in orm_actions.items() if action == "protect"
        }

        # every DDL RESTRICT table must have an ORM PROTECT mirror
        unmirrored = ddl_restrict_tables - orm_protect_tables
        assert not unmirrored, (
            "DDL RESTRICT org-FK tables with NO ORM PROTECT mirror (the "
            "collector deletes the rows before the DB restriction "
            f"fires): {sorted(unmirrored)}"
        )
        # every ORM PROTECT mirror must have a DDL FK that REFUSES the
        # delete (the reverse drift — an ORM guard without the DB-level
        # constraint). P330/E2: RESTRICT or NO ACTION both refuse at the
        # database — the journal/invoice lines and the payment
        # allocation carry NO ACTION org-FKs with PROTECT mirrors.
        orphaned = {
            tbl
            for tbl in orm_protect_tables
            if ddl_rows.get(tbl) not in {"r", "a"}
        }
        assert not orphaned, (
            "ORM PROTECT org-FK mirrors with NO DDL RESTRICT/NO ACTION (the "
            "DB-level guarantee missing): "
            f"{sorted(orphaned)} (catalog says: "
            f"{ {t: ddl_rows.get(t) for t in sorted(orphaned)} })"
        )

    def test_e3_the_collector_never_deletes_the_payment(
        self, test_organisation: Organisation
    ) -> None:
        """The dynamic proof (r1's threshold-twin exhibit shape): an
        org holding a payment refuses the ORM delete — the collector
        raises ProtectedError BEFORE any row vanishes (the pre-fix
        collector deleted the payment and the DB RESTRICT never
        fired)."""
        org = test_organisation
        contact = Contact.objects.create(
            org=org,
            name="P324 payee",
            is_customer=False,
            email="p324-payee@example.com",
        )
        from apps.core.models import Account

        gl = Account.objects.create(
            org=org,
            code="1101",
            name="P324 Bank GL",
            account_type="ASSET",
        )
        bank = BankAccount.objects.create(
            org=org,
            bank_name="P324 Bank",
            account_number="1234567890",
            account_name="P324 Holder",
            currency="SGD",
            gl_account=gl,
        )
        Payment.objects.create(
            org=org,
            payment_type="RECEIVED",
            payment_number="PAY-P324-1",
            payment_date=datetime.date(2024, 1, 20),
            contact=contact,
            bank_account=bank,
            amount=Decimal("100.00"),
            base_amount=Decimal("100.00"),
            currency="SGD",
            payment_method="BANK_TRANSFER",
        )
        with pytest.raises(ProtectedError):
            org.delete()
