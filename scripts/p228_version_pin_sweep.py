#!/usr/bin/env python3
"""P228 version-pin sweep: re-aim the LIVE v1.2.70 pins to v1.2.71
(the P227 precedent — historical narrative mentions stay untouched;
only the assertion-shaped current-version pins move)."""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

# the live-pin patterns (assert-shaped, current-version)
PATTERNS = [
    ("Version:    1.2.70", "Version:    1.2.71"),
    ('== "1.2.70"', '== "1.2.71"'),
    ('assertIn("v1.2.70"', 'assertIn("v1.2.71"'),
    ('assert "1.2.70" in header', 'assert "1.2.71" in header'),
    # the p110 newest-changelog pin (the P228 row becomes the newest;
    # the P227 row assert stays — add it below)
    (
        'assert "v1.2.70 (2026-12-16)" in text, (\n'
        '            "the changelog must carry the P227 row"\n'
        "        )",
        'assert "v1.2.71 (2026-12-16)" in text, (\n'
        '            "the changelog must carry the P228 row"\n'
        "        )\n"
        '        assert "v1.2.70 (2026-12-16)" in text, (\n'
        '            "the changelog must carry the P227 row"\n'
        "        )",
    ),
    # check_docker_health.py's operator instructions name the current
    # ladder version
    (
        'the §13 ladder to v1.2.70 or reinit: database_schema.sql at "\n'
        '            "v1.2.70 carries the single-definition fix',
        'the §13 ladder to v1.2.71 or reinit: database_schema.sql at "\n'
        '            "v1.2.71 carries the single-definition fix',
    ),
    ('apply the §13 ladder to v1.2.70",', 'apply the §13 ladder to v1.2.71",'),
]

changed = []
for path in TESTS.rglob("*.py"):
    text = original = path.read_text(encoding="utf-8")
    for old, new in PATTERNS:
        text = text.replace(old, new)
    if text != original:
        path.write_text(text)
        changed.append(path.name)
print(f"{len(changed)} files re-aimed:")
for name in sorted(changed):
    print(f"  {name}")
