"""P202 probe — measure the mypy-tests TAIL's next mechanical class.

The candidate extension of the P199 annotator: defs whose only
blockers are (a) unannotated params carrying LITERAL defaults
(str/int/bool/float literals — the type IS the literal's) and (b) a
missing -> None return on an otherwise none-returning body. Everything
else (unknown params without literal defaults, value-returning bodies)
stays refused — never a guess.

Counts, per class, across apps/backend/tests.
"""

from __future__ import annotations

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "apps" / "backend" / "tests"

LITERAL_TYPES: dict[type, str] = {
    ast.Constant: "",  # dispatched on value type below
}


def _literal_annotation(default: ast.expr) -> str | None:
    """The safe literal->type map; anything else returns None."""
    if isinstance(default, ast.Constant):
        if isinstance(default.value, str):
            return "str"
        if isinstance(default.value, bool):
            return "bool"
        if isinstance(default.value, int):
            return "int"
        if isinstance(default.value, float):
            return "float"
        if default.value is None:
            return None  # the None default needs the POSITIVE type — never a guess
    return None


def _none_returning(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    class _Probe(ast.NodeVisitor):
        returns_value = False
        yields = False

        def visit_Return(self, stmt: ast.Return) -> None:
            if stmt.value is not None:
                self.returns_value = True

        def visit_Yield(self, expr: ast.Yield) -> None:
            self.yields = True

        def visit_YieldFrom(self, expr: ast.YieldFrom) -> None:
            self.yields = True

        def visit_FunctionDef(self, inner: ast.FunctionDef) -> None:
            return  # nested defs own their own annotations

        def visit_AsyncFunctionDef(self, inner: ast.AsyncFunctionDef) -> None:
            return

    probe = _Probe()
    # P203 (the visitor bug this wave found live): the old call shape
    # ``probe.visit(node)`` dispatched straight to visit_FunctionDef,
    # which early-returns — the OUTER def's own body was NEVER visited
    # and every def measured none-returning (the always-True probe that
    # mis-measured the tail's candidate classes). The scoped truth:
    # visit the outer def's OWN body statements directly — its own
    # return/yield statements count; a nested def statement (and any
    # def nested deeper) is skipped by the visit_FunctionDef early
    # return above, which is the scoping the probe always intended.
    for stmt in node.body:
        probe.visit(stmt)
    return not probe.returns_value and not probe.yields


def _classify(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    if node.returns is not None:
        return None  # already annotated
    args = node.args
    blockers: list[str] = []
    literal_fixable = 0
    for arg in (*args.posonlyargs, *args.args, *args.kwonlyargs):
        if arg.arg in ("self", "cls") or arg.annotation is not None:
            continue
        blockers.append(arg.arg)
    # match against defaults (positional)
    pos = [*args.posonlyargs, *args.args]
    for arg, default in zip(pos[-len(args.defaults):] if args.defaults else [], args.defaults):
        if arg.annotation is None and _literal_annotation(default):
            blockers.remove(arg.arg)
            literal_fixable += 1
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        if arg.annotation is None and default is not None and _literal_annotation(default):
            if arg.arg in blockers:
                blockers.remove(arg.arg)
                literal_fixable += 1
    if not _none_returning(node):
        return None  # value-returning — the hard tail, refused
    if not blockers:
        # P204 (the classification-truth fix, the P203 visitor doctrine's
        # sibling): the old predicate ``len(blockers) == literal_fixable``
        # was a COINCIDENCE match — a def holding an unknown param
        # WITHOUT a literal default (walk(patterns, prefix="") /
        # _seed_coa(org_id, gst_registered=True)) counted as a candidate
        # whenever the remaining blockers happened to equal the fixable
        # count; the annotator's own doctrine (the P199 predicates the
        # house applies) refuses the WHOLE def on any unknown param —
        # the measurement tool must measure what the doctrine would
        # actually take. The honest classes: a def whose ONLY unannotated
        # params carry literal defaults is the literal-default class;
        # a def with NO unannotated params is the pure-none class.
        return "literal-default" if literal_fixable else "pure-none"
    return None


def main() -> None:
    counts: dict[str, int] = {}
    files = 0
    for path in sorted(TESTS.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        n = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                kind = _classify(node)
                if kind:
                    counts[kind] = counts.get(kind, 0) + 1
                    n += 1
        if n:
            files += 1
    print(f"classes: {counts} across {files} files")


if __name__ == "__main__":
    main()
