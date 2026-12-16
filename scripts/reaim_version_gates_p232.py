# ruff: noqa: E501
"""P232 — the version-gate sweep: re-aim every ASSERTION literal that
pins the schema header / changelog-head version from 1.2.72 to
1.2.73 (the v1.2.73 rung's own in-step re-aim; the P231 precedent's
sweep class).

Rules (line-by-line, ONLY on lines that carry an assertion marker AND
a 1.2.72 literal — historical docstrings and the P229 rung's own
gates stay untouched):

1. ``Version:    1.2.73`` → ``Version:    1.2.73`` (the header pin);
2. ``v1.2.73 (2026-12-16)`` → ``v1.2.73 (2026-12-16)`` (the changelog
   head entry pin — same date, the new rung's own row);
3. ``v1.2.74`` → ``v1.2.73`` (the bare v-pins);
4. ``"1.2.73"`` → ``"1.2.73"`` (the == header comparisons + the bare
   in-checks);
5. the SAME line's stale message literals (any other ``v?1.2.\\d+``
   naming a DIFFERENT version than the pin — e.g. "must carry
   v1.2.35", "moves to v1.2.64", "must read 1.2.36") re-aim to
   1.2.73: the message describes what the assertion checks (the
   CURRENT header), and the P230 wave's own precedent fixed exactly
   this stale-message class.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

ASSERT_MARKERS = ("assert", "assertIn")
VERSION_ANY = re.compile(r"v?1\.2\.\d+")
OLD = "1.2.73"
NEW = "1.2.74"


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
        lambda m: m.group(0) if m.group(0).lstrip("v") == NEW else f"v{NEW}"
        if m.group(0).startswith("v")
        else NEW,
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
            print(f"[p232-sweep] {path.relative_to(REPO)}")
    print(f"[p232-sweep] {changed_files} files, {changed_lines} assertion lines re-aimed {OLD} -> {NEW}")


if __name__ == "__main__":
    main()
