"""P308 — the seam family's own completeness (the fresh-eyes
convergence wave: the P307 changeset audit's load-bearing findings,
pinned shut — docs/REMEDIATION_PLAN_2026-12-26_P308.md).

The wave's rows:

- Wave A — the env-dict lane joins the seam (the audit's F-2): the
  three migration-machinery files' ``_env()`` PGHOST defaults ride
  ``pg_test_host()`` (the spawned-script lane — the stamper, the
  era scripts, all reading ``os.environ.get("PGHOST", ...)`` —
  sees the same host the direct psql argv dials; the split-brain
  closed) + the AST gate's rule 4 (the env-dict host default) and
  its parse guard;
- Wave B — the pins the annotations already claim (F-1/F-5): the
  p306 t7 live-site pin (the gate ALLOWED annotation's
  claimed-but-missing protection) + the p224 ×2 / p245 call-shape
  pins (the function-internal DSN sites the module-const parity
  table does not cover — a re-vert of any seam'd site now answers
  a RED row);
- Wave C — the empty-knob doctrine (F-8): an exported-EMPTY
  host knob normalizes to the fallback (never the libpq
  socket-dir retarget); ``require_psql`` passes a file-shaped
  default verbatim; the substrate tools' `.env` contingency — the
  development settings resolve the sandbox `.env`'s own
  coordinates through the same decouple lane the three tools ride
  (the four-surface parity);
- Wave D — the diagnostic's hygiene (F-7):
  ``tests/test_db_conn.py``'s ``load_env()`` is leak-free (the
  F2a class) and its failure paths answer ``pytest.fail``, never
  ``sys.exit`` (a mid-test exit kills the whole session).

The RED state at HEAD (observed pre-fix): the env-dict lane pins
(the three ``_env()`` literals), the empty-knob pins (the
exported-empty lane answers ``""``), the diagnostic pins (the leak,
the exits) — the Wave B protection pins are GREEN at HEAD by
design (the sites are already seam'd; RED-proven against the
pristine pre-P307 copies where the sites carried literals).
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from pytest import MonkeyPatch

if TYPE_CHECKING:
    from types import ModuleType

BACKEND = Path(__file__).resolve().parents[2]

# The three machinery files whose _env() PGHOST lane joins the seam
# (the audit's F-2 — the spawned-script hand-off surface).
ENV_DICT_FILES = [
    "tests/security/test_migration_machinery_p285.py",
    "tests/security/test_migration_machinery_tail_p286.py",
    "tests/security/test_migration_machinery_visibility_p287.py",
]

GATE = "tests/security/test_no_unseamed_host_literals_pr4.py"

# The seam'd call sites the Wave B pins protect (the annotation's
# claimed-but-missing coverage — the audit's F-1/F-5).
# P309/Wave C (the fresh-eyes F-1 — the multiplicity doctrine):
# every entry carries its EXPECTED COUNT — the assert is
# count-based, so a single-site re-vert of a multi-site file
# answers RED (the "a re-vert of ANY seam'd site" sentence
# becomes literally true; the p224 pair is byte-identical, so
# ONE entry with expected_count=2 replaces the duplicated two).
CALL_SITE_PINS = [
    # (file, the seam-call fragment the site must carry, the
    # expected occurrence count)
    ("tests/security/test_era_pre_flight_p306.py",
     "_pg_seams.pg_test_host(),", 1),  # t7's live host arg (F-1)
    ("tests/invariants/test_journal_insert_seal_p224.py",
     '"host=" + _pg_seams.pg_test_host("localhost") + " port=" + _PG_TEST_PORT', 2),
    ("tests/gst/test_settlement_cash_linkage_p245.py",
     '"host=" + _pg_seams.pg_test_host() + " port=" + _pg_seams.pg_test_port()', 1),
]


def _source(rel: str) -> str:
    return (BACKEND / rel).read_text(encoding="utf-8")


class TestTheEnvDictLaneP308:
    """Wave A — the three ``_env()`` helpers' PGHOST default rides
    the seam (unset → the historical ``127.0.0.1`` byte-identical;
    ``TEST_PG_HOST`` exported → the spawned scripts dial the same
    host the direct psql argv already dials)."""

    def test_the_pghost_env_dict_default_rides_the_seam(self) -> None:
        for rel in ENV_DICT_FILES:
            src = _source(rel)
            assert (
                'env.setdefault("PGHOST", _pg_seams.pg_test_host())' in src
            ), (
                f"the spawned-script PGHOST lane must ride the seam "
                f"(the audit's F-2 — the env dict is the hand-off "
                f"surface to scripts reading os.environ['PGHOST']): {rel}"
            )

    def test_no_bare_pghost_literal_remains(self) -> None:
        for rel in ENV_DICT_FILES:
            src = _source(rel)
            assert (
                'env.setdefault("PGHOST", "127.0.0.1")' not in src
            ), (
                f"the bare loopback PGHOST literal is the seam family's "
                f"own last hardcoded lane: {rel}"
            )

    def test_the_gate_carries_the_env_dict_rule(self) -> None:
        """The never-weaken doctrine's own pin: the AST gate carries
        rule 4 (the env-dict host-default register) and the parse
        guard (a syntax-broken file answers a clean verdict, never
        a collection crash)."""
        src = _source(GATE)
        assert "HOST_ENV_KNOBS" in src, (
            "the gate's rule 4 (the PGHOST/PGHOSTADDR setdefault "
            "lane) must be a standing rule — the audit's F-2 rider"
        )
        assert "SyntaxError" in src, (
            "the gate must answer a syntax-broken file with a clean "
            "offender row (the audit's F-4e), never a collection crash"
        )


class TestTheCallSitePinsP308:
    """Wave B — the pins the gate's ALLOWED annotation already
    claimed (F-1) and the function-internal DSN sites' own coverage
    (F-5): every seam'd call site carries the seam call — a re-vert
    answers a RED row."""

    def test_every_seam_d_call_site_carries_the_seam_call(self) -> None:
        for rel, fragment, expected_count in CALL_SITE_PINS:
            src = _source(rel)
            assert src.count(fragment) == expected_count, (
                f"the seam'd sites must carry the seam call at the "
                f"registered multiplicity (the re-vert residual "
                f"class — the audit's F-1/F-5, the P309 "
                f"multiplicity doctrine): {rel} :: {fragment!r} "
                f"expected {expected_count}, found "
                f"{src.count(fragment)}"
            )


class TestTheEmptyKnobDoctrineP308:
    """Wave C — the exported-EMPTY lane normalizes to the fallback
    (the audit's F-8): an exported empty/whitespace host knob is a
    misconfiguration, never a silent libpq socket-dir retarget; the
    binary knobs' empty lanes skip to the next resolution lane; a
    file-shaped require_psql default passes verbatim."""

    def test_the_empty_host_knob_normalizes_to_the_fallback(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        import tests._pg_seams as _pg_seams

        mp = monkeypatch  # the pytest fixture — auto-restored
        mp.setenv("TEST_PG_HOST", "")
        assert _pg_seams.pg_test_host() == "127.0.0.1", (
            "an exported-EMPTY TEST_PG_HOST must fall back — the "
            "libpq socket-dir silent retarget is the footgun "
            "(the audit's F-8)"
        )
        assert _pg_seams.pg_test_host("localhost") == "localhost"
        mp.setenv("TEST_PG_HOST", "   ")
        assert _pg_seams.pg_test_host() == "127.0.0.1", (
            "a whitespace-only host knob is the same misconfiguration"
        )
        mp.setenv("TEST_PG_HOST", "10.0.0.9")
        assert _pg_seams.pg_test_host() == "10.0.0.9", (
            "a GENUINE exported host still wins — the knob's "
            "contract unchanged"
        )

    def test_the_empty_binary_knobs_skip_to_the_next_lane(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        import tests._pg_seams as _pg_seams

        mp = monkeypatch
        mp.setenv("PGBIN_PSQL", "")
        mp.setenv("PG_BIN", "")
        # the which lane is pinned deterministically: with which
        # answering None, the empty knobs must SKIP to the fallback
        # (an empty knob is an unset knob — the truthiness lane)
        mp.setattr("shutil.which", lambda name: None)
        assert _pg_seams.psql_binary("/fallback/psql") == "/fallback/psql", (
            "exported-EMPTY binary knobs must be treated as unset "
            "(the truthiness lane — pinned now)"
        )

    def test_require_psql_passes_a_file_shaped_default_verbatim(
        self, monkeypatch: MonkeyPatch, tmp_path: Path
    ) -> None:
        import tests._pg_seams as _pg_seams

        mp = monkeypatch
        mp.delenv("PGBIN_PSQL", raising=False)
        mp.delenv("PG_BIN", raising=False)
        fake = tmp_path / "psql"
        fake.write_text("#!/bin/sh\n", encoding="utf-8")
        mp.setattr("shutil.which", lambda name: None)
        # require_psql itself (the join lives THERE — a file-shaped
        # default must not gain a phantom "/psql" child). At HEAD the
        # corrupted candidate answered the loud skip (the zero-skip
        # suite's own observable); after the fix it resolves verbatim.
        resolved = _pg_seams.require_psql(str(fake))
        assert resolved == str(fake), (
            "a file-shaped default passes verbatim — the dual "
            "tolerance the psql_binary lane already carries "
            "(require_psql must not join 'psql' onto a file)"
        )


class TestTheSubstrateEnvLaneP308:
    """Wave C rider — the substrate tools' `.env` contingency (the
    audit's F-6): the DEVELOPMENT settings resolve the sandbox
    `.env`'s own coordinates through the same decouple lane the
    three self-bootstrapping tools ride (the four-surface parity —
    the tools + the live app answer the SAME coordinates). The
    contingency (a fresh checkout without `.env` answers the dev
    defaults) is the deliberate P307 FIX-5 doctrine, documented
    here."""

    def test_the_development_settings_resolve_the_env_coordinates(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        env_file = BACKEND / ".env"
        if not env_file.exists():
            pytest.skip("no sandbox .env — the contingency lane")
        rows = {}
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                if key.strip() in ("DB_HOST", "DB_NAME", "DB_USER"):
                    rows[key.strip()] = value.strip()
        mp = monkeypatch
        for knob in ("DB_HOST", "DB_NAME", "DB_USER"):
            mp.delenv(knob, raising=False)
        code = (
            "import os; os.environ.pop('DB_HOST', None); "
            "os.environ.pop('DB_NAME', None); "
            "os.environ.pop('DB_USER', None); "
            "os.environ['DJANGO_SETTINGS_MODULE'] = "
            "'config.settings.development'; "
            "import django; django.setup(); "
            "from django.conf import settings; "
            "d = settings.DATABASES['default']; "
            "print(d['HOST'], d['NAME'], d['USER'])"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            cwd=str(BACKEND),
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"the development-settings bootstrap failed: "
            f"{proc.stderr[-400:]}"
        )
        host, name, user = proc.stdout.split()
        assert (host, name, user) == (
            rows.get("DB_HOST", "localhost"),
            rows.get("DB_NAME", "ledgersg_dev"),
            rows.get("DB_USER", "ledgersg"),
        ), (
            "the four-surface parity: the development settings (the "
            "lane the three substrate tools bootstrap through after "
            "P307/FIX-5) must resolve the .env's own coordinates"
        )


class TestTheDiagnosticHygieneP308:
    """Wave D — the pre-existing straggler the P307 doctrine
    exposed (the audit's F-7): ``tests/test_db_conn.py``'s
    ``load_env()`` is leak-free (the F2a class — the helper plants
    its rows into the PROCESS env with no restore) and the failure
    paths answer ``pytest.fail``, never ``sys.exit`` (a mid-test
    exit kills the whole session)."""

    def _load_module(self) -> ModuleType:
        src = BACKEND / "tests" / "test_db_conn.py"
        spec = importlib.util.spec_from_file_location(
            "db_conn_probe_p308", src
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_load_env_is_leak_free(self, tmp_path: Path) -> None:
        module = self._load_module()
        sentinel_dir = Path(str(tmp_path))
        env_file = sentinel_dir / ".env"
        env_file.write_text(
            "PROBE_P308_SENTINEL=planted\n", encoding="utf-8"
        )
        before = dict(os.environ)
        before.pop("PROBE_P308_SENTINEL", None)
        try:
            module.load_env(str(env_file))
            assert "PROBE_P308_SENTINEL" not in os.environ, (
                "load_env leaked its rows into the process env (the "
                "F2a class — the audit's F-7: the helper even plants "
                "DB_NAME mid-session, the P62/BE-C1 hazard shape)"
            )
        finally:
            os.environ.pop("PROBE_P308_SENTINEL", None)
            os.environ.clear()
            os.environ.update(before)

    def test_the_failure_paths_never_exit_the_session(self) -> None:
        src = _source("tests/test_db_conn.py")
        assert "sys.exit(1)" not in src, (
            "a mid-test sys.exit kills the whole session — the "
            "diagnostic's failure paths must answer pytest.fail "
            "(the audit's F-7)"
        )
