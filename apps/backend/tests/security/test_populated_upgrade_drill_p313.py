"""P313/Wave A — the populated-upgrade drill's own truth (the drill
must drill): the baseline resolves to the PREVIOUS rung's schema (not
the removal hit), the population carries the rung's own tables (a
RESTRICT FK is unobservable on empty tables), a failed probe never
answers PARITY, and the drill leaks no temp files.

The P312 self-audit register (fresh-eyes over commit 4888ccfe): the
drill executed "PARITY" only because the removal commit did not exist
when it first ran; the standing CI job inherited the broken baseline
resolution. RED tests first, then the fixes.
"""

from __future__ import annotations

import pathlib
import subprocess
import sys
from unittest import mock

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]
SCRIPT = REPO / "scripts" / "populated_upgrade_parity.py"


@pytest.mark.django_db
class TestTheDrillBaselineP313:
    def test_a1_the_baseline_resolves_to_the_previous_rung(self) -> None:
        """A1: _baseline_ref() must name a commit whose schema header
        READS v1.2.102 (the ADD hit, the eldest) — today it names the
        removal hit (4888ccfe itself, whose header reads 1.2.103) and
        the drill compares fresh-vs-fresh."""
        sys.path.insert(0, str(REPO / "scripts"))
        import populated_upgrade_parity as drill  # type: ignore[import-not-found]

        ref = drill._baseline_ref()
        header = subprocess.run(
            ["git", "-C", str(REPO), "show", f"{ref}:apps/backend/database_schema.sql"],
            capture_output=True, text=True, timeout=60,
        ).stdout
        assert "Version:    1.2.102" in header[:2000], (
            f"the baseline ref {ref[:12]} carries "
            f"{[ln for ln in header.splitlines() if 'Version:' in ln][:1]} — "
            "the drill loads the CURRENT schema (the removal hit), "
            "not the previous rung's"
        )

    def test_a2_the_population_carries_the_rung_tables(self) -> None:
        """A2: POPULATION_SQL must populate the rung's own RESTRICT
        families — gst.threshold_snapshot, banking.bank_transaction —
        an empty table proves nothing about a RESTRICT FK move (the
        journal.entry family's own min-2-lines trigger chain makes a
        raw-SQL header population impossible without the service seam;
        its CHECK coverage rides the constraints dimension)."""
        source = SCRIPT.read_text(encoding="utf-8")
        for table in (
            "gst.threshold_snapshot",
            "banking.bank_transaction",
        ):
            assert table in source, (
                f"POPULATION_SQL does not populate {table} — the "
                "rung's own tables stay empty through the drill"
            )
        assert "refuses deletion" in source or "DELETE FROM core.organisation" in source, (
            "the drill never probes the RESTRICT refusal against live rows"
        )


class TestTheDrillFailClosedP313:
    def test_a3_a_failed_probe_never_answers_parity(self) -> None:
        """A3: a probe whose psql call FAILS (returncode != 0) must not
        be skipped into PARITY — the comparison lane is fail-closed like
        the baseline-load lane."""
        sys.path.insert(0, str(REPO / "scripts"))
        import populated_upgrade_parity as drill  # noqa: F811 — the second site

        # the probe loop shape: a failed probe must set drift (or exit
        # non-zero) — monkeypatch _run to fail ONLY the -tAc probes and
        # capture main()'s return value
        original_run = drill._run
        calls: list[list[str]] = []

        def failing_probe_run(
            args: list[str], env: dict[str, str]
        ) -> subprocess.CompletedProcess[str]:
            calls.append(args)
            if "-tAc" in args:
                result = subprocess.CompletedProcess(
                    args, 1, stdout="", stderr="connection refused"
                )
                return result
            return original_run(args, env)  # type: ignore[no-any-return]

        with mock.patch.object(drill, "_run", failing_probe_run):
            rc = drill.main()
        assert rc != 0, (
            "a failed catalog probe answered PARITY (exit 0) — "
            "the comparison lane is fail-open ({calls[:1]} probes seen)"
        )
