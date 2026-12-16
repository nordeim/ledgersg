"""P235 / Leg A — the mypy-slice family (the W4/W5 findings; the
plan: ``docs/REMEDIATION_PLAN_2026-12-17_P235.md``).

The pre-fix posture (measured this session, by execution): the
tests-tree mypy ratchet reads **3564 vs the pinned 3441 (+123)** —
the P234 session's registered pre-existing drift, proven by this
session's own P203-worktree measurement to be purely the post-P203
modules (the P203 tree itself measures exactly 3441; the delta is
+124/−1 across 35 files landed P204-P233 — the sessions' "held at
3441" claims were carried, not measured; the full-tree ratchet was
never re-run after the pin).

The fix this wave: the annotation slice (the 124 added findings
fixed honestly across the 35 files — real types, never ``Any``
where the type is known; the P199 doctrine) + the honest downward
re-pin. AND the structural closure: the ratchet becomes a standing
pytest row — every future certification run MEASURES it; the
"carried, not measured" failure mode dies.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RATCHET = REPO / "scripts" / "mypy_ratchet.py"


class TestTheMypySliceP235:
    def test_m1_the_tests_ratchet_is_green_in_the_suite(self) -> None:
        """W4 — the structural closure: the shrink-only tests ratchet
        runs INSIDE the suite (the gate that has not been RUN since
        the P203-era pin becomes a standing row — the drift class
        can never again accumulate silently across 31 waves). Pre-fix:
        exit 1 (3564 > the pinned 3441)."""
        proc = subprocess.run(
            [sys.executable, str(RATCHET), "--tests"],
            capture_output=True,
            text=True,
            cwd=REPO / "apps" / "backend",
            timeout=900,
        )
        assert proc.returncode == 0, (
            "the tests-tree mypy ratchet must be GREEN (the count ≤ "
            "the pin) — the annotation slice closed the +123 drift:\n"
            f"{proc.stdout}\n{proc.stderr}"
        )

    def test_m2_this_waves_modules_are_mypy_clean(self) -> None:
        """The P234 convention, held: this wave's own gate modules
        measure ZERO findings per-file (never a new drift)."""
        modules = [
            "tests/gst/test_tombstone_seams_p235.py",
            "tests/security/test_tombstone_backstop_p235.py",
            "tests/security/test_mypy_slice_p235.py",
            "tests/security/test_corpus_pins_p235.py",
        ]
        proc = subprocess.run(
            [sys.executable, "-m", "mypy", *modules, "--no-error-summary"],
            capture_output=True,
            text=True,
            cwd=REPO / "apps" / "backend",
            timeout=900,
        )
        assert proc.returncode == 0, (
            "the P235 gate modules must be mypy-clean per-file:\n"
            f"{proc.stdout}\n{proc.stderr}"
        )
