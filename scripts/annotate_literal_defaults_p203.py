#!/usr/bin/env python3
"""P203 — the mypy tests TAIL's fourth slice: the LITERAL-DEFAULT
param class (the probe's measured 151 + 11 defs across 106 files).

The measured gap (scripts/probe_mypy_tail_p202.py, re-run at the P203
tree): the P199/P200 annotators own only KNOWN-FIXTURE params
(``_known_params_ok`` refuses the WHOLE def when any unannotated param
is not in the fixture map), and the P202 tool owns only no-param
single-line signatures. The dominant remaining honest class: defs
whose unannotated params all carry LITERAL defaults — ``def f(x="",
flag=False)`` — the type IS the literal's (str/int/bool/float; a None
default needs the POSITIVE type and stays refused — never a guess).

The doctrine (the P199 predicates, imported verbatim — the SAME tool,
the shape it did not own):
- ``node.returns is None`` (never touch an annotated def);
- ``_body_is_none_returning_scoped`` — the SCOPE-AWARE probe the
  house's own committed measurement tool
  (``scripts/probe_mypy_tail_p202.py``'s ``_none_returning``) uses:
  a nested def's ``return``/``yield`` belongs to the NESTED def's
  scope, never the outer's, so an outer test def holding a
  value-returning helper def still provably returns nothing itself.
  (The P199 visitor refused this shape — its simple probe could not
  scope-track; the P203 tool imports the committed probe's scoped
  semantics verbatim, the same measurement truth the register's
  counts already ride);
- every unannotated param is self/cls, a known FIXTURE (the
  FIXTURE_TYPES map + its import machinery), or carries a literal
  default;
- the ``-> None`` insertion rides the P199 ``_signature_closer``
  (multi-line) or the P202 single-line trailing-colon shape;
- the E501 guard: every insertion the def would make on a line counts
  (the P199 per-line simulation); an overflow refuses the WHOLE def —
  the default-carrying re-wrap class stays the registered tail (the
  P200 tool's own refused shape), never bulk-rewritten by a position
  tool;
- the parse-guard re-parse refuses any file whose edit breaks the
  syntax.

The edit: ``name=default`` → ``name: <type> = default`` (the insertion
sits after the NAME — the default's source text is never moved), plus
the `` -> None`` before the signature's closing colon.

Usage:
  python3 scripts/annotate_literal_defaults_p203.py           # dry run
  python3 scripts/annotate_literal_defaults_p203.py --write    # apply
"""

from __future__ import annotations

import argparse
import ast
import importlib.util as _ilu
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

# the P199 annotator's own predicates + the fixture map + the import
# machinery — imported verbatim (the SAME doctrine; this tool extends
# only the PARAM class it owns)
_SPEC = _ilu.spec_from_file_location(
    "p199_annotator", REPO / "scripts" / "annotate_test_returns_p199.py"
)
_P199 = _ilu.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_P199)  # type: ignore[union-attr]

_body_is_none_returning = _P199._body_is_none_returning
_signature_closer = _P199._signature_closer
FIXTURE_TYPES = _P199.FIXTURE_TYPES

# the SCOPE-AWARE body probe — the committed house measurement tool's
# own visitor (``scripts/probe_mypy_tail_p202.py``'s
# ``_none_returning``), imported verbatim: a nested def's
# return/yield statements belong to the nested def's scope, never the
# outer's (correct Python semantics — the register's counts already
# ride this truth)
_SPEC2 = _ilu.spec_from_file_location(
    "p202_probe", REPO / "scripts" / "probe_mypy_tail_p202.py"
)
_P202_PROBE = _ilu.module_from_spec(_SPEC2)
_SPEC2.loader.exec_module(_P202_PROBE)  # type: ignore[union-attr]
_body_is_none_returning_scoped = _P202_PROBE._none_returning

_LINE_LIMIT = 100

_LITERAL_TYPES: tuple[tuple[type, str], ...] = (
    (bool, "bool"),
    (int, "int"),
    (float, "float"),
    (str, "str"),
)


def _literal_type(default: ast.expr) -> str | None:
    """The safe literal->type map (the probe's own); anything else
    returns None — a None default needs the POSITIVE type (never a
    guess), a non-literal default is the refused tail."""
    if not isinstance(default, ast.Constant):
        return None
    for py_type, annotation in _LITERAL_TYPES:
        # bool BEFORE int: True/False are ints in Python's class
        # hierarchy — the probe's own dispatch order
        if isinstance(default.value, py_type):
            return annotation
    return None


def _param_annotation(
    arg: ast.arg, default: ast.expr | None
) -> tuple[str, set[tuple[str, str]]] | None:
    """The param's annotation + its import needs, or None for any
    param the class does not own (never a guess)."""
    if arg.annotation is not None or arg.arg in ("self", "cls"):
        return ("", set())  # nothing to do for this param
    if arg.arg in FIXTURE_TYPES:
        annotation, imports = FIXTURE_TYPES[arg.arg]
        return (f": {annotation}", set(imports))
    if default is not None:
        literal = _literal_type(default)
        if literal is not None:
            return (f": {literal}", set())
    return None  # an unknown param without a literal default — refuse


def _params_ok(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Every unannotated param is a known fixture or carries a literal
    default (self/cls exempt); anything else refuses the WHOLE def."""
    args = node.args
    positional = [*args.posonlyargs, *args.args]
    defaulted = (
        dict(
            zip(
                positional[-len(args.defaults):],
                args.defaults,
            )
        )
        if args.defaults
        else {}
    )
    kwonly = dict(zip(args.kwonlyargs, args.kw_defaults))
    for arg in (*positional, *args.kwonlyargs):
        if arg.annotation is not None or arg.arg in ("self", "cls"):
            continue
        default = defaulted.get(arg, kwonly.get(arg))
        if _param_annotation(arg, default) is None:
            return False
    return True


def process(path: Path, write: bool) -> tuple[int, list[str]]:
    """Return (edits_applied, warnings). A parse failure skips the file."""
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return 0, [f"SKIP (source parse) {path.relative_to(REPO)}"]
    lines = source.splitlines(keepends=True)

    edits: list[tuple[int, int, str]] = []
    needed: set[tuple[str, str]] = set()

    candidates: list[ast.FunctionDef | ast.AsyncFunctionDef] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.returns is None and _params_ok(node) and _body_is_none_returning_scoped(node):
            candidates.append(node)

    for node in candidates:
        args = node.args
        positional = [*args.posonlyargs, *args.args]
        defaulted = (
            dict(zip(positional[-len(args.defaults):], args.defaults))
            if args.defaults
            else {}
        )
        kwonly = dict(zip(args.kwonlyargs, args.kw_defaults))

        # the signature's closing colon: the P199 multi-line closer, or
        # the P202 single-line trailing-colon shape
        closer = _signature_closer(lines, node)
        if closer is not None:
            line = lines[closer]
            colon = line.rfind(":")
            if colon == -1:
                continue
        else:
            head = lines[node.lineno - 1].rstrip("\n")
            if not head.rstrip().endswith(":"):
                continue
            closer = node.lineno - 1
            colon = len(head.rstrip()) - 1

        pending: list[tuple[int, int, str]] = []
        pending_imports: set[tuple[str, str]] = set()
        for arg in (*positional, *args.kwonlyargs):
            default = defaulted.get(arg, kwonly.get(arg))
            annotation = _param_annotation(arg, default)
            if annotation is None:
                continue  # unreachable (the class gate) — skip honestly
            text, imports = annotation
            pending_imports.update(imports)
            if not text:
                continue
            # the insertion sits AFTER the param name (the default's
            # source text never moves): name=default -> name: T = default
            pending.append((arg.lineno - 1, arg.col_offset + len(arg.arg), text))
        pending.append((closer, colon, " -> None"))

        # the E501 guard: every insertion on a line counts; an overflow
        # refuses the WHOLE def (the default-carrying re-wrap is the
        # P200 tool's own refused tail, never this tool's business)
        per_line: dict[int, int] = {}
        for line_idx, _, text in pending:
            per_line[line_idx] = per_line.get(line_idx, 0) + len(text)
        if any(
            len(lines[idx].rstrip("\n")) + extra > _LINE_LIMIT
            for idx, extra in per_line.items()
        ):
            continue

        needed.update(pending_imports)
        edits.extend(pending)

    if not edits:
        return 0, []

    # the import additions: only the names the file does not already
    # import AT MODULE SCOPE (the P199 doctrine verbatim — the lazy
    # annotations + the TYPE_CHECKING block)
    have: set[str] = set()
    typechecking_block: ast.If | None = None
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                have.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                have.add(alias.asname or alias.name)
        elif (
            isinstance(node, ast.If)
            and isinstance(node.test, ast.Name)
            and node.test.id == "TYPE_CHECKING"
        ):
            typechecking_block = node
            for sub in node.body:
                if isinstance(sub, ast.ImportFrom):
                    for alias in sub.names:
                        have.add(alias.asname or alias.name)
                elif isinstance(sub, ast.Import):
                    for alias in sub.names:
                        have.add(alias.asname or alias.name)
    from_imports: dict[str, set[str]] = {}
    for name, module in needed:
        if name in have:
            continue
        from_imports.setdefault(module, set()).add(name)
    type_lines = [
        f"from {m} import {', '.join(sorted(ns))}\n"
        for m, ns in sorted(from_imports.items())
    ]
    needs_typing_import = (
        bool(type_lines)
        and typechecking_block is None
        and "TYPE_CHECKING" not in have
    )

    # the position edits in reverse document order (in-place, no shifts)
    for line_idx, col, text in sorted(edits, key=lambda e: (-e[0], -e[1])):
        line = lines[line_idx]
        lines[line_idx] = line[:col] + text + line[col:]

    if type_lines:
        if typechecking_block is not None:
            insert_at = typechecking_block.end_lineno
        else:
            last_import_end = 0
            for node in tree.body:
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    last_import_end = max(last_import_end, node.end_lineno or 0)
            insert_at = last_import_end
        indented = [f"    {t}" for t in type_lines]
        if typechecking_block is None:
            indented = ["if TYPE_CHECKING:\n", *indented]
        for offset, text in enumerate(indented):
            lines.insert(insert_at + offset, text)

    if needs_typing_import:
        last_import_end = 0
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                last_import_end = max(last_import_end, node.end_lineno or 0)
        lines.insert(last_import_end, "from typing import TYPE_CHECKING\n")

    if "from __future__ import annotations" not in source:
        doc_end = 0
        if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(
            tree.body[0].value, ast.Constant
        ) and isinstance(tree.body[0].value.value, str):
            doc_end = tree.body[0].end_lineno or 0
        lines.insert(doc_end, "\nfrom __future__ import annotations\n")

    new_source = "".join(lines)
    try:
        ast.parse(new_source)  # the safety re-parse guard
    except SyntaxError:
        return 0, [f"SKIP (parse guard) {path.relative_to(REPO)}"]

    if write:
        path.write_text(new_source)
    return len(edits), []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="apply the edits (default: dry run)"
    )
    args = parser.parse_args()
    total = 0
    warnings: list[str] = []
    for path in sorted(TESTS.rglob("*.py")):
        applied, file_warnings = process(path, args.write)
        total += applied
        warnings.extend(file_warnings)
    mode = "WROTE" if args.write else "DRY RUN"
    print(f"{mode}: {total} insertions across the tests tree")
    for warning in warnings[:20]:
        print(f"  {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
