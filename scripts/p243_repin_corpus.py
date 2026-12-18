#!/usr/bin/env python3
"""P243 — the version re-pin: v1.2.81 -> v1.2.82 (the census HOLDS at
45/150 — the five-report rung adds NEITHER a table NOR a policy: two
columns, one partial unique index, one function-body re-create, one
deferred constraint trigger; the second census-HOLD rung).

The P186 convention (the in-step re-pin the whole corpus-pin family
rides — scripts/p242_repin_corpus.py, last exercised by P242): every
LIVE version pin in the tests tree re-pins in-step. The pins live as
literal assert rows; this script rewrites the LIVE pin tokens ONLY,
adding the P243 in-step annotation above each moved row (never
rewriting history — the historical arrow rows keep their numbers).

The measured moves (the schema file at the v1.2.82 rider):
- header/banner v1.2.81 -> v1.2.82 (top banner + END banner)
- the doc-truth corpus family's newest-version pins (p216/p207/p107)
- the census pins HOLD (45/150 — nothing moves there)

Usage (the repo-root convention):
    python3 scripts/p243_repin_corpus.py          # apply
    python3 scripts/p243_repin_corpus.py --check  # verify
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
    # the header regex-group pin
    (r'header\.group\(1\) == "1\.2\.81"', 'header.group(1) == "1.2.82"'),
    # the top-banner substring pin (the assert / assertIn forms)
    (r'"Version:    1\.2\.81"', '"Version:    1.2.82"'),
    # the END banner agreement pin (the P243 wording pair — the
    # 16/16+ banner unification rides the same re-pin)
    (
        r'"LedgerSG v1\.2\.81 — PostgreSQL 16 Database Initialization"',
        '"LedgerSG v1.2.82 — PostgreSQL 16+ Database Initialization"',
    ),
    # the doc-truth corpus family (p216's assertIn rows)
    (r'assertIn\("v1\.2\.81"', 'assertIn("v1.2.82"'),
    # the newest-head assertion rows (p207/p107 shapes)
    (r'assert "v1\.2\.81" in', 'assert "v1.2.82" in'),
]

IN_STEP = (
    "# P243 in-step: the v1.2.82 five-report rung re-pin "
    "(the census HOLDS 45/150).\n"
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
            if "-> v1.2.82" in line or "-> 1.2.82" in line:
                continue
            new = m.expand(replacement)
            text = text[: m.start()] + new + text[m.end() :]
            # the in-step annotation above the assert's line (once per
            # assert block — the P186 convention)
            if "P243 in-step" not in text[max(0, line_start - 220): line_start]:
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
            print(f"[p243_repin] {rel}: {hits} pin(s) moved")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p243_repin] {mode} {total} live pin(s) to v1.2.82 "
          "(the census holds at 45/150)")


if __name__ == "__main__":
    main()
