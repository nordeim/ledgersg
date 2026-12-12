#!/usr/bin/env python3
"""P57/BE-M1 — the mypy ratchet: the register's standing precondition, closed.

The measured baseline (this sprint's audit, strict mode, the django + drf
plugins): 898 errors in 79 files on the PRODUCTION scope (apps common
config, /tests/ excluded — the repo's two-tree convention: the tests'
verification is the pytest suite itself). The full-strict count including
tests is 1894 (registered as INFO-P57-1 for the future scope
conversation).

The policy: the count may NEVER grow. This script runs mypy on the same
scoped tree, counts the errors, and:
  - exit 0 at <= baseline, printing the shrink headroom;
  - exit 1 above baseline, printing the delta and the files with
    findings (compare against the previous run's list — a gate that
    cannot fail is not a gate).

P58/BE-P58-C1: mypy is resolved via `sys.executable -m mypy`, NOT the
hardcoded apps/backend/.venv/bin/mypy path — the CI runner installs with
`pip install -e ".[dev]"` into the setup-python interpreter and has no
.venv, so the old path made the CI step crash with FileNotFoundError on
every push (the gate could never run where it was born to run).

P58/BE-P58-C2: mypy's exit code is CHECKED. A crashed mypy (returncode 2:
bad config, plugin failure) emits no ` error: ` lines on stdout — the
old code counted 0 and printed "RATCHET OK", a false green that would
pass forever while measuring nothing. Now a crash is a hard FAIL.

`--update-baseline` rewrites the pin — for the honest shrink commits
ONLY (the sprint that fixes a slice re-pins at the lower count; the
count may never move up). The pin lives in scripts/.mypy_baseline.

Usage (the repo-root convention):
  make -C apps/backend lint-mypy            # the gate
  python3 scripts/mypy_ratchet.py --update-baseline   # after a shrink
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASELINE_FILE = Path(__file__).resolve().parent / ".mypy_baseline"
# The scoped tree: the production sources only (the two-tree convention).
SCOPE = ["apps", "common", "config"]
MYPY_EXCLUDE = "/tests/"

# P199 — the tests-tree ratchet: the two-tree convention UPGRADED from
# "the tests' verification is the pytest suite itself" (the tree held
# OUTSIDE every gate; the debt grew 4045/275 [P183] -> 4647/325 [this
# tree] with nothing to stop it) to "PINNED, shrink-only" — the same
# doctrine as the product scope, its own pin, never upward. The first
# shrink slice (the P199 fixture-typed annotator, the conftest's own
# return types — never Any) landed in-step; the tail beyond the
# mechanical class stays in the forward register.
TESTS_BASELINE_FILE = Path(__file__).resolve().parent / ".mypy_tests_baseline"
TESTS_SCOPE = ["tests"]


def run_mypy(tests: bool = False) -> tuple[int, list[str]]:
    """Run mypy on the scoped tree; return (error_count, error_lines).

    P58/BE-P58-C1: `[sys.executable, "-m", "mypy"]` — the ratchet runs
    under a python that has mypy importable in BOTH the venv and the CI
    runner's setup-python interpreter (which installs with pip, no venv).
    P58/BE-P58-C2: a mypy crash (returncode 2) is a hard failure — it
    must never masquerade as "0 errors".
    """
    if tests:
        scope, exclude = TESTS_SCOPE, None
    else:
        scope, exclude = SCOPE, MYPY_EXCLUDE
    cmd = [
        sys.executable,
        "-m",
        "mypy",
        *scope,
    ]
    if exclude:
        cmd.append(f"--exclude={exclude}")
    try:
        proc = subprocess.run(
            cmd,
            cwd=REPO / "apps" / "backend",
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        print(
            "RATCHET FAIL — mypy is not launchable by this interpreter "
            f"({sys.executable}); install the dev extras (pip install -e '.[dev]')"
        )
        raise SystemExit(1) from exc
    if proc.returncode not in (0, 1):
        # 0 = clean, 1 = findings reported, anything else = mypy itself
        # failed (bad config, plugin crash). stdout carries no findings
        # in that mode — counting them would be a false green.
        print(
            f"RATCHET FAIL — mypy itself crashed (rc={proc.returncode}); "
            "the gate refuses to measure a broken run"
        )
        if proc.stderr.strip():
            print(f"mypy stderr:\n{proc.stderr.strip()[:2000]}")
        raise SystemExit(1)
    lines = [ln for ln in proc.stdout.splitlines() if " error: " in ln]
    if proc.returncode == 1 and not lines:
        # P61/BE-P61-C1: `python -m mypy` with NO mypy installed exits
        # rc=1 with "No module named mypy" on stderr and NOTHING on
        # stdout — the P58-C2 crash guard (rc not in (0,1)) does not
        # catch it, and 0 error lines <= the pin printed "RATCHET OK"
        # over a run that measured nothing (proven by execution on the
        # base tree with /usr/bin/python3). A REAL rc=1 from this
        # strict config ALWAYS carries at least one ` error: ` line
        # (the pin itself is 859 of them) — so a findings-free rc=1 is
        # the missing-module shape, a hard failure.
        print(
            "RATCHET FAIL — mypy reported rc=1 with ZERO findings: this is "
            f"the no-mypy shape, not a clean run ({sys.executable} cannot "
            "import mypy — install the dev extras: pip install -e '.[dev]')"
        )
        if proc.stderr.strip():
            print(f"stderr:\n{proc.stderr.strip()[:2000]}")
        raise SystemExit(1)
    return len(lines), lines


def read_baseline(pin: Path = BASELINE_FILE) -> int:
    """P58/BE-P58-L5: a corrupt/missing pin is a clean gate failure,
    not a ValueError traceback."""
    try:
        return int(pin.read_text().strip())
    except (OSError, ValueError) as exc:
        print(
            f"RATCHET FAIL — the pin file {pin} is unreadable "
            f"({exc}); re-pin it with --update-baseline after verifying the tree"
        )
        raise SystemExit(1) from exc


def write_baseline(count: int, pin: Path = BASELINE_FILE) -> None:
    pin.write_text(f"{count}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="the mypy shrink-only ratchet")
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="re-pin at the CURRENT count (shrink commits only; never upward)",
    )
    parser.add_argument(
        "--tests",
        action="store_true",
        help="the P199 tests-tree scope: pin .mypy_tests_baseline, never upward",
    )
    args = parser.parse_args()

    pin = TESTS_BASELINE_FILE if args.tests else BASELINE_FILE
    scope_name = "tests" if args.tests else "product"
    count, lines = run_mypy(tests=args.tests)

    if args.update_baseline:
        old = read_baseline(pin) if pin.exists() else None
        if old is not None and count > old:
            print(
                f"RATCHET REFUSES — the new {scope_name} count {count} is ABOVE "
                f"the pin {old}; the baseline may only move DOWN "
                "(--update-baseline is for shrink commits, not regressions)"
            )
            return 1
        write_baseline(count, pin)
        print(f"{scope_name} baseline re-pinned: {old} -> {count}")
        return 0

    if not pin.exists():
        print(
            f"RATCHET FAIL — no {scope_name} baseline pinned at {pin}; "
            "run with --update-baseline once"
        )
        return 1
    baseline = read_baseline(pin)

    if count > baseline:
        delta = count - baseline
        new_files = sorted({ln.split(":")[0] for ln in lines})
        print(
            f"RATCHET FAIL ({scope_name}) — {count} errors > the pinned "
            f"{baseline} (+{delta})"
        )
        print(
            f"the tree's {len(new_files)} files with findings "
            "(compare against the previous run — the NEW ones are yours):"
        )
        shown = new_files if len(new_files) <= 100 else new_files[:100]
        for f in shown:
            print(f"  {f}")
        if len(new_files) > 100:
            print(f"  ... and {len(new_files) - 100} more files")
        print(
            "\nThe count may never grow. Fix the regressions, or (for an honest "
            "shrink) re-pin with --update-baseline AFTER fixing a slice."
        )
        return 1

    print(
        f"RATCHET OK ({scope_name}) — {count}/{baseline} errors "
        f"(the shrink headroom: {baseline - count}); the count may never grow"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
