#!/usr/bin/env python3
"""P183 — the version-pin family re-pin: v1.2.48 -> v1.2.49.

The P158/P160/P174/P178/P182 convention (the in-step re-pin the whole
version-pin family rides): every test file pinning the schema version
re-pins in-step with the schema's own header bump. The pins live as
literal strings ("Version:    1.2.48" / "1.2.48" / "v1.2.48
(2026-12-11)") inside comments + assertions; this script rewrites the
version tokens ONLY (the dates and the comments' historical references
are preserved -- the OLD rung's historical comment lines stay, only
the LIVE pin rows move).

The P182 live lesson is carried forward: a suite's OWN rung locator (an
assert pinning its own rung's changelog row / its own-rung column
comment) keeps its own rung version -- the s.split/s.find skip rule +
the hand-revert audit after the run.

Usage (the repo-root convention):
    python3 scripts/p183_repin_version_family.py          # apply
    python3 scripts/p183_repin_version_family.py --check  # verify
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND = REPO / "apps" / "backend"

OLD = "1.2.48"
NEW = "1.2.49"
OLD_DATE = "v1.2.48 (2026-12-11)"
NEW_DATE = "v1.2.49 (2026-12-11)"


def repin(text: str) -> tuple[str, int]:
    """Re-pin ONE file's live version tokens.

    The rules (the P158/P160/P174/P182 in-step convention):
    - the live pin lines (assertions + the in-step comment lines)
      move from OLD to NEW;
    - the HISTORICAL annotation rows ("P158 in-step: v1.2.42 ->
      v1.2.48") are annotated in place: the historical row gains the
      P183 row above it (never rewriting history).
    - the rung-locator-skip rule (the P160 live lesson, added at
      P174): a suite's OWN s.split marker + its guard keep THEIR
      rung version -- skip the locator lines entirely (the live pin
      family moves; a suite's own locator never does).
    """
    count = 0
    out_lines: list[str] = []
    lines = text.splitlines(keepends=True)
    for line in lines:
        if OLD in line:
            # the historical annotation rows: the comment carries the
            # arrow form (v1.2.42 -> v1.2.48) -- annotate, don't rewrite
            if "-> " + OLD in line and "in-step" in line:
                out_lines.append(
                    "# P183 in-step: v1.2.48 -> v1.2.49 (the Box-13 "
                    "P&L-sourcing rung, ADDITIVE-ONLY: gst.\"return\"'s "
                    "two disclosed reconciliation columns).\n"
                )
                out_lines.append(line)
                count += 1
                continue
            # the rung-locator convention: a suite's OWN s.split marker
            # + its guard keep THEIR rung version
            if "s.split(" in line or "s.find(" in line:
                out_lines.append(line)
                continue
            # the changelog-row pins move to the new date
            if OLD_DATE in line:
                out_lines.append(line.replace(OLD_DATE, NEW_DATE))
                count += 1
                continue
            out_lines.append(line.replace(OLD, NEW))
            count += 1
            continue
        out_lines.append(line)
    return "".join(out_lines), count


def main() -> int:
    check = "--check" in sys.argv
    changed_any = False
    total = 0
    for path in sorted(BACKEND.rglob("*.py")):
        if ".venv" in path.parts or "__pycache__" in path.parts:
            continue
        if path.parent.name == "node_modules":
            continue
        text = path.read_text(encoding="utf-8")
        if OLD not in text:
            continue
        new_text, count = repin(text)
        if check:
            if new_text != text:
                print(f"WOULD RE-PIN {path.relative_to(REPO)} ({count} tokens)")
                changed_any = True
            continue
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            print(f"RE-PINNED {path.relative_to(REPO)} ({count} tokens)")
            total += count
            changed_any = True
    if check:
        if changed_any:
            print("CHECK FAILED — the pin family is stale")
            return 1
        print("CHECK OK — the pin family is in-step")
        return 0
    print(f"RE-PINNED {total} tokens")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
