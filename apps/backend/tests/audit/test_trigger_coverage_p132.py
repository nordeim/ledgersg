"""P132 — the audit-coverage core/gst rung (audit 2's M-01, the second
ladder rung).

The 2026-12-08 independent audit (report 2, finding M-01, Medium):
"DB audit coverage 14 of ~36 mutating tables … Fix: continue ladder
documents → journals → payments → banking, each with a RED-first
direct-SQL test." P126 closed the coa/core six (8 → 14); P131 closed
banking/invoicing (14 → 18). This rung — the P131 §4 register's named
core-domain + gst-domain remainder — lands the six triggers (schema
v1.2.28): core.app_user (the auth-identity mutations), core.exchange_
rate (the FX globals), core.document_sequence (the numbering), core.
organisation_setting (the key-value config), gst.threshold_snapshot
(the registration-threshold evidence), gst.organisation_peppol_settings
(the Peppol credentials row). DB audit coverage: 18 → 24 tables.

core.currency is EXCLUDED by design (registered forward): its PK is
``code CHAR(3)``, not a UUID — ``audit.log_change`` reads ``NEW.id``
(undefined on currency) and ``audit.event_log.entity_id`` is
``UUID NOT NULL``, so the row shape needs a deliberate design call,
not a trigger.

Two shared-writer extensions ride the same rung (CREATE OR REPLACE
audit.log_change):
- **the org-less fallback fix** — the undefined_column branch's
  ``v_org_id := NEW.id`` is correct ONLY for core.organisation (the
  row IS the org); every other org-less table (app_user) now anchors
  ``org_id = NULL`` — the honest shape the schema's own comment
  sanctions for pre-org LOGIN rows;
- **the app_user redaction** — ``to_jsonb(NEW) - 'password'``: the
  password-change FACT stays auditable (changed_fields is computed
  from the full rows, then the payloads are redacted), but the Django
  hash never lands in the immutable trail (the P97 envelope doctrine
  — no credential at rest).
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
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the six P132 tables: (trigger name, entity_table the audit row carries)
THE_SIX = [
    ("trg_audit_app_user", "app_user"),
    ("trg_audit_exchange_rate", "exchange_rate"),
    ("trg_audit_document_sequence", "document_sequence"),
    ("trg_audit_organisation_setting", "organisation_setting"),
    ("trg_audit_threshold_snapshot", "threshold_snapshot"),
    ("trg_audit_organisation_peppol_settings", "organisation_peppol_settings"),
]


def _audit_rows(table: str) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(entity_table=table).order_by("id")
    )


# ---------------------------------------------------------------------------
# 1. the schema census — the six triggers ship, idempotent
# ---------------------------------------------------------------------------


class TestTheSchemaCensusP132:
    def test_the_six_triggers_exist_in_the_schema(self) -> None:
        """The drift pin: all six P132 triggers ship in
        database_schema.sql, each behind its §13-ladder idempotence
        DROP (the P119/P126/P131 re-run contract)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for trigger, _table in THE_SIX:
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent — no DROP IF EXISTS)"
            )
            assert f"CREATE TRIGGER {trigger}" in text, f"{trigger} missing"

    def test_the_changelog_names_v128(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "v1.2.28 (2026-12-08)" in text, (
            "the v1.2.28 changelog entry is missing"
        )

    def test_the_live_db_carries_all_six_triggers(self) -> None:
        """The live census: the six triggers exist on the tables (the
        rung-applied DB — the same assertion shape as the P126/P131
        coverage gates)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgname FROM pg_trigger WHERE tgname IN "
                "('trg_audit_app_user','trg_audit_exchange_rate',"
                "'trg_audit_document_sequence','trg_audit_organisation_setting',"
                "'trg_audit_threshold_snapshot',"
                "'trg_audit_organisation_peppol_settings')"
            )
            names = {row[0] for row in cursor.fetchall()}
        assert names == {t for t, _ in THE_SIX}, (
            f"the live DB trigger census — got {sorted(names)}"
        )

    def test_the_log_change_orgless_fallback_is_name_guarded(self) -> None:
        """The A1 extension pin: the shared writer's org-less fallback
        anchors the org only for the organisation table itself; every
        other org-less table anchors NULL (the honest shape — never a
        wrong UUID in the org column)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "TG_TABLE_NAME = 'organisation'" in text, (
            "the org-less fallback must be name-guarded (the pre-P132 "
            "shape wrote the row's own id into org_id for EVERY org-less "
            "table)"
        )

    def test_the_log_change_redacts_the_app_user_password(self) -> None:
        """The A1 extension pin: the app_user row's payload drops the
        password key — the hash is never an audit payload."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "TG_TABLE_NAME = 'app_user'" in text and "'password'" in text, (
            "the app_user redaction seam is missing from audit.log_change"
        )


# ---------------------------------------------------------------------------
# 2. the per-table evidence — the audit's own direct-writer tests
# ---------------------------------------------------------------------------


class TestAppUserCoverage:
    def test_the_insert_lands_a_create_row_anchored_null(
        self, test_user: AppUser
    ) -> None:
        """The auth-identity mutation: a direct INSERT lands the CREATE
        row. The org anchor is NULL — the user row is org-less (the
        fallback fix; the pre-P132 shape would have written the user's
        id into org_id)."""
        from apps.core.models import AppUser

        uid = _uuid.uuid4().hex[:8]
        user = AppUser.objects.create(
            email=f"p132-{uid}@example.com",
            password="hash-not-a-secret-0000",
            full_name="P132 Direct User",
        )
        rows = [r for r in _audit_rows("app_user") if r.entity_id == user.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id is None, "the org-less anchor is NULL"
        # the redaction: the payload carries no password key
        assert "password" not in (rows[0].new_data or {}), (
            "the password hash must never land in the audit payload"
        )
        assert (rows[0].new_data or {}).get("email") == user.email

    def test_the_password_change_lands_the_fact_not_the_hash(
        self, test_user: AppUser
    ) -> None:
        """A password change lands the UPDATE row: changed_fields still
        records the password-change FACT (the diff is computed on the
        full rows), but neither old_data nor new_data carries the hash
        (the payloads are redacted after the diff)."""
        captured = test_user.id
        test_user.password = "new-hash-value-not-a-secret"
        test_user.save(update_fields=["password"])

        rows = [
            r for r in _audit_rows("app_user")
            if r.entity_id == captured and r.action == "UPDATE"
        ]
        assert rows, "the UPDATE row"
        row = rows[-1]
        assert "password" in (row.changed_fields or []), (
            "the password-change fact stays auditable"
        )
        assert "password" not in (row.new_data or {}), "the new payload"
        assert "password" not in (row.old_data or {}), "the old payload"
        assert row.org_id is None

    def test_the_security_state_columns_ride_unredacted(self, test_user) -> None:
        """The P101/P104 security-state columns are the auditable
        facts — a lockout bump rides the payload unredacted."""
        captured = test_user.id
        test_user.failed_login_attempts = 2
        test_user.save(update_fields=["failed_login_attempts"])

        rows = [
            r for r in _audit_rows("app_user")
            if r.entity_id == captured and r.action == "UPDATE"
        ]
        assert rows, "the lockout UPDATE row"
        assert (rows[-1].new_data or {}).get("failed_login_attempts") == 2


class TestExchangeRateCoverage:
    def test_the_create_and_update_rows_land(self, test_organisation) -> None:
        """The FX global (org-scoped): CREATE lands org-attributed; the
        rate UPDATE carries the changed field — the FX history is
        reconstructable from the trail alone."""
        from apps.core.models import ExchangeRate

        rate = ExchangeRate.objects.create(
            org=test_organisation,
            currency_code="USD",
            rate_date=date(2026, 12, 1),
            rate=Decimal("1.350000"),
            source="mas",
        )
        rows = _audit_rows("exchange_rate")
        create = [r for r in rows if r.entity_id == rate.id]
        assert create and create[0].action == "CREATE"
        assert create[0].org_id == test_organisation.id

        rate.rate = Decimal("1.360000")
        rate.save(update_fields=["rate"])
        update = [
            r for r in _audit_rows("exchange_rate")
            if r.entity_id == rate.id and r.action == "UPDATE"
        ]
        assert update and "rate" in (update[-1].changed_fields or [])
        assert update[-1].org_id == test_organisation.id


class TestDocumentSequenceCoverage:
    def test_the_create_and_update_rows_land(self, test_organisation) -> None:
        """The numbering row (the gap-free sequence the legal-number
        allocation walks): CREATE + the next_number bump land
        org-attributed — the numbering history is reconstructable."""
        from apps.core.models import DocumentSequence

        seq = DocumentSequence.objects.create(
            org=test_organisation,
            document_type="PURCHASE_CREDIT_NOTE",
            prefix="PCN-",
            next_number=1,
            padding=5,
        )
        rows = _audit_rows("document_sequence")
        create = [r for r in rows if r.entity_id == seq.id]
        assert create and create[0].action == "CREATE"
        assert create[0].org_id == test_organisation.id

        seq.next_number = 2
        seq.save(update_fields=["next_number"])
        update = [
            r for r in _audit_rows("document_sequence")
            if r.entity_id == seq.id and r.action == "UPDATE"
        ]
        assert update and "next_number" in (update[-1].changed_fields or [])
        assert update[-1].org_id == test_organisation.id


class TestOrganisationSettingCoverage:
    def test_the_create_and_update_rows_land(self, test_organisation) -> None:
        """The key-value config: CREATE + the setting change land
        org-attributed."""
        from apps.core.models import OrganisationSetting

        setting = OrganisationSetting.objects.create(
            org=test_organisation,
            setting_key="invoice_footer",
            setting_value={"text": "Thank you"},
        )
        rows = _audit_rows("organisation_setting")
        create = [r for r in rows if r.entity_id == setting.id]
        assert create and create[0].action == "CREATE"
        assert create[0].org_id == test_organisation.id

        setting.setting_value = {"text": "Thank you very much"}
        setting.save(update_fields=["setting_value"])
        update = [
            r for r in _audit_rows("organisation_setting")
            if r.entity_id == setting.id and r.action == "UPDATE"
        ]
        assert update and "setting_value" in (update[-1].changed_fields or [])
        assert update[-1].org_id == test_organisation.id


class TestThresholdSnapshotCoverage:
    def test_the_direct_sql_insert_lands_the_audit_row(
        self, test_organisation: Organisation
    ) -> None:
        """The audit's own prescribed shape — a RED-first DIRECT-SQL
        writer (no model exists for the table): the raw INSERT leaves
        its evidence row, org-attributed (the registration-threshold
        history is reconstructable)."""
        snap_id = _uuid.uuid4()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO gst.threshold_snapshot (
                    id, org_id, snapshot_date, rolling_12m_revenue,
                    threshold_amount, threshold_pct, alert_level
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, 'WATCH'
                )
                """,
                [snap_id, test_organisation.id, date(2026, 12, 1),
                 Decimal("500000.0000"), Decimal("1000000.0000"),
                 Decimal("50.00")],
            )
        rows = _audit_rows("threshold_snapshot")
        assert any(
            r.action == "CREATE" and r.entity_id == snap_id for r in rows
        ), "the direct-SQL CREATE row"
        row = [r for r in rows if r.entity_id == snap_id][-1]
        assert row.org_id == test_organisation.id, "the org attribution"
        assert (row.new_data or {}).get("alert_level") == "WATCH"


class TestOrganisationPeppolSettingsCoverage:
    def test_the_create_and_update_rows_land(self, test_organisation) -> None:
        """The Peppol credentials row: CREATE + the is_active flip land
        org-attributed — the credential lifecycle is reconstructable
        from the trail (the sealed envelope rides the payload; the
        envelope doctrine already keeps the plaintext out of the row
        itself)."""
        from apps.peppol.models import OrganisationPeppolSettings

        settings = OrganisationPeppolSettings.objects.create(
            org=test_organisation,
            access_point_provider="Storecove",
            access_point_api_url="https://api-sandbox.storecove.com",
            access_point_client_id="cid-1",
        )
        rows = _audit_rows("organisation_peppol_settings")
        create = [r for r in rows if r.entity_id == settings.id]
        assert create and create[0].action == "CREATE"
        assert create[0].org_id == test_organisation.id

        settings.is_active = False
        settings.save(update_fields=["is_active"])
        update = [
            r for r in _audit_rows("organisation_peppol_settings")
            if r.entity_id == settings.id and r.action == "UPDATE"
        ]
        assert update and "is_active" in (update[-1].changed_fields or [])
        assert update[-1].org_id == test_organisation.id


# ---------------------------------------------------------------------------
# 3. the shared-writer regression — the organisation anchor unchanged
# ---------------------------------------------------------------------------


class TestTheLogChangeRegression:
    def test_the_organisation_trigger_anchor_is_unchanged(
        self, test_user: AppUser
    ) -> None:
        """THE regression row (the A1 fallback fix must be
        byte-identical for the existing trigger): a direct org INSERT's
        CREATE row anchors org_id = the row's OWN id — the row IS the
        org (the pre-P132 special case, now name-guarded)."""
        from apps.core.models import Organisation

        uid = _uuid.uuid4().hex[:8]
        org = Organisation.objects.create(
            name=f"P132 Org {uid}",
            legal_name=f"P132 Org {uid} Pte Ltd",
            uen=f"{uid[:8]}A",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        rows = [
            r for r in _audit_rows("organisation")
            if r.entity_id == org.id and r.action == "CREATE"
        ]
        assert rows, "the organisation CREATE row"
        assert rows[0].org_id == org.id, (
            "the organisation trigger's own-id anchor — the name-guard "
            "must not change it"
        )
