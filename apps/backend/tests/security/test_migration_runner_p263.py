"""P263 TDD module (Wave F) — the migration-runner provenance family
(the 2026-12-19 audit cohort's DB-01(r11)/DB-02/C02/M06(r14) rows).

The validated bugs (this sandbox, source-confirmed):

1. ``apply_p243_rung.py`` demanded the 48/157 census immediately
   after the five riders — a GENUINE v1.2.81 baseline holds 45/150
   (the riders add no table/policy) and aborted on its own gate (the
   audits' "block in-place upgrades").
2. ``_stamp_schema_rung.py`` stamped the schema FILE's current header
   (v1.2.87) — never the rung being applied, so an intermediate apply
   could label an incomplete database current.
3. ``apply_p249_rung.py``'s parity probe cast an INCOMPLETE signature
   ('audit.append_event(bigint') to regproc (SQLSTATE 42883 on every
   fresh database) and then SKIPPED the comparison on the failed
   probe; its stamp failure printed a warning then reported done.
4. ``apply_p253_rung.py`` joined psql onto the hardcoded sandbox path
   (crash on any other host) and continued to the seed after a failed
   DDL command.
5. No ``apply_p258_rung.py`` ever shipped — the composite-FK swap
   exists only in the fresh-install schema (held volumes keep the
   three single-column FKs under the same 1.2.87 label).

The rows (each against a REAL scratch database — the p244
fresh-boot family's own pattern):
- f1  the p243 census gate admits the ERA pair (45/150) and the
      current pair (48/157) — the source-level contract.
- f2  the stamper's --rung-version stamps the RUNG, not the tip.
- f3  the p249 parity probe resolves the routine by catalog join
      (never the truncated cast) and a failed probe is fatal.
- f4  the p253 psql resolution chain falls back to shutil.which.
- f5  the NEW apply_p258_rung: the idempotent re-run on a composite
      DB, and the single→composite swap on a simulated held volume.

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Wave F.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from uuid import uuid4

import pytest

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

REPO = Path(__file__).resolve().parents[4]
# PR-4/FIX-2 (P307/Wave A): the psql resolution rides the PGBIN_PSQL /
# PG_BIN knobs (unset → the sandbox default, byte-identical).
PSQL = _pg_seams.require_psql(_pg_seams.SANDBOX_PGBIN_DEFAULT)
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
APPLY_P258 = REPO / "scripts" / "apply_p258_rung.py"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"

pytestmark = pytest.mark.django_db


def _env() -> dict[str, str]:
    env = dict(__import__("os").environ)
    env["PGPASSWORD"] = "ledgersg_secret_to_change"
    return env


def _scratch() -> str:
    """A fresh-schema scratch database (the p244 fresh-boot shape)."""
    name = f"scratch_p263_{uuid4().hex[:8]}"
    subprocess.run(
        [PSQL, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d", "ledgersg_dev",
         "-c", f"DROP DATABASE IF EXISTS {name}"],
        env=_env(), capture_output=True, text=True,
    )
    create = subprocess.run(
        [PSQL, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d", "ledgersg_dev",
         "-c", f"CREATE DATABASE {name}"],
        env=_env(), capture_output=True, text=True,
    )
    assert create.returncode == 0, create.stderr[:400]
    load = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", _pg_seams.pg_test_host(), "-U", "ledgersg",
         "-d", name, "-f", str(SCHEMA)],
        env=_env(), capture_output=True, text=True,
    )
    assert load.returncode == 0, load.stderr[:400]
    return name


def _drop_scratch(name: str) -> None:
    subprocess.run(
        [PSQL, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d", "ledgersg_dev",
         "-c", f"DROP DATABASE IF EXISTS {name} WITH (FORCE)"],
        env=_env(), capture_output=True, text=True,
    )


def _sql(db: str, sql: str) -> str:
    proc = subprocess.run(
        [PSQL, "-tA", "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d", db,
         "-c", sql],
        env=_env(), capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr[:400]
    return proc.stdout.strip()


class TestMigrationRunnerSourceP263:
    """f1-f4 — the source-level contracts (fail-closed shapes)."""

    def test_f1_the_p243_census_is_era_aware(self) -> None:
        source = (REPO / "scripts" / "apply_p243_rung.py").read_text()
        assert '"45/150", "48/157"' in source.replace("'", '"') or (
            'in {"45/150", "48/157"}' in source
        ), (
            "the census gate must admit BOTH the era pair (45/150 — a "
            "genuine .81 baseline right after the riders) and the "
            "current pair (48/157) — the pre-P263 unconditional 48/157 "
            "aborted every genuine .81 upgrade (the audits' DB-01)"
        )

    def test_f2_the_stamper_takes_the_rung_version(self) -> None:
        source = STAMP.read_text()
        assert "--rung-version" in source, (
            "the stamper must stamp the RUNG the apply script names, "
            "never the schema file's tip (the audits' DB-02/C02 — "
            "applying P249 could stamp 1.2.87 over missing P251/P253 "
            "objects)"
        )

    def test_f3_the_p249_parity_probe_is_catalog_joined_and_fatal(self) -> None:
        source = (REPO / "scripts" / "apply_p249_rung.py").read_text()
        # the truncated cast is GONE
        assert "append_event(bigint'" not in source, (
            "the incomplete routine cast ('audit.append_event(bigint') "
            "raised 42883 on every fresh database (the audits' DB-02)"
        )
        assert "pg_proc p " in source and "pg_namespace" in source, (
            "the parity probe must resolve the routine by catalog join "
            "(exact identity), never a truncated signature cast"
        )
        assert "STAMP FAILED (fatal)" in source, (
            "a failed stamp must be fatal — the pre-P263 shape printed "
            "a warning then reported done (an operator could not infer "
            "completeness from the success line)"
        )

    def test_f4_the_p253_psql_chain_falls_back_to_which(self) -> None:
        source = (REPO / "scripts" / "apply_p253_rung.py").read_text()
        assert 'shutil.which("psql")' in source, (
            "the psql resolution chain must fall back to "
            "shutil.which('psql') — the pre-P263 shape joined psql "
            "onto a non-existent sandbox path on any other host"
        )

    def test_f6_the_p245_stamp_is_fatal_and_rung_versioned_p265(self) -> None:
        """P265 (R15 DB-02's residual, caught by the independent
        re-validation pass): p245 was named in the P263 §0 CONFIRMED
        column but never edited — its stamp failure printed a warning
        then 'done', and the stamp named the file header, not the
        rung (the exact fail-open class the family closed for
        p249/p253/_stamp_schema_rung)."""
        source = (REPO / "scripts" / "apply_p245_rung.py").read_text()
        # P295/F2 in-step: the literal moved into the RUNG_VERSION
        # constant (the one source of truth the gate and the stamp read)
        assert 'RUNG_VERSION = "1.2.84"' in source, (
            "the p245 stamp must name the RUNG's own version (the F2 "
            "doctrine — applying p245 on a volume whose schema file "
            "already carries a newer header must never stamp that "
            "header as the applied rung)"
        )
        assert "STAMP FAILED (fatal)" in source, (
            "a failed stamp must be fatal — the pre-P265 shape "
            "printed 'stamp warning' then 'done' (the operator could "
            "not infer incompleteness from the success line — R15 "
            "DB-02's own words)"
        )
        assert "stamp warning" not in source, (
            "the warning-then-done shape is gone entirely (the "
            "fail-open class, not just its message)"
        )


class TestApplyP258RungP263:
    """f5 — the NEW held-volume composite swap, executed for real."""

    def test_f5a_the_idempotent_rerun_on_a_composite_db(self) -> None:
        """A fresh-schema scratch database already carries the three
        composites — the script's honest no-op (the idempotence
        contract the audits demand for every transition)."""
        scratch = _scratch()
        try:
            assert _sql(
                scratch,
                "SELECT count(*) FROM pg_constraint WHERE conname LIKE "
                "'settlement_allocation_linked_%_composite_fkey'",
            ) == "3"
            proc = subprocess.run(
                ["python3", str(APPLY_P258)],
                env={**_env(), "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch,
                     "PG_BIN": _pg_seams.psql_binary(_pg_seams.SANDBOX_PGBIN_DEFAULT) or str(PSQL)},
                capture_output=True, text=True, timeout=300,
            )
            # P295/F2 in-step: the idempotence contract is now the
            # GATE's typed no-op — the scratch (a fresh schema load,
            # ledger seeded at the head) is already-ahead of this old
            # rung, so the DDL never runs and the exit is the
            # documented 3 (stronger than the pre-P295 shape: the
            # DDL-as-no-op guard dance is not even attempted)
            assert proc.returncode == 3, (
                f"the idempotent re-run must answer the typed no-op:\n"
                f"{proc.stdout[-800:]}\n{proc.stderr[-400:]}"
            )
            assert "already-ahead" in proc.stdout
            # the composites are untouched (exactly the 3 the fresh
            # load carries — the DDL never ran)
            assert _sql(
                scratch,
                "SELECT count(*) FROM pg_constraint WHERE conname LIKE "
                "'settlement_allocation_linked_%_composite_fkey'",
            ) == "3"
        finally:
            _drop_scratch(scratch)

    def test_f5b_the_swap_on_a_simulated_held_volume(self) -> None:
        """The single-column → composite swap: the fresh scratch is
        wound BACK to the pre-P258 posture (composites dropped, the
        three single-column FKs re-added) and the script must land
        the composites and remove the singles."""
        scratch = _scratch()
        try:
            # wind back to the pre-P258 posture
            wind_back = subprocess.run(
                [PSQL, "-v", "ON_ERROR_STOP=1", "-h", _pg_seams.pg_test_host(),
                 "-U", "ledgersg", "-d", scratch, "-c", """
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT settlement_allocation_linked_payment_composite_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_payment_id_fkey
    FOREIGN KEY (linked_payment_id) REFERENCES banking.payment(id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT settlement_allocation_linked_bank_txn_composite_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_bank_transaction_id_fkey
    FOREIGN KEY (linked_bank_transaction_id)
    REFERENCES banking.bank_transaction(id);
ALTER TABLE gst.settlement_allocation
    DROP CONSTRAINT settlement_allocation_linked_journal_composite_fkey;
ALTER TABLE gst.settlement_allocation
    ADD CONSTRAINT settlement_allocation_linked_journal_entry_id_fkey
    FOREIGN KEY (linked_journal_entry_id) REFERENCES journal.entry(id);
"""],
                env=_env(), capture_output=True, text=True,
            )
            assert wind_back.returncode == 0, wind_back.stderr[:400]
            assert _sql(
                scratch,
                "SELECT count(*) FROM pg_constraint WHERE conname LIKE "
                "'settlement_allocation_linked_%_composite_fkey'",
            ) == "0"
            # P295/F2 in-step: the pre-flight gate reads the LEDGER,
            # not the constraints — the scratch's fresh-boot seed
            # (the head version) would gate this old rung to the
            # already-ahead no-op. The TRUE held-volume shape winds
            # the ledger back too (a pre-P258 volume: the rung it
            # actually rode, 1.2.86)
            _sql(
                scratch,
                "DELETE FROM core.schema_rung_history "
                "WHERE version NOT IN ('1.2.86', '1.2.85')",
            )
            _sql(
                scratch,
                "INSERT INTO core.schema_rung_history "
                "(version, checksum, applied_by) "
                "VALUES ('1.2.86', 'FRESH-BOOT', 'fresh-boot') "
                "ON CONFLICT (version) DO NOTHING",
            )

            proc = subprocess.run(
                ["python3", str(APPLY_P258)],
                env={**_env(), "PGDATABASE": scratch,
                     "PGTESTDATABASE": scratch,
                     "PG_BIN": _pg_seams.psql_binary(_pg_seams.SANDBOX_PGBIN_DEFAULT) or str(PSQL)},
                capture_output=True, text=True, timeout=300,
            )
            assert proc.returncode == 0, (
                f"the swap must land:\n{proc.stdout[-800:]}\n"
                f"{proc.stderr[-400:]}"
            )
            composites = _sql(
                scratch,
                "SELECT count(*) FROM pg_constraint WHERE conname LIKE "
                "'settlement_allocation_linked_%_composite_fkey'",
            )
            singles = _sql(
                scratch,
                "SELECT count(*) FROM pg_constraint WHERE conname IN ("
                "'settlement_allocation_linked_payment_id_fkey', "
                "'settlement_allocation_linked_bank_transaction_id_fkey', "
                "'settlement_allocation_linked_journal_entry_id_fkey')",
            )
            assert composites == "3", (
                f"the three composite FKs must land (got {composites})"
            )
            assert singles == "0", (
                f"the single-column FKs must be gone (got {singles})"
            )
        finally:
            _drop_scratch(scratch)
