#!/usr/bin/env python3
"""P195 — the version-pin sweep (schema rung v1.2.54 -> v1.2.55).

The in-step re-aim convention (P193/P194): every CURRENT-rung pin in
the backend test family moves to the new rung the moment the schema
header does; historical mentions (the rung-attribution comments in
mfa_service/totp_device, the P194 ladder module's own docstring) stay
at the version they name.

This wave's rung: gst.retained_asset.acquired_as_going_concern
(report 2's H-06 — the F8 threshold's claimed-OR-acquired conjunct).

Run from the repo root:  python3 scripts/bump_version_pins_p195.py
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

P195_COMMENT = (
    "# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset "
    "conjunct rung, report 2's H-06)."
)
P194_LINE = (
    "# P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, "
    "report 1's M-3)."
)

# (needle, replacement) — the CURRENT-rung pins only
REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('"Version:    1.2.54"', '"Version:    1.2.55"'),
    ('header.group(1) == "1.2.54"', 'header.group(1) == "1.2.55"'),
    ('"v1.2.54 (2026-12-12)"', '"v1.2.55 (2026-12-12)"'),
    (
        '"v1.2.54" in changelog_head, "the changelog\'s newest row must be v1.2.54"',
        '"v1.2.55" in changelog_head, "the changelog\'s newest row must be v1.2.55"',
    ),
    ('assert "1.2.54" in header', 'assert "1.2.55" in header'),
    ("moves to v1.2.54", "moves to v1.2.55"),
    ("(v1.2.54)", "(v1.2.55)"),
    ("must be v1.2.54", "must be v1.2.55"),
    ("is v1.2.54", "is v1.2.55"),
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
        # append the P195 ladder line after every P194 in-step comment
        if P194_LINE in text:
            count = text.count(P194_LINE)
            text = text.replace(P194_LINE, P194_LINE + "\n" + P195_COMMENT)
            edits += count
        if text != original:
            path.write_text(text, encoding="utf-8")
            files_touched += 1
            edits_total += edits
            print(f"  re-aimed: {path.relative_to(REPO)} ({edits} pins)")
    print(f"\nfiles touched: {files_touched}, pins re-aimed: {edits_total}")

    # the residue report: any 1.2.54 left in the tests tree?
    residue = [
        (str(p.relative_to(REPO)), line)
        for p in sorted(TESTS.rglob("*.py"))
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"1\.2\.54", line)
    ]
    if residue:
        print(f"\nresidual 1.2.54 mentions ({len(residue)}) — expect the HISTORICAL ones only:")
        for name, line in residue:
            print(f"  {name}: {line.strip()[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
