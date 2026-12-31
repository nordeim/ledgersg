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
