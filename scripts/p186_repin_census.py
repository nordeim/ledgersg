#!/usr/bin/env python3
"""P186 — the census re-pin: 39/129/34 -> 40/133/35.

The P139 convention (the in-step re-pin the whole census-pin family
rides): every test file pinning the domain census re-pins in-step
with the schema's own first-new-table-since-P139 rung. The pins live
as literal rows (``== 39`` / ``== 129`` / ``== 34`` + their census
comment lines); this script rewrites the census tokens ONLY, adding
the P186 in-step annotation above each moved row (never rewriting
history).

The rung-locator-skip rule is carried forward: a suite's OWN
historical annotation rows ("P139 in-step: the webauthn rung moved
the census (37/123/32 -> 39/129/34 ...)") keep their historical
numbers — the script only moves the LIVE pin rows (the assert
comparisons + their own trailing census words).

Usage (the repo-root convention):
    python3 scripts/p186_repin_census.py          # apply
    python3 scripts/p186_repin_census.py --check  # verify
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND = REPO / "apps" / "backend"

OLD = {"objects": 39, "policies": 129, "covered": 34}
NEW = {"objects": 40, "policies": 133, "covered": 35}


def repin(text: str, path: Path) -> tuple[str, int]:
    """Re-pin ONE file's live census tokens.

    The rules:
    - a LIVE pin row (``== 39`` / ``== 129`` / ``== 34`` in an assert,
      or the census words in the assert's own message like
      "the P139 webauthn rung's census (39 objects)") moves to the new
      number, with a ``# P186 in-step:`` annotation line above it;
    - a HISTORICAL row (``37/123/32 -> 39/129/34`` — the arrow form in
      a comment) keeps its numbers (never rewriting history).
    """
    count = 0
    out: list[str] = []
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        # the historical arrow rows never move
        if "-> 39/129/34" in line or "37/123/32" in line:
            out.append(line)
            continue
        moved = False
        # == 39 (the objects pin)
        if re.search(r"== 39\b", line) and "objects" not in line.split("#")[0][:0]:
            if re.search(r"== 39\b", line):
                out.append(
                    "# P186 in-step: 39/129/34 -> 40/133/35 (the P186 "
                    "outbox rung — gst.reminder_delivery + its four "
                    "policies + its P133-class trigger).\n"
                )
                out.append(re.sub(r"== 39\b", "== 40", line))
                count += 1
                moved = True
        if not moved and re.search(r"== 129\b", line):
            out.append(re.sub(r"== 129\b", "== 133", line))
            count += 1
            moved = True
        if not moved and re.search(r"== 34\b", line):
            out.append(re.sub(r"== 34\b", "== 35", line))
            count += 1
            moved = True
        if not moved and "the census 39/129/34" in line:
            out.append(line.replace("the census 39/129/34", "the census 40/133/35"))
            count += 1
            moved = True
        if not moved:
            out.append(line)
    return "".join(out), count


def main() -> int:
    check = "--check" in sys.argv
    changed_any = False
    total = 0
    for path in sorted(BACKEND.rglob("*.py")):
        if ".venv" in path.parts or "__pycache__" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if "== 39" not in text and "== 129" not in text and "== 34" not in text:
            continue
        # the P186 module itself carries the NEW pins — skip it
        if "test_reminder_outbox_p186" in path.name:
            continue
        new_text, count = repin(text, path)
        if new_text != text:
            if check:
                print(f"WOULD RE-PIN {path.relative_to(REPO)} ({count} rows)")
                changed_any = True
                continue
            path.write_text(new_text, encoding="utf-8")
            print(f"RE-PINNED {path.relative_to(REPO)} ({count} rows)")
            total += count
            changed_any = True
    if check:
        if changed_any:
            print("CHECK FAILED — the census family is stale")
            return 1
        print("CHECK OK — the census family is in-step")
        return 0
    print(f"RE-PINNED {total} census rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
