"""P285 Wave F — the migration machinery (reports 6's H02/H04,
R6-M09 / R2-OPS-02 / R2-DOC-01;
``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

F1 (the missing rungs): no apply_p274_rung.py (v1.2.90) /
apply_p275_rung.py (v1.2.91) existed — a held-volume v1.2.89 →
v1.2.97 upgrade crashed on the missing content_checksum/build_version
columns; the audit.append_event ORDER BY alignment never rode a rung
(R6-H01).

F2 (the p279 clobber): apply_p279_rung.py re-installed its
historical PRE-v1.2.96 _TRIGGER_DDL unconditionally — a re-run on a
volume carrying the v1.2.96 purge vocabulary REGRESSED the guard.

F3 (the fail-open gate): _stamp_schema_rung treated EVERY
history-read failure as permission-to-continue, and the P278-P282
callers matched the phrase "ordered-history gate" anywhere in
combined stdout — a real per-DB failure was masked into "done".

F4 (the provenance honesty): the standalone upgrade blocks stamped
FRESH-BOOT rows; the standalone re-stamp rewrote the current
fresh-boot row's provenance to "manual".
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
from django.db import connection

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
STAMPER = SCRIPTS / "_stamp_schema_rung.py"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

# PR-4/FIX-2 (P307/Wave A): the psql resolution rides the
# PGBIN_PSQL / PG_BIN knobs (unset → the sandbox default,
# byte-identical) and the DSN host rides the TEST_PG_HOST seam.
PSQL_BIN = Path(
    _pg_seams.require_psql(_pg_seams.SANDBOX_PGBIN_DEFAULT)
)
PGBIN = PSQL_BIN.parent


def _psql() -> str:
    return str(PSQL_BIN)


def _env() -> dict[str, str]:
    from django.conf import settings as dj_settings  # noqa: F401

    env = dict(os.environ)
    env["PGPASSWORD"] = _db_password()
    env.setdefault("PGUSER", "ledgersg")
    # P308/Wave A (the fresh-eyes F-2): the spawned-script PGHOST lane
    # rides the seam — unset answers the historical loopback default
    # byte-identically; TEST_PG_HOST exported feeds the spawned
    # scripts the same host the direct psql argv already dials.
    env.setdefault("PGHOST", _pg_seams.pg_test_host())
    if not env.get("PGHOST", "").strip():
        # P309/Wave C (the fresh-eyes F-4 — the empty-knob doctrine's
        # spawn-side twin): a present-but-EMPTY ambient PGHOST survives
        # setdefault (only absent keys are filled); normalize it — the
        # spawned scripts never see the libpq socket-dir silent
        # retarget the pg_test_host empty-knob doctrine forbids.
        env["PGHOST"] = _pg_seams.pg_test_host()
    # the stamper's `which psql` fallback needs the sandbox rootless
    # binary on PATH (PG_BIN would also work — the DIRECTORY form)
    env["PATH"] = f"{PGBIN}{os.pathsep}{env.get('PATH', '')}"
    return env


def _db_password() -> str:
    """The SUITE's own database password (P339/A1 — the owner-credential
    seam; the pre-P339 shape read the shell's ``PGPASSWORD`` first,
    which the documented recipe sets to the APP role's password)."""
    return _pg_seams.owner_password()


class TestTheMissingRungsP285:
    def test_f1_the_two_rungs_exist_and_extract_verbatim(self) -> None:
        """F1: both rung scripts exist, take the guards VERBATIM from
        the schema file's LAST definition (rindex — the final live
        form), and stamp their own rung versions through the typed
        stamper (exit code 3 = the already-ahead no-op, never the
        phrase match)."""
        for name, version in (
            ("apply_p274_rung.py", "1.2.90"),
            ("apply_p275_rung.py", "1.2.91"),
        ):
            src = (SCRIPTS / name).read_text(encoding="utf-8")
            assert f'"{version}"' in src, (
                f"{name} must stamp its own rung version {version}"
            )
            assert "rindex" in src, (
                f"{name} must extract the schema file's LAST definition"
            )
            assert "returncode == 3" in src, (
                f"{name} must use the typed exit code (no phrase match)"
            )
            assert "ordered-history gate\" in stamp.stdout" not in src, (
                f"{name} must not phrase-match the stamp output"
            )
        # the p274 rung closes R6-H01: append_event rides it
        p274 = (SCRIPTS / "apply_p274_rung.py").read_text(
            encoding="utf-8"
        )
        assert "audit.append_event(" in p274
        # the p275 rung carries the content identity columns
        p275 = (SCRIPTS / "apply_p275_rung.py").read_text(
            encoding="utf-8"
        )
        assert "content_checksum" in p275
        assert "build_version" in p275

    def test_f1b_the_held_volume_ladder_is_complete(self) -> None:
        """The v1.2.89 → v1.2.97 upgrade path has every rung: the
        apply family covers each version step (a missing rung crashed
        the held-volume upgrade on the missing columns)."""
        ladder = {
            "1.2.89": "apply_p265_rung.py",
            "1.2.90": "apply_p274_rung.py",
            "1.2.91": "apply_p275_rung.py",
            "1.2.92": "apply_p278_rung.py",
            "1.2.93": "apply_p279_rung.py",
            "1.2.94": "apply_p280_rung.py",
            "1.2.95": "apply_p281_rung.py",
            "1.2.96": "apply_p282_rung.py",
            "1.2.97": "apply_p285_rung.py",
        }
        for version, script in ladder.items():
            path = SCRIPTS / script
            assert path.exists(), (
                f"the held-volume ladder step {version} has no apply "
                f"script ({script})"
            )
            src = path.read_text(encoding="utf-8")
            assert version in src, (
                f"{script} must name its rung version {version}"
            )


class TestTheP279ClobberP285:
    def test_f2_the_preflight_skips_the_historical_body(self) -> None:
        """F2 (source pin): the p279 runner probes the installed
        guard's body — when it already carries the v1.2.96+ purge
        vocabulary the historical _TRIGGER_DDL is SKIPPED (never
        reinstall an older body over a newer one)."""
        src = (SCRIPTS / "apply_p279_rung.py").read_text(encoding="utf-8")
        assert "pg_get_functiondef" in src, (
            "the preflight must probe the INSTALLED body"
        )
        assert "retention_purge" in src, (
            "the probe keys on the v1.2.96 purge vocabulary"
        )
        assert "SKIPPED" in src, "the skip is logged, never silent"

    def test_f2b_the_probe_answers_modern_on_the_live_db(self) -> None:
        """The behavioral arm: the live guard carries the modern
        vocabulary, so a re-run of p279's DDL path takes the SKIP
        branch (the probe answers 'modern')."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT CASE WHEN pg_get_functiondef(oid) "
                "LIKE '%retention_purge%' THEN 'modern' ELSE 'legacy' "
                "END FROM pg_proc "
                "WHERE proname = 'coverage_guard_manual_evidence'"
            )
            installed = cur.fetchone()[0]
        assert installed == "modern", (
            "the live guard must carry the v1.2.96+ purge vocabulary"
        )


class TestTheFailOpenGateP285:
    def test_f3_the_stamper_source_is_fail_closed(self) -> None:
        """F3 (source pin): the typed per-database outcomes — a
        history-read failure is a REFUSAL (the 42P01 fresh-boot case
        the ONLY pass-through); the callers use exit code 3."""
        src = STAMPER.read_text(encoding="utf-8")
        for needle in (
            "42P01",
            '"refused-earlier"',
            "SystemExit(3)",
            "fail-closed",
        ):
            assert needle in src, f"the stamper must carry {needle!r}"
        # no caller phrase-matches anymore
        for script in SCRIPTS.glob("apply_p*_rung.py"):
            text = script.read_text(encoding="utf-8")
            assert (
                '"ordered-history gate" in stamp.stdout' not in text
            ), (
                f"{script.name} still phrase-matches the stamp output"
            )

    def test_f3b_a_dropped_ledger_refuses_the_stamp(self) -> None:
        """The behavioral arm (the audits' exact fail-open exhibit):
        a database whose ledger read FAILS (a dropped ledger) REFUSES
        the stamp — the pre-P285 shape returned permission-to-continue
        and stamped a phantom row."""
        scratch = f"scratch_p285f_{uuid.uuid4().hex[:8]}"
        env = _env()
        psql = _psql()
        try:
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
                env=env, capture_output=True, text=True,
            )
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 "postgres", "-c", f"CREATE DATABASE {scratch}"],
                env=env, capture_output=True, text=True, check=True,
            )
            # the schema loads (the ledger table + the fresh seeds)
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 scratch, "-v", "ON_ERROR_STOP=1", "-f", str(SCHEMA)],
                env=env, capture_output=True, text=True, check=True,
                timeout=180,
            )
            # the ledger is dropped (a held volume's damaged ledger —
            # the read FAILS, it is not the 42P01 fresh-boot case: the
            # schema carries other core tables)
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 scratch, "-c", "DROP TABLE core.schema_rung_history"],
                env=env, capture_output=True, text=True, check=True,
            )
            run = subprocess.run(
                [sys.executable, str(STAMPER),
                 "--applied-by", "apply_p285_rung",
                 "--rung-version", "1.2.97"],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=60,
            )
            assert run.returncode != 0, (
                "the pre-P285 fail-open shape stamped a phantom row "
                "over a damaged ledger"
            )
            assert "REFUSED" in run.stdout, (
                "the refusal must be typed and loud, never silent"
            )
        finally:
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
                env=env, capture_output=True, text=True,
            )


class TestTheProvenanceHonestyP285:
    def test_f4_the_section_seeds_stamp_standalone_upgrade(self) -> None:
        """F4 (source pin): the RUNG standalone blocks' seeds stamp
        STANDALONE-UPGRADE provenance — never FRESH-BOOT (a held
        volume's upgrade is not a fresh boot)."""
        src = SCHEMA.read_text(encoding="utf-8")
        assert "VALUES ('1.2.90', 'FRESH-BOOT', 'STANDALONE-UPGRADE')" in src
        assert "VALUES ('1.2.91', 'FRESH-BOOT', 'STANDALONE-UPGRADE')" in src
        assert (
            "VALUES ('1.2.90', 'FRESH-BOOT', 'fresh-boot')" not in src
        )

    def test_f4b_the_standalone_re_stamp_preserves_provenance(
        self,
    ) -> None:
        """The behavioral arm: a standalone re-stamp (no --applied-by)
        refreshes the checksum but PRESERVES the row's own provenance
        — the pre-P285 default rewrote the apply-path row to
        'manual'."""
        env = _env()
        run = subprocess.run(
            [sys.executable, str(STAMPER)],
            env=env, capture_output=True, text=True, timeout=60,
        )
        assert run.returncode in (0, 3), (
            f"the standalone re-stamp must succeed: {run.stdout[-400:]}"
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT applied_by FROM core.schema_rung_history "
                "WHERE version = '1.2.97'"
            )
            applied_by = cur.fetchone()[0]
        assert applied_by != "manual", (
            "the standalone re-stamp must never rewrite the row's "
            f"provenance to 'manual' (got {applied_by!r})"
        )
