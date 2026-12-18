"""P133 — the audit-coverage transient security-artifact rung (audit 2's
M-01, the third ladder rung — the ladder's CLOSE).

The 2026-12-08 independent audit (report 2, finding M-01, Medium):
"DB audit coverage 14 of ~36 mutating tables … Fix: continue ladder
documents → journals → payments → banking, each with a RED-first
direct-SQL test." P126 closed the coa/core six (8 → 14); P131 closed
banking/invoicing (14 → 18); P132 closed core/gst (18 → 24). This
rung — the P132 §4 register's named remainder — lands the six
transient security-artifact triggers (schema v1.2.29):
core.email_invitation (the privilege-grant artifact),
core.password_reset_token + core.email_verification_token (the
single-use token artifacts, org-less), core.consent_record (the PDPA
consent history), core.pdpa_breach_log (the s26 breach log),
gst.peppol_transmission_log (the InvoiceNow delivery evidence).
DB audit coverage: 24 → 30 tables.

THE LADDER'S CLOSE: the four deliberate exclusions are named and
pinned as the final design posture — audit.event_log (the trail
itself; auditing the trail would recurse), core.currency (the
CHAR(3) PK static ISO-4217 catalogue), coa.account_type +
coa.account_sub_type (the SMALLINT PK static reference catalogues) —
their mutations are rare admin operations on seed catalogues, covered
by the app-emit layer. 30 of 34 domain tables covered; the register
is CLOSED, not parked.

One shared-writer extension rides the same rung (CREATE OR REPLACE
audit.log_change): **the token_hash redaction** — for the three
token-artifact tables the payload pair drops the ``token_hash`` key
(the single-use credential's sha256 hex never lands in the immutable
trail — the P97 envelope doctrine; the same class the P132 app_user
password redaction closed). The change FACT rides ``changed_fields``
(computed on the full rows BEFORE the redaction — the P132 ordering).
gst.peppol_transmission_log.request_hash is a payload digest, NOT a
credential — it rides unredacted by design (pinned below).
"""

from __future__ import annotations

import uuid as _uuid
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection

from apps.core.models import AuditEventLog

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the six P133 tables: (trigger name, entity_table the audit row carries)
THE_SIX = [
    ("trg_audit_email_invitation", "email_invitation"),
    ("trg_audit_password_reset_token", "password_reset_token"),
    ("trg_audit_email_verification_token", "email_verification_token"),
    ("trg_audit_consent_record", "consent_record"),
    ("trg_audit_pdpa_breach_log", "pdpa_breach_log"),
    ("trg_audit_peppol_transmission_log", "peppol_transmission_log"),
]

# the four deliberate exclusions — the ladder's CLOSED posture
THE_EXCLUSIONS = [
    "audit.event_log",
    "core.currency",
    "coa.account_type",
    "coa.account_sub_type",
]


def _audit_rows(table: str) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(entity_table=table).order_by("id")
    )


# ---------------------------------------------------------------------------
# 1. the schema census — the six triggers ship, the ladder is CLOSED
# ---------------------------------------------------------------------------


class TestTheSchemaCensusP133:
    def test_the_six_triggers_exist_in_the_schema(self) -> None:
        """The drift pin: all six P133 triggers ship in
        database_schema.sql, each behind its §13-ladder idempotence
        DROP (the P119/P126/P131/P132 re-run contract)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for trigger, _table in THE_SIX:
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent — no DROP IF EXISTS)"
            )
            assert f"CREATE TRIGGER {trigger}" in text, f"{trigger} missing"

    def test_the_changelog_names_v129(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "v1.2.29 (2026-12-08)" in text, (
            "the v1.2.29 changelog entry is missing"
        )

    def test_the_live_db_carries_all_six_triggers(self) -> None:
        """The live census: the six triggers exist on the tables (the
        rung-applied DB — the same assertion shape as the P126/P131/
        P132 coverage gates)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgname FROM pg_trigger WHERE tgname IN "
                "('trg_audit_email_invitation',"
                "'trg_audit_password_reset_token',"
                "'trg_audit_email_verification_token',"
                "'trg_audit_consent_record',"
                "'trg_audit_pdpa_breach_log',"
                "'trg_audit_peppol_transmission_log')"
            )
            names = {row[0] for row in cursor.fetchall()}
        assert names == {t for t, _ in THE_SIX}, (
            f"the live DB trigger census — got {sorted(names)}"
        )

    def test_the_live_db_census_is_30_of_34(self) -> None:
        """THE LADDER'S CLOSE: 30 of the 34 domain tables carried the
        audit trigger at v1.2.29/30 (the four exclusions are the named
        design posture — live DB census, the audit's own `grep -c`
        metric, re-settled).

        P136 in-step pin update: the census is 32 of 36 (the MFA rung
        v1.2.31's two security-artifact tables join their class's
        trigger — the ladder doctrine; the four exclusions stand)."""
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT count(*) FROM (
                    SELECT DISTINCT t.tgrelid
                      FROM pg_trigger t
                      JOIN pg_class c ON c.oid = t.tgrelid
                      JOIN pg_namespace n ON n.oid = c.relnamespace
                     WHERE t.tgname LIKE 'trg\\_audit\\_%'
                       AND c.relkind = 'r'
                       AND n.nspname IN ('core','gst','journal',
                           'invoicing','banking','coa')
                ) covered
                """
            )
            covered = cursor.fetchone()[0]
        # P197 in-step: the email-outbox rung's trg_audit_email_outbox (36 -> 37)
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P251 in-step: the trigger-coverage census moves 41 -> 42 (the
# v1.2.86 logout-scoping rung — core.session_revoke + its
# P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
# trg_audit_session_revoke; the header/banner 1.2.87).
        assert covered == 42, (
            f"the closed ladder + the MFA rung — 32 covered tables expected, got {covered}"
        )

    def test_the_log_change_redacts_the_token_hash(self) -> None:
        """The A1 extension pin: the shared writer's redaction block
        covers the three token-artifact tables — the single-use
        credential's hash is never an audit payload."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "TG_TABLE_NAME IN ('email_invitation'" in text, (
            "the token-table redaction seam is missing from audit.log_change"
        )
        # the rung comment names the class (the digest-not-credential
        # distinction for peppol_transmission_log rides the comment too)
        assert "request_hash" in text

    def test_the_schema_names_the_four_exclusions(self) -> None:
        """The CLOSED-posture pin: the §11a rung comment names the four
        deliberate exclusions — the design call the P132 §4 register
        registered forward is now a documented decision, not a gap."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "32 of 36" in text, (
            "the closed-ladder census comment (32 of 36, the P136-updated "
            "posture) is missing"
        )
        for exclusion in THE_EXCLUSIONS:
            assert exclusion in text, (
                f"the closed-ladder comment must name {exclusion}"
            )


# ---------------------------------------------------------------------------
# 2. the per-table evidence — the audit's own direct-writer tests
# ---------------------------------------------------------------------------


class TestEmailInvitationCoverage:
    def test_the_create_row_lands_redacted_and_org_anchored(
        self, test_organisation: Organisation
    ) -> None:
        """The privilege-grant artifact: a direct CREATE lands the
        audit row, org-anchored, with the token_hash REDACTED from the
        payload (the P97 doctrine) while the email rides it."""
        from apps.core.models import EmailInvitation, Role

        role = Role.objects.first() or Role.objects.create(
            name="Owner", code="OWNER"
        )
        token_hash = _uuid.uuid4().hex + _uuid.uuid4().hex  # 64 hex
        invite = EmailInvitation.objects.create(
            org=test_organisation,
            email=f"p133-{_uuid.uuid4().hex[:8]}@example.com",
            role=role,
            token_hash=token_hash,
            expires_at=datetime(2026, 12, 15, tzinfo=None),
        )
        rows = [r for r in _audit_rows("email_invitation")
                if r.entity_id == invite.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id == test_organisation.id
        assert "token_hash" not in (rows[0].new_data or {}), (
            "the single-use token's hash must never land in the payload"
        )
        assert (rows[0].new_data or {}).get("email") == invite.email

    def test_the_delete_row_survives_as_evidence(self, test_organisation) -> None:
        """The revocation: the DELETE row survives as evidence (the
        invitation's lifecycle is reconstructable)."""
        from apps.core.models import EmailInvitation, Role

        role = Role.objects.first() or Role.objects.create(
            name="Owner", code="OWNER"
        )
        invite = EmailInvitation.objects.create(
            org=test_organisation,
            email=f"p133d-{_uuid.uuid4().hex[:8]}@example.com",
            role=role,
            token_hash=_uuid.uuid4().hex + _uuid.uuid4().hex,
            expires_at=datetime(2026, 12, 15, tzinfo=None),
        )
        captured = invite.id
        invite.delete()
        rows = [r for r in _audit_rows("email_invitation")
                if r.entity_id == captured and r.action == "DELETE"]
        assert rows, "the DELETE row survives as evidence"
        assert "token_hash" not in (rows[0].old_data or {}), (
            "the old payload is redacted too"
        )


class TestPasswordResetTokenCoverage:
    def test_the_create_row_lands_org_null_and_redacted(self, test_user) -> None:
        """The single-use reset artifact (org-less): the CREATE row
        anchors NULL (the name-guarded fallback) and the token_hash is
        REDACTED from the payload."""
        from apps.core.models import PasswordResetToken

        token = PasswordResetToken.objects.create(
            user=test_user,
            token_hash=_uuid.uuid4().hex + _uuid.uuid4().hex,
            expires_at=datetime(2026, 12, 8, 12, 30),
        )
        rows = [r for r in _audit_rows("password_reset_token")
                if r.entity_id == token.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id is None, "the org-less anchor is NULL"
        assert "token_hash" not in (rows[0].new_data or {}), (
            "the token hash must never land in the payload"
        )
        assert (rows[0].new_data or {}).get("user_id") == str(test_user.id)

    def test_the_use_flip_lands_the_fact_not_the_hash(self, test_user) -> None:
        """The single-use consumption: the UPDATE row records the
        used_at change FACT (changed_fields) while neither payload
        carries the hash."""
        from apps.core.models import PasswordResetToken

        token = PasswordResetToken.objects.create(
            user=test_user,
            token_hash=_uuid.uuid4().hex + _uuid.uuid4().hex,
            expires_at=datetime(2026, 12, 8, 12, 30),
        )
        token.used_at = datetime(2026, 12, 8, 12, 5)
        token.save(update_fields=["used_at"])
        rows = [r for r in _audit_rows("password_reset_token")
                if r.entity_id == token.id and r.action == "UPDATE"]
        assert rows, "the UPDATE row"
        assert "used_at" in (rows[-1].changed_fields or []), (
            "the single-use consumption fact stays auditable"
        )
        assert "token_hash" not in (rows[-1].new_data or {})
        assert "token_hash" not in (rows[-1].old_data or {})


class TestEmailVerificationTokenCoverage:
    def test_the_create_row_lands_org_null_and_redacted(self, test_user) -> None:
        """The verification artifact (org-less): CREATE anchors NULL,
        token_hash REDACTED, the user anchor rides the payload."""
        from apps.core.models import EmailVerificationToken

        token = EmailVerificationToken.objects.create(
            user=test_user,
            token_hash=_uuid.uuid4().hex + _uuid.uuid4().hex,
            expires_at=datetime(2026, 12, 9, 12, 30),
        )
        rows = [r for r in _audit_rows("email_verification_token")
                if r.entity_id == token.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id is None, "the org-less anchor is NULL"
        assert "token_hash" not in (rows[0].new_data or {}), (
            "the token hash must never land in the payload"
        )
        assert (rows[0].new_data or {}).get("user_id") == str(test_user.id)


class TestConsentRecordCoverage:
    def test_the_create_row_lands_org_anchored(self, test_organisation) -> None:
        """The PDPA consent history: a direct CREATE lands the
        org-anchored audit row (the consent trail is reconstructable
        from the DB layer alone)."""
        from apps.core.models import ConsentRecord, Contact

        contact = Contact.objects.create(
            org=test_organisation,
            name=f"P133 Contact {_uuid.uuid4().hex[:6]}",
            contact_type="CUSTOMER",
        )
        record = ConsentRecord.objects.create(
            org=test_organisation,
            contact=contact,
            purpose="MARKETING",
            channel="EMAIL",
            granted_at=datetime(2026, 12, 8, 10, 0),
            source="web-form",
        )
        rows = [r for r in _audit_rows("consent_record")
                if r.entity_id == record.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id == test_organisation.id
        assert (rows[0].new_data or {}).get("purpose") == "MARKETING"

    def test_the_withdrawal_lands_the_changed_field(
        self, test_organisation: Organisation
    ) -> None:
        """The withdrawal: the UPDATE row carries the withdrawn_at
        change — the PDPA consent lifecycle (grant → withdraw) rides the
        DB trail."""
        from apps.core.models import ConsentRecord, Contact

        contact = Contact.objects.create(
            org=test_organisation,
            name=f"P133W Contact {_uuid.uuid4().hex[:6]}",
            contact_type="CUSTOMER",
        )
        record = ConsentRecord.objects.create(
            org=test_organisation,
            contact=contact,
            purpose="MARKETING",
            channel="EMAIL",
            granted_at=datetime(2026, 12, 8, 10, 0),
            source="web-form",
        )
        record.withdrawn_at = datetime(2026, 12, 8, 11, 0)
        record.save(update_fields=["withdrawn_at"])
        rows = [r for r in _audit_rows("consent_record")
                if r.entity_id == record.id and r.action == "UPDATE"]
        assert rows, "the UPDATE row"
        assert "withdrawn_at" in (rows[-1].changed_fields or [])


class TestPdpaBreachLogCoverage:
    def test_the_create_row_lands_org_anchored(self, test_user,
                                               test_organisation):
        """The s26 breach log: a direct CREATE lands the org-anchored
        row — the statutory trail is reconstructable from the DB layer
        alone."""
        from apps.core.models import PdpaBreachLog

        log = PdpaBreachLog.objects.create(
            org=test_organisation,
            reported_by=test_user,
            discovered_at=datetime(2026, 12, 7, 9, 0),
            breach_class="LOSS",
            affected_count=12,
            description="P133 direct-write probe — minimised",
        )
        rows = [r for r in _audit_rows("pdpa_breach_log")
                if r.entity_id == log.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id == test_organisation.id
        assert (rows[0].new_data or {}).get("breach_class") == "LOSS"


class TestPeppolTransmissionLogCoverage:
    def test_the_create_row_lands_org_anchored_hash_unredacted(
        self, test_organisation: Organisation
    ) -> None:
        """The InvoiceNow delivery evidence: a direct CREATE lands the
        org-anchored row, and request_hash rides the payload
        UNREDACTED — it is a payload digest, not a credential (the
        documented distinction, pinned)."""
        from apps.core.models import Contact, InvoiceDocument
        from apps.peppol.models import PeppolTransmissionLog

        contact = Contact.objects.create(
            org=test_organisation,
            name=f"P133P Contact {_uuid.uuid4().hex[:6]}",
            contact_type="CUSTOMER",
        )
        document = InvoiceDocument.objects.create(
            org=test_organisation,
            document_type="SALES_INVOICE",
            contact=contact,
            document_number=f"INV-P133-{_uuid.uuid4().hex[:6]}",
            issue_date=date(2026, 12, 8),
            due_date=date(2027, 1, 8),
            status="APPROVED",
        )
        entry = PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=document.id,
            status="DELIVERED",
            request_hash=_uuid.uuid4().hex + _uuid.uuid4().hex,
        )
        rows = [r for r in _audit_rows("peppol_transmission_log")
                if r.entity_id == entry.id]
        assert rows and rows[0].action == "CREATE", "the CREATE row"
        assert rows[0].org_id == test_organisation.id
        assert (rows[0].new_data or {}).get("request_hash") == (
            entry.request_hash
        ), "the payload digest rides unredacted by design"


# ---------------------------------------------------------------------------
# 3. the shared-writer regression — the P132 rows unchanged
# ---------------------------------------------------------------------------


class TestTheLogChangeRegressionP133:
    def test_the_app_user_redaction_is_unchanged(self, test_user) -> None:
        """THE regression row (the A1 extension must not disturb the
        P132 shape): the app_user password redaction still holds."""
        from apps.core.models import AppUser

        uid = _uuid.uuid4().hex[:8]
        user = AppUser.objects.create(
            email=f"p133-{uid}@example.com",
            password="hash-not-a-secret-0000",
            full_name="P133 Regression User",
        )
        rows = [r for r in _audit_rows("app_user")
                if r.entity_id == user.id]
        assert rows and rows[0].action == "CREATE"
        assert "password" not in (rows[0].new_data or {}), (
            "the P132 password redaction must hold after the extension"
        )
        assert (rows[0].new_data or {}).get("email") == user.email

    def test_the_organisation_anchor_is_unchanged(self, test_user) -> None:
        """THE regression row (the name-guarded fallback must not
        change): the organisation trigger's own-id anchor holds."""
        from apps.core.models import Organisation

        uid = _uuid.uuid4().hex[:8]
        org = Organisation.objects.create(
            name=f"P133 Org {uid}",
            legal_name=f"P133 Org {uid} Pte Ltd",
            uen=f"{uid[:8]}A",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        rows = [r for r in _audit_rows("organisation")
                if r.entity_id == org.id and r.action == "CREATE"]
        assert rows, "the organisation CREATE row"
        assert rows[0].org_id == org.id, (
            "the organisation trigger's own-id anchor must hold"
        )
