#!/usr/bin/env python3
"""P199 — the tests-tree fixture-typed annotator (the first shrink slice).

The mypy tests remainder measured 4647 errors / 325 files at this tree;
the cycle's own AST survey found the pure ``-> None`` class EMPTY (every
untyped def wraps across lines and carries unannotated pytest FIXTURE
params). This tool performs the honest mechanical class instead:

  every ``def``/``async def`` whose unannotated parameters are all KNOWN
  house fixtures (the conftest's own return types — real types, never
  ``Any``), whose body holds no ``yield`` and no ``return <value>``
  gets each fixture param annotated with its conftest type AND the
  ``-> None`` return.

The edits are position-based (AST arg coordinates, applied in reverse
document order), each edited file is re-parsed as a guard (a parse
failure reverts that file), and the needed imports are appended to the
existing import block. Anything outside the class — unknown params,
value-returning helpers, generators — stays in the register's tail.

Usage:
    python3 scripts/annotate_test_returns_p199.py            # dry run
    python3 scripts/annotate_test_returns_p199.py --write    # apply
"""

from __future__ import annotations

import argparse
import ast
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

# The house fixture type map — the conftest's OWN signatures (the
# honest types, never Any). Each entry: annotation text + the base
# names the file must import (name, module).
FIXTURE_TYPES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "api_client": ("APIClient", [("APIClient", "rest_framework.test")]),
    "auth_client": ("APIClient", [("APIClient", "rest_framework.test")]),
    "test_user": ("AppUser", [("AppUser", "apps.core.models")]),
    "test_organisation": ("Organisation", [("Organisation", "apps.core.models")]),
    "test_tax_codes": (
        "dict[str, TaxCode]",
        [("TaxCode", "apps.core.models")],
    ),
    "test_accounts": (
        "dict[str, Account]",
        [("Account", "apps.core.models")],
    ),
    "test_fiscal_period": ("FiscalPeriod", [("FiscalPeriod", "apps.core.models")]),
    "monkeypatch": ("pytest.MonkeyPatch", []),
}


def _known_params_ok(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Every unannotated param must be a known fixture (self/cls exempt)."""
    args = node.args
    for arg in (*args.posonlyargs, *args.args, *args.kwonlyargs):
        if arg.arg in ("self", "cls") or arg.annotation is not None:
            continue
        if arg.arg not in FIXTURE_TYPES:
            return False
    for a in (args.vararg, args.kwarg):
        if a is not None and a.annotation is None:
            return False
    return True


def _body_is_none_returning(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """True when the body never returns a value and never yields."""

    class _Probe(ast.NodeVisitor):
        returns_value = False
        yields = False

        def visit_Return(self, item: ast.Return) -> None:  # noqa: N802
            if item.value is not None:
                self.returns_value = True

        def visit_Yield(self, item: ast.Yield) -> None:  # noqa: N802
            self.yields = True

        def visit_YieldFrom(self, item: ast.YieldFrom) -> None:  # noqa: N802
            self.yields = True

    probe = _Probe()
    probe.visit(node)
    return not probe.returns_value and not probe.yields


def _signature_closer(
    lines: list[str], node: ast.FunctionDef | ast.AsyncFunctionDef
) -> int | None:
    """The 0-based line index of the signature's closing ``):`` line."""
    for idx in range(node.body[0].lineno - 2, node.lineno - 1, -1):
        if lines[idx].lstrip().startswith(")"):
            return idx
    return None


def _rewrap_block(
    lines: list[str],
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    closer: int,
) -> list[str] | None:
    """The one-param-per-line re-wrap block for the def's whole signature.

    Returns the replacement lines for the span [def line .. closer]
    inclusive, or None for any shape the tool does not own (the head not
    ending at the open paren, the closer carrying more than ``):``).
    """
    head = lines[node.lineno - 1].rstrip("\n")
    if not head.rstrip().endswith("("):
        return None
    if lines[closer].strip() != "):":
        return None  # trailing content on the closer — the tail's class
    indent = head[: len(head) - len(head.lstrip())]
    params: list[str] = []
    for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs):
        line = lines[arg.lineno - 1]
        text = line[arg.col_offset:arg.end_col_offset].strip()
        if arg.annotation is None and arg.arg not in ("self", "cls"):
            text += f": {FIXTURE_TYPES[arg.arg][0]}"
        params.append(f"{indent}    {text},\n")
    return [head + "\n", *params, f"{indent}) -> None:\n"]


def process(path: Path, write: bool, rewrap: bool = False) -> tuple[int, list[str]]:
    """Return (edits_applied, warnings). A parse-guard failure skips the file."""
    source = path.read_text()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return 0, [f"SKIP (source parse) {path.relative_to(REPO)}"]
    lines = source.splitlines(keepends=True)

    edits: list[tuple[int, int, str]] = []  # (0-based line, col, insert)
    rewraps: list[tuple[int, int, list[str]]] = []  # (start, end, block)
    needed: set[tuple[str, str]] = set()  # (name, module) pairs
    needs_pytest_import = False

    candidates: list[ast.FunctionDef | ast.AsyncFunctionDef] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.returns is None
                and _known_params_ok(node)
                and _body_is_none_returning(node)
            ):
                candidates.append(node)

    for node in candidates:
        closer = _signature_closer(lines, node)
        if closer is None:
            continue  # a shape the tool does not own — skip honestly (whole def)
        line = lines[closer]
        colon = line.rfind(":")
        if colon == -1:
            continue
        # the E501 guard: simulate the FINAL line — every insertion the
        # def would make on a line counts (the per-arg check missed
        # multi-insertion lines). A def whose annotated line would
        # exceed the house limit (100) is skipped WHOLE — the re-wrap
        # class is the register's tail, never bulk-rewritten by a
        # position tool.
        pending: list[tuple[int, int, str]] = []
        pending_imports: set[tuple[str, str]] = set()
        pending_pytest = False
        for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs):
            if arg.arg in ("self", "cls") or arg.annotation is not None:
                continue
            annotation, imports = FIXTURE_TYPES[arg.arg]
            pending.append((arg.lineno - 1, arg.end_col_offset, f": {annotation}"))
            pending_imports.update(imports)
            if arg.arg == "monkeypatch":
                pending_pytest = True
        pending.append((closer, colon, " -> None"))
        per_line: dict[int, int] = {}
        for line_idx, _, text in pending:
            per_line[line_idx] = per_line.get(line_idx, 0) + len(text)
        if any(
            len(lines[idx].rstrip("\n")) + extra > 100
            for idx, extra in per_line.items()
        ):
            # P200 (--rewrap): the E501 class, now mechanical — instead of
            # skipping the WHOLE def, the signature is re-wrapped
            # one-param-per-line at the def's indent (the house signature
            # style), the same fixture-typed map applying. Only the
            # DEFAULT-CARRYING or marker-carrying shapes still skip whole
            # (their re-wrap needs the default source text — the tail).
            if not rewrap or node.args.defaults or node.args.kw_defaults or (
                node.args.posonlyargs or node.args.vararg or node.args.kwarg
            ):
                continue
            block = _rewrap_block(lines, node, closer)
            if block is None:
                continue
            rewraps.append((node.lineno - 1, closer, block))
            for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs):
                if arg.arg in ("self", "cls") or arg.annotation is not None:
                    continue
                _ann, imports = FIXTURE_TYPES[arg.arg]
                needed.update(imports)
                if arg.arg == "monkeypatch":
                    needs_pytest_import = True
            continue
        needed.update(pending_imports)
        if pending_pytest:
            needs_pytest_import = True
        edits.extend(pending)

    if not edits and not rewraps:
        return 0, []

    # the import additions: only the names the file does not already
    # import AT MODULE SCOPE (function-local imports — the Django
    # circular-avoidance pattern — do NOT make a name available to
    # module-scope annotations; the first pass's F821 class). The
    # annotations are LAZY (every touched file gains ``from
    # __future__ import annotations``), so the type imports ride an
    # ``if TYPE_CHECKING:`` block — the house TCH doctrine.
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
    if needs_pytest_import and "pytest" not in have:
        type_lines.append("import pytest\n")
    # a plain (non-annotation) typing import only when we CREATE a block
    needs_typing_import = (
        bool(type_lines)
        and typechecking_block is None
        and "TYPE_CHECKING" not in have
    )

    # apply the position edits in reverse document order (in-place, no
    # line shifts — the rewrap span indices stay valid)
    for line_idx, col, text in sorted(edits, key=lambda e: (-e[0], -e[1])):
        line = lines[line_idx]
        lines[line_idx] = line[:col] + text + line[col:]

    # then the rewrap span replacements, bottom-up (P200 --rewrap)
    for start, end, block in sorted(rewraps, key=lambda r: -r[0]):
        lines[start : end + 1] = block

    if type_lines:
        if typechecking_block is not None:
            # append inside the existing block (before its last line)
            end = typechecking_block.end_lineno  # 1-based inclusive
            insert_at = end  # 0-based index right after it
        else:
            last_import_end = 0
            for node in tree.body:  # top-level only
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    last_import_end = max(last_import_end, node.end_lineno or 0)
            insert_at = last_import_end  # 0-based index right after it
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

    # the lazy-annotation preamble: after the module docstring, before
    # everything else (only when missing)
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
    return len(edits) + len(rewraps), []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="apply the edits (default: dry run)"
    )
    parser.add_argument(
        "--rewrap",
        action="store_true",
        help="the P200 E501 class: one-param-per-line re-wrap instead of the whole-def skip",
    )
    args = parser.parse_args()

    total = 0
    files = 0
    warnings: list[str] = []
    for path in sorted(TESTS.rglob("*.py")):
        count, warns = process(path, args.write, rewrap=args.rewrap)
        warnings.extend(warns)
        if count:
            files += 1
            total += count
    mode = "applied" if args.write else "dry-run"
    print(f"{mode}: {total} annotations across {files} files")
    for warning in warnings:
        print(warning)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
