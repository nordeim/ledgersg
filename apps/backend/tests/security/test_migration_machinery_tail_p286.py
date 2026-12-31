"""P286 Wave C — the migration machinery's own tail (the P285/F
self-audit + reports 3's M01 / 4's F-M06;
``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1 Wave C).

C1 (the dead fresh-boot detector): the P285/F3 gate matches
``"42P01" in proc.stderr`` — but psql at DEFAULT VERBOSITY prints no
SQLSTATE (``ERROR:  relation ... does not exist``), so the documented
fresh-boot pass-through can NEVER fire: a genuinely ledger-less
database is REFUSED instead (fail-closed, but the documented path is
dead and no behavioral test ever ran it against a real psql).

C2 (the caller contract): ``apply_p285_rung.py`` treats ANY non-zero
stamp exit as fatal — including exit 3 (the documented already-ahead
no-op the p279/p281/p282 callers honor). Re-applying v1.2.97 on a
ledger carrying something newer yields a false "STAMP FAILED (fatal)".

C3 (the p253 provenance tail): ``apply_p253_rung.py`` still stamps
``'manual'`` inline (the pre-stamper shape) — the R3-M01/R4-F-M06
family's last member. The fix routes it through the shared stamper
(the ordered-history gate + the typed outcomes + the honest
``apply_p253_rung`` provenance).
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
STAMPER = SCRIPTS / "_stamp_schema_rung.py"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
P285_RUNG = SCRIPTS / "apply_p285_rung.py"
P253_RUNG = SCRIPTS / "apply_p253_rung.py"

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
    # P339/A1: the owner credential is the SUITE's (the seam), never the
    # shell's exported PGPASSWORD — the documented recipe exports the
    # APP role's password there, which failed this family's live rows.
    env = dict(os.environ)
    env["PGPASSWORD"] = _pg_seams.owner_password()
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
    env["PATH"] = f"{PGBIN}{os.pathsep}{env.get('PATH', '')}"
    return env


def _drop(scratch: str, env: dict[str, str]) -> None:
    subprocess.run(
        [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
         "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
        env=env, capture_output=True, text=True,
    )


def _create(scratch: str, env: dict[str, str]) -> None:
    subprocess.run(
        [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
         "postgres", "-c", f"CREATE DATABASE {scratch}"],
        env=env, capture_output=True, text=True, check=True,
    )


def _load_schema(scratch: str, env: dict[str, str]) -> None:
    subprocess.run(
        [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
         scratch, "-v", "ON_ERROR_STOP=1", "-f", str(SCHEMA)],
        env=env, capture_output=True, text=True, check=True,
        timeout=180,
    )


def _sql(scratch: str, env: dict[str, str], sql: str) -> str:
    proc = subprocess.run(
        [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
         scratch, "-tA", "-c", sql],
        env=env, capture_output=True, text=True, check=True,
    )
    return proc.stdout.strip()


class TestTheFreshBootDetectorP286:
    def test_c1_a_ledgerless_database_takes_the_fresh_boot_path(
        self,
    ) -> None:
        """The behavioral exhibit the P285 wave never ran: a database
        with NO schema at all (the genuine fresh boot) must take the
        fresh-boot pass-through and stamp cleanly — the pre-P286 shape
        REFUSED it because psql prints no SQLSTATE at default
        VERBOSITY and the ``42P01`` match could never fire."""
        scratch = f"scratch_p286c1_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)  # NO schema — the genuine fresh boot
            run = subprocess.run(
                [sys.executable, str(STAMPER),
                 "--applied-by", "apply_p286_rung",
                 "--rung-version", "1.2.98"],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=60,
            )
            assert run.returncode == 0, (
                "the fresh-boot path must stamp cleanly — the pre-P286 "
                f"detector never matched psql's real output: {run.stdout[-400:]}"
            )
            assert "fresh-boot" in run.stdout.lower(), (
                "the fresh-boot branch must be the one that fired"
            )
        finally:
            _drop(scratch, env)

    def test_c1b_a_dropped_ledger_still_refuses(self) -> None:
        """The fail-closed arm holds: a database carrying the schema
        but a DAMAGED ledger (the table dropped) still REFUSES — the
        detector fix must not widen the pass-through."""
        scratch = f"scratch_p286c1b_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)
            _load_schema(scratch, env)
            subprocess.run(
                [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
                 scratch, "-c", "DROP TABLE core.schema_rung_history"],
                env=env, capture_output=True, text=True, check=True,
            )
            run = subprocess.run(
                [sys.executable, str(STAMPER),
                 "--applied-by", "apply_p286_rung",
                 "--rung-version", "1.2.98"],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=60,
            )
            assert run.returncode != 0, (
                "a damaged ledger (dropped table WITH the rest of the "
                "schema present) must REFUSE — never a pass-through"
            )
            assert "REFUSED" in run.stdout
        finally:
            _drop(scratch, env)


class TestTheAlreadyAheadCallerContractP286:
    def test_c2_the_source_honors_exit_3(self) -> None:
        """The source pin: apply_p285_rung.py carries the exit-3
        branch (the documented already-ahead no-op — the p279/p281/
        p282 callers' own shape)."""
        src = P285_RUNG.read_text(encoding="utf-8")
        assert "returncode == 3" in src, (
            "apply_p285_rung.py must honor the stamper's exit 3 (the "
            "already-ahead no-op), like the p279/p281/p282 callers"
        )

    def test_c2b_a_newer_ledger_is_the_warning_not_the_fatal(self) -> None:
        """The behavioral exhibit: re-applying v1.2.97 on a ledger
        carrying something NEWER is the documented already-ahead
        posture — exit 0 with the warning, never the false
        'STAMP FAILED (fatal)'."""
        scratch = f"scratch_p286c2_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)
            _load_schema(scratch, env)
            # the ledger carries something NEWER than 1.2.97
            # (P288 in-step: the schema file's own fresh-boot seed now
            # carries 1.2.100 — the scratch's future row must clear
            # it; P294 in-step: the seed moved 1.2.99 → 1.2.100, so
            # the future row rides 1.2.101; P295 in-step: the
            # seed moved 1.2.100 → 1.2.101, so the future
            # row rides 1.2.102; P310 in-step: the seed moved
            # 1.2.101 → 1.2.102, so the future row rides 1.2.103;
            # P312 in-step: the seed moved 1.2.102 → 1.2.103, so the
            # future row rides 1.2.104; P318 in-step: the seed moved
            # 1.2.103 → 1.2.104 (the file's OWN header row now lands
            # with the seed family), so the future row rides 1.2.105;
            # P324 in-step: the seed moved 1.2.104 → 1.2.105 (the
            # filing-evidence integrity rung), so the future row rides
            # 1.2.106 — and the INSERT must stay safe against the
            # file's own fresh-boot row for the header version (the
            # ON CONFLICT no-op keeps the probe's NEWER row the
            # comparison's own subject)
            _sql(
                scratch, env,
                "INSERT INTO core.schema_rung_history "
                "(version, checksum, applied_by) "
                "VALUES ('1.2.106', 'x', 'scratch') "
                "ON CONFLICT (version) DO NOTHING",
            )
            run = subprocess.run(
                [sys.executable, str(P285_RUNG)],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=120,
            )
            # P295/F2 in-step: the already-ahead posture is now the
            # PRE-FLIGHT GATE's typed exit 3 (the DDL never runs on
            # an ahead volume — stronger than the pre-P295 stamper
            # post-hoc branch: exit 0 with a warning after the DDL
            # ran as a no-op dance)
            assert run.returncode == 3, (
                "the already-ahead re-apply is the documented typed "
                f"no-op (exit 3): {run.stdout[-500:]}"
            )
            assert "already-ahead" in run.stdout, (
                "the skip copy must name the already-ahead posture"
            )
        finally:
            _drop(scratch, env)


class TestTheP253ProvenanceTailP286:
    def test_c3_the_source_stamps_via_the_shared_stamper(self) -> None:
        """The source pin: the inline 'manual' seed is GONE; the
        stamp rides the shared stamper with the honest provenance."""
        src = P253_RUNG.read_text(encoding="utf-8")
        assert "'manual'" not in src, (
            "the inline 'manual' provenance seed must die (the "
            "R3-M01/R4-F-M06 tail)"
        )
        assert "_stamp_schema_rung" in src, (
            "p253 must stamp through the shared stamper (the "
            "ordered-history gate + the typed outcomes)"
        )
        assert "returncode == 3" in src, (
            "the already-ahead no-op is honored, never fatal"
        )

    def test_c3b_a_held_volume_at_v126_stamps_the_honest_provenance(
        self,
    ) -> None:
        """The behavioral exhibit: a held volume whose ledger reads
        v1.2.86 (the last pre-253 rung) applies p253 and the stamp
        lands with the honest ``apply_p253_rung`` provenance — never
        'manual'."""
        scratch = f"scratch_p286c3_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)
            _load_schema(scratch, env)
            # the held volume's ledger: exactly v1.2.86 (everything
            # else cleared — the p253 stamp must be the newest write)
            _sql(
                scratch, env,
                "DELETE FROM core.schema_rung_history; "
                "INSERT INTO core.schema_rung_history "
                "(version, checksum, applied_by) "
                "VALUES ('1.2.86', 'x', 'held-volume')",
            )
            run = subprocess.run(
                [sys.executable, str(P253_RUNG)],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch,
                     "DB_NAME": scratch},
                capture_output=True, text=True, timeout=120,
            )
            assert run.returncode == 0, (
                f"the held-volume apply must succeed: {run.stdout[-500:]}"
            )
            applied_by = _sql(
                scratch, env,
                "SELECT applied_by FROM core.schema_rung_history "
                "WHERE version = '1.2.87'",
            )
            assert applied_by == "apply_p253_rung", (
                "the v1.2.87 stamp must carry the honest apply-path "
                f"provenance (got {applied_by!r})"
            )
        finally:
            _drop(scratch, env)
