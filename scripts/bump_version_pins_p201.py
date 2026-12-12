#!/usr/bin/env python3
"""P201 — the version-pin sweep (schema rung v1.2.57 -> v1.2.58).

The in-step re-aim convention (P193/P194/P195/P197/P198): every
CURRENT-rung pin in the backend test family moves to the new rung the
moment the schema header does; historical mentions (the rung-
attribution comments, the older modules' own docstrings) stay at the
version they name.

This wave's rung: the F5↔FILED-F8 cross-type overlap guard (audits
2026-12-12_6 LSG-M-02 / _3 N-5 — the sibling predicate of
gst.enforce_gst_period_overlap extends across types; TRIGGER-BODY-ONLY
— the census HOLDS at 42/141).

Run from the repo root:  python3 scripts/bump_version_pins_p201.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P201_COMMENT = (
    "# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type "
    "overlap rung — TRIGGER-BODY-ONLY)."
)
P198_LINE = (
    "# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder "
    "rung — ADD COLUMN ONLY)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.57"', '"Version:    1.2.58"'),
    ('header.group(1) == "1.2.57"', 'header.group(1) == "1.2.58"'),
    ('"v1.2.57 (2026-12-12)"', '"v1.2.58 (2026-12-13)"'),
    (
        '"v1.2.57" in changelog_head, "the changelog\'s newest row must be v1.2.57"',
        '"v1.2.58" in changelog_head, "the changelog\'s newest row must be v1.2.58"',
    ),
    ('assert "1.2.57" in header', 'assert "1.2.58" in header'),
    ("moves to v1.2.57", "moves to v1.2.58"),
    ("(v1.2.57)", "(v1.2.58)"),
    ("must be v1.2.57", "must be v1.2.58"),
    ("is v1.2.57", "is v1.2.58"),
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
        # append the P201 ladder line after every P198 in-step comment
        if P198_LINE in text and P201_COMMENT not in text:
            count = text.count(P198_LINE)
            text = text.replace(P198_LINE, P198_LINE + "\n" + P201_COMMENT)
            edits += count
        if text != original:
            path.write_text(text, encoding="utf-8")
            files_touched += 1
            edits_total += edits
            print(f"  re-aimed: {path.relative_to(REPO)} ({edits} pins)")
    print(f"\nfiles touched: {files_touched}, pins re-aimed: {edits_total}")

    # the residue report: any 1.2.57 left in the tests tree?
    residue = [
        (str(p.relative_to(REPO)), line)
        for p in sorted(TESTS.rglob("*.py"))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"1\.2\.57", line)
    ]
    if residue:
        print(f"\nresidual 1.2.57 mentions ({len(residue)}) — expect the HISTORICAL ones only:")
        for name, line in residue:
            print(f"  {name}: {line.strip()[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
