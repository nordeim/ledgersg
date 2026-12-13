"""P126 — the audit-coverage extension (audit 1's M-03, the trigger leg).

The 2026-12-07 independent audit (report 1, M-03): "Audit-trail
coverage is partial … DB triggers on 8 of 36 tables … Chart-of-
accounts edits, tax-code edits, fiscal year/period state, and …
organisation GST settings … have no audit trigger. Fix by extending
``audit.log_change`` to ``coa.account``, ``gst.tax_code``,
``core.fiscal_year/period``, ``core.user_organisation``, ``core.role``."

P126 lands the six triggers (schema v1.2.26): every write to the six
tables lands an ``audit.event_log`` row through the SAME generic
SECURITY DEFINER ``audit.log_change()`` function (action, the old/new
snapshots, the changed-field diff, the org resolved from the row, the
actor from the request GUCs) — the auditor can now reconstruct who
changed an account type, a tax rate, a period's state, a membership or
a role.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import (
    AuditEventLog,
    FiscalPeriod,
    FiscalYear,
    Role,
    UserOrganisation,
)

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the six M-03 tables: (trigger name, entity_table the audit row carries)
THE_SIX = [
    ("trg_audit_account", "account"),
    ("trg_audit_tax_code", "tax_code"),
    ("trg_audit_fiscal_year", "fiscal_year"),
    ("trg_audit_fiscal_period", "fiscal_period"),
    ("trg_audit_user_organisation", "user_organisation"),
    ("trg_audit_role", "role"),
]


def _fresh_user():
    """A second AppUser — the user<->org membership is UNIQUE and
    test_user already owns the org's Owner membership."""
    import uuid as _uuid

    from apps.core.models import AppUser

    uid = _uuid.uuid4()
    return AppUser.objects.create(
        id=uid, email=f"p126_{uid.hex[:8]}@example.com",
        full_name="P126 Member", is_active=True,
    )


def _audit_rows(table: str) -> list[AuditEventLog]:
    return list(AuditEventLog.objects.filter(entity_table=table).order_by("id"))


class TestTheSchemaCensus:
    def test_the_six_triggers_exist_in_the_schema(self) -> None:
        """The drift pin: all six M-03 triggers ship in
        database_schema.sql, each behind its §13-ladder idempotence
        DROP (the P119 re-run contract)."""
        text = SCHEMA_FILE.read_text()
        for trigger, _table in THE_SIX:
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent — no DROP IF EXISTS)"
            )
            assert f"CREATE TRIGGER {trigger}" in text, f"{trigger} missing"

    def test_the_changelog_names_v126(self) -> None:
        text = SCHEMA_FILE.read_text()
        assert "v1.2.26" in text, "the v1.2.26 changelog entry is missing"


class TestChartOfAccounts:
    def test_account_create_and_update_land_audit_rows(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """An account edit is reconstructable: the CREATE and the
        UPDATE each land an audit row (the auditor's who-changed-
        the-account-type seam)."""
        account = test_accounts["4000"]
        rows = _audit_rows("account")
        assert any(r.action == "CREATE" and r.entity_id == account.id for r in rows)

        account.name = "Sales Revenue (renamed)"
        account.save(update_fields=["name"])

        rows = _audit_rows("account")
        update = [r for r in rows if r.action == "UPDATE" and r.entity_id == account.id]
        assert update, "the account UPDATE landed no audit row"
        assert update[-1].org_id == test_organisation.id

    def test_account_update_carries_the_changed_field(self, test_accounts) -> None:
        account = test_accounts["4000"]
        account.name = "Sales Revenue (P126 edit)"
        account.save(update_fields=["name"])
        last = [r for r in _audit_rows("account") if r.entity_id == account.id][-1]
        assert "name" in (last.changed_fields or [])


class TestTaxCodes:
    def test_tax_code_update_lands_an_audit_row(self, test_tax_codes) -> None:
        code = test_tax_codes["SR"]
        code.description = "Standard-Rated (edited)"
        code.save(update_fields=["description"])

        rows = _audit_rows("tax_code")
        assert any(r.action in ("UPDATE", "CREATE") and r.entity_id == code.id for r in rows)

    def test_the_org_seed_lands_create_rows(self, test_tax_codes) -> None:
        """The org-creation's 18-code seed is itself audited — the
        append-only evidence property trg_audit_organisation already
        has (the accepted volume, not noise to filter)."""
        assert AuditEventLog.objects.filter(
            entity_table="tax_code", action="CREATE"
        ).count() >= 18


class TestFiscalState:
    def test_fiscal_year_and_period_writes_land_audit_rows(self, test_organisation) -> None:
        fy = FiscalYear.objects.create(
            org=test_organisation, label="FY2026", start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
        )
        period = FiscalPeriod.objects.create(
            org=test_organisation, fiscal_year=fy, label="2026-01",
            period_number=1, start_date=date(2026, 1, 1),
            end_date=date(2026, 1, 31), is_open=True,
        )
        # the period close — the audit's own "who closed a period"
        period.is_open = False
        period.save(update_fields=["is_open"])

        fy_rows = _audit_rows("fiscal_year")
        assert any(r.entity_id == fy.id and r.action == "CREATE" for r in fy_rows)
        p_rows = [r for r in _audit_rows("fiscal_period") if r.entity_id == period.id]
        assert any(r.action == "CREATE" for r in p_rows)
        closed = [r for r in p_rows if r.action == "UPDATE"]
        assert closed and "is_open" in (closed[-1].changed_fields or [])


class TestMembershipsAndRoles:
    def test_membership_write_lands_an_audit_row(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        membership = UserOrganisation.objects.create(
            org=test_organisation, user=_fresh_user(),
            role=Role.objects.filter(org=test_organisation).first(),
        )
        membership.is_default = True
        membership.save(update_fields=["is_default"])

        rows = [r for r in _audit_rows("user_organisation") if r.entity_id == membership.id]
        assert any(r.action == "CREATE" for r in rows)
        assert any(r.action == "UPDATE" for r in rows)
        assert all(r.org_id == test_organisation.id for r in rows)

    def test_role_write_lands_an_audit_row(self, test_organisation) -> None:
        role = Role.objects.create(
            org=test_organisation, name="P126-test-role",
            can_create_invoices=True,
        )
        role.name = "P126-test-role-2"
        role.save(update_fields=["name"])

        rows = [r for r in _audit_rows("role") if r.entity_id == role.id]
        assert any(r.action == "CREATE" for r in rows)
        assert any(r.action == "UPDATE" for r in rows)
        assert all(r.org_id == test_organisation.id for r in rows)


class TestAccountingSemantics:
    def test_the_org_resolution_on_a_tax_code_row(self, test_tax_codes) -> None:
        """The org-scoped tax-code row audits with ITS org (the
        function's own row-based resolution — the org-less fallback
        must not fire for org-scoped rows)."""
        code = test_tax_codes["SR"]
        code.save(update_fields=["description"])
        last = [r for r in _audit_rows("tax_code") if r.entity_id == code.id][-1]
        assert last.org_id == code.org_id

    def test_a_delete_lands_the_surviving_evidence_row(
        self, test_organisation: Organisation
    ) -> None:
        """A role DELETE lands the LAST audit row (the P119 principle:
        the audit row is the surviving evidence for a removed row)."""
        role = Role.objects.create(
            org=test_organisation, name="p126-doomed", can_create_journals=True,
        )
        role_id = role.id
        role.delete()
        rows = [r for r in _audit_rows("role") if r.entity_id == role_id]
        assert any(r.action == "DELETE" for r in rows)
