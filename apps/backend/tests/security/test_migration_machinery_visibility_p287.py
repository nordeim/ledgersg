"""P287 Wave B1/B6 — the migration machinery's own visibility (the
P286 self-audit's M-1 and I-1;
``docs/REMEDIATION_PLAN_2026-12-22_P287.md`` §1 Wave B).

M-1 (the swallowed NOTICE): the v1.2.98 rung's NOT VALID fallback
RAISEd the orphan count as a psql NOTICE — which
``subprocess.run(capture_output=True)`` swallowed on success, and
the FK postcondition probe (``LIKE '%ON DELETE RESTRICT%'``) matched
VALID and NOT VALID alike — a dirty volume stamped indistinguishably
from a clean one. B1: the notices print on success, and a
convalidated companion probe reports the FK's validated state in
the summary line.

I-1 (the bootstrap posture gap): the stamper's fresh-boot bootstrap
mirrored only the ledger CREATE TABLE — no ENABLE RLS, no runtime
role grant (fail-closed, but a posture gap window until the full
schema load). B6: the bootstrap carries the schema file's own
posture (RLS on + the guarded SELECT grant for ledgersg_app).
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
P286_RUNG = SCRIPTS / "apply_p286_rung.py"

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
        env=env, capture_output=True, text=True, check=True, timeout=300,
    )


def _sql(scratch: str, env: dict[str, str], sql: str) -> str:
    proc = subprocess.run(
        [_psql(), "-h", _pg_seams.pg_test_host(), "-U", env["PGUSER"], "-d",
         scratch, "-tA", "-c", sql],
        env=env, capture_output=True, text=True, check=True,
    )
    return proc.stdout.strip()


class TestTheRungsOwnVisibilityP287:
    def test_b1_the_dirty_volume_landing_is_visible(self) -> None:
        """B1's live exhibit: on a schema-loaded scratch volume with
        an ORPHANED journal.entry row, the rung lands the FK NOT
        VALID and the run's stdout CARRIES both the orphan NOTICE
        and the NOT VALID wording — never the silent pre-P287
        stamp."""
        scratch = f"scratch_p287b1_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)
            _load_schema(scratch, env)
            # an orphaned journal.entry row — the held-volume legacy
            # shape (a row whose org_id references no organisation;
            # the superuser test lane mints it under
            # session_replication_role=replica, the only honest way
            # past the FK/triggers that normally make orphans
            # impossible — the damage this test exists to witness)
            _sql(
                scratch, env,
                "BEGIN; SET LOCAL session_replication_role = replica; "
                "INSERT INTO journal.entry (id, org_id, entry_number, "
                "entry_date, source_type, narration, fiscal_year_id, "
                "fiscal_period_id, is_reversed, posted_at, posted_by, "
                "posting_txid) VALUES (gen_random_uuid(), "
                "gen_random_uuid(), 1, '2019-01-01', 'MANUAL', "
                "'P287 orphan probe', gen_random_uuid(), "
                "gen_random_uuid(), false, now(), gen_random_uuid(), "
                "txid_current()); COMMIT;",
            )
            # P295/F2 in-step: the pre-flight gate reads the LEDGER —
            # the fresh load's head seed would gate this old rung to
            # the already-ahead no-op. The TRUE held-volume shape
            # winds the ledger back to the rung's own era (1.2.97,
            # the version this v1.2.98 rung followed)
            _sql(
                scratch, env,
                "DELETE FROM core.schema_rung_history; "
                "INSERT INTO core.schema_rung_history "
                "(version, checksum, applied_by) "
                "VALUES ('1.2.97', 'FRESH-BOOT', 'fresh-boot');",
            )
            run = subprocess.run(
                [sys.executable, str(P286_RUNG)],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=120,
            )
            assert run.returncode == 0, (
                f"the rung must land on a dirty volume (the NOT VALID "
                f"fallback): {run.stdout[-400:]} {run.stderr[-400:]}"
            )
            assert "1 orphaned journal.entry rows" in run.stdout, (
                "the orphan-count NOTICE must be operator-visible "
                f"(got: {run.stdout[-600:]!r})"
            )
            assert "NOT VALID" in run.stdout, (
                "the summary line must name the FK's NOT VALID state"
            )
            state = _sql(
                scratch, env,
                "SELECT convalidated FROM pg_constraint "
                "WHERE conrelid = 'journal.entry'::regclass "
                "AND contype = 'f' "
                "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'",
            )
            assert state == "f", "the FK genuinely landed NOT VALID"
        finally:
            _drop(scratch, env)

    def test_b1b_the_clean_volume_landing_is_visible(self) -> None:
        """B1's other arm: on a CLEAN volume the summary says
        VALIDATED and no orphan NOTICE rides the output."""
        scratch = f"scratch_p287b1b_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)
            _load_schema(scratch, env)
            # P295/F2 in-step: the held-volume ledger wind-back (the
            # fresh load's head seed would gate this old rung to the
            # already-ahead no-op — see b1's note)
            _sql(
                scratch, env,
                "DELETE FROM core.schema_rung_history; "
                "INSERT INTO core.schema_rung_history "
                "(version, checksum, applied_by) "
                "VALUES ('1.2.97', 'FRESH-BOOT', 'fresh-boot');",
            )
            run = subprocess.run(
                [sys.executable, str(P286_RUNG)],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=120,
            )
            assert run.returncode == 0, run.stdout[-400:]
            assert "the FK VALIDATED" in run.stdout, (
                "the clean volume's summary names the validated state"
            )
            assert "orphaned journal.entry" not in run.stdout
        finally:
            _drop(scratch, env)


class TestTheBootstrapPostureP287:
    def test_b6_the_fresh_boot_ledger_carries_the_schema_posture(
        self,
    ) -> None:
        """B6's live exhibit: the fresh-boot bootstrap (a database
        with no schema at all) lands the ledger WITH the schema
        file's own posture — RLS enabled and the runtime role's
        SELECT granted (the writes revoked) — no privilege-gap
        window before the full load."""
        scratch = f"scratch_p287b6_{uuid.uuid4().hex[:8]}"
        env = _env()
        try:
            _drop(scratch, env)
            _create(scratch, env)  # NO schema — the genuine fresh boot
            run = subprocess.run(
                [sys.executable, str(STAMPER),
                 "--applied-by", "apply_p287_test",
                 "--rung-version", "1.2.98"],
                env={**env,
                     "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch},
                capture_output=True, text=True, timeout=60,
            )
            assert run.returncode == 0, run.stdout[-400:]
            rls = _sql(
                scratch, env,
                "SELECT relrowsecurity FROM pg_class "
                "WHERE oid = 'core.schema_rung_history'::regclass",
            )
            assert rls == "t", "the bootstrapped ledger enables RLS"
            grants = _sql(
                scratch, env,
                "SELECT count(*) FROM information_schema.role_table_grants "
                "WHERE table_schema = 'core' "
                "AND table_name = 'schema_rung_history' "
                "AND grantee = 'ledgersg_app' "
                "AND privilege_type = 'SELECT'",
            )
            assert grants == "1", (
                "the runtime role witnesses the bootstrapped ledger "
                "(SELECT granted — the writes stay revoked)"
            )
        finally:
            _drop(scratch, env)
