"""P332 / Wave B — the v1.2.108 posture rung (the 2026-12-29 audit
report 4's S-1 + S-5, both validated live before the rung was cut).

S-1 — ``core.organisation.chk_igds_evidence`` shipped NOT VALID (the
P221 grandfathering) and was never validated: new rows are checked,
the pre-existing rows never were. Zero violating rows on either live
database at P332 — the rung VALIDATEs the constraint (a violating row
refuses the rung loudly; never a silent skip).

S-5 — ``ledgersg_app`` carried a table-level INSERT grant on
``audit.event_log`` that nothing can use (both writers —
``audit.append_event`` and the ``audit.log_change`` trigger — are
SECURITY DEFINER; a direct insert is RLS-refused). The rung revokes it:
the append-only guarantee no longer depends on policy state.

A constraint-validation move and an ACL move are census-blind — the
census HOLDS 48/158.
"""

from __future__ import annotations

import pathlib
import sys

import pytest

pytestmark = pytest.mark.django_db

REPO = pathlib.Path(__file__).resolve().parents[4]
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
SCRIPTS = REPO / "scripts"


def _one(sql: str) -> str:
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(sql)
        row = cursor.fetchone()
    assert row is not None
    return str(row[0]).lower()


class TestTheLivePosture:
    def test_b1_the_igds_evidence_constraint_is_validated(self) -> None:
        assert _one(
            "SELECT convalidated FROM pg_constraint "
            "WHERE conname = 'chk_igds_evidence' "
            "AND conrelid = 'core.organisation'::regclass"
        ) == "true", "chk_igds_evidence must read VALIDATED"

    def test_b2_the_app_role_cannot_insert_into_the_audit_log(self) -> None:
        assert _one(
            "SELECT has_table_privilege('ledgersg_app', "
            "'audit.event_log', 'INSERT')"
        ) == "false", "the dead table-level INSERT grant must be revoked"
        assert _one(
            "SELECT has_table_privilege('ledgersg_app', "
            "'audit.event_log', 'SELECT')"
        ) == "true", "the read grant stays"

    def test_b3_the_definer_write_path_is_intact(self) -> None:
        """The only write path — the SECURITY DEFINER function — stays
        executable by the app role after the revoke."""
        assert _one(
            "SELECT has_function_privilege('ledgersg_app', "
            "'audit.append_event(uuid,text,text,text,uuid,text,text,uuid,"
            "jsonb,jsonb,inet,text,text)', 'EXECUTE')"
        ) == "true"


class TestTheRungArtefacts:
    def test_b4_the_applier_and_the_chain_tail(self) -> None:
        if str(SCRIPTS) not in sys.path:
            sys.path.insert(0, str(SCRIPTS))
        import apply_p332_rung as rung  # type: ignore[import-not-found]
        import populated_upgrade_parity as drill  # type: ignore[import-not-found]

        assert rung.RUNG_VERSION == "1.2.108"
        rung._guard_rung_copy()  # the twin-source doctrine: script == schema block
        # P336: the chain grew — the P332 applier stays IN it, ahead of the tail
        assert "apply_p332_rung.py" in drill.THE_CHAIN
        assert drill.THE_CHAIN.index("apply_p332_rung.py") < len(drill.THE_CHAIN) - 1
        assert "VALIDATE CONSTRAINT chk_igds_evidence" in rung._RUNG_DDL
        assert "REVOKE INSERT ON audit.event_log FROM ledgersg_app" in rung._RUNG_DDL

    def test_b5_the_schema_file_moves_together(self) -> None:
        text = SCHEMA.read_text(encoding="utf-8")
        assert "Version:    1.2.109" in text
        # P336 in-step: the END banner moves with the header (the three
        # rung lines below are the P332 rung's own and stay at v1.2.108)
        assert "LedgerSG v1.2.109 — PostgreSQL 16+ Database Initialization" in text
        assert "RUNG v1.2.108 (2026-12-30, P332" in text
        assert "-- v1.2.108 (2026-12-30) — the P332 posture rung" in text
        assert "VALUES ('1.2.108', 'FRESH-BOOT', 'fresh-boot')" in text
        assert "GRANT SELECT ON audit.event_log TO ledgersg_app;" in text
        assert "GRANT SELECT, INSERT ON audit.event_log TO ledgersg_app;" not in text
