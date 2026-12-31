"""P197 — the generic email outbox rung (schema v1.2.56, ADD TABLE ONLY).

The standing register's own row (the P128-era forward register: "the
generic-email-outbox dispatcher"), executed here as the transport-evidence
half of the outbox wave. The 2026-12-12 audit pair's findings are all
closed (P193–P196); this wave consumes the FORWARD REGISTER's head:
L-1-r1's full closure (the verified-email gates) needs the durable
delivery record the six ``EmailMessage(...).send()`` sites never had —
``gst.reminder_delivery`` (P186) stays the filing-reminder BUSINESS
evidence (the dedup triple); ``core.email_outbox`` is the generic
TRANSPORT evidence every email kind shares.

The P197 contract (docs/REMEDIATION_PLAN_2026-12-12_P197.md §1):

- one durable row per outbound email: the kind vocabulary
  (VERIFICATION_EMAIL / PASSWORD_RESET / INVITATION / BREACH_ALERT /
  FILING_REMINDER / INVOICE), the recipient, the subject, the rendered
  body, the PENDING → SENT lifecycle (the bounded retry → the terminal
  FAILED);
- the claim/lease doctrine generalized from P186: claim-first, the
  15-minute crashed-worker lease, a stamped row is NEVER re-claimable
  (Leg B pins the dispatch ceremony; this module pins the SCHEMA);
- the §17b four-policy RLS block (the P104/P136/P139 hand-created
  convention) — org-scoped; the user-scoped rows (a pre-org
  verification email) carry org_id NULL and the log_change trigger
  anchors NULL (the honest P132/M-01 shape for org-less rows);
- the P133-class audit trigger (``trg_audit_email_outbox``) — the
  INSERT/claim/stamp lifecycle lands the immutable trail. NO new
  vocabulary word: the trigger's own CREATE/UPDATE/DELETE rows are the
  delivery evidence (the outbox row IS the record the REMINDER_SENT
  emission used to compensate for its absence);
- the census moves 41/137/35 -> 42/141/36 — ONE table, its four
  policies, its trigger; the version pins move to v1.2.56.

The five rows: the census · the model map · the RLS set · the audit
trigger row · the idempotent re-run.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _count(sql: str) -> int:
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return int(cursor.fetchone()[0])


class TestTheSchemaRung:
    def test_the_census_moves_to_42_141(self) -> None:
        """The second new table of the outbox family: 42 domain objects /
        141 policies (live against the test DB — the p186 canonical
        census query)."""
        objects = _count(
            "SELECT count(*) FROM information_schema.tables WHERE "
            "table_schema IN ('core','coa','gst','journal','invoicing',"
            "'banking','audit') AND table_name NOT LIKE 'django_%' "
            "AND table_name NOT LIKE 'auth_%' "
            "AND table_name NOT LIKE 'token_blacklist_%'"
        )
        policies = _count(
            "SELECT count(*) FROM pg_policies WHERE schemaname IN "
            "('core','coa','gst','journal','invoicing','banking','audit')"
        )
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 objects — core.session_revoke; the header/banner 1.2.86).
        assert objects == 48, f"42 domain objects — got {objects}"
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"141 policies — got {policies}"

    def test_the_table_exists_with_the_expected_shape(self) -> None:
        """core.email_outbox: the transport columns, the kind/status
        CHECKs, the claim-lease stamps, the bounded-attempts counter."""
        columns = _count(
            "SELECT count(*) FROM information_schema.columns WHERE "
            "table_schema='core' AND table_name='email_outbox' AND "
            "column_name IN ('id','org_id','user_id','kind',"
            "'recipient_email','subject','body','status','claimed_at',"
            "'claim_expires_at','attempts','last_error','sent_at',"
            "'created_at','updated_at')"
        )
        assert columns == 15, f"the 15 transport columns — got {columns}"
        # the kinds the six send sites speak
        kinds = _count(
            "SELECT count(*) FROM core.email_outbox WHERE FALSE"
        )
        assert kinds == 0, "the table answers a query at all"
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                "conrelid = 'core.email_outbox'::regclass AND "
                "contype = 'c' AND pg_get_constraintdef(oid) ILIKE '%kind%'"
            )
            kind_check = cursor.fetchone()
        assert kind_check is not None, "the kind CHECK constraint exists"
        assert "VERIFICATION_EMAIL" in kind_check[0]
        assert "FILING_REMINDER" in kind_check[0]
        assert "INVOICE" in kind_check[0]

    def test_the_status_check_carries_the_lifecycle(self) -> None:
        """PENDING / SENT / FAILED — the claim/stamp/retry lifecycle's
        own vocabulary (the terminal FAILED is the bounded retry's
        end)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                "conrelid = 'core.email_outbox'::regclass AND "
                "contype = 'c' AND pg_get_constraintdef(oid) ILIKE '%status%'"
            )
            status_check = cursor.fetchone()
        assert status_check is not None, "the status CHECK constraint exists"
        assert "PENDING" in status_check[0]
        assert "SENT" in status_check[0]
        assert "FAILED" in status_check[0]

    def test_the_rls_four_policy_set(self) -> None:
        """The §17b hand-created convention: ENABLE + FORCE, then the
        four org-scoped policies (the p186 mirror)."""
        rls_forced = _count(
            "SELECT count(*) FROM pg_catalog.pg_class c JOIN "
            "pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname='core' AND c.relname='email_outbox' "
            "AND c.relrowsecurity AND c.relforcerowsecurity"
        )
        assert rls_forced == 1, "RLS is enabled AND forced on core.email_outbox"
        names = _count(
            "SELECT count(*) FROM pg_policies WHERE schemaname='core' "
            "AND tablename='email_outbox' AND policyname IN ("
            "'rls_select_email_outbox','rls_insert_email_outbox',"
            "'rls_update_email_outbox','rls_delete_email_outbox')"
        )
        assert names == 4, f"the four §17b policies — got {names}"

    def test_the_audit_trigger_row_lands(self) -> None:
        """The P133-class evidence: the outbox row's INSERT lands the
        immutable trail (entity_table='email_outbox', action='CREATE');
        the claim/stamp UPDATE lands 'UPDATE'. NO vocabulary word —
        the row IS the record."""
        from apps.core.models import EmailOutbox

        row = EmailOutbox.objects.create(
            kind="VERIFICATION_EMAIL",
            recipient_email="p197-rung@example.com",
            subject="Confirm your LedgerSG email address",
            body="the rendered body",
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT action FROM audit.event_log WHERE "
                "entity_table='email_outbox' AND entity_id=%s ORDER BY "
                "created_at DESC LIMIT 1",
                [row.id],
            )
            found = cursor.fetchone()
        assert found is not None, "the INSERT landed the audit trail row"
        assert found[0] == "CREATE"
        row.status = "SENT"
        row.save()
        # NOTE: now() is fixed within the test's transaction — both audit
        # rows share one created_at, so the stamp row is asserted by its
        # own existence, never by a tie-broken ORDER BY.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log WHERE "
                "entity_table='email_outbox' AND entity_id=%s AND "
                "action='UPDATE'",
                [row.id],
            )
            stamped = cursor.fetchone()[0]
        assert stamped == 1, (
            "the stamp UPDATE landed the audit trail row"
        )

    def test_the_rung_is_idempotent_on_a_live_db(self) -> None:
        """The §17b convention: re-running the table block on a live
        post-rung host is harmless (CREATE IF NOT EXISTS / DROP+CREATE
        policies)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS core.email_outbox ("
                "id UUID PRIMARY KEY DEFAULT gen_random_uuid())"
            )
        # no error, and the real column set is untouched
        columns = _count(
            "SELECT count(*) FROM information_schema.columns WHERE "
            "table_schema='core' AND table_name='email_outbox'"
        )
        assert columns == 15, f"the column set is untouched — got {columns}"


class TestTheModelMap:
    def test_the_model_maps_the_table(self) -> None:
        """The EmailOutbox model: managed=False (the schema owns the
        DDL — the §13 rung ladder), the kinds/status vocabulary, the
        db_table path."""
        from apps.core.models import EmailOutbox

        assert EmailOutbox._meta.managed is False
        assert EmailOutbox._meta.db_table == 'core"."email_outbox'
        kinds = {c[0] for c in EmailOutbox._meta.get_field("kind").choices or []}
        assert kinds == {
            "VERIFICATION_EMAIL",
            "PASSWORD_RESET",
            "INVITATION",
            "BREACH_ALERT",
            "FILING_REMINDER",
            "INVOICE",
            # P211 (F-09): the three out-of-band security-notification
            # kinds the v1.2.65 rung widened the CHECK with
            "MFA_DEVICE_LOCKED",
            "MFA_DISABLED",
            "RECOVERY_CODE_USED",
            # P336/A6 (MFA-05): the two factor-ADDED kinds the v1.2.109
            # rung widened the CHECK with (the registry mirrors the live
            # constraint — the exact-equality pin stays exact)
            "MFA_ENABLED",
            "MFA_PASSKEY_ADDED",
        }
        statuses = {c[0] for c in EmailOutbox._meta.get_field("status").choices or []}
        assert statuses == {"PENDING", "SENT", "FAILED"}

    def test_the_org_and_user_anchors_are_nullable(self) -> None:
        """A pre-org verification email carries org_id NULL (the
        user-scoped row — the honest P132/M-01 shape); an org-scoped
        email (the invoice, the reminder) carries its org."""
        from apps.core.models import EmailOutbox

        user_scoped = EmailOutbox.objects.create(
            kind="VERIFICATION_EMAIL",
            recipient_email="pre-org@example.com",
            subject="s",
            body="b",
        )
        assert user_scoped.org_id is None
        assert user_scoped.user_id is None

    def test_a_row_keeps_the_identity_default(self) -> None:
        """The UUID PK defaults server-side (gen_random_uuid) and the
        model's own uuid4 fallback never conflicts with it."""
        from apps.core.models import EmailOutbox

        row = EmailOutbox.objects.create(
            kind="BREACH_ALERT",
            recipient_email="identity@example.com",
            subject="s",
            body="b",
        )
        assert isinstance(row.id, uuid.UUID)


class TestTheSchemaHeaderRung:
    def test_the_schema_header_reads_the_current_rung(self) -> None:
        """The header rung pin (the p103/p107 doc-truth gates derive
        from it — the residue sweep script confirms the standing pins).
        P198 in-step: the CURRENT rung is v1.2.61 (the passkey-arm
        probe-ladder ADD COLUMN rung — this row rides the header, not
        the rung it was born in)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, (
            "the schema header must read 1.2.57"
        )
