#!/usr/bin/env python3
"""P197 — the version-pin sweep (schema rung v1.2.55 -> v1.2.56).

The in-step re-aim convention (P193/P194/P195): every CURRENT-rung pin
in the backend test family moves to the new rung the moment the schema
header does; historical mentions (the rung-attribution comments, the
P194 ladder module's own docstring, the P195 module's docstring) stay
at the version they name.

This wave's rung: core.email_outbox (the generic email-outbox table,
the standing register's own dispatcher row, executed with the
verified-email gates wave — the census 41/137/35 -> 42/141/36).

Run from the repo root:  python3 scripts/bump_version_pins_p197.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P197_COMMENT = (
    "# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox "
    "rung, the standing register's dispatcher row)."
)
P195_LINE = (
    "# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset "
    "conjunct rung, report 2's H-06)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.55"', '"Version:    1.2.56"'),
    ('header.group(1) == "1.2.55"', 'header.group(1) == "1.2.56"'),
    ('"v1.2.55 (2026-12-12)"', '"v1.2.56 (2026-12-12)"'),
    (
        '"v1.2.55" in changelog_head, "the changelog\'s newest row must be v1.2.55"',
        '"v1.2.56" in changelog_head, "the changelog\'s newest row must be v1.2.56"',
    ),
    ('assert "1.2.55" in header', 'assert "1.2.56" in header'),
    ("moves to v1.2.55", "moves to v1.2.56"),
    ("(v1.2.55)", "(v1.2.56)"),
    ("must be v1.2.55", "must be v1.2.56"),
    ("is v1.2.55", "is v1.2.56"),
)


def main() -> int:
    files_touched = 0
    edits_total = 0
    for path in sorted(TESTS.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        original = text
        edits = 0
        for needle, replacement in REPLACEMENTS:
            if needle in text:
                edits += text.count(needle)
                text = text.replace(needle, replacement)
        # append the P197 ladder line after every P195 in-step comment
        # (P196 added no rung — the ladder skips a beat, the census
        # comment in the P196 modules names v1.2.55 historically)
        if P195_LINE in text and P197_COMMENT not in text:
            count = text.count(P195_LINE)
            text = text.replace(P195_LINE, P195_LINE + "\n" + P197_COMMENT)
            edits += count
        if text != original:
            path.write_text(text, encoding="utf-8")
            files_touched += 1
            edits_total += edits
            print(f"  re-aimed: {path.relative_to(REPO)} ({edits} pins)")
    print(f"\nfiles touched: {files_touched}, pins re-aimed: {edits_total}")

    # the residue report: any 1.2.55 left in the tests tree?
    residue = [
        (str(p.relative_to(REPO)), line)
        for p in sorted(TESTS.rglob("*.py"))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"1\.2\.55", line)
    ]
    if residue:
        print(f"\nresidual 1.2.55 mentions ({len(residue)}) — expect the HISTORICAL ones only:")
        for name, line in residue:
            print(f"  {name}: {line.strip()[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
