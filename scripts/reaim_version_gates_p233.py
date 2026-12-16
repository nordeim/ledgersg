# ruff: noqa: E501
"""P233 — the version-gate sweep: re-aim every ASSERTION literal that
pins the schema header / changelog-head version from 1.2.74 to
1.2.75 (the v1.2.75 rung's own in-step re-aim; the P231/P232
precedents' sweep class).

Rules (line-by-line, ONLY on lines that carry an assertion marker AND
a 1.2.74 literal — historical docstrings and the P232 rung's own
gates stay untouched):
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

ASSERT_MARKERS = ("assert", "assertIn")
VERSION_ANY = re.compile(r"v?1\.2\.\d+")
OLD = "1.2.74"
NEW = "1.2.75"


def sweep_line(line: str) -> tuple[str, bool]:
    if OLD not in line:
        return line, False
    if not any(marker in line for marker in ASSERT_MARKERS):
        return line, False
    swept = line
    swept = swept.replace(f"Version:    {OLD}", f"Version:    {NEW}")
    swept = swept.replace(f"v{OLD} (2026-12-16)", f"v{NEW} (2026-12-16)")
    swept = swept.replace(f"v{OLD}", f"v{NEW}")
    swept = swept.replace(f'"{OLD}"', f'"{NEW}"')
    # the stale same-line message literals
    swept = VERSION_ANY.sub(
        lambda m: (
            m.group(0)
            if m.group(0).lstrip("v") == NEW
            else f"v{NEW}"
            if m.group(0).startswith("v")
            else NEW
        ),
        swept,
    )
    return swept, swept != line


def main() -> None:
    changed_files = 0
    changed_lines = 0
    for path in sorted(TESTS.rglob("*.py")):
        text = path.read_text()
        lines = text.splitlines(keepends=True)
        new_lines = []
        file_changed = False
        for line in lines:
            swept, did = sweep_line(line)
            new_lines.append(swept)
            if did:
                changed_lines += 1
                file_changed = True
        if file_changed:
            path.write_text("".join(new_lines))
            changed_files += 1
            print(f"[p233-sweep] {path.relative_to(REPO)}")
    print(
        f"[p233-sweep] {changed_files} files, {changed_lines} "
        f"assertion lines re-aimed {OLD} -> {NEW}"
    )


if __name__ == "__main__":
    main()
