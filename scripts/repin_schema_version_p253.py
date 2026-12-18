#!/usr/bin/env python3
"""P253 in-step re-pin: the test modules' schema-version asserts move
1.2.86 -> 1.2.87 with the rung (the documented P245 convention — the
test's expected value moves in the same commit as the header bump).

The rule: a line that asserts/mentions 1.2.86 becomes 1.2.87 UNLESS the
line (or the one above it) is a historical wave comment (contains
'P251 in-step' / 'P249 in-step' / 'P245 in-step' — the era-stamped
provenance the P64 mark-never-rewrite doctrine keeps).
"""

from __future__ import annotations

import re
from pathlib import Path

TESTS = Path("/home/z/my-project/ledgersg/apps/backend/tests")
HISTORICAL_MARKS = ("P251 in-step", "P249 in-step", "P245 in-step", "P253 in-step")
BUMP_COMMENT = "# P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY)."


def re_pin(path: Path) -> int:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    changed = 0
    out: list[str] = []
    for i, ln in enumerate(lines):
        if "1.2.86" in ln:
            prev = lines[i - 1] if i else ""
            if any(mark in ln for mark in HISTORICAL_MARKS) or any(
                mark in prev for mark in HISTORICAL_MARKS
            ):
                out.append(ln)  # historical provenance stays
                continue
            # an assertion or prose line — bump the expected value
            out.append(ln.replace("1.2.86", "1.2.87"))
            changed += 1
            # add the in-step comment once, right above the first bump
            if changed == 1 and not any(BUMP_COMMENT in _ln for _ln in lines):
                idx = len(out) - 1
                indent = re.match(r"\s*", out[idx]).group(0)
                out.insert(idx, f"{indent}{BUMP_COMMENT}\n")
            continue
        out.append(ln)
    if changed:
        path.write_text("".join(out), encoding="utf-8")
    return changed


def main() -> int:
    total = 0
    for py in sorted(TESTS.rglob("*.py")):
        n = re_pin(py)
        if n:
            print(f"{py.relative_to(TESTS)}: {n} sites bumped")
            total += n
    print(f"TOTAL: {total} sites re-pinned to 1.2.87")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
