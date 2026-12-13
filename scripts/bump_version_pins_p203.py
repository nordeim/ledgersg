#!/usr/bin/env python3
"""P203 — the version-pin sweep (schema rung v1.2.59 -> v1.2.60).

The in-step re-aim convention (P193/P194/P195/P197/P198/P201): every
CURRENT-rung pin in the backend test family moves to the new rung the
moment the schema header does; historical mentions (the rung-
attribution comments, the older modules' own docstrings) stay at the
version they name.

This wave's rung: the RC/OVR regime vocabularies
(core.organisation.gst_registration_regime + invoicing.document.supply_class
— ADD COLUMN ONLY x2, the ADR-P202 execution contract; the census
HOLDS at 42/141).

Run from the repo root:  python3 scripts/bump_version_pins_p203.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P203_COMMENT = (
    "# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — "
    "ADD COLUMN ONLY x2)."
)
P202_LINE = (
    "# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window "
    "rung — ADD COLUMN ONLY)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.59"', '"Version:    1.2.60"'),
    ('header.group(1) == "1.2.59"', 'header.group(1) == "1.2.60"'),
    ('"v1.2.59 (2026-12-13)"', '"v1.2.60 (2026-12-13)"'),
    (
        '"v1.2.59" in changelog_head, "the changelog\'s newest row must be v1.2.59"',
        '"v1.2.60" in changelog_head, "the changelog\'s newest row must be v1.2.60"',
    ),
    ('assert "1.2.59" in header', 'assert "1.2.60" in header'),
    ("moves to v1.2.59", "moves to v1.2.60"),
    ("(v1.2.59)", "(v1.2.60)"),
    ("must be v1.2.59", "must be v1.2.60"),
    ("is v1.2.59", "is v1.2.60"),
    ("== '1.2.59'", "== '1.2.60'"),
    ("== \"1.2.59\"", "== \"1.2.60\""),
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
        # append the P202 ladder line after every P201 in-step comment
        if P202_LINE in text and P203_COMMENT not in text:
            count = text.count(P202_LINE)
            text = text.replace(P202_LINE, P202_LINE + "\n" + P203_COMMENT)
            edits += count
        if text != original:
            path.write_text(text, encoding="utf-8")
            files_touched += 1
            edits_total += edits
            print(f"  re-aimed: {path.relative_to(REPO)} ({edits} pins)")
    print(f"\nfiles touched: {files_touched}, pins re-aimed: {edits_total}")

    # the residue report: any 1.2.58 left in the tests tree?
    residue = [
        (str(p.relative_to(REPO)), line)
        for p in sorted(TESTS.rglob("*.py"))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"1\.2\.59", line)
    ]
    if residue:
        print(f"\nresidual 1.2.59 mentions ({len(residue)}) — expect the HISTORICAL ones only:")
        for name, line in residue:
            print(f"  {name}: {line.strip()[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
