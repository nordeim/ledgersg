#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P200 header)
"""P204 — the version-pin sweep (schema rung v1.2.60 -> v1.2.61).

The in-step re-aim convention (P193/P194/P195/P197/P198/P201/P203):
every CURRENT-rung pin in the backend test family moves to the new
rung the moment the schema header does; historical mentions (the rung-
attribution comments, the older modules' own docstrings) stay at the
version they name.

This wave's rung: the regime-evidence columns
(gst.threshold_snapshot's five ADD COLUMN ONLY columns — the P182
evidence-table pattern extended to the P203 class monitors; the
census HOLDS at 42/141).

Run from the repo root:  python3 scripts/bump_version_pins_p204.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P204_COMMENT = (
    "# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — "
    "ADD COLUMN ONLY x5)."
)
P203_LINE = (
    "# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — "
    "ADD COLUMN ONLY x2)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.60"', '"Version:    1.2.61"'),
    ('header.group(1) == "1.2.60"', 'header.group(1) == "1.2.61"'),
    ('"v1.2.60 (2026-12-13)"', '"v1.2.61 (2026-12-13)"'),
    (
        '"v1.2.60" in changelog_head, "the changelog\'s newest row must be v1.2.60"',
        '"v1.2.61" in changelog_head, "the changelog\'s newest row must be v1.2.61"',
    ),
    ('assert "1.2.60" in header', 'assert "1.2.61" in header'),
    ("moves to v1.2.60", "moves to v1.2.61"),
    ("(v1.2.60)", "(v1.2.61)"),
    ("must be v1.2.60", "must be v1.2.61"),
    ("is v1.2.60", "is v1.2.61"),
    ("== '1.2.60'", "== '1.2.61'"),
    ('== "1.2.60"', '== "1.2.61"'),
    ('"Version:    v1.2.60"', '"Version:    v1.2.61"'),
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
        # append the P204 ladder line after every P203 in-step comment
        if P203_LINE in text and P204_COMMENT not in text:
            count = text.count(P203_LINE)
            text = text.replace(P203_LINE, P203_LINE + "\n" + P204_COMMENT)
            edits += count
        if text != original:
            path.write_text(text, encoding="utf-8")
            files_touched += 1
            edits_total += edits
            print(f"  re-aimed: {path.relative_to(REPO)} ({edits} pins)")
    print(f"\nfiles touched: {files_touched}, pins re-aimed: {edits_total}")

    # the residue report: any 1.2.60 left in the tests tree?
    residue = [
        (str(p.relative_to(REPO)), line)
        for p in sorted(TESTS.rglob("*.py"))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"1\.2\.60", line)
    ]
    if residue:
        print(f"\nresidual 1.2.60 mentions ({len(residue)}) — expect the HISTORICAL ones only:")
        for name, line in residue:
            print(f"  {name}: {line.strip()[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
