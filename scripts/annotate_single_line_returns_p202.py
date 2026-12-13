"""P202 — the mypy tests TAIL's third slice: the SINGLE-LINE-signature
``-> None`` annotator.

The measured gap (scripts/probe_mypy_tail_p202.py): the P199/P200
annotators own only MULTI-LINE signatures (``_signature_closer`` scans
for a ``)``-leading line BELOW the def — a single-line signature's
scan is empty by construction), so ~1,020 none-returning defs whose
signature closes on the def line itself — the dominant remaining
``no-untyped-def`` shape — were never candidates. This tool extends
the SAME doctrine to that shape:

- ``node.returns is None`` (never touch an annotated def);
- ``_known_params_ok`` verbatim (every unannotated param must be a
  known fixture — self/cls exempt; anything else refuses the WHOLE
  def, never a guess);
- ``_body_is_none_returning`` verbatim (the tool's own strict probe —
  nested defs included: an outer def holding a value-returning nested
  def refuses);
- the body must start BELOW the def line (a one-liner
  ``def f(): return x`` shape is refused — the signature colon is not
  the line's last character);
- the def line must END with ``:`` (the signature closes on it);
- the resulting line must stay within the house limit (100) — an
  overflow refuses the def (the E501 tail stays registered, never
  forced).

The edit is the insertion of `` -> None`` before the trailing colon.
Never a param annotation, never a return type other than None, never
Any — the P199 doctrine, the shape it did not own.

Usage:
  python3 scripts/annotate_single_line_returns_p202.py           # dry run
  python3 scripts/annotate_single_line_returns_p202.py --write    # apply
"""

from __future__ import annotations

import argparse
import ast
import importlib.util as _ilu
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

# the P199 annotator's own predicates — imported verbatim (the SAME
# doctrine; this tool extends only the SIGNATURE SHAPE it owns)

_SPEC = _ilu.spec_from_file_location(
    "p199_annotator", REPO / "scripts" / "annotate_test_returns_p199.py"
)
_P199 = _ilu.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_P199)  # type: ignore[union-attr]

_known_params_ok = _P199._known_params_ok
_body_is_none_returning = _P199._body_is_none_returning
_FIXTURE_TYPES = _P199.FIXTURE_TYPES  # noqa: F841 — the doctrine's own map (documentation)
_LINE_LIMIT = 100


def _annotate_line(line: str) -> str | None:
    """`def f(...):` → `def f(...) -> None:`; None for any shape not
    owned (not a trailing-colon def line, or the E501 overflow)."""
    stripped = line.rstrip("\n")
    if not stripped.endswith(":"):
        return None
    candidate = stripped[:-1] + " -> None:"
    if len(candidate) > _LINE_LIMIT:
        return None
    if " -> " in stripped.split("(")[0]:
        return None  # an annotated single-line signature — never ours
    return candidate


def process(path: Path, write: bool) -> tuple[int, list[str]]:
    """Return (edits_applied, warnings). A parse failure skips the file."""
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return 0, [f"SKIP (source parse) {path.relative_to(REPO)}: {exc}"]
    lines = source.splitlines(keepends=True)
    edits: list[tuple[int, str, str]] = []  # (0-based line idx, old, new)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if (
            node.returns is None
            and _known_params_ok(node)
            and _body_is_none_returning(node)
            and node.body[0].lineno > node.lineno  # the body starts BELOW
        ):
            idx = node.lineno - 1
            old = lines[idx]
            new = _annotate_line(old)
            if new is None:
                continue  # a shape this tool does not own — skip honestly
            edits.append((idx, old, new))
    if not edits:
        return 0, []
    if write:
        # the parse guard: every edit keeps the file syntactically valid
        for idx, old, new in edits:
            lines[idx] = new + ("\n" if old.endswith("\n") else "")
        rewritten = "".join(lines)
        try:
            ast.parse(rewritten)
        except SyntaxError as exc:
            return 0, [
                f"REVERTED (parse guard) {path.relative_to(REPO)}: {exc}"
            ]
        path.write_text(rewritten, encoding="utf-8")
        return len(edits), []
    return len(edits), [f"DRY {path.relative_to(REPO)}: {len(edits)} edits"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="apply the edits (default: dry run)"
    )
    args = parser.parse_args()

    total = 0
    files = 0
    warnings: list[str] = []
    for path in sorted(TESTS.rglob("*.py")):
        count, warns = process(path, args.write)
        warnings.extend(warns)
        if count:
            files += 1
            total += count
    mode = "applied" if args.write else "dry-run"
    print(f"{mode}: {total} annotations across {files} files")
    for warning in warnings[:40]:
        print(warning)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
