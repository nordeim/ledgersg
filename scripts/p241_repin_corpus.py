#!/usr/bin/env python3
"""P241 — the census + version re-pin: 44/147/39 -> 45/150/40 and
v1.2.79 -> v1.2.80.

The P186 convention (the in-step re-pin the whole corpus-pin family
rides — scripts/p186_repin_census.py, last exercised by P240): the
sole-filer break-glass record rung is the register's third census
move, so every test file pinning the domain census (objects /
policies / covered tables) and every header/banner pin re-pins
in-step. The pins live as literal assert rows; this script rewrites
the LIVE pin tokens ONLY, adding the P241 in-step annotation above
each moved row (never rewriting history — the historical arrow rows
keep their numbers).

The measured moves (the live DB at the v1.2.80 rung):
- objects  44 -> 45  (core.filing_break_glass)
- policies 147 -> 150 (three §17b policies, NO delete)
- covered   39 -> 40  (trg_audit_filing_break_glass)
- header/banner v1.2.79 -> v1.2.80

Usage (the repo-root convention):
    python3 scripts/p241_repin_corpus.py          # apply
    python3 scripts/p241_repin_corpus.py --check  # verify
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND = REPO / "apps" / "backend" / "tests"

# (pattern, replacement) — the LIVE pin rows only; the in-step
# comment rides above each moved assert.
PIN_MOVES: list[tuple[str, str]] = [
    # the objects census (both variable shapes)
    (r"assert objects == 44\b", "assert objects == 45"),
    (r"assert tables \+ views == 44\b", "assert tables + views == 45"),
    # the policies census
    (r"assert policies == 147\b", "assert policies == 150"),
    (r"(fetchone\(\)\[0\]) == 147\b", r"\1 == 150"),
    # the covered-tables census (both variable shapes)
    (r"assert covered == 39\b", "assert covered == 40"),
    (r"assert triggers == 39\b", "assert triggers == 40"),
    # the header regex-group pin
    (r'header\.group\(1\) == "1\.2\.79"', 'header.group(1) == "1.2.80"'),
    # the header substring pin (the assert / assertIn forms)
    (r'"Version:    1\.2\.79"', '"Version:    1.2.80"'),
    # the END banner agreement pin
    (
        r'"LedgerSG v1\.2\.79 — PostgreSQL 16 Database Initialization"',
        '"LedgerSG v1.2.80 — PostgreSQL 16 Database Initialization"',
    ),
]

IN_STEP = (
    "# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer\n"
    "# break-glass rung — core.filing_break_glass + its THREE §17b\n"
    "# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).\n"
)


def repin(text: str) -> tuple[str, int]:
    """Re-pin ONE file's live tokens; the historical arrow rows (the
    ``->`` in-step comments) never move."""
    hits = 0
    for pattern, replacement in PIN_MOVES:
        matches = list(re.finditer(pattern, text))
        for m in reversed(matches):
            # the line's own context: skip historical comment rows
            line_start = text.rfind("\n", 0, m.start()) + 1
            line = text[line_start : text.find("\n", m.end())]
            if "-> 45/150/40" in line:
                continue
            new = m.expand(replacement)
            text = text[: m.start()] + new + text[m.end() :]
            # the in-step annotation above the assert's line (once per
            # assert block — the P186 convention)
            if "P241 in-step" not in text[max(0, line_start - 220) : line_start]:
                text = text[:line_start] + IN_STEP + text[line_start:]
            hits += 1
    return text, hits


def main() -> None:
    check = "--check" in sys.argv
    total = 0
    for path in sorted(BACKEND.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        new, hits = repin(text)
        if hits and new != text:
            if not check:
                path.write_text(new, encoding="utf-8")
            rel = path.relative_to(REPO)
            print(f"[p241_repin] {rel}: {hits} pin(s) moved")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p241_repin] {mode} {total} live pin(s) to 45/150/40 + v1.2.80")


if __name__ == "__main__":
    main()
