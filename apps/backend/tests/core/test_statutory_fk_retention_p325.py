"""P325 / Wave C — the 18-CASCADE retention classification (r5's L-4
row, validated live against the test DB: 18 org FKs still CASCADE).

The classification (the retention doctrine the P282/P318/P324-M5
family carries — statutory-evidence rows never read as
org-delete-cascadable): the FIVE statutory-evidence tables move to
RESTRICT — core.consent_record (the PDPA consent evidence), core
.pdpa_breach_log (the breach assessment records), core
.filing_break_glass (the break-glass audit trail), core.uen_claim
(the UEN identity-claim evidence), gst.reminder_delivery (the
statutory reminder delivery log) — each with the ORM PROTECT mirror
(the collector never deletes the evidence rows). The thirteen
cascade-intended config/workspace tables (bank_account, account,
document_sequence, email_invitation, exchange_rate, fiscal_period,
fiscal_year, organisation_setting, role, user_organisation,
peppol_settings, tax_code, contact) keep the cascade — the intended
org-teardown shape, and the downstream NO ACTION web (journal lines
→ accounts, journal entries → fiscal periods) already refuses the
deletion for any org with history; the classification comment lands
in the schema beside the rung.
"""

from __future__ import annotations

import datetime

import pytest
from django.db import connection, models
from django.db.models import ProtectedError

from apps.core.models import FilingBreakGlass, Organisation

pytestmark = pytest.mark.django_db

# the five statutory-evidence tables (qualified schema.table)
STATUTORY_TABLES = (
    "core.consent_record",
    "core.pdpa_breach_log",
    "core.filing_break_glass",
    "core.uen_claim",
    "gst.reminder_delivery",
)


def _org_fk_action(model: type[models.Model]) -> str | None:
    """The model's org FK on_delete action as a short code — None when
    the model carries no org FK (the P324 introspection shape: the
    action lives on the field's remote side, never the bare
    ``field.on_delete``)."""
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


def _ddl_org_fk_actions() -> dict[str, str]:
    """The live catalog's org-FK confdeltype map (schema.table ->
    'c'/'r'/'n'/'a')."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT n.nspname, c.relname, con.confdeltype "
            "FROM pg_constraint con "
            "JOIN pg_class c ON c.oid = con.conrelid "
            "JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE con.confrelid = 'core.organisation'::regclass "
            "AND con.contype = 'f'",
        )
        return {
            f"{schema}.{table}": action for schema, table, action in cursor.fetchall()
        }


class TestTheStatutoryRetentionRungP325:
    def test_c1_the_five_statutory_fks_carry_restrict(self) -> None:
        """C1: the five statutory-evidence org FKs say RESTRICT in the
        live catalog (the pre-fix posture: all 18 CASCADE, live-verified
        this session — an org delete cascades the PDPA consent
        evidence, the breach log, the break-glass audit trail, the UEN
        claims and the reminder delivery log away)."""
        actions = _ddl_org_fk_actions()
        cascading = {
            tbl for tbl in STATUTORY_TABLES if actions.get(tbl) != "r"
        }
        assert not cascading, (
            f"statutory-evidence tables whose org FK is NOT RESTRICT: "
            f"{sorted(cascading)} (catalog: "
            f"{ {t: actions.get(t) for t in sorted(cascading)} }) — "
            "the statutory retention class (the L-4 classification)"
        )

    def test_c2_the_five_orm_mirrors_declare_protect(self) -> None:
        """C2: every statutory model declares the org PROTECT override
        (the P282 convention — the collector never deletes the
        evidence rows; the DB restriction is the backstop, never the
        only guard)."""
        from apps.core.models import (
            ConsentRecord,
            PdpaBreachLog,
            ReminderDelivery,
            UENClaim,
        )

        for model in (
            ConsentRecord,
            PdpaBreachLog,
            FilingBreakGlass,
            UENClaim,
            ReminderDelivery,
        ):
            assert _org_fk_action(model) == "protect", (
                f"{model.__name__}'s org FK must declare PROTECT (the "
                "ORM RESTRICT mirror — the pre-fix CASCADE inherits or "
                "the explicit CASCADE the models carried)"
            )

    def test_c3_the_collector_never_deletes_the_break_glass_evidence(
        self,
    ) -> None:
        """C3: the dynamic proof (the P324 M-5 exhibit shape): an org
        holding a break-glass record refuses the ORM delete — the
        collector raises ProtectedError BEFORE any evidence row
        vanishes. A CLEAN org (minted here — the shared fixture's
        membership→role PROTECT pair would answer the refusal for
        reasons unrelated to the break glass) deletes freely without
        the evidence row, isolating the proof to the statutory FK."""
        org = Organisation.objects.create(
            name="P325 break-glass probe",
            legal_name="P325 Break Glass Probe Pte Ltd",
            uen="P325BGP1",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        FilingBreakGlass.objects.create(
            org=org,
            reason="P325 statutory retention proof row",
            expires_at=datetime.datetime(
                2026, 12, 29, 23, 0, tzinfo=datetime.UTC
            ),
        )
        with pytest.raises(ProtectedError):
            org.delete()

    def test_c4_the_cascade_intended_family_holds_the_classification(
        self,
    ) -> None:
        """C4: the thirteen cascade-intended tables keep the CASCADE
        (the org-teardown shape — the L-4 classification's own other
        half; the pin keeps a future rung from flipping them without
        the classification being re-argued)."""
        actions = _ddl_org_fk_actions()
        cascade_intended = {
            "banking.bank_account",
            "coa.account",
            "core.document_sequence",
            "core.email_invitation",
            "core.exchange_rate",
            "core.fiscal_period",
            "core.fiscal_year",
            "core.organisation_setting",
            "core.role",
            "core.user_organisation",
            "gst.organisation_peppol_settings",
            "gst.tax_code",
            "invoicing.contact",
        }
        flipped = {
            tbl
            for tbl in cascade_intended
            if actions.get(tbl) not in ("c", None)
        }
        assert not flipped, (
            f"cascade-intended config tables whose FK flipped: "
            f"{sorted(flipped)} — the L-4 classification must be "
            "re-argued before any of these move"
        )
        # and the census: the CASCADE subset of the org-FK family is
        # EXACTLY the classification's thirteen (the audit's 18-way
        # CASCADE family minus the five this rung moved to RESTRICT)
        still_cascading = {
            tbl for tbl, action in actions.items() if action == "c"
        }
        assert still_cascading == cascade_intended, (
            f"the CASCADE family moved: extra={sorted(still_cascading - cascade_intended)} "
            f"missing={sorted(cascade_intended - still_cascading)} — the "
            "L-4 classification census must be re-argued before the "
            "family changes"
        )

    def test_c5_the_schema_carries_the_classification_comment(self) -> None:
        """C5: the schema file documents the classification at the
        rung — the statutory five + the cascade-intended thirteen
        (the downstream NO ACTION web the thirteen ride: journal
        lines → accounts, journal entries → fiscal periods — the
        org-with-history deletion is already refused)."""
        schema = (
            __import__("pathlib")
            .Path(__file__)
            .resolve()
            .parents[4]
            .joinpath("apps/backend/database_schema.sql")
            .read_text(encoding="utf-8")
        )
        assert "RUNG v1.2.106" in schema, (
            "the v1.2.106 retention rung banner must land in the schema"
        )
        assert "cascade-intended" in schema, (
            "the L-4 classification comment (the cascade-intended "
            "thirteen) must document the retention split at the rung"
        )
