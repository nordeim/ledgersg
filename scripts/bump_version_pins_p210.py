#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P210 headers)
"""P210 — the version-pin sweep (schema rung v1.2.63 -> v1.2.64).

The in-step re-aim convention (P193..P209): every CURRENT-rung pin in
the backend test family moves to the new rung the moment the schema
header does; historical mentions (the rung-attribution comments, the
older modules' own docstrings) stay at the version they name.

This wave's rung: the global-role seed idempotence (the §14a guarded
INSERTs — the external API authorization audit's finding 4; the census
HOLDS at 42/141).

Run from the repo root:  python3 scripts/bump_version_pins_p210.py
"""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P210_COMMENT = (
    "# P210 in-step: v1.2.63 -> v1.2.64 (the global-role seed-idempotence "
    "rung — the guarded seed INSERTs)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.63"', '"Version:    1.2.64"'),
    ('header.group(1) == "1.2.63"', 'header.group(1) == "1.2.64"'),
    ('"v1.2.63 (2026-12-14)"', '"v1.2.64 (2026-12-14)"'),
    (
        '"v1.2.63" in changelog_head, "the changelog\'s newest row must be v1.2.63"',
        '"v1.2.64" in changelog_head, "the changelog\'s newest row must be v1.2.64"',
    ),
    ('assert "1.2.63" in header', 'assert "1.2.64" in header'),
    ("moves to v1.2.63", "moves to v1.2.64"),
    ("(v1.2.63)", "(v1.2.64)"),
    ("must be v1.2.63", "must be v1.2.64"),
    ("is v1.2.63", "is v1.2.64"),
    ("== '1.2.63'", "== '1.2.64'"),
    ("== \"1.2.63\"", "== \"1.2.64\""),
    ("schema v1.2.63", "schema v1.2.64"),
    ("version v1.2.63", "version v1.2.64"),
)

def main() -> None:
    changed = 0
    for py in sorted(TESTS.rglob("*.py")):
        src = py.read_text()
        orig = src
        for old, new in REPLACEMENTS:
            src = src.replace(old, new)
        if src != orig:
            py.write_text(src)
            changed += 1
            print(f"  swept {py.relative_to(REPO)}")
    print(f"\nswept {changed} files")


if __name__ == "__main__":
    main()
