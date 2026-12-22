#!/usr/bin/env python3
"""P295 in-step: the v1.2.101 recovery-completion rung re-pin.

The established convention (P288 → P294 → P295): the schema banner
moved 1.2.100 → 1.2.101; every test pin that reads the CURRENT
header/END-banner version moves with it. Historical narrative (the
rung names in comments, the v1.2.100 rung test's own ladder/seed
assertions, the RESTRICT posture probe names) stays untouched.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

OLD_COMMENT = "# P294 in-step: the v1.2.100 payment-retention rung re-pin."
NEW_COMMENT = "# P295 in-step: the v1.2.101 recovery-completion rung re-pin."
OLD_COMMENT_NP = "# P294 in-step: the v1.2.100 payment-retention rung re-pin"
NEW_COMMENT_NP = "# P295 in-step: the v1.2.101 recovery-completion rung re-pin"

changed_files: list[str] = []
total_pins = 0

for path in sorted(TESTS.rglob("test_*.py")):
    src = path.read_text(encoding="utf-8")
    original = src
    pins = 0

    # 1. the header-banner assertion pins
    n = src.count('"Version:    1.2.100"')
    if n:
        src = src.replace('"Version:    1.2.100"', '"Version:    1.2.101"')
        pins += n

    # 2. the END-banner assertion pins
    n = src.count('"LedgerSG v1.2.100 ')
    if n:
        src = src.replace('"LedgerSG v1.2.100 ', '"LedgerSG v1.2.101 ')
        pins += n

    # 3. the header-group equality pins
    n = src.count('header.group(1) == "1.2.100"')
    if n:
        src = src.replace(
            'header.group(1) == "1.2.100"',
            'header.group(1) == "1.2.101"',
        )
        pins += n

    # 4. the in-step provenance comment (the latest bump wins)
    n = src.count(OLD_COMMENT)
    if n:
        src = src.replace(OLD_COMMENT, NEW_COMMENT)
    n = src.count(OLD_COMMENT_NP)
    if n:
        src = src.replace(OLD_COMMENT_NP, NEW_COMMENT_NP)

    if src != original:
        path.write_text(src, encoding="utf-8")
        changed_files.append(f"{path.relative_to(REPO)} ({pins} pins)")
        total_pins += pins

# 5. the p286-tail future-row probe: the scratch's future row must
# clear the NEW seed head (1.2.101) — rides 1.2.102
tail = TESTS / "security" / "test_migration_machinery_tail_p286.py"
src = tail.read_text(encoding="utf-8")
old_probe = "VALUES ('1.2.101', 'x', 'scratch')"
new_probe = "VALUES ('1.2.102', 'x', 'scratch')"
assert src.count(old_probe) == 1, f"probe count: {src.count(old_probe)}"
src = src.replace(old_probe, new_probe)
old_note = (
    "P294 in-step: the seed moved 1.2.99 \u2192 1.2.100, so\n"
    "            # the future row rides 1.2.101)"
)
new_note = (
    "P294 in-step: the seed moved 1.2.99 \u2192 1.2.100, so\n"
    "            # the future row rides 1.2.101; P295 in-step: the\n"
    "            # seed moved 1.2.100 \u2192 1.2.101, so the future\n"
    "            # row rides 1.2.102)"
)
assert src.count(old_note) == 1, f"note count: {src.count(old_note)}"
src = src.replace(old_note, new_note)
tail.write_text(src, encoding="utf-8")
changed_files.append(
    "apps/backend/tests/security/test_migration_machinery_tail_p286.py"
    " (probe 1.2.101 -> 1.2.102)"
)

print(f"{len(changed_files)} files, {total_pins} banner pins moved:")
for line in changed_files:
    print(f"  {line}")
