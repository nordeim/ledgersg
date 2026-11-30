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
  - exit 1 above baseline, printing the delta and the NEW files' names
    (a gate that cannot fail is not a gate).

`--update-baseline` rewrites the pin — for the honest shrink commits
ONLY (the sprint that fixes a slice re-pins at the lower count; the
count may never move up). The pin lives in scripts/.mypy_baseline.

Usage (the repo-root convention):
  make -C apps/backend lint-mypy            # the gate
  python3 scripts/mypy_ratchet.py --update-baseline   # after a shrink
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASELINE_FILE = Path(__file__).resolve().parent / ".mypy_baseline"
# The scoped tree: the production sources only (the two-tree convention).
SCOPE = ["apps", "common", "config"]
MYPY_EXCLUDE = "/tests/"


def run_mypy() -> tuple[int, list[str]]:
    """Run mypy on the scoped tree; return (error_count, error_lines)."""
    cmd = [
        str(REPO / "apps" / "backend" / ".venv" / "bin" / "mypy"),
        *SCOPE,
        f"--exclude={MYPY_EXCLUDE}",
    ]
    proc = subprocess.run(
        cmd,
        cwd=REPO / "apps" / "backend",
        capture_output=True,
        text=True,
    )
    lines = [ln for ln in proc.stdout.splitlines() if " error: " in ln]
    return len(lines), lines


def read_baseline() -> int:
    return int(BASELINE_FILE.read_text().strip())


def write_baseline(count: int) -> None:
    BASELINE_FILE.write_text(f"{count}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="the mypy shrink-only ratchet")
    parser.add_argument(
        "--update-baseline",
        action="store_true",
        help="re-pin at the CURRENT count (shrink commits only; never upward)",
    )
    args = parser.parse_args()

    count, lines = run_mypy()

    if args.update_baseline:
        old = read_baseline() if BASELINE_FILE.exists() else None
        if old is not None and count > old:
            print(
                f"RATCHET REFUSES — the new count {count} is ABOVE the pin {old}; "
                "the baseline may only move DOWN (--update-baseline is for shrink "
                "commits, not regressions)"
            )
            return 1
        write_baseline(count)
        print(f"baseline re-pinned: {old} -> {count}")
        return 0

    if not BASELINE_FILE.exists():
        print("RATCHET FAIL — no baseline pinned; run with --update-baseline once")
        return 1
    baseline = read_baseline()

    if count > baseline:
        delta = count - baseline
        new_files = sorted({ln.split(":")[0] for ln in lines})
        print(f"RATCHET FAIL — {count} errors > the pinned {baseline} (+{delta})")
        print(f"the tree's {len(new_files)} files with findings (look for NEW files):")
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
        f"RATCHET OK — {count}/{baseline} errors (the shrink headroom: "
        f"{baseline - count}); the count may never grow"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
