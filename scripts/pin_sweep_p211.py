#!/usr/bin/env python3
"""P211 — the version-pin sweep v1.2.64 → v1.2.65 (assert lines only).

The P204/P210 convention: the ~37 gate files that pin the schema file's
CURRENT version in their assert lines move to the new rung; historical
attribution comments (docstrings naming the rung a wave WAS born in)
stay at their named version. The patterns swept:

- ``"Version:    1.2.64"``  → ``"Version:    1.2.65"``  (header pins)
- ``"v1.2.64 (2026-12-14)"`` → ``"v1.2.65 (2026-12-14)"`` (changelog-row pins)
- ``== "1.2.64"``            → ``== "1.2.65"``             (header.group pins)
- ``"1.2.64" in header``     → ``"1.2.65" in header``
- the breach-clock/rls-generator changelog-head pins + their messages

Usage: python3 scripts/pin_sweep_p211.py   (from the repo root)
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TESTS = REPO / "apps" / "backend" / "tests"

REPLACEMENTS = [
    ('"Version:    1.2.64"', '"Version:    1.2.65"'),
    ('"v1.2.64 (2026-12-14)"', '"v1.2.65 (2026-12-14)"'),
    ('== "1.2.64"', '== "1.2.65"'),
    ('"1.2.64" in header', '"1.2.65" in header'),
    (
        '"v1.2.64" in changelog_head, "the changelog\'s newest row must be v1.2.64"',
        '"v1.2.65" in changelog_head, "the changelog\'s newest row must be v1.2.65"',
    ),
]

EXCLUDE = ("test_security_notifications_p211.py",)

changed = []
for path in sorted(TESTS.rglob("*.py")):
    if path.name in EXCLUDE:
        continue
    text = path.read_text(encoding="utf-8")
    original = text
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    if text != original:
        path.write_text(text, encoding="utf-8")
        rel = path.relative_to(REPO)
        # audit: print every changed line (the over-reach check)
        for i, (before, after) in enumerate(
            zip(original.splitlines(), text.splitlines())
        ):
            if before != after:
                prefix = "".join(original.splitlines(keepends=True)[:i])
                print(f"{rel}:{prefix.count(chr(10)) + 1}:")
                print(f"  - {before.strip()[:70]}")
                print(f"  + {after.strip()[:70]}")
        changed.append(rel)

print(f"\n[sweep] {len(changed)} files moved to the v1.2.65 pin")
