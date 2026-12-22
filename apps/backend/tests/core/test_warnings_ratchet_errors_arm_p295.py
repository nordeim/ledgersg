"""P295 — the warnings ratchet's own error arm (the M-1 repair's pin).

The P294 zero-count repair taught the ratchet to count a legitimate 0:
a summary carrying "N passed/failed" measured something. But pytest
exits 2 with ``10 passed, 1 error in 3.4s`` when SOME files collect
while one fails collection — the P294 discriminator reads that as
measured, counts 0 warnings, and the gate prints ``RATCHET OK (0/0)``
while part of the family (tests/core + tests/gst) never ran. The old
``"error" in stdout.lower()`` heuristic caught this case (alongside
its false positives); the P294 repair dropped the arm entirely.

The P295 contract (this file): the summary classifier — extracted
from ``run_family`` as ``summary_warning_count`` — refuses a partial
collection: a summary line carrying an errors count NEVER measures a
green gate, whatever else it carries (the file's own doctrine: "a run
that measured nothing is never a green gate" — a run that measured
LESS is the same class). The clean-zero, counted-warnings, and
p209-filename regression shapes stay green.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# the repo root (the p84 gate's own derivation — parents[4] from
# tests/core/ lands on the repo root, where scripts/ lives)
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))

from scripts.warnings_ratchet import (  # type: ignore[import-not-found]  # noqa: E402 — the repo-root scripts tree
    summary_warning_count,
)


def test_b1a_a_partial_collection_error_refuses() -> None:
    """The M-1 window: a summary that BOTH measured tests AND carries a
    collection error is a partial run — the family's denominator
    silently shrank. The classifier must refuse (SystemExit), never
    count the legitimate-looking 0."""
    with pytest.raises(SystemExit):
        summary_warning_count(
            summary="10 passed, 1 error in 3.4s",
            stdout="... E _ test_error_envelope_unification_p209.py ...\n"
            "10 passed, 1 error in 3.4s",
        )


def test_b1b_the_plural_errors_twin_refuses() -> None:
    """The plural twin: multiple collection errors, warnings present —
    the counted branch would have answered 5 over a partial set."""
    with pytest.raises(SystemExit):
        summary_warning_count(
            summary="10 passed, 2 errors, 5 warnings in 3.4s",
            stdout="10 passed, 2 errors, 5 warnings in 3.4s",
        )


def test_b1c_the_clean_zero_stays_green() -> None:
    """The P294 repair's own shape: a full run with zero warnings
    counts 0 — never a refusal (the regression guard for the repair
    this wave extends)."""
    count = summary_warning_count(
        summary="1234 passed in 5.0s",
        stdout="1234 passed in 5.0s",
    )
    assert count == 0


def test_b1d_the_counted_warnings_stay_counted() -> None:
    """The stock shape: warnings counted from the summary clause."""
    count = summary_warning_count(
        summary="1234 passed, 5 warnings in 5.0s",
        stdout="1234 passed, 5 warnings in 5.0s",
    )
    assert count == 5


def test_b1e_the_p209_filename_stdout_shape_stays_green() -> None:
    """The P294 repair's motivating regression: the collected PATHS
    carry the substring 'error' (test_error_envelope_unification_
    p209.py) — a clean zero-warning run over that family must stay
    green (the arm is scoped to the SUMMARY line, never stdout)."""
    count = summary_warning_count(
        summary="1234 passed in 5.0s",
        stdout=(
            "tests/core/test_error_envelope_unification_p209.py "
            "PASSED tests/core/test_error_envelope_unification_p209.py\n"
            "1234 passed in 5.0s"
        ),
    )
    assert count == 0


def test_b1f_the_empty_set_still_refuses() -> None:
    """The pre-P294 shape: no summary at all measured nothing."""
    with pytest.raises(SystemExit):
        summary_warning_count(summary="", stdout="")


def test_b1g_no_tests_ran_still_refuses() -> None:
    """The stock refusal: the explicit no-tests shape."""
    with pytest.raises(SystemExit):
        summary_warning_count(
            summary="no tests ran in 0.01s", stdout="no tests ran in 0.01s"
        )
