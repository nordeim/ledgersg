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
import pathlib
import re
import subprocess
import sys
from typing import TYPE_CHECKING

import pytest

from tests._pg_seams import (
    owner_env,
    owner_user,
    pg_test_host,
    pg_test_port,
    require_psql,
)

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


# P342: the verify step reads the REWRITTEN dump back (`cat` of
# RESTORE_DUMP_PATH) to derive the organisation-row expectation from the
# dump's own COPY section (the P338 doctrine). The fake's default answers
# that read with a ten-row section under the dev-restore connect — every
# default-constructed fake now exercises the real derivation path, and a
# test can hand ``dump_text=""`` to pin the section-unreadable skip.
DEFAULT_DUMP_TEXT = (
    "--\n-- the rewritten dump the verify step reads back\n--\n"
    "\\connect ledgersg_dev_restore\n"
    "CREATE TABLE core.organisation (id uuid, name text);\n"
    "COPY core.organisation (id, name) FROM stdin;\n"
    + "1\torg\n" * 10
    + "\\.\n"
    "\\connect test_ledgersg_dev_restore\n"
    "CREATE TABLE core.organisation (id uuid, name text);\n"
)


class _FakeDocker:
    """A scripted ``docker`` stand-in: records every call, answers by
    the shape of the command (the census, the replay, the cutover)."""

    def __init__(self, *, replay_out: str = "ERROR:  role \"ledgersg\" already exists\n",
                 restore_rows: str = "10", live_rows: str = "10",
                 restore_rc: int = 0, restore_out: str | None = None,
                 live_rc: int = 0, live_out: str | None = None,
                 pg_database_count: str = "0\n", preflight: bool = False,
                 raise_on: str | None = None,
                 exc: Exception | None = None,
                 pg_database_quarantine: str = "", quarantine_rc: int = 0,
                 dump_text: str | None = None) -> None:
        self.calls: list[tuple[str, ...]] = []
        self.replay_out = replay_out
        self.restore_rows = restore_rows
        self.live_rows = live_rows
        # P333 knobs (defaults reproduce the pre-P330 fake byte for byte):
        # the organisation-row reads may FAIL (rc + psql's own error text),
        # the cutover's pg_database census may answer a surviving live
        # database, the preflight shapes may be answered, and ONE command
        # shape may raise — the subprocess.TimeoutExpired class the real
        # runner raises when a `docker exec` overruns its timeout.
        self.restore_rc, self.restore_out = restore_rc, restore_out
        self.live_rc, self.live_out = live_rc, live_out
        self.pg_database_count = pg_database_count
        self.preflight = preflight
        self.raise_on, self.exc = raise_on, exc
        # P338/C4 knobs: the preflight's stale-quarantine discovery —
        # the datname rows the LIKE query answers ("" = a clean slate)
        # and the read's own rc (0 unless the discovery itself fails).
        self.pg_database_quarantine = pg_database_quarantine
        # P342: the P338 dump-derived expectation — the verify step's
        # `cat` of the rewritten dump answers this ("" pins the
        # section-unreadable skip; the default carries ten org rows).
        self.dump_text = DEFAULT_DUMP_TEXT if dump_text is None else dump_text
        self.quarantine_rc = quarantine_rc

    def __call__(self, *args: str, timeout: int = 300) -> tuple[int, str]:
        self.calls.append(args)
        joined = " ".join(args)
        if self.raise_on is not None and self.raise_on in joined:
            raise self.exc if self.exc is not None else subprocess.TimeoutExpired(
                list(args), timeout,
            )
        if self.preflight:
            if "inspect" in joined:
                return 0, "healthy\n"
            if "ls -l" in joined:
                return 0, ("-rw-r--r-- 1 postgres postgres 12345678 2026-12-30 10:00 "
                           "/backup/z_sandbox_pg_dumpall_latest.sql\n")
            if "grep -c '^CREATE DATABASE'" in joined and "sed" not in joined:
                return 0, "2\n<md5>  /backup/z_sandbox_pg_dumpall_latest.sql"
        if "sed" in joined and "grep -c" in joined:
            return 0, "0\n2\n<md5>  /tmp/dump_restore_names.sql"
        if "psql" in joined and "-f" in joined and "postgres" in joined:
            return 0, self.replay_out
        if "pg_policies" in joined:
            return 0, "158\n"
        if "information_schema.tables" in joined:
            return 0, "48\n"
        if "count(*) FROM core.organisation" in joined:
            if "_restore" in joined:
                out = self.restore_out if self.restore_out is not None else self.restore_rows
                return self.restore_rc, out + "\n"
            out = self.live_out if self.live_out is not None else self.live_rows
            return self.live_rc, out + "\n"
        if "pg_database WHERE datname IN" in joined:
            return 0, self.pg_database_count
        # P338/C4: the preflight's stale-quarantine discovery — routed on
        # the SELECT's shape, never on its predicate text (the predicate
        # is what the F3 rows pin, against the real engine)
        if "SELECT datname FROM pg_database" in joined:
            return self.quarantine_rc, self.pg_database_quarantine
        # P342: the verify step's dump read — `docker exec … cat
        # RESTORE_DUMP_PATH`. rc 0 with whatever text the knob carries
        # ("" is the section-unreadable skip the script logs).
        if "cat" in args:
            return 0, self.dump_text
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
            "restore.cutover_quarantine_live",
            "restore.cutover_rename_restores",
        ]
        assert all(s.status == "PASS" for s in mod.STEPS)
        # the replay targets the REWRITTEN dump against postgres — never
        # the raw snapshot
        replay = next(c for c in fake.calls if "-f" in c)
        assert replay[replay.index("-f") + 1] == mod.RESTORE_DUMP_PATH
        # P336/D5: the live pair is QUARANTINED (renamed) AFTER the replay
        # in the recorded calls — never dropped; then the restores take
        # the live names (four renames in all)
        quarantine = next(
            i for i, c in enumerate(fake.calls)
            if "RENAME TO" in " ".join(c) and mod.QUARANTINE_SUFFIX in " ".join(c)
        )
        assert quarantine > fake.calls.index(replay)
        assert _live_drops(mod, fake) == []
        renames = [c for c in fake.calls if "RENAME TO" in " ".join(c)]
        assert len(renames) == 4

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
        mismatch) stops BEFORE the cutover — the live pair stays.
        P342: the row-parity mismatch is now RESTORE-vs-THE-DUMP's-own-
        section (the P338 doctrine — the expectation derives from the
        dump, never from the live side, whose divergence is advisory);
        the fake's restore answers 9 against the dump's ten rows."""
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


def _patch(mod: ModuleType, monkeypatch: pytest.MonkeyPatch, fake: _FakeDocker) -> None:
    """Route the script's three runner seams (``docker``, ``psql``, ``run``)
    through ONE fake so no phase can reach a real Docker binary."""
    monkeypatch.setattr(mod, "docker", fake)
    monkeypatch.setattr(mod, "psql", lambda db, sql: fake(
        "exec", mod.DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql,
    ))
    monkeypatch.setattr(mod, "run", lambda cmd, timeout=300: fake(*cmd, timeout=timeout))


def _live_drops(mod: ModuleType, fake: _FakeDocker) -> list[tuple[str, ...]]:
    return [
        c for c in fake.calls
        if "dropdb" in c and mod.DEV_DB in c
        and mod.RESTORE_SUFFIX not in " ".join(c)
    ]


class TestTheRobustnessWaveP333:
    """G1 — the recovery tool survives its OWN disaster case and its own
    runner: (a) the verification must not depend on the LIVE database
    being readable (the state the tool exists to recover from), and
    (b) a ``subprocess.TimeoutExpired`` (or any non-``Abort`` exception)
    from a runner call must become a FAIL record + ``Abort`` so the
    cleanup/summary path runs — never a raw traceback with the api
    container left STOPPED (the script stops it first)."""

    _LIVE_GONE = ('psql: error: connection to server on socket '
                  '"/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  '
                  'database "ledgersg_dev" does not exist\n')

    def test_g1a_a_missing_live_database_skips_parity_and_still_verifies(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """THE disaster case: the live ``ledgersg_dev`` is GONE. The
        pre-P333 verification compared the restore's organisation count
        with psql's ERROR TEXT for the live read, failed, and aborted
        with "the fresh restores did not verify" — the tool refused to
        recover from the very loss it exists for. The parity read is
        SKIPPED with an explicit logged line; the census + policy checks
        on both restores carry the verification; the cutover proceeds.
        P342: the expectation derives from the DUMP's own section (the
        P338 doctrine) and the skip that fires is the LIVE side's — the
        module docstring's promised explicit line (P333) must reach the
        detail and the transcript."""
        mod = _load()
        fake = _FakeDocker(live_rc=1, live_out=self._LIVE_GONE)
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        mod.restore_phase()  # no Abort — the restore verifies
        assert [s.name for s in mod.STEPS] == [
            "restore.stop_api",
            "restore.rewrite_dump_names",
            "restore.replay_fresh_names",
            "restore.verify_fresh_names",
            "restore.cutover_quarantine_live",
            "restore.cutover_rename_restores",
        ]
        assert all(s.status == "PASS" for s in mod.STEPS), [
            (s.name, s.status, s.detail) for s in mod.STEPS
        ]
        verify = mod.STEPS[3]
        assert "SKIP" in verify.detail.upper(), verify.detail
        assert "cannot be read" in verify.detail and mod.DEV_DB in verify.detail
        # the explicit logged line reaches the operator's transcript
        transcript = capsys.readouterr().out
        assert "SKIP" in transcript.upper() and "parity" in transcript.lower()
        # the verification still LEANS on the census + policy reads of
        # BOTH restores — the skip removes one check, never the rest
        census = [c for c in fake.calls if "information_schema.tables" in " ".join(c)]
        policies = [c for c in fake.calls if "pg_policies" in " ".join(c)]
        assert len(census) == 2 and len(policies) == 2
        # the restore's own row count is still read and reported
        assert "10" in verify.detail

    def test_g1a_control_an_unreadable_restore_count_still_fails_closed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control that bounds the skip: it is the LIVE side only.
        A restore whose own organisation count cannot be read is a
        broken replacement — the verification fails and the live pair
        is never dropped."""
        mod = _load()
        fake = _FakeDocker(restore_rc=1, restore_out=(
            'psql: error: connection to server on socket '
            '"/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  '
            'database "ledgersg_dev_restore" does not exist\n'))
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        assert "did not verify" in str(exc.value)
        assert not _live_drops(mod, fake)
        assert not any("RENAME TO" in " ".join(c) for c in fake.calls)

    def test_p342_a_live_database_that_advanced_past_the_snapshot_is_advisory(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The P338 observed-live case: the LIVE dev database minted
        organisation rows AFTER the snapshot (scratch journeys) — 18
        against the dump's ten. The pre-P338 live-parity gate aborted
        every honest late restore; now the divergence is an ADVISORY
        line on the transcript and the verification still passes (the
        expectation derives from the dump, not from the live side)."""
        mod = _load()
        fake = _FakeDocker(live_rows="18")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        mod.restore_phase()  # no Abort — the divergence is advisory
        verify = mod.STEPS[3]
        assert verify.status == "PASS", verify.detail
        assert "== the dump's own count" in verify.detail, verify.detail
        transcript = capsys.readouterr().out
        assert "advanced past the snapshot" in transcript, (
            "the advisory line must reach the operator's transcript"
        )
        assert not _live_drops(mod, fake)

    def test_p342_an_unreadable_dump_section_skips_parity_and_verifies(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The dump-section skip (the P338 seam the default fake now
        exercises): the rewritten dump's organisation COPY section
        cannot be read (rc 0, no section). The skip is logged in the
        step's detail; the census + policy checks on BOTH restores
        carry the verification; the cutover proceeds."""
        mod = _load()
        fake = _FakeDocker(dump_text="")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        mod.restore_phase()  # no Abort
        verify = mod.STEPS[3]
        assert verify.status == "PASS", verify.detail
        assert "the dump's organisation section cannot be read" in verify.detail
        assert "census" in verify.detail
        census = [c for c in fake.calls if "information_schema.tables" in " ".join(c)]
        policies = [c for c in fake.calls if "pg_policies" in " ".join(c)]
        assert len(census) == 2 and len(policies) == 2, (
            "the skip removes ONE check — the census + policy reads of "
            "both restores still run"
        )
        assert not _live_drops(mod, fake)

    def test_g1b_a_runner_timeout_is_a_fail_record_and_an_abort(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The replay's ``docker exec psql -f`` overruns its 600 s
        timeout. The pre-P333 ``TimeoutExpired`` escaped ``main()`` as
        a traceback with the api container STOPPED. Now: the step is a
        FAIL record naming the cause, the phase aborts through its own
        path (the api restarted, the live pair untouched), and the
        abort names the api restart."""
        mod = _load()
        fake = _FakeDocker(raise_on=f"-f {mod.RESTORE_DUMP_PATH}")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        message = str(exc.value)
        assert "LIVE databases are untouched" in message
        assert mod.API_CONTAINER in message, message
        failed = [s for s in mod.STEPS if s.status != "PASS"]
        assert [s.name for s in failed] == ["restore.replay_fresh_names"]
        assert "TimeoutExpired" in failed[0].detail, failed[0].detail
        # the api restart was ATTEMPTED through the runner, and the
        # live pair was never dropped or renamed
        assert any("start" in c and mod.API_CONTAINER in c for c in fake.calls)
        assert not _live_drops(mod, fake)
        assert not any("RENAME TO" in " ".join(c) for c in fake.calls)

    def test_g1b2_a_timeout_never_escapes_main_with_a_traceback(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """End to end through ``main()``: the timeout lands in the
        status report (a FAIL row + VERDICT: FAILED, exit 1) — the
        operator gets the summary path, never a traceback."""
        mod = _load()
        fake = _FakeDocker(preflight=True, raise_on=f"-f {mod.RESTORE_DUMP_PATH}")
        _patch(mod, monkeypatch, fake)
        monkeypatch.setattr(sys, "argv", ["z_sandbox_pg_complete_database_recovery.py", "--yes"])
        mod.STEPS.clear()
        rc = mod.main()
        transcript = capsys.readouterr().out
        assert rc == 1
        assert "ABORTED" in transcript
        assert "VERDICT: FAILED" in transcript
        assert "Traceback" not in transcript, transcript[-800:]
        assert "restore.replay_fresh_names" in transcript and "TimeoutExpired" in transcript
        assert "FAIL" in transcript
        assert any("start" in c and mod.API_CONTAINER in c for c in fake.calls)
        assert not _live_drops(mod, fake)

    def test_g1b3_a_timeout_after_the_live_drop_names_the_api_restart(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A timeout in the rename — AFTER the live drop. The api is
        still stopped here (it only restarts in phase 4), so the abort
        must name the remedy ``docker start z_sandbox_api`` rather than
        leave the operator with a stopped api and no instruction."""
        mod = _load()
        fake = _FakeDocker(raise_on="RENAME TO")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        message = str(exc.value)
        # P336/D5: the first RENAME is the live pair's quarantine — the
        # timeout lands there, before any restore is renamed into place
        assert "could not be quarantined" in message
        assert f"docker start {mod.API_CONTAINER}" in message, message
        assert "*_restore pair is intact" in message
        failed = [s for s in mod.STEPS if s.status != "PASS"]
        assert [s.name for s in failed] == ["restore.cutover_quarantine_live"]
        assert "TimeoutExpired" in failed[0].detail

    def test_g1b4_a_failed_live_drop_names_the_api_restart(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The sibling post-drop abort: the drop's own pg_database
        census reports a surviving live database — the abort names the
        manual remedy AND the api restart."""
        mod = _load()
        fake = _FakeDocker(pg_database_count="1\n")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        message = str(exc.value)
        # P336/D5: the census answers a surviving live name after the
        # quarantine renames — the abort names the remedy and the restart
        assert "could not be quarantined" in message
        assert "still exist" in str(next(s for s in mod.STEPS if s.status != "PASS").detail)
        assert f"docker start {mod.API_CONTAINER}" in message, message

    def test_g1b5_a_failing_api_restart_during_the_abort_is_still_an_abort(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The cleanup line is a runner call too: when the api restart
        itself times out, the abort path must STILL reach the summary
        (an Abort whose text says the restart was not confirmed and
        names the command) — never a second traceback."""
        mod = _load()
        fake = _FakeDocker(replay_out='ERROR:  syntax error at or near "boom"\n',
                           raise_on="start")
        _patch(mod, monkeypatch, fake)
        mod.STEPS.clear()
        with pytest.raises(mod.Abort) as exc:
            mod.restore_phase()
        message = str(exc.value)
        assert "LIVE databases are untouched" in message
        assert "NOT" in message, message
        assert f"docker start {mod.API_CONTAINER}" in message, message
        assert not _live_drops(mod, fake)


# P339/A1: the live rehearsal no longer keys on an exported PGPASSWORD —
# the owner credential it hands pg_dumpall/psql is the SUITE's own (the
# seam), and require_psql() skips loudly where no psql exists. (The
# pre-P339 skipif read PGPASSWORD as the OWNER's password while the
# documented recipe exports the APP role's — 1 of the 20 baseline rows.)
class TestTheLocalFreshNameRehearsalP330:
    def test_f3_a_real_dumpall_replays_into_the_fresh_names(self) -> None:
        """The SQL flow rehearsed on the local PG 17: a real pg_dumpall of
        the dev cluster, the spec's rewrite, a replay into the fresh
        names, the census on both replacements — then the restores are
        dropped again (the rehearsal never touches the live pair; the
        cutover's drop+rename is pinned by the fake-runner rows above)."""
        mod = _load()
        env = owner_env()
        # the PR-4/FIX-2 seams: the host and the binaries never hardcode
        host = pg_test_host()
        port = pg_test_port()
        psql_bin = require_psql("psql")
        dumpall_bin = str(pathlib.Path(psql_bin).with_name("pg_dumpall"))
        dump = subprocess.run(
            [dumpall_bin, "-h", host, "-p", port, "-U", owner_user()],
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
