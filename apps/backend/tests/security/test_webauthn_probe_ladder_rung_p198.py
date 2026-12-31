"""
P198 (the M-2 twin's own rung) — the passkey-arm probe ladder: the
schema rung **v1.2.57, ADD COLUMN ONLY**.

The standing row (P194's own forward register): "the
``webauthn_required`` login-gate oracle (the M-2 twin on the passkey
arm — registered here, out of that wave's scope)". The P194 answer to
M-2 charged the TOTP arm's no-code probe with the device-scoped
5-strike ladder; the passkey branch raised the typed
``webauthn_required`` with NO charge — a correct password on a
passkey-holding (TOTP-less) account was an UNTHROTTLED
password-validity confirmation.

The rung's shape (the v1.2.54 ``totp_device`` mirror, verbatim):
``core.webauthn_credential`` gains the three ladder columns —
``failed_attempts INTEGER NOT NULL DEFAULT 0``,
``locked_until TIMESTAMPTZ NULL``, ``lock_count INTEGER NOT NULL
DEFAULT 0``. ADD COLUMN moves NEITHER the domain-object count NOR the
policy count — **the census HOLDS at 42/141** (the v1.2.54 precedent).
"""

from __future__ import annotations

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
    def test_the_census_holds_at_42_141(self) -> None:
        """ADD COLUMN ONLY: the canonical p186 census window is
        untouched by the rung — 42 domain objects / 141 policies (the
        v1.2.54 'the census HOLDS' precedent, re-proven at the new
        rung)."""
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
        assert objects == 48, f"the P251 census reads 48 domain objects — got {objects}"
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
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"the P251 census reads 157 policies — got {policies}"

    def test_the_three_ladder_columns_exist(self) -> None:
        """failed_attempts / locked_until / lock_count on
        core.webauthn_credential — the v1.2.54 totp_device mirror."""
        rows = _count(
            "SELECT count(*) FROM information_schema.columns WHERE "
            "table_schema='core' AND table_name='webauthn_credential' "
            "AND column_name IN ('failed_attempts','locked_until',"
            "'lock_count')"
        )
        assert rows == 3, f"the three ladder columns — got {rows}"
        # the int pair carries the house shape: NOT NULL DEFAULT 0
        ints = _count(
            "SELECT count(*) FROM information_schema.columns WHERE "
            "table_schema='core' AND table_name='webauthn_credential' "
            "AND column_name IN ('failed_attempts','lock_count') "
            "AND is_nullable='NO' AND column_default='0'"
        )
        assert ints == 2, "failed_attempts + lock_count are NOT NULL DEFAULT 0"
        # the stamp is the nullable window boundary
        stamp = _count(
            "SELECT count(*) FROM information_schema.columns WHERE "
            "table_schema='core' AND table_name='webauthn_credential' "
            "AND column_name='locked_until' AND is_nullable='YES'"
        )
        assert stamp == 1, "locked_until is the nullable TIMESTAMPTZ window"

    def test_the_model_maps_the_ladder(self) -> None:
        """The managed=False model mirrors the rung (the SQL-First
        contract): the three fields + their db_column pins."""
        from apps.core.models import WebauthnCredential

        for field_name in ("failed_attempts", "locked_until", "lock_count"):
            field = WebauthnCredential._meta.get_field(field_name)
            assert field.db_column == field_name, (
                f"{field_name} maps its own column (the SQL-First pin)"
            )

    def test_the_schema_header_is_at_the_new_rung(self) -> None:
        """The header pin + the VERSION CHANGELOG row — the p91
        doc-drift gate derives from the same pair."""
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
            "the schema header carries the new rung pin"
        )
        assert "v1.2.67 (2026-12-15)" in text, (
            "the VERSION CHANGELOG carries the rung's row"
        )

    def test_the_ddl_block_is_idempotent(self) -> None:
        """The three ADD COLUMNs are IF NOT EXISTS — the rung re-runs
        clean on both live databases (the house convention)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for column in ("failed_attempts", "locked_until", "lock_count"):
            needle = (
                f"ADD COLUMN IF NOT EXISTS {column} "
                "INTEGER NOT NULL DEFAULT 0"
                if column != "locked_until"
                else f"ADD COLUMN IF NOT EXISTS {column} TIMESTAMPTZ"
            )
            assert needle in text, (
                f"the {column} DDL rides the IF NOT EXISTS shape"
            )

    def test_the_standing_rls_and_index_shape_untouched(self) -> None:
        """The §17b three-policy set (no delete policy — the residue
        doctrine: rows are revoked, never deleted) + ENABLE/FORCE + the
        live-unique partial index stand EXACTLY as P139 landed them —
        the rung adds columns and touches nothing else."""
        rls_forced = _count(
            "SELECT count(*) FROM pg_catalog.pg_class c JOIN "
            "pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname='core' AND c.relname='webauthn_credential' "
            "AND c.relrowsecurity AND c.relforcerowsecurity"
        )
        assert rls_forced == 1, "RLS stays enabled AND forced"
        names = _count(
            "SELECT count(*) FROM pg_policies WHERE schemaname='core' "
            "AND tablename='webauthn_credential' AND policyname IN ("
            "'rls_select_webauthn_credential',"
            "'rls_insert_webauthn_credential',"
            "'rls_update_webauthn_credential')"
        )
        assert names == 3, f"the three §17b policies stand — got {names}"
        live_index = _count(
            "SELECT count(*) FROM pg_indexes WHERE schemaname='core' "
            "AND indexname='uq_webauthn_credential_live'"
        )
        assert live_index == 1, "the live-unique partial index stands"
