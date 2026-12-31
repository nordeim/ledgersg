"""P295/Wave D — the schema rung v1.2.101 (the registered rung family;
``docs/REMEDIATION_PLAN_2026-12-23_P295.md`` §1 Wave D).

D1 (the P294 register's standing row, re-validated at HEAD af5ad4ea):
the retention-purge recovery row (``RETENTION_PURGE_RECOVERED`` in
``audit.event_log``) has idempotency enforced ONLY at the application
layer — ``_recovery_row_claimed``'s check-then-emit guard, whose own
docstring names the residual ("both racers check before either
commits — a duplicate CRITICAL row is provenance noise"). The
register's own note: "needs its own rung; the duplicate is benign".
The rung closes the residual at the DB layer — the same layer that
owns every other immutability guarantee on ``audit.event_log``: the
PARTIAL unique index on the completion link
(``((new_data->>'completes')) WHERE action =
'RETENTION_PURGE_RECOVERED'``), with the family's dirty-volume
doctrine (audit rows are immutable and NO-DELETE: the rung counts
existing duplicates first — 0 → create; >0 → the duplicate-evidence
NOTICE + skip, never deletes a statutory row to land a constraint).

The census HOLDS 48 objects / 158 policies (an index moves no
pg_policies rows).
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.db import IntegrityError, connection

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
RUNG_SCRIPT = REPO / "scripts" / "apply_p295_rung.py"
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"


def _q(sql: str, params: list[Any] | None = None) -> list[tuple[Any, ...]]:
    with connection.cursor() as cur:
        cur.execute(sql, params or [])
        return list(cur.fetchall())


class TestTheRecoveryCompletesIndexP295:
    def test_d1_the_partial_unique_index_is_live(self) -> None:
        """The validated arm: the index exists, is UNIQUE, is PARTIAL
        (scoped to the recovery action), and rides the completion
        link expression — the DB-level idempotency the register's
        residual asked for."""
        rows = _q(
            "SELECT indexdef FROM pg_indexes "
            "WHERE schemaname = 'audit' AND indexname = "
            "'uq_event_log_recovery_completes'"
        )
        assert rows, (
            "audit.event_log must carry uq_event_log_recovery_completes"
        )
        definition = rows[0][0]
        assert "CREATE UNIQUE INDEX" in definition, definition
        assert "new_data ->> 'completes'" in definition, (
            f"the index rides the completion link expression "
            f"(got {definition})"
        )
        # the partial predicate: the recovery action rides the WHERE
        # clause (Postgres normalizes the cast shapes; pin the word in
        # the predicate, never the literal normalization)
        predicate = definition.split("WHERE", 1)[-1]
        assert "RETENTION_PURGE_RECOVERED" in predicate, (
            f"the index is PARTIAL on the recovery action (got {definition})"
        )

    def test_d1b_the_inline_definition_carries_the_index(self) -> None:
        """The fresh-load shape: §3's own index section carries the
        partial unique index (the rung alone would leave fresh loads
        without the DB-level guard)."""
        src = SCHEMA_FILE.read_text(encoding="utf-8")
        assert (
            "CREATE UNIQUE INDEX uq_event_log_recovery_completes" in src
        ), "the inline §3 must carry the recovery-completes index"
        # the inline definition is PARTIAL too — scoped to the action
        start = src.index(
            "CREATE UNIQUE INDEX uq_event_log_recovery_completes"
        )
        window = src[start : start + 600]
        assert "RETENTION_PURGE_RECOVERED" in window, (
            "the inline index carries the partial predicate"
        )

    def test_d1c_the_duplicate_completion_refuses(
        self, test_organisation: Organisation
    ) -> None:
        """The behavioral probe: a second recovery row with the SAME
        completes link answers IntegrityError — the DB decides, no
        application-layer guard involved (the exact both-racers-
        checked-first window the register carried since P289).

        P307/PR-4 FIX-4: the org anchor rides the conftest's own
        ``test_organisation`` fixture (ORM-created inside THIS test's
        transaction, visible to ``_q()`` through the same connection)
        — the fresh-test-DB trap (V-9/V-10: a rebuilt DB carries no
        committed org residue under ``--reuse-db``) is closed; the
        ``pytest.fail`` crutch and its bare-anchor twin are deleted.
        """
        from apps.core.models import AuditEventLog

        org_id = test_organisation.id
        link = "00000000-0000-0000-0000-00000000d1c1"
        first = AuditEventLog.emit(
            user_id=None,
            action="RETENTION_PURGE_RECOVERED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org_id,
            new_data={
                "return_id": "?",
                "org_id": str(org_id),
                "archive_path": "/tmp/p295-d1c.tar.gz",
                "archive_sha256": "0" * 64,
                "recovered_from": "p295-d1c-sibling.tar.gz",
                "completes": link,
            },
            critical=True,
        )
        assert first is not None, "the first emit lands its row"
        # the racing twin: the SAME completes link — the partial
        # unique index refuses at the DB layer
        with (
            pytest.raises(IntegrityError),
            connection.cursor() as cur,
        ):
            cur.execute(
                "INSERT INTO audit.event_log "
                "(action, entity_schema, entity_table, entity_id, "
                " new_data) VALUES "
                "('RETENTION_PURGE_RECOVERED', 'core', "
                " 'organisation', %s, %s)",
                [
                    org_id,
                    '{"completes": "' + link + '"}',
                ],
            )

    def test_d1d_the_non_recovery_action_coexists(
        self, test_organisation: Organisation
    ) -> None:
        """The partial predicate's own pin: the SAME completes value
        under a DIFFERENT action word coexists — the index scopes to
        the recovery action alone (never over-blocking the trail).

        P307/PR-4 FIX-4: the anchor rides the fixture (the
        fresh-test-DB trap closed — no bare ``anchor[0][0]`` on a
        rebuilt DB's empty table).
        """
        from apps.core.models import AuditEventLog

        org_id = test_organisation.id
        link = "00000000-0000-0000-0000-00000000d1d2"
        AuditEventLog.emit(
            user_id=None,
            action="RETENTION_PURGE_RECOVERED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org_id,
            new_data={"completes": link},
            critical=True,
        )
        # a non-recovery action row with the same link value — the
        # partial predicate leaves it alone
        coexist = AuditEventLog.emit(
            user_id=None,
            action="RETENTION_PURGE_APPLIED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org_id,
            new_data={"completes": link},
        )
        assert coexist is not None, (
            "the non-recovery action row lands — the index is PARTIAL"
        )


class TestTheRungScriptP295:
    def test_d2_the_rung_script_contract(self) -> None:
        """The source pin: the rung names v1.2.101, stamps through the
        shared stamper, honors the already-ahead exit 3, and carries
        the dirty-volume doctrine (a duplicate-bearing volume answers
        the NOTICE + skip — never deletes a statutory row to land the
        constraint)."""
        src = RUNG_SCRIPT.read_text(encoding="utf-8")
        assert "1.2.101" in src, "the rung must name its version"
        assert "_stamp_schema_rung" in src, (
            "the stamp rides the shared stamper"
        )
        assert "returncode == 3" in src, (
            "the already-ahead no-op is honored, never fatal"
        )
        assert "uq_event_log_recovery_completes" in src, (
            "the rung carries the index name"
        )
        # the dirty-volume doctrine: count FIRST, skip on duplicates
        assert "duplicate" in src.lower(), (
            "the duplicate-evidence NOTICE is the >0 arm's answer"
        )

    def test_d2b_the_schema_ladder_carries_the_rung(self) -> None:
        """The §13 ladder + the §14 changelog entry (NEWEST-FIRST) +
        the fresh-boot seed family — the fresh load and the held
        volume converge on the same posture."""
        src = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "RUNG v1.2.101" in src, "the §13 ladder carries the rung"
        assert "VALUES ('1.2.101', 'FRESH-BOOT', 'fresh-boot')" in src, (
            "the fresh-boot seed family carries the row"
        )
        # NEWEST-FIRST: the v1.2.101 changelog entry precedes v1.2.100's
        assert src.index("-- v1.2.101") < src.index("-- v1.2.100"), (
            "the changelog ladder is NEWEST-FIRST"
        )
        # the ladder-order doctrine (P227): the index name appears in
        # exactly ONE rung block
        assert src.count("RUNG v1.2.101") == 1, (
            "one canonical rung block in the ladder"
        )

    def test_d2c_the_version_banner_reads_1_2_101(self) -> None:
        """The header banner + the END banner both carry v1.2.101 (the
        fresh load's own version truth)."""
        src = SCHEMA_FILE.read_text(encoding="utf-8")
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in src, "the header banner"
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "LedgerSG v1.2.109" in src, "the END banner (P325 in-step)"


class TestTheExtractionGuardP296:
    """L-5 — the extraction guard's own crash class: the guard's
    ``schema.index(...)`` lookups raise a RAW ValueError when the
    schema's banner is ever reworded — fail-closed but untyped,
    contra the changeset's own typed-refusal doctrine (and the
    guard carried NO suite pin: a regression would surface only at
    operator time). The guard answers the TYPED refusal (the
    drift-class copy), never a bare ValueError."""

    def _load_guard(self) -> Any:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "p296_guard_probe", RUNG_SCRIPT
        )
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_d4_the_guard_passes_against_the_live_schema(self) -> None:
        """The parity control: the rung DDL the script carries IS the
        schema file's own §13 block (the M02 anti-drift doctrine)."""
        mod = self._load_guard()
        mod._guard_rung_copy()  # no raise — the parity holds

    def test_d4b_a_reworded_banner_answers_the_typed_refusal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A schema whose §13 marker moved (a reworded banner) answers
        the TYPED SystemExit refusal naming the drift class — never
        the raw ValueError the bare ``str.index`` raises."""
        mod = self._load_guard()
        reworded = tmp_path / "database_schema.sql"
        reworded.write_text(
            "-- the banner was reworded; the RUNG marker is gone\n",
            encoding="utf-8",
        )
        monkeypatch.setattr(mod, "SCHEMA_FILE", reworded)
        with pytest.raises(SystemExit) as excinfo:
            mod._guard_rung_copy()
        assert "drifted" in str(excinfo.value), (
            "the typed refusal names the drift class — the pre-P296 "
            "shape raised a raw ValueError from str.index"
        )
