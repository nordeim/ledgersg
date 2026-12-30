"""P330 / Wave F — the recovery artefacts fail SAFE (the 2026-12-29 audit
reports 1–5's C-03 and report 4's H-05, validated at source).

The pre-P330 recovery script dropped BOTH live databases and THEN
replayed the dump — a dump that passed the size/marker sniff but failed
mid-replay left no database at all; the runbook's two chained ``sed``
substitutions double-suffixed ``test_ledgersg_dev`` into
``…_restore_restore`` and its switch dropped the live pair before a
rename that could only fail.

The fix: the restore replays into FRESH names first, the replacements
are VERIFIED, and only then do the live databases drop and the restores
rename. These rows pin the name-rewrite spec, the phase ORDER (a fake
Docker runner — no Docker in the test environment), and rehearse the
SQL flow on the local PostgreSQL 17 (a real ``pg_dumpall`` replayed into
the fresh names; the live pair is never touched by the rehearsal).
"""

from __future__ import annotations

import importlib.util
import os
import pathlib
import re
import subprocess
from typing import TYPE_CHECKING

import pytest

from tests._pg_seams import pg_test_host, pg_test_port, require_psql

if TYPE_CHECKING:
    from types import ModuleType

REPO = pathlib.Path(__file__).resolve().parents[4]
SCRIPT = REPO / "docs" / "z_sandbox_pg_complete_database_recovery.py"

SAMPLE_DUMP = (
    "--\n-- PostgreSQL database cluster dump\n--\n"
    "\nCREATE ROLE ledgersg;\nALTER ROLE ledgersg WITH SUPERUSER;\n"
    "CREATE ROLE ledgersg_app;\n"
    "\nCREATE DATABASE ledgersg_dev WITH TEMPLATE = template0 "
    "OWNER = ledgersg;\n"
    "\\connect ledgersg_dev\n"
    "SET transaction_timeout = 0;\n"
    "CREATE TABLE core.organisation (id uuid, name text);\n"
    "\\connect postgres\n"
    "CREATE DATABASE test_ledgersg_dev WITH TEMPLATE = template0 "
    "OWNER = ledgersg;\n"
    "\\connect test_ledgersg_dev\n"
    "CREATE TABLE core.organisation (id uuid, name text);\n"
)


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("z_recovery_p330", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeDocker:
    """A scripted ``docker`` stand-in: records every call, answers by
    the shape of the command (the census, the replay, the cutover)."""

    def __init__(self, *, replay_out: str = "ERROR:  role \"ledgersg\" already exists\n",
                 restore_rows: str = "10", live_rows: str = "10") -> None:
        self.calls: list[tuple[str, ...]] = []
        self.replay_out = replay_out
        self.restore_rows = restore_rows
        self.live_rows = live_rows

    def __call__(self, *args: str, timeout: int = 300) -> tuple[int, str]:
        self.calls.append(args)
        joined = " ".join(args)
        if "sed" in joined and "grep -c" in joined:
            return 0, "0\n2\n<md5>  /tmp/dump_restore_names.sql"
        if "psql" in joined and "-f" in joined and "postgres" in joined:
            return 0, self.replay_out
        if "pg_policies" in joined:
            return 0, "158\n"
        if "information_schema.tables" in joined:
            return 0, "48\n"
        if "count(*) FROM core.organisation" in joined:
            return 0, (self.restore_rows if "_restore" in joined else self.live_rows) + "\n"
        if "pg_database WHERE datname IN" in joined:
            return 0, "0\n"
        return 0, ""


class TestTheNameRewriteSpecP330:
    def test_f1_both_databases_gain_the_suffix_once(self) -> None:
        mod = _load()
        out = mod.rewrite_dump_names(SAMPLE_DUMP)
        assert "CREATE DATABASE ledgersg_dev_restore" in out
        assert "\\connect ledgersg_dev_restore" in out
        assert "CREATE DATABASE test_ledgersg_dev_restore" in out
        assert "\\connect test_ledgersg_dev_restore" in out
        assert "restore_restore" not in out, "the double-suffix the audits named"
        # roles and identifiers outside the two database names stay byte-identical
        assert "CREATE ROLE ledgersg;" in out and "CREATE ROLE ledgersg_app;" in out
        assert "OWNER = ledgersg;" in out

    def test_f1b_the_docker_side_sed_matches_the_spec(self) -> None:
        """The container lane's sed (GNU sed) produces the SAME text as
        the host-side spec — run through the real sed binary."""
        mod = _load()
        proc = subprocess.run(
            ["sed", mod.NAME_REWRITE_SED], input=SAMPLE_DUMP, text=True,
            capture_output=True, check=True,
        )
        assert proc.stdout == mod.rewrite_dump_names(SAMPLE_DUMP)

    def test_f1c_the_old_chained_form_reproduces_the_double_suffix(self) -> None:
        """The exhibits pinned: the pre-P330 runbook's two substitutions
        DID produce ``test_ledgersg_dev_restore_restore`` (the reason
        the switch's rename could only fail after the drop)."""
        proc = subprocess.run(
            ["sed", "s/ledgersg_dev/ledgersg_dev_restore/g; "
             "s/test_ledgersg_dev/test_ledgersg_dev_restore/g"],
            input="\\connect test_ledgersg_dev\n", text=True, capture_output=True, check=True,
        )
        assert "test_ledgersg_dev_restore_restore" in proc.stdout


class TestThePhaseOrderP330:
    def test_f2_the_happy_path_replays_verifies_then_cuts_over(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        mod = _load()
        fake = _FakeDocker()
        monkeypatch.setattr(mod, "docker", fake)
        monkeypatch.setattr(mod, "psql", lambda db, sql: fake(
            "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql,
        ))
        mod.STEPS.clear()
        mod.restore_phase()
        order = [s.name for s in mod.STEPS]
        assert order == [
            "restore.stop_api",
            "restore.rewrite_dump_names",
            "restore.replay_fresh_names",
            "restore.verify_fresh_names",
            "restore.cutover_drop_live",
            "restore.cutover_rename_restores",
        ]
        assert all(s.status == "PASS" for s in mod.STEPS)
        # the replay targets the REWRITTEN dump against postgres — never
        # the raw snapshot
        replay = next(c for c in fake.calls if "-f" in c)
        assert replay[replay.index("-f") + 1] == mod.RESTORE_DUMP_PATH
        # the live drop comes AFTER the replay in the recorded calls
        drop_live = next(
            i for i, c in enumerate(fake.calls)
            if "dropdb" in c and mod.DEV_DB in c and mod.RESTORE_SUFFIX not in " ".join(c)
        )
        assert drop_live > fake.calls.index(replay)
        # the renames land both restores into the live names
        renames = [c for c in fake.calls if "RENAME TO" in " ".join(c)]
        assert len(renames) == 2

    def test_f2b_a_failed_replay_never_reaches_the_live_drop(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """THE hazard: the dump passes the sniff but the replay meets an
        UNEXPECTED error — the live databases must be untouched."""
        mod = _load()
        fake = _FakeDocker(replay_out='ERROR:  syntax error at or near "boom"\n')
        monkeypatch.setattr(mod, "docker", fake)
        monkeypatch.setattr(mod, "psql", lambda db, sql: fake(
            "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql,
        ))
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        assert "LIVE databases are untouched" in str(exc.value)
        live_drops = [
            c for c in fake.calls
            if "dropdb" in c and mod.DEV_DB in c
            and f"{mod.DEV_DB}{mod.RESTORE_SUFFIX}" not in c
        ]
        assert not live_drops, "no live database was dropped on a failed replay"
        assert not any("RENAME TO" in " ".join(c) for c in fake.calls)

    def test_f2c_a_failed_verification_never_reaches_the_live_drop(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The replacement that does not verify (a census or row-parity
        mismatch) stops BEFORE the cutover — the live pair stays."""
        mod = _load()
        fake = _FakeDocker(restore_rows="9", live_rows="10")
        monkeypatch.setattr(mod, "docker", fake)
        monkeypatch.setattr(mod, "psql", lambda db, sql: fake(
            "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql,
        ))
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        assert "did not verify" in str(exc.value)
        assert not any(
            "dropdb" in c and mod.DEV_DB in c and mod.RESTORE_SUFFIX not in " ".join(c)
            for c in fake.calls
        )


@pytest.mark.skipif(
    not os.environ.get("PGPASSWORD"),
    reason="needs PGPASSWORD (the drill gate's own knob) and the psql seam",
)
class TestTheLocalFreshNameRehearsalP330:
    def test_f3_a_real_dumpall_replays_into_the_fresh_names(self) -> None:
        """The SQL flow rehearsed on the local PG 17: a real pg_dumpall of
        the dev cluster, the spec's rewrite, a replay into the fresh
        names, the census on both replacements — then the restores are
        dropped again (the rehearsal never touches the live pair; the
        cutover's drop+rename is pinned by the fake-runner rows above)."""
        mod = _load()
        env = dict(os.environ, PGPASSWORD=os.environ["PGPASSWORD"])
        # the PR-4/FIX-2 seams: the host and the binaries never hardcode
        host = pg_test_host()
        port = pg_test_port()
        psql_bin = require_psql("psql")
        dumpall_bin = str(pathlib.Path(psql_bin).with_name("pg_dumpall"))
        dump = subprocess.run(
            [dumpall_bin, "-h", host, "-p", port, "-U", "ledgersg"],
            env=env, capture_output=True, text=True, check=True, timeout=300,
        ).stdout
        assert "CREATE DATABASE ledgersg_dev" in dump
        assert "CREATE DATABASE test_ledgersg_dev" in dump
        rewritten = mod.rewrite_dump_names(dump)
        assert "restore_restore" not in rewritten
        try:
            # NO ON_ERROR_STOP: the replay's OWN error census is the
            # gate (the pre-P330 runbook claimed ON_ERROR_STOP=1 "allows"
            # the 4 role-exists errors — measured live this session, it
            # ABORTS on the first one, before any database is created:
            # the auditors' contradiction #4). Only role-exists errors
            # (and the test database's known FK-residue lane) are
            # tolerated; anything else is the abort.
            proc = subprocess.run(
                [psql_bin, "-h", host, "-p", port, "-U", "ledgersg", "-d", "postgres",
                 "-f", "-"],
                input=rewritten, env=env, capture_output=True, text=True, timeout=600,
            )
            transcript = proc.stdout + proc.stderr
            n_role = len(re.findall(r"ERROR:.*role .* already exists", transcript))
            n_db = len(re.findall(r'ERROR:\s+database ".*" already exists', transcript))
            n_fk = len(re.findall(r"violates foreign key constraint", transcript))
            n_all = len(re.findall(r"ERROR:", transcript))
            others = n_all - n_role - n_db - n_fk
            assert others == 0, (
                f"{others} unexpected replay errors",
                [line for line in transcript.splitlines() if "ERROR:" in line][:5],
            )
            assert "CREATE DATABASE" in rewritten and n_role >= 1
            for db in ("ledgersg_dev_restore", "test_ledgersg_dev_restore"):
                census = subprocess.run(
                    [psql_bin, "-h", host, "-p", port, "-U", "ledgersg", "-d", db,
                     "-tAc", mod.CENSUS_SQL],
                    env=env, capture_output=True, text=True, check=True,
                ).stdout.strip()
                policies = subprocess.run(
                    [psql_bin, "-h", host, "-p", port, "-U", "ledgersg", "-d", db,
                     "-tAc", "SELECT count(*) FROM pg_policies"],
                    env=env, capture_output=True, text=True, check=True,
                ).stdout.strip()
                assert census == str(mod.EXPECTED_OBJECTS), (db, census)
                assert policies == str(mod.EXPECTED_POLICIES), (db, policies)
        finally:
            for db in ("test_ledgersg_dev_restore", "ledgersg_dev_restore"):
                subprocess.run(
                    [psql_bin, "-h", host, "-p", port, "-U", "ledgersg", "-d", "postgres",
                     "-c", f'DROP DATABASE IF EXISTS "{db}"'],
                    env=env, capture_output=True, text=True,
                )
        # the live pair is intact
        live = subprocess.run(
            [psql_bin, "-h", host, "-p", port, "-U", "ledgersg", "-d", "postgres", "-tAc",
             "SELECT count(*) FROM pg_database "
             "WHERE datname IN ('ledgersg_dev','test_ledgersg_dev')"],
            env=env, capture_output=True, text=True, check=True,
        ).stdout.strip()
        assert live == "2"
