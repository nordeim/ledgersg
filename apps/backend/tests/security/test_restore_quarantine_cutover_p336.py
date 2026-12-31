"""P336 / D5 — the restore cutover QUARANTINES the live databases before
they are replaced (the 2026-12-30_2 H-07 / 2026-12-30_4 H-07 row, OPS-01).

The defect (at source, ``docs/z_sandbox_pg_complete_database_recovery.py``):
the cutover DROPPED both live databases and only then renamed the
``*_restore`` pair into the live names. A rename failure after the drop
(the P330 incident's own shape — the rewritten dump producing
``test_ledgersg_dev_restore_restore``) left NO live database and only the
dump file between the operator and the data.

The contract pinned here:
- the cutover's first step RENAMES each live database to a quarantine
  name (``<db>_quarantine_<stamp>``) — never a ``dropdb`` of a live name
  anywhere in the script;
- the restores are renamed into the live names only after both
  quarantines exist;
- the quarantine pair is dropped only AFTER the api is back (phase 4)
  and the external health check passes — a failed health check leaves
  the quarantine in place for the rollback rename.
The replay's zero-tolerance census (role / database / FK classes only)
is unchanged and already pinned by the P330 family.

P338 (the register's C4) adds the re-run-after-an-abort gate: the
quarantine pair this run mints is dropped after the api answers healthy,
but an earlier run that aborted before that drop left its pair standing
— and a fresh process's ``QUARANTINE_NAMES`` starts EMPTY, so the re-run
neither dropped the orphans nor could its own cutover quarantine the
live pair when the earlier abort fell between the quarantine and the
rename (the live names no longer existed). The preflight now DISCOVERS
pre-existing ``*_quarantine_*`` databases by pattern before any
rename/drop and ABORTS fail-closed, naming each orphan as a potential
rollback copy with its remedy.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.security.test_recovery_artefacts_p330 import _FakeDocker, _load

if TYPE_CHECKING:
    import pathlib
    from types import ModuleType

pytestmark = pytest.mark.django_db

QUARANTINE = "_quarantine_"


def _restore_phase(mod: ModuleType, monkeypatch: pytest.MonkeyPatch) -> _FakeDocker:
    fake = _FakeDocker()
    monkeypatch.setattr(mod, "docker", fake)
    monkeypatch.setattr(
        mod,
        "psql",
        lambda db, sql: fake(
            "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql
        ),
    )
    mod.STEPS.clear()
    mod.restore_phase()
    return fake


class TestTheQuarantineCutover:
    def test_the_live_databases_are_renamed_not_dropped(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        mod = _load()
        fake = _restore_phase(mod, monkeypatch)
        order = [s.name for s in mod.STEPS]
        assert "restore.cutover_quarantine_live" in order, (
            "the cutover's first step must quarantine (rename) the live pair"
        )
        assert "restore.cutover_drop_live" not in order, (
            "the live pair is never dropped before the restores are in place"
        )
        quarantines = [
            c for c in fake.calls
            if "RENAME TO" in " ".join(c) and QUARANTINE in " ".join(c)
        ]
        assert len(quarantines) == 2, "both live databases are quarantined"
        live_drops = [
            c
            for c in fake.calls
            if "dropdb" in c
            and any(
                a == mod.DEV_DB or a == mod.TEST_DB
                for a in c
            )
        ]
        assert live_drops == [], "no step may drop a live database by name"

    def test_the_renames_into_place_follow_the_quarantine(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        mod = _load()
        fake = _restore_phase(mod, monkeypatch)
        q = next(
            i
            for i, c in enumerate(fake.calls)
            if "RENAME TO" in " ".join(c) and QUARANTINE in " ".join(c)
        )
        into_place = [
            i
            for i, c in enumerate(fake.calls)
            if "RENAME TO" in " ".join(c) and QUARANTINE not in " ".join(c)
        ]
        assert into_place and min(into_place) > q, (
            "the restores take the live names only after the quarantine"
        )

    def test_a_failed_quarantine_never_renames_the_restores(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        mod = _load()
        fake = _FakeDocker(raise_on=QUARANTINE)
        monkeypatch.setattr(mod, "docker", fake)
        monkeypatch.setattr(
            mod,
            "psql",
            lambda db, sql: fake(
                "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql
            ),
        )
        mod.STEPS.clear()
        with pytest.raises(mod.Abort):
            mod.restore_phase()
        into_place = [
            c
            for c in fake.calls
            if "RENAME TO" in " ".join(c) and QUARANTINE not in " ".join(c)
        ]
        assert into_place == [], "a failed quarantine aborts before any restore is renamed"

    def test_the_quarantine_drop_comes_after_the_api_health_check(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        source = (mod_path()).read_text(encoding="utf-8")
        drop_at = source.index('"restore.cutover_drop_quarantine"')
        health_at = source.index('"external.api_health"')
        assert health_at < drop_at, (
            "the quarantine pair is dropped only after the api answered healthy"
        )


def mod_path() -> pathlib.Path:
    from tests.security.test_recovery_artefacts_p330 import SCRIPT

    return SCRIPT


class TestTheRerunAfterAnAbortP338:
    """P338 (the register's C4): a re-run after an abort must not
    silently orphan an earlier run's quarantine pair — the preflight
    discovers ``*_quarantine_*`` databases by pattern (before any
    rename/drop) and aborts fail-closed with the operator's decision
    spelled out."""

    _ORPHANS = (
        "ledgersg_dev_quarantine_20261230_010203\n"
        "test_ledgersg_dev_quarantine_20261230_010203\n"
    )

    def _patched(
        self, mod: ModuleType, monkeypatch: pytest.MonkeyPatch, fake: _FakeDocker
    ) -> _FakeDocker:
        monkeypatch.setattr(mod, "docker", fake)
        monkeypatch.setattr(mod, "psql", lambda db, sql: fake(
            "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql
        ))
        monkeypatch.setattr(mod, "run", lambda cmd, timeout=300: fake(*cmd, timeout=timeout))
        mod.STEPS.clear()
        return fake

    def test_c4a_a_pre_existing_quarantine_pair_aborts_before_any_rename(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """THE re-run-after-an-abort row: the discovery query answers an
        orphaned pair — the script ABORTS in the preflight (before any
        rename or drop), names EVERY orphan (each a potential rollback
        copy) and the two remedies (drop deliberately, or rename back
        when the live names are gone), then asks for the re-run."""
        mod = _load()
        fake = self._patched(
            mod, monkeypatch,
            _FakeDocker(preflight=True, pg_database_quarantine=self._ORPHANS),
        )
        with pytest.raises(mod.Abort) as exc:
            mod.preflight()
        message = str(exc.value)
        for orphan in (
            "ledgersg_dev_quarantine_20261230_010203",
            "test_ledgersg_dev_quarantine_20261230_010203",
        ):
            assert orphan in message, message
        assert "ROLLBACK COPY" in message, message
        assert "drop" in message.lower() and "rename" in message.lower(), message
        assert "re-run" in message, message
        # fail-closed: THIS run renamed and dropped nothing
        assert not any("RENAME TO" in " ".join(c) for c in fake.calls), fake.calls
        assert not any("dropdb" in c for c in fake.calls), fake.calls
        # the discovery is a recorded step (the report names it)
        assert any(s.name == "preflight.stale_quarantine" for s in mod.STEPS), [
            s.name for s in mod.STEPS
        ]

    def test_c4b_a_failed_discovery_read_aborts_fail_closed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The read itself failing (rc != 0) is its own FAIL — the gate
        never proceeds on an unreadable precondition."""
        mod = _load()
        fake = self._patched(
            mod, monkeypatch,
            _FakeDocker(preflight=True, pg_database_quarantine="", quarantine_rc=1),
        )
        with pytest.raises(mod.Abort) as exc:
            mod.preflight()
        assert "discovery read failed" in str(exc.value), str(exc.value)
        assert not any("dropdb" in c for c in fake.calls), fake.calls
        assert not any("RENAME TO" in " ".join(c) for c in fake.calls), fake.calls

    def test_c4c_a_clean_slate_proceeds_as_before(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control: no orphan answers the discovery — the preflight
        passes (the step recorded PASS) and returns the dump md5 exactly
        as before."""
        mod = _load()
        fake = self._patched(mod, monkeypatch, _FakeDocker(preflight=True))
        md5 = mod.preflight()
        assert "md5" in md5 or md5 == "<md5>", md5
        step = next(s for s in mod.STEPS if s.name == "preflight.stale_quarantine")
        assert step.status == "PASS", step.detail
        assert "clean slate" in step.detail, step.detail
        # the discovery query rode the script's own docker/psql seam
        assert any(
            "pg_database" in " ".join(c) and "LIKE" in " ".join(c) for c in fake.calls
        ), fake.calls
