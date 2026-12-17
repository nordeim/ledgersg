#!/usr/bin/env python3
"""P240 — the census + version re-pin: 43/144/38 -> 44/147/39 and
v1.2.78 -> v1.2.79.

The P186 convention (the in-step re-pin the whole corpus-pin family
rides — scripts/p186_repin_census.py, last exercised by P239): the
claim-then-verify lifecycle rung is the register's second census
move, so every test file pinning the domain census (objects /
policies / covered tables) and every header/banner pin re-pins
in-step. The pins live as literal assert rows; this script rewrites
the LIVE pin tokens ONLY, adding the P240 in-step annotation above
each moved row (never rewriting history — the historical arrow rows
keep their numbers).

The measured moves (the live DB at the v1.2.79 rung):
- objects  43 -> 44  (core.uen_claim)
- policies 144 -> 147 (three §17b policies, NO delete)
- covered   38 -> 39  (trg_audit_uen_claim)
- header/banner v1.2.78 -> v1.2.79

Usage (the repo-root convention):
    python3 scripts/p240_repin_corpus.py          # apply
    python3 scripts/p240_repin_corpus.py --check  # verify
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
    (r"assert objects == 43\b", "assert objects == 44"),
    (r"assert tables \+ views == 43\b", "assert tables + views == 44"),
    # the policies census
    (r"assert policies == 144\b", "assert policies == 147"),
    (r"(fetchone\(\)\[0\]) == 144\b", r"\1 == 147"),
    # the covered-tables census (both variable shapes)
    (r"assert covered == 38\b", "assert covered == 39"),
    (r"assert triggers == 38\b", "assert triggers == 39"),
    # the header regex-group pin
    (r'header\.group\(1\) == "1\.2\.78"', 'header.group(1) == "1.2.79"'),
    # the header substring pin (the assert / assertIn forms)
    (r'"Version:    1\.2\.78"', '"Version:    1.2.79"'),
    # the END banner agreement pin
    (
        r'"LedgerSG v1\.2\.78 — PostgreSQL 16 Database Initialization"',
        '"LedgerSG v1.2.79 — PostgreSQL 16 Database Initialization"',
    ),
]

IN_STEP = (
    "# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify\n"
    "# lifecycle rung — core.uen_claim + its THREE §17b policies +\n"
    "# its trg_audit trigger; header v1.2.78 -> v1.2.79).\n"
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
            if "-> 44/147/39" in line:
                continue
            new = m.expand(replacement)
            text = text[: m.start()] + new + text[m.end() :]
            # the in-step annotation above the assert's line (once per
            # assert block — the P186 convention)
            if "P240 in-step" not in text[max(0, line_start - 220) : line_start]:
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
            print(f"[p240_repin] {rel}: {hits} pin(s) moved")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p240_repin] {mode} {total} live pin(s) to 44/147/39 + v1.2.79")


if __name__ == "__main__":
    main()
