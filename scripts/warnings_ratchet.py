#!/usr/bin/env python3
"""P266 — the third-party warnings shrink-only ratchet (R15/F1's
registered fallback lane, now built).

The P263-era fallback made the Django-removal warnings family ERRORS
(pytest.ini's RemovedInDjango61Warning line) while third-party
deprecations stayed `default` — visible, non-failing. The registered
lane: a counting ratchet so the third-party families can never GROW
silently (the same doctrine as the mypy ratchets).

The gate runs pytest over the FIXED representative family set (the
same set the P266 warnings census used: tests/core + tests/gst — the
fast, deterministic slice), parses the summary line's warning count,
and:
  - exit 0 at <= baseline, printing the shrink headroom;
  - exit 1 above baseline, printing the delta;
  - a crashed pytest is a hard FAIL — a run that measured nothing is
    never a green gate (the P58-C2 doctrine).

The P266 Wave A context (why the pin is where it is): the naive-datetime
fixture family (849 RuntimeWarnings in this very set — 80% of the
suite's warnings) was swept to the aware idioms this wave, so the pin
is born at the post-sweep honest count, never the pre-sweep one.

`--update-baseline` rewrites the pin — for the honest shrink commits
ONLY (the count may never move up). The pin lives in
scripts/.warnings_baseline.

Usage (the repo-root convention):
  make -C apps/backend warnings-ratchet        # the gate
  python3 scripts/warnings_ratchet.py --update-baseline   # after a shrink
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASELINE_FILE = Path(__file__).resolve().parent / ".warnings_baseline"
# The fixed representative set — the P266 census's own family scope.
FAMILY_SCOPE = ["tests/core", "tests/gst"]
# P269 — the DETERMINISM filter. The psycopg connection-GC
# ResourceWarning ("<psycopg.Connection object ...> was deleted while
# still open") fires at garbage-collection time inside psycopg's own
# destructor, so its count flickers across sessions on an UNCHANGED
# tree (observed live: the P268 tree measured 196 during session 542
# and 198 during session 544 — same commit, different GC schedule).
# A census that counts GC noise is not a ratchet, it is a dice roll:
# the gate could fail a future wave at random. The narrow filter
# ignores ONLY this message class — every other ResourceWarning (file
# handles, sockets) and the whole naive-datetime family stay counted.
GC_NOISE_FILTER = "ignore:<psycopg.Connection object:ResourceWarning"


def summary_warning_count(summary: str, stdout: str) -> int:
    """P295/M-1 — the summary classifier (extracted from run_family so
    the refusal matrix is pinnable): parse the warning count from a
    pytest summary line, REFUSING every shape that did not measure
    the full family set.

    The refusal family (each answers SystemExit — a run that measured
    nothing, or LESS than the whole set, is never a green gate):
      - no summary line at all (the empty-set shape);
      - "no tests ran" in the run's stdout (the explicit empty set);
      - a summary with NO measured outcome clause (no "N passed"
        and no "N failed" — the P294 discriminator);
      - a summary carrying an ERRORS count (the P295/M-1 arm: pytest
        exits 2 with ``10 passed, 1 error`` when some files collect
        while one fails collection — the measured denominator
        silently shrank; the count over a partial set undercounts by
        construction, so the gate refuses rather than green-light a
        number the family did not produce).
    The arm is scoped to the SUMMARY line, never the whole stdout —
    the P294 repair's own lesson (the collected PATHS carry the
    substring 'error': tests/core/test_error_envelope_unification_
    p209.py; a clean run over that family is green).
    """
    m = re.search(r"(\d+) warnings?", summary)
    if re.search(r"\b\d+ errors?\b", summary):
        print(
            "RATCHET FAIL — the family set summary carries an errors "
            "count (a partial collection — part of the family never "
            "ran); refusing to measure a partial set"
        )
        raise SystemExit(1)
    if not m:
        # a run with NO summary line measured nothing (the empty-set
        # shape) — never a green gate. P294 (the zero-count repair):
        # the branch was never exercisable before the whitenoise
        # closure (the family never measured 0), and its old
        # `"error" in stdout.lower()` heuristic false-positives on the
        # collected PATHS themselves (tests/core/test_error_envelope_
        # unification_p209.py carries the substring) — a clean
        # zero-warning run answered "collection error". The honest
        # discriminator: a run that MEASURED tests (a "N passed/failed"
        # clause in the summary) counted a legitimate 0; only a run
        # with no measured outcome refuses.
        measured = re.search(r"\d+ passed", summary) or re.search(
            r"\d+ failed", summary
        )
        if "no tests ran" in stdout or not measured:
            print(
                "RATCHET FAIL — the family set produced no measurable "
                "summary (collection error?); refusing to count 0"
            )
            raise SystemExit(1)
        return 0
    return int(m.group(1))


def run_family() -> tuple[int, str]:
    """Run pytest over the family set; return (warning_count, summary)."""
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-W",
        GC_NOISE_FILTER,
        *FAMILY_SCOPE,
        "-q",
        "--no-header",
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=REPO / "apps" / "backend",
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        print(
            "RATCHET FAIL — pytest is not launchable by this interpreter "
            f"({sys.executable}); install the dev extras (pip install -e '.[dev]')"
        )
        raise SystemExit(1) from exc
    if proc.returncode not in (0, 1, 2, 3, 4, 5):
        # the usage/collection/execution exits all carry a summary; the
        # interpreter-level crashes do not
        print(
            f"RATCHET FAIL — pytest itself crashed (rc={proc.returncode}); "
            "the gate refuses to measure a broken run"
        )
        if proc.stderr.strip():
            print(f"stderr:\n{proc.stderr.strip()[:2000]}")
        raise SystemExit(1)
    summary = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""
    # P295/M-1: the classifier (with the errors arm) lives in its own
    # pinnable function — this call site is behavior-identical to the
    # pre-extraction inline shape plus the partial-collection refusal
    count = summary_warning_count(summary=summary, stdout=proc.stdout)
    # test failures in the family set are NOT this gate's subject, but a
    # failing run's count is still real (warnings emit before failures);
    # report the failures for the caller's attention
    failed = re.search(r"(\d+) failed", summary)
    if failed:
        print(
            f"NOTE — the family set carries {failed.group(1)} failing rows; "
            "the warning count still measured (fix the failures separately)"
        )
    return count, summary


def read_baseline() -> int:
    try:
        return int(BASELINE_FILE.read_text().strip())
    except (OSError, ValueError) as exc:
        print(
            f"RATCHET FAIL — the pin file {BASELINE_FILE} is unreadable "
            f"({exc}); re-pin it with --update-baseline after verifying the tree"
        )
        raise SystemExit(1) from exc


def main() -> int:
    parser = argparse.ArgumentParser(
        description="the third-party warnings shrink-only ratchet"
    )
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="re-pin at the CURRENT count (shrink commits only; never upward)",
    )
    args = parser.parse_args()

    count, summary = run_family()
    print(f"family summary: {summary}")

    if args.update_baseline:
        old = read_baseline() if BASELINE_FILE.exists() else None
        if old is not None and count > old:
            print(
                f"RATCHET REFUSES — the new count {count} is ABOVE the pin "
                f"{old}; the baseline may only move DOWN (--update-baseline "
                "is for shrink commits, not regressions)"
            )
            return 1
        BASELINE_FILE.write_text(f"{count}\n")
        print(f"warnings baseline re-pinned: {old} -> {count}")
        return 0

    if not BASELINE_FILE.exists():
        print(
            f"RATCHET FAIL — no baseline pinned at {BASELINE_FILE}; "
            "run with --update-baseline once"
        )
        return 1
    baseline = read_baseline()

    if count > baseline:
        print(
            f"RATCHET FAIL (warnings) — {count} warnings > the pinned "
            f"{baseline} (+{count - baseline})"
        )
        print(
            "\nThe count may never grow. Fix the new warnings (the aware-clock "
            "and third-party families), or (for an honest shrink) re-pin with "
            "--update-baseline AFTER fixing a slice."
        )
        return 1

    print(
        f"RATCHET OK (warnings) — {count}/{baseline} warnings "
        f"(the shrink headroom: {baseline - count}); the count may never grow"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
