#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P210 headers)
"""P235 — the version-pin sweep (schema rung v1.2.75 -> v1.2.76).

The in-step re-aim convention (P193..P234): every CURRENT-rung pin in
the backend test family moves to the new rung the moment the schema
header does; historical mentions (the rung-attribution comments, the
older modules' own docstrings, the P233 rung section's own body
comments) stay at the version they name.

This wave's rung: the EXPIRED tombstone's DB-level terminality (the
immutability trigger's DELETE arm widened + the new UPDATE arm — the
§11e/P235-rung/apply-script triple in step; the census HOLDS at
42/141).

Run from the repo root:  python3 scripts/bump_version_pins_p235.py
"""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

# (needle, replacement) — the CURRENT-rung pins only (assertion
# shapes; the attribution comments keep their era)
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.75"', '"Version:    1.2.76"'),
    ('header.group(1) == "1.2.75"', 'header.group(1) == "1.2.76"'),
    ('assert "1.2.75" in header', 'assert "1.2.76" in header'),
    ('"v1.2.75" in changelog_head', '"v1.2.76" in changelog_head'),
    ('must be v1.2.75', 'must be v1.2.76'),
    ('is v1.2.75', 'is v1.2.76'),
    ('moves to v1.2.75', 'moves to v1.2.76'),
    ('== "1.2.75"', '== "1.2.76"'),
    ("== '1.2.75'", "== '1.2.76'"),
    ('schema v1.2.75', 'schema v1.2.76'),
    ('version v1.2.75', 'version v1.2.76'),
    ('the schema header moves to v1.2.75', 'the schema header moves to v1.2.76'),
    ('"the schema header must read v1.2.75"', '"the schema header must read v1.2.76"'),
    ("'the schema header must read v1.2.75'", "'the schema header must read v1.2.76'"),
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
