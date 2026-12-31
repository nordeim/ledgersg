#!/usr/bin/env python3
"""P159 / audit 1's L-10 — the atomic-error lint.

The rule (validated at source, documented in the PAD's Service Layer
Supremacy section + DEPLOYMENT §12.7):

  ``ATOMIC_REQUESTS=True`` opens one transaction per request and the
  custom exception handler returns a NORMAL ``Response`` for every handled
  ``LedgerSGException`` — the request transaction COMMITS on every typed
  domain error.  That is intentional for the lockout counters (the
  failed-attempt stamp must survive the 401), but a service that WRITES and
  then raises a typed refusal OUTSIDE its own ``transaction.atomic()``
  leaves the caller's partial state committed behind the refusal.

The lint (the audit's own named fix: "lint for writes preceding raises
outside ``atomic()``"): for every function in a service module, find each
``raise`` of a ``LedgerSGException`` subclass; walk BACKWARD over the
statements already executed in the same function; a DB-write call
(``.save(`` / ``.create(`` / ``.update(`` / ``.delete(`` / ``.bulk_create(``)
at the SAME ``atomic()`` depth as the raise — i.e. executed before it and
NOT inside a deeper ``with transaction.atomic():`` block — is a finding,
UNLESS the write line carries the ``# atomic-commit-intent:`` marker (the
documented escape hatch for the intentional commits the rule exists FOR).
P336/D2 (LINT-01): the write is recognised in EVERY shape — the bare
statement (``row.save()``) and the assigned shapes alike (``row =
Model.objects.create(...)``, ``obj, _ = Model.objects.get_or_create(...)``,
``row: T = Model.objects.create(...)``, the walrus ``if (row := ...):``);
the pre-P336 matcher saw the bare statement only, so an assigned write
bypassed the rule.
P338/C3 (the P337 audit's probe): two more shapes the walk was blind
to — ``return Model.objects.create(...)`` (a Return whose VALUE is the
write call) and writes inside comprehensions
(``[X.objects.create(...) for _ in y]`` — the statement's value is a
comprehension node, not a Call). Both are findings at depth 0 under the
same WRITE_METHODS set.

Exit codes: 0 = clean, 1 = violations (one line each, the file:line
the function name, and the offending write).

Usage:
  python3 scripts/atomic_error_lint_p159.py --check            # apps/*/services/
  python3 scripts/atomic_error_lint_p159.py --check <file>...  # explicit paths
"""
from __future__ import annotations

import argparse
import ast
import sys
from collections.abc import Iterator
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# the exception classes whose handled raise COMMITS the request (the
# common/exceptions.py ledger — every subclass of LedgerSGException;
# ValidationError is the LedgerSG subclass, the DRF shape never lives in
# the services tree's raises)
#
# P334/F1: the set is RESOLVED from the ledger by AST, never hand-copied.
# The literal it replaces named six of the twelve subclasses and four
# names that exist nowhere — DuplicateResource was absent, so the P333
# A1 defect (raise DuplicateResource after a create(), outside atomic())
# was never lintable. A new typed refusal joins the gate the moment it
# joins the ledger.
_EXCEPTION_LEDGERS = (
    REPO / "apps" / "backend" / "common" / "exceptions.py",
)
_TYPED_NAMES: set[str] | None = None


def typed_raise_names() -> set[str]:
    """Every transitive ``LedgerSGException`` subclass declared in the
    ledger (cached per process — the ledger is read, never imported)."""
    global _TYPED_NAMES
    if _TYPED_NAMES is not None:
        return _TYPED_NAMES
    names: set[str] = {"LedgerSGException"}
    # P335/A8a: a missing ledger used to degrade SILENTLY to the bare
    # base name — every typed raise in the tree invisible, the gate
    # printing OK. Refuse to run instead.
    present = [ledger for ledger in _EXCEPTION_LEDGERS if ledger.is_file()]
    if not present:
        raise SystemExit(
            "atomic_error_lint_p159: the exception ledger "
            "(apps/backend/common/exceptions.py) was not found at "
            + ", ".join(str(ledger) for ledger in _EXCEPTION_LEDGERS)
            + " — refusing to run with a vacuous name set"
        )
    for ledger in present:
        tree = ast.parse(ledger.read_text(encoding="utf-8"))
        classes = {
            node.name: [ast.unparse(base) for base in node.bases]
            for node in tree.body
            if isinstance(node, ast.ClassDef)
        }
        changed = True
        while changed:
            changed = False
            for name, bases in classes.items():
                if name not in names and any(
                    base.split(".")[-1] in names for base in bases
                ):
                    names.add(name)
                    changed = True
    _TYPED_NAMES = names
    return names


# the pre-P334 name, kept as an alias for any external importer
def __getattr__(name: str):  # noqa: D103 — module-level alias
    if name == "TYPED_RAISE_NAMES":
        return frozenset(typed_raise_names())
    raise AttributeError(name)

WRITE_METHODS = {
    "save",
    "create",
    "update",
    "delete",
    "bulk_create",
    "bulk_update",
    "get_or_create",
    "update_or_create",
    "select_for_update",
}

INTENT_MARKER = "atomic-commit-intent:"


def _import_aliases(tree: ast.AST) -> dict[str, str]:
    """P335/A8b: the module's ``from common.exceptions import X as Y``
    bindings, local name -> ledger name. The pre-P335 matcher read raise
    NAMES, so ``raise _Ve(...)`` after a write slipped past the gate."""
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not node.module:
            continue
        if node.module.split(".")[-1] != "exceptions":
            continue
        for alias in node.names:
            local = alias.asname or alias.name
            if alias.name != local:
                aliases[local] = alias.name
    return aliases


def _is_typed_raise(node: ast.Raise, aliases: dict[str, str] | None = None) -> bool:
    """The raise names a typed LedgerSG exception class — directly, via
    an import alias, or via exc= Name/Call."""
    aliases = aliases or {}
    target = node.exc
    # `raise ValidationError(...)` — the Call's func
    if isinstance(target, ast.Call):
        target = target.func
    if isinstance(target, ast.Name):
        return target.id in typed_raise_names() or aliases.get(target.id) in typed_raise_names()
    if isinstance(target, ast.Attribute):
        return target.attr in typed_raise_names()
    return False


def _is_write_call(node: ast.AST) -> str | None:
    """A DB-write call site: ``something.save()`` / ``Model.objects.create()``/
    ``.update(...)`` etc. Returns the method name, else None.

    P336/D2 (LINT-01): the matcher used to accept the bare expression
    statement ONLY (``row.save()``), so a write BOUND TO A NAME bypassed
    the rule — ``row = Model.objects.create(...)``, the tuple-target
    ``obj, _ = Model.objects.get_or_create(...)``, the annotated
    ``row: Invoice = Model.objects.create(...)`` and the walrus
    ``if (row := Model.objects.create(...)):`` wrote, raised a typed
    refusal and left the caller's partial state committed with the gate
    silent. The same WRITE_METHODS set now governs every shape whose
    VALUE is the write call: ``ast.Expr`` (the bare call), ``ast.Assign``,
    ``ast.AnnAssign``, ``ast.NamedExpr`` — and, since P338/C3 (the P337
    audit's probe), ``ast.Return`` (``return Model.objects.create(...)``
    — a returned write committed just the same, and the pre-P338 shapes
    list had no node for it)."""
    value: ast.AST | None
    if isinstance(node, (ast.Expr, ast.Return)):
        value = node.value
    elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
        value = node.value
    else:
        return None
    if (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Attribute)
        and value.func.attr in WRITE_METHODS
    ):
        return value.func.attr
    return None


def _iter_own_exprs(stmt: ast.stmt) -> Iterator[ast.AST]:
    """Every node of ``stmt``'s OWN expressions — the statement's subtree
    minus the subtrees of its nested statements. Each nested statement is
    walked as its own predecessor by the caller (so its writes are
    reported at ITS line, never twice), and a nested ``with
    transaction.atomic():`` body is a deeper depth by construction — a
    walrus write inside it must never be read as the outer statement's
    depth-0 write."""
    stack: list[ast.AST] = [stmt]
    while stack:
        node = stack.pop()
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.stmt):
                continue
            stack.append(child)
            yield child


def _write_sites(stmt: ast.stmt) -> list[tuple[int, str]]:
    """Every DB-write site a depth-0 statement owns, as ``(lineno,
    method)``: the statement's own write (the bare call, the assigned
    call, the annotated assignment, the returned call), each walrus
    write in the statement's own expressions (an ``if``/``while`` test,
    a ``return`` value, an assignment's right-hand side), and — since
    P338/C3 (the P337 audit's probe) — each write call inside a
    comprehension the statement's own expressions carry
    (``[X.objects.create(...) for _ in y]``: the statement's value is a
    ListComp/SetComp/DictComp/GeneratorExp, never a Call, so the shape
    matcher above could not see the writes its element expression
    performs). A write node is reported once (the walrus rule and the
    comprehension rule can both reach a walrus inside a comprehension)."""
    sites: list[tuple[int, str]] = []
    reported: set[int] = set()

    def _add(lineno: int, method: str, call: ast.AST) -> None:
        if id(call) in reported:
            return
        reported.add(id(call))
        sites.append((lineno, method))

    method = _is_write_call(stmt)
    if method is not None:
        value = getattr(stmt, "value", None)
        _add(stmt.lineno, method, value if isinstance(value, ast.Call) else stmt)
    for node in _iter_own_exprs(stmt):
        if isinstance(node, ast.NamedExpr):
            walrus = _is_write_call(node)
            if walrus is not None:
                walrus_value = node.value
                _add(
                    node.lineno,
                    walrus,
                    walrus_value if isinstance(walrus_value, ast.Call) else node,
                )
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            for sub in ast.walk(node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in WRITE_METHODS
                ):
                    _add(sub.lineno, sub.func.attr, sub)
    return sites


def _atomic_depth(stmt: ast.stmt, depths: dict[int, int]) -> int:
    """The atomic() nesting depth a statement sits at (the function body
    = 0; each `with transaction.atomic():` block adds one)."""
    return depths.get(id(stmt), 0)


def _has_atomic_decorator(func: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """P334/F1: ``@transaction.atomic()`` (bare or called) on the function
    is an atomic block too — the depth walk only ever counted
    ``with transaction.atomic():`` blocks, so every decorated service
    method (``PaymentService.allocate`` among them) was reported as
    write-then-raise-outside-atomic the moment the raise set was
    completed. The whole body sits at depth 1 under the decorator."""
    for dec in func.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr == "atomic":
            return True
        if isinstance(target, ast.Name) and target.id == "atomic":
            return True
    return False


def _build_depths(func: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[int, int]:
    """Map statement-id -> atomic depth for the function's body."""
    depths: dict[int, int] = {}

    def walk(body: list[ast.stmt], depth: int) -> None:
        for stmt in body:
            depths[id(stmt)] = depth
            # a `with transaction.atomic():` block adds a level for its body
            if (
                isinstance(stmt, ast.With)
                and any(
                    (
                        isinstance(item.context_expr, ast.Call)
                        and isinstance(item.context_expr.func, ast.Attribute)
                        and item.context_expr.func.attr == "atomic"
                    )
                    or (
                        isinstance(item.context_expr, ast.Attribute)
                        and item.context_expr.attr == "atomic"
                    )
                    for item in stmt.items
                )
            ):
                walk(stmt.body, depth + 1)
            elif isinstance(stmt, (ast.If, ast.Try, ast.While, ast.For)):
                for branch in getattr(stmt, "body", []) + list(
                    getattr(stmt, "orelse", [])
                ) + list(getattr(stmt, "finalbody", [])):
                    if isinstance(branch, ast.stmt):
                        depths[id(branch)] = depth
                for field in ("body", "orelse", "finalbody"):
                    for branch in getattr(stmt, field, []):
                        if isinstance(
                            branch, (ast.If, ast.Try, ast.With, ast.While, ast.For)
                        ):
                            _walk_nested(branch, depth, depths)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                walk(stmt.body, depth)

    def _walk_nested(
        branch: ast.stmt, depth: int, depths: dict[int, int]
    ) -> None:
        for field in ("body", "orelse", "finalbody"):
            for sub in getattr(branch, field, []):
                depths[id(sub)] = depth if field == "body" else depth
                if isinstance(sub, (ast.If, ast.Try, ast.With, ast.AsyncWith)):
                    _walk_nested(sub, depth, depths)

    # P334/F1: a decorated method's whole body sits at depth 1
    walk(func.body, 1 if _has_atomic_decorator(func) else 0)
    return depths


def _line_has_marker(source_lines: list[str], lineno: int) -> bool:
    """The write line, or the comment line(s) immediately above it, carry
    the intent marker. A multi-line call puts ``.update(`` on the first
    line while the marker sits on the preceding comment line (the repo's
    own commenting convention). lineno is 1-based."""
    for cand in (lineno, lineno - 1, lineno - 2):
        if 1 <= cand <= len(source_lines):
            if INTENT_MARKER in source_lines[cand - 1]:
                return True
    return False


def check_file(path: Path) -> list[str]:
    """Lint one service module; return the violation report lines."""
    source = path.read_text(encoding="utf-8")
    source_lines = source.splitlines()
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"{path}: UNPARSEABLE ({exc})"]

    findings: list[str] = []
    aliases = _import_aliases(tree)
    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        depths = _build_depths(func)
        # the flat statement order; a write "precedes" the raise when it
        # appears earlier in the walk. A raise at depth >= 1 sits INSIDE a
        # transaction.atomic() block — the pair is atomic by construction,
        # never a finding (the doctrine's own remedy). Only a raise at the
        # function's depth 0 (outside ANY atomic) can leave the caller's
        # partial state committed behind it.
        body_stmts: list[ast.stmt] = []
        for node in ast.walk(func):
            if isinstance(node, ast.stmt) and id(node) in depths:
                body_stmts.append(node)
        ordered = sorted(body_stmts, key=lambda s: (s.lineno, s.col_offset))
        for stmt in ordered:
            if not isinstance(stmt, ast.Raise) or not _is_typed_raise(stmt, aliases):
                continue
            if _atomic_depth(stmt, depths) >= 1:
                continue  # the raise sits inside its own atomic() — safe
            # walk backward over the depth-0 predecessors
            idx = ordered.index(stmt)
            for prev in reversed(ordered[:idx]):
                if _atomic_depth(prev, depths) != 0:
                    continue
                for write_lineno, method in _write_sites(prev):
                    if _line_has_marker(source_lines, write_lineno):
                        continue  # the documented escape hatch
                    findings.append(
                        f"{path}:{write_lineno}: `{func.name}` — a .{method}() "
                        f"write precedes the typed raise at line {stmt.lineno} "
                        "outside transaction.atomic() — ATOMIC_REQUESTS commits "
                        "the partial state behind the refusal (audit 1's L-10); "
                        "wrap the write+raise pair in its own "
                        "transaction.atomic(), or mark the write line with "
                        f"`# {INTENT_MARKER} <why>` if the commit is intentional"
                    )
    return findings


def service_files(explicit: list[Path] | None = None) -> list[Path]:
    """The lint's scope: the service modules (apps/backend/apps/*/services/
    *.py), or the caller's explicit paths (the self-proof fixtures)."""
    if explicit:
        return [Path(p) for p in explicit]
    backend = REPO / "apps" / "backend"
    return sorted(
        p
        for p in (backend / "apps").glob("*/services/*.py")
        if p.is_file()
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        nargs="*",
        metavar="PATH",
        help="lint the service tree, or the given files (the self-proof shape)",
    )
    args = parser.parse_args(argv)
    if args.check is None:
        parser.error("use --check [file ...]")

    paths = service_files(args.check or None)
    findings: list[str] = []
    for path in paths:
        findings.extend(check_file(path))

    if findings:
        print(f"ATOMIC-ERROR LINT — {len(findings)} finding(s):")
        for line in findings:
            print(f"  {line}")
        return 1
    print(f"ATOMIC-ERROR LINT OK — {len(paths)} service module(s) clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
